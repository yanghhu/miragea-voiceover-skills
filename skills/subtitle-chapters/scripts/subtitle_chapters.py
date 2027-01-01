#!/usr/bin/env python3
"""Subtitle chapter marks (字幕章节时间戳): turn an SRT into a draft chapter list (chapters_youtube.txt, 00:00 style) by looking for
transition phrases (第一步, 接下来, 最后, 下面) and long pauses. Offline, rule based, read-only: the subtitle file is never changed.
Titles are draft cue text, a human should rename them. Chapters shorter than --min-len seconds are merged into the previous one.

  python3 scripts/subtitle_chapters.py selftest
  python3 scripts/subtitle_chapters.py transcribe MEDIA -o OUT [--dry-run]     # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_chapters.py demo -o DIR                              # DIR/talk.srt (fictional), no key, no network
  python3 scripts/subtitle_chapters.py build SRT -o OUT [--min-len 10] [--gap 2.5]   # chapters_youtube.txt, chapters.csv, report.md
  python3 scripts/subtitle_chapters.py verify SRT -o OUT [--min-len 10] [--gap 2.5]  # outputs match a fresh run, input unchanged

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, hashlib, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.0, 6.0, "大家好，今天讲怎么给视频加字幕"),
    (6.1, 14.0, "先说一下整个流程一共分四步"),
    (14.1, 24.0, "第一步，准备好视频和文字稿"),
    (24.1, 40.0, "文件名不要带空格，格式用 mp4 就可以"),
    (40.1, 52.0, "接下来，用工具识别出字幕"),
    (52.1, 70.0, "识别完成后会得到一份字幕文件"),
    (74.0, 86.0, "第三步，检查字幕有没有错字"),
    (86.1, 100.0, "重点看人名和数字"),
    (100.1, 112.0, "最后，导出成片并上传"),
    (112.1, 125.0, "上传前再完整看一遍，今天就到这里"),
]
MARKERS = ["第一步", "第二步", "第三步", "第四步", "接下来", "下面", "然后是", "最后", "总结一下", "首先", "其次", "再来看", "我们来看", "说一下"]


class Err(Exception):
    pass


def ts_parse(s):
    m = re.match(r"\s*(?:(\d+):)?(\d+):(\d+)(?:[,.](\d+))?", s)
    if not m:
        raise Err("时间轴格式不对：%s" % s.strip()[:40])
    frac = m.group(4) or "0"
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(frac) / (10 ** len(frac))


def read_subs(path):
    if not os.path.isfile(path):
        raise Err("找不到字幕文件：%s" % path)
    try:
        raw = open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    except UnicodeDecodeError:
        raise Err("字幕不是 UTF-8 编码，请另存为 UTF-8：%s" % path)
    cues = []
    for block in re.split(r"\n\s*\n", raw.strip()):
        lines = block.split("\n")
        idx = next((i for i, x in enumerate(lines) if "-->" in x), None)
        if idx is None:
            continue
        a, b = lines[idx].split("-->")[:2]
        cues.append((ts_parse(a), ts_parse(b.split()[0] if b.split() else b), " ".join(x.strip() for x in lines[idx + 1:] if x.strip())))
    if not cues:
        raise Err("没有读到字幕：%s" % path)
    return cues


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def csv_safe(x):
    x = re.sub(r"[\x00-\x1f\x7f]", " ", str(x)).lstrip()
    return "'" + x if x[:1] in "=+-@" else x


def md_safe(s):
    s = re.sub(r"[\x00-\x1f\x7f]", " ", str(s))
    for ch, rep in (("&", "＆"), ("<", "＜"), (">", "＞"), ("|", "/"), ("`", "'"), ("*", "＊"), ("_", "＿"), ("[", "（"), ("]", "）")):
        s = s.replace(ch, rep)
    return s


def fmt_t(sec):
    sec = int(sec)
    return "%02d:%02d" % (sec // 60, sec % 60)


def mmss(sec):
    sec = int(sec)
    return "%d:%02d" % (sec // 60, sec % 60) if sec < 3600 else "%d:%02d:%02d" % (sec // 3600, sec % 3600 // 60, sec % 60)


def title_of(t):
    t = re.sub(r"^(第[一二三四五六七八九十]步|首先|其次|接下来|下面|然后是|最后|总结一下|再来看|我们来看|说一下)[，,：: ]*", "", t).strip() or t
    return t[:18]


def build_chapters(cues, min_len, gap):
    """Return list of (cue_index, start_seconds, reason, title). First chapter always starts at 0."""
    starts = [(1, 0.0, "开头", title_of(cues[0][2]))]
    for i in range(1, len(cues)):
        a, b, t = cues[i]
        reason = None
        m = next((x for x in MARKERS if t.startswith(x)), None)
        if m:
            reason = "转场词：" + m
        elif a - cues[i - 1][1] >= gap:
            reason = "停顿 %.1f 秒" % (a - cues[i - 1][1])
        if reason:
            starts.append((i + 1, a, reason, title_of(t)))
    kept = [starts[0]]
    for s in starts[1:]:
        if s[1] - kept[-1][1] >= min_len:
            kept.append(s)
    return kept


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows([[csv_safe(x) for x in r] for r in rows])


def write_outputs(a, cues):
    os.makedirs(a.output, exist_ok=True)
    ch = build_chapters(cues, a.min_len, a.gap)
    open(os.path.join(a.output, "chapters_youtube.txt"), "w", encoding="utf-8").write(
        "\n".join("%s %s" % (mmss(s), re.sub(r"[\x00-\x1f\x7f]", " ", t)) for _, s, _, t in ch) + "\n")
    write_csv(os.path.join(a.output, "chapters.csv"), ["chapter", "start", "cue", "reason", "draft_title"],
              [(n, mmss(s), i, r, t) for n, (i, s, r, t) in enumerate(ch, 1)])
    end = cues[-1][1]
    md = ["# 字幕章节时间戳报告", "", "字幕 %d 条（输入指纹 %s），总长 %s，生成 %d 个章节草稿。" % (len(cues), sha(a.srt), mmss(end), len(ch)), ""]
    for n, (i, s, r, t) in enumerate(ch, 1):
        md.append("- 第 %d 章 %s（第 %d 条，%s）：%s" % (n, mmss(s), i, md_safe(r), md_safe(t)))
    notes = []
    if len(ch) < 3:
        notes.append("章节不足 3 个，YouTube 章节功能要求至少 3 个，请调低 --min-len 或 --gap，或手动补。")
    md += ["", *notes, "标题只是字幕原句草稿，请按内容改成短标题；每章至少 %g 秒，第一章从 0:00 开始。脚本只生成草稿，不改字幕。" % a.min_len]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    return ch


def cmd_build(a):
    cues = read_subs(a.srt)
    ch = write_outputs(a, cues)
    print("字幕 %d 条，生成 %d 个章节草稿" % (len(cues), len(ch)))
    for i, s, r, t in ch:
        print("  %s %s（%s）" % (mmss(s), t, r))
    if len(ch) < 3:
        print("提示：章节不足 3 个，YouTube 章节功能至少要 3 个")
    print("明细见 %s/chapters_youtube.txt、chapters.csv、report.md" % a.output)
    return 0


def cmd_verify(a):
    cues = read_subs(a.srt)
    for name in ("chapters_youtube.txt", "chapters.csv", "report.md"):
        if not os.path.isfile(os.path.join(a.output, name)):
            raise Err("找不到 %s/%s，先运行 build" % (a.output, name))
    if "输入指纹 %s" % sha(a.srt) not in open(os.path.join(a.output, "report.md"), encoding="utf-8").read():
        print("不一致：字幕文件与生成报告时不同，请重新运行 build")
        return 1
    ch = build_chapters(cues, a.min_len, a.gap)
    got = list(csv.reader(open(os.path.join(a.output, "chapters.csv"), encoding="utf-8", newline="")))[1:]
    if [r[1] for r in got] != [mmss(x[1]) for x in ch]:
        print("不一致：chapters.csv 与重新计算不同（--min-len、--gap 是否与 build 时一致？）")
        return 1
    print("核对通过：字幕 %d 条，%d 个章节，原字幕未被修改（指纹 %s）" % (len(cues), len(ch), sha(a.srt)))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "talk.srt"), SAMPLE)
    print("已写出示例：%s/talk.srt（虚构，10 条字幕教程口播，约 2 分钟）" % a.output)
    return 0


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "recognized.srt")
    if a.dry_run:
        K.write_srt(p, SAMPLE)
        print("wrote %s（%d 条，示例字幕）  [dry-run：未调用接口]" % (p, len(SAMPLE)))
        return 0
    K.require_key(False)
    if not a.media or not os.path.isfile(a.media):
        raise K.KitError("找不到音视频文件：%s" % a.media)
    if os.path.exists(p):
        os.remove(p)
    r = subprocess.run([sys.executable, K.CLIENT, "recognize", "--file", a.media, "--wait", "--subtitle-format", "srt", "--output", p],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write((r.stdout + r.stderr)[-600:] + "\n")
        raise SystemExit(r.returncode or 1)
    print("wrote %s" % p)
    return 0


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    cues = read_subs(d + "/talk.srt")
    ch = build_chapters(cues, 10, 2.5)
    assert [x[0] for x in ch] == [1, 3, 5, 7, 9], ch
    assert mmss(75) == "1:15" and mmss(3700) == "1:01:40"
    assert csv_safe("  =1+1") == "'=1+1" and "<" not in md_safe("<b>")
    ns = argparse.Namespace(srt=d + "/talk.srt", output=d + "/o", min_len=10.0, gap=2.5)
    assert cmd_build(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_chapters.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="ch_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="ch_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("build", cmd_build), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="ch_out")
        x.add_argument("--min-len", type=float, default=10.0); x.add_argument("--gap", type=float, default=2.5); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
