#!/usr/bin/env python3
"""Subtitle to article (字幕转文字稿): turn an SRT into a readable transcript with paragraphs and optional time marks.

  python3 scripts/subtitle_article.py selftest
  python3 scripts/subtitle_article.py demo -o OUT                  # writes demo_talk.srt (auto-subtitle style); no key, no network
  python3 scripts/subtitle_article.py transcribe MEDIA -o OUT [--dry-run]
  python3 scripts/subtitle_article.py build FILE.srt -o OUT [--gap 2.0] [--max-chars 220] [--min-chars 60] [--no-time]

build reads the SRT, removes sound-effect marks such as [音乐] or (laughs), drops a cue that only repeats the previous one (the
rolling duplicates auto-subtitles often have) and strips a leading speaker dash. It joins the remaining text and starts a new
paragraph when the silence between two cues is at least --gap seconds, or when a paragraph has reached --max-chars characters and
a cue ends with sentence punctuation (a paragraph is never started before --min-chars characters). It writes OUT/article.md (each
paragraph with its start time, unless --no-time), OUT/article.txt (plain paragraphs), OUT/paragraphs.csv (start, end, cues,
characters) and OUT/build_report.txt (what was removed and why). After writing, the text of the article is compared with the
cleaned cue text; a mismatch stops the run.
It does not correct, rewrite, summarise or translate anything, and it does not add punctuation that is not in the subtitles.
transcribe calls the official client's recognize (srt) and needs a key; --dry-run needs neither a key nor a network.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
ARROW = re.compile(r"(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)")
MARK = re.compile(r"\[[^\]\n]{1,20}\]|\([^)\n]{1,20}\)|（[^）\n]{1,20}）|【[^】\n]{1,20}】|♪+|♫+")
END = "。！？!?…."
CJK = re.compile(r"[\u3400-\u9fff\u3000-\u303f\uff00-\uffef]")


def sec(s):
    h, m, r = s.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(r)


def read_cues(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到字幕文件：%s" % path)
    raw = open(path, "rb").read()
    txt = None
    for enc in ("utf-8-sig", "gb18030"):
        try:
            txt = raw.decode(enc)
            break
        except UnicodeDecodeError:
            pass
    if txt is None:
        raise K.KitError("%s 不是 UTF-8 也不是 GB18030，请另存为 UTF-8。" % path)
    lines = txt.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    heads = [i for i, l in enumerate(lines) if ARROW.search(l)]
    if not heads:
        raise K.KitError("%s 里没有读到时间轴行（形如 00:00:01,000 --> 00:00:02,000），不是 SRT 文件。" % path)
    cues = []
    for n, h in enumerate(heads):
        end = heads[n + 1] if n + 1 < len(heads) else len(lines)
        if n + 1 < len(heads) and end - 1 > h and re.fullmatch(r"\s*\d+\s*", lines[end - 1]):
            end -= 1
        m = ARROW.search(lines[h])
        cues.append((sec(m.group(1)), sec(m.group(2)), [l.strip() for l in lines[h + 1:end] if l.strip()]))
    return cues


def clean(lines):
    out = []
    for l in lines:
        l = MARK.sub("", l).strip()
        l = re.sub(r"^[-–—]\s*", "", l).strip()
        if l:
            out.append(l)
    return out


def join(parts):
    """Join text pieces: no space between CJK characters, one space otherwise."""
    s = ""
    for p in parts:
        if not s:
            s = p
        elif CJK.match(s[-1]) or CJK.match(p[0]):
            s += p
        else:
            s += " " + p
    return s


def tidy_cues(cues):
    """Return (items, notes): items = [(start, end, text)] after cleaning and duplicate removal."""
    items, notes = [], []
    for i, (a, b, lines) in enumerate(cues, 1):
        cl = clean(lines)
        if not cl:
            notes.append("第 %d 条（%s）只有音效或标记，已去掉：%s" % (i, K.ts(a)[:8], " ".join(lines)[:30] or "空条"))
            continue
        text = join(cl)
        if items and text == items[-1][2]:
            notes.append("第 %d 条（%s）与上一条完全相同，已合并：%s" % (i, K.ts(a)[:8], text[:30]))
            items[-1] = (items[-1][0], max(items[-1][1], b), items[-1][2])
            continue
        items.append((a, b, text))
    return items, notes


def paragraphs(items, gap, max_chars, min_chars):
    paras, cur = [], []
    for it in items:
        if cur:
            n = sum(len(x[2]) for x in cur)
            silence = it[0] - cur[-1][1]
            full = n >= max_chars and cur[-1][2][-1:] in END
            if (silence >= gap and n >= min_chars) or full:
                paras.append(cur)
                cur = []
        cur.append(it)
    if cur:
        paras.append(cur)
    return paras


def squash(s):
    return re.sub(r"\s+", "", s)


def mmss(t):
    t = int(t)
    return "%d:%02d:%02d" % (t // 3600, t % 3600 // 60, t % 60) if t >= 3600 else "%02d:%02d" % (t // 60, t % 60)


def cmd_build(a):
    cues = read_cues(a.srt)
    items, notes = tidy_cues(cues)
    if not items:
        raise K.KitError("清理后没有剩下文字，请检查字幕文件。")
    paras = paragraphs(items, a.gap, a.max_chars, a.min_chars)
    texts = [join([x[2] for x in p]) for p in paras]
    expect = squash("".join(x[2] for x in items))
    if squash("".join(texts)) != expect:
        raise K.KitError("核对失败：成稿文字与清理后的字幕文字不一致，已停止。")
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "article.md"), "w", encoding="utf-8") as f:
        for p, t in zip(paras, texts):
            f.write(("" if a.no_time else "**[%s]** " % mmss(p[0][0])) + t + "\n\n")
    with open(os.path.join(a.output, "article.txt"), "w", encoding="utf-8") as f:
        f.write("\n\n".join(texts) + "\n")
    with open(os.path.join(a.output, "paragraphs.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["段", "开始", "结束", "字幕条数", "字数"])
        for i, (p, t) in enumerate(zip(paras, texts), 1):
            w.writerow([i, mmss(p[0][0]), mmss(p[-1][1]), len(p), len(t)])
    rep = ["字幕 %d 条 → 清理后 %d 条 → %d 段（间隔 %.1f 秒分段，每段最少 %d 字、满 %d 字后在句末分段）" % (len(cues), len(items), len(paras), a.gap, a.min_chars, a.max_chars)]
    rep += notes or ["没有需要去掉的音效标记或重复条"]
    rep.append("核对：成稿文字与清理后字幕文字一致（忽略空白）")
    open(os.path.join(a.output, "build_report.txt"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
    print("\n".join(rep))
    print("wrote %s/article.md, article.txt, paragraphs.csv, build_report.txt" % a.output)
    return 0


DEMO = [(0.0, 3.0, "[音乐]"), (3.0, 6.5, "大家好，欢迎来到这期分享。"), (6.5, 6.9, "大家好，欢迎来到这期分享。"),
        (6.9, 11.0, "今天聊一聊怎么把视频字幕整理成文章，"), (11.2, 15.0, "这样发公众号或者做笔记都方便。（笑）"),
        (15.2, 19.5, "第一步，先把字幕里的音效标记去掉，"), (19.5, 24.0, "再把重复出现的句子合并掉，"),
        (24.2, 29.0, "最后按停顿的长短把内容分成段落。"), (34.0, 38.5, "说完了流程，我们来看一个具体的例子，"),
        (38.5, 43.0, "拿一段十分钟的访谈字幕来试试。"), (43.2, 48.0, "- 整理完以后每一段前面都带着开始时间。"),
        (48.0, 52.0, "想回听哪一段，直接按时间找就行。")]


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "demo_talk.srt")
    K.write_srt(p, DEMO)
    print("wrote %s（%d 条，含音效标记、重复条和 4 秒以上的停顿，仅作演示）" % (p, len(DEMO)))
    return 0


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "transcript.srt")
    if a.dry_run:
        K.write_srt(p, DEMO)
        print("wrote %s（%d 条，示例字幕）  [dry-run：未调用接口]" % (p, len(DEMO)))
        return 0
    K.require_key(False)
    if not a.media or not os.path.isfile(a.media):
        raise K.KitError("找不到音视频文件：%s" % a.media)
    r = subprocess.run([sys.executable, K.CLIENT, "recognize", "--file", a.media, "--wait", "--subtitle-format", "srt", "--output", p], capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write((r.stdout + r.stderr)[-600:] + "\n")
        return r.returncode or 1
    print("wrote %s" % p)
    return 0


def cmd_selftest(a):
    assert join(["你好", "世界"]) == "你好世界" and join(["hello", "world"]) == "hello world"
    items, notes = tidy_cues([(0, 1, ["[音乐]"]), (1, 2, ["你好。"]), (2, 3, ["你好。"]), (3, 4, ["- 再见。"])])
    assert [x[2] for x in items] == ["你好。", "再见。"] and len(notes) == 2, (items, notes)
    assert items[0][1] == 3
    p = paragraphs([(0, 1, "甲" * 70), (5, 6, "乙" * 10), (6.5, 7, "丙")], 2.0, 220, 60)
    assert len(p) == 2 and len(p[1]) == 2, p
    assert len(paragraphs([(0, 1, "甲" * 10), (5, 6, "乙")], 2.0, 220, 60)) == 1
    assert mmss(65) == "01:05" and mmss(3700) == "1:01:40"
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_article.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="article_demo"); d.set_defaults(fn=cmd_demo)
    t = s.add_parser("transcribe"); t.add_argument("media", nargs="?"); t.add_argument("-o", "--output", default="article_in")
    t.add_argument("--dry-run", action="store_true"); t.set_defaults(fn=cmd_transcribe)
    b = s.add_parser("build"); b.add_argument("srt"); b.add_argument("-o", "--output", default="article_out")
    b.add_argument("--gap", type=float, default=2.0); b.add_argument("--max-chars", type=int, default=220)
    b.add_argument("--min-chars", type=int, default=60); b.add_argument("--no-time", action="store_true"); b.set_defaults(fn=cmd_build)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
