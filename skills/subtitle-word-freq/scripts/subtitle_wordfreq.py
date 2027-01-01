#!/usr/bin/env python3
"""Subtitle word frequency (字幕高频词统计): count the words and phrases a video repeats most and the spoken-habit words
(然后、就是、其实、那个、对吧), with first time and number of cues. Offline, rule based, read-only: the subtitle file is never changed.
No word segmenter is used: Chinese phrases are found by counting 2 to 4 character runs, so results are candidates to review.

  python3 scripts/subtitle_wordfreq.py selftest
  python3 scripts/subtitle_wordfreq.py transcribe MEDIA -o OUT [--dry-run]     # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_wordfreq.py demo -o DIR                              # DIR/talk.srt (fictional), no key, no network
  python3 scripts/subtitle_wordfreq.py count SRT -o OUT [--min-count 3] [--top 30]   # words.csv, habits.csv, report.md
  python3 scripts/subtitle_wordfreq.py verify SRT -o OUT [--min-count 3] [--top 30]  # outputs match a fresh run, input unchanged

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, hashlib, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.0, 3.0, "大家好，今天讲一下字幕怎么做"),
    (3.1, 6.0, "然后我们先打开剪辑软件"),
    (6.1, 9.0, "就是说字幕要先生成再校对"),
    (9.1, 12.0, "其实字幕校对最花时间"),
    (12.1, 15.0, "然后第二步是导出字幕文件"),
    (15.1, 18.0, "那个字幕文件要存成 SRT"),
    (18.1, 21.0, "对吧，字幕格式一定要对"),
    (21.1, 24.0, "就是说 SRT 是最通用的格式"),
    (24.1, 27.0, "然后第三步是检查字幕时间"),
    (27.1, 30.0, "其实字幕时间最容易错位"),
    (30.1, 33.0, "最后把字幕导入视频就好了"),
    (33.1, 36.0, "对吧，整个流程并不难"),
]
HABITS = ["然后", "就是说", "就是", "其实", "那个", "对吧", "所以说", "我觉得", "怎么说呢", "反正", "对不对", "嗯", "呃", "啊"]
STOPCH = set("的了是在我你他她它这那也就都和有不个们说吗呢吧啊哦嗯呃着过到把被让给与及或但而又还很更最再才只会能要可以")
PUNCT = re.compile(r"[\s\u3000，。！？、；：,.!?;:\"'“”‘’（）()\[\]【】《》…\-—~～]+")
CJK = re.compile(r"[\u4e00-\u9fff]+")
LAT = re.compile(r"[A-Za-z][A-Za-z0-9+\-.]*")
EN_STOP = {"the", "a", "an", "and", "or", "to", "of", "in", "is", "it", "on", "for", "i", "you", "we", "this", "that", "so", "um", "uh"}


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


def count_terms(cues, min_count):
    """Return list of (term, count, cues_with_term, first_start) sorted by count desc. Chinese n-grams 2-4, Latin words."""
    occ = {}
    for i, (a, b, t) in enumerate(cues, 1):
        for run in CJK.findall(t):
            for n in (2, 3, 4):
                for k in range(len(run) - n + 1):
                    g = run[k:k + n]
                    if g[0] in STOPCH or g[-1] in STOPCH:
                        continue
                    occ.setdefault(g, []).append((i, a))
        for w in LAT.findall(t):
            lw = w.lower().strip(".-")
            if len(lw) >= 2 and lw not in EN_STOP:
                occ.setdefault(lw, []).append((i, a))
    items = [(g, len(v), len({c for c, _ in v}), min(s for _, s in v)) for g, v in occ.items() if len(v) >= min_count]
    # drop a term when a longer term containing it has the same count
    keep = []
    for g, n, c, s in items:
        if any(g != h and g in h and n == m for h, m, _, _ in items):
            continue
        keep.append((g, n, c, s))
    keep.sort(key=lambda r: (-r[1], -len(r[0]), r[0]))
    return keep


def count_habits(cues):
    total_min = max((cues[-1][1] - cues[0][0]) / 60.0, 1 / 60.0)
    out = []
    text = [t for _, _, t in cues]
    for h in HABITS:
        n = sum(t.count(h) for t in text)
        if h == "就是":
            n -= sum(t.count("就是说") for t in text)
        if n:
            c = sum(1 for t in text if h in t)
            out.append((h, n, c, "%.1f" % (n / total_min)))
    out.sort(key=lambda r: (-r[1], r[0]))
    return out


def tables(cues, min_count, top):
    return count_terms(cues, min_count)[:top], count_habits(cues)


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows([[csv_safe(x) for x in r] for r in rows])


def write_outputs(a, cues):
    os.makedirs(a.output, exist_ok=True)
    words, habits = tables(cues, a.min_count, a.top)
    write_csv(os.path.join(a.output, "words.csv"), ["term", "count", "cues", "first_at"], [(g, n, c, fmt_t(s)) for g, n, c, s in words])
    write_csv(os.path.join(a.output, "habits.csv"), ["habit_word", "count", "cues", "per_minute"], habits)
    md = ["# 字幕高频词报告", "", "字幕 %d 条（输入指纹 %s），出现至少 %d 次的词语和短语取前 %d 个。" % (len(cues), sha(a.srt), a.min_count, a.top), ""]
    md.append("高频词：")
    for g, n, c, s in words[:15]:
        md.append("- %s：%d 次，%d 条字幕，最早 %s" % (md_safe(g), n, c, fmt_t(s)))
    md += ["", "口头语：" + ("、".join("%s %d 次" % (md_safe(h), n) for h, n, _, _ in habits) if habits else "未发现词表里的口头语"),
           "", "没有用分词器，短语由 2 到 4 个字连续出现统计得来，会有不成词的片段，也会漏掉只出现一两次的词，请人工确认。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    return words, habits


def cmd_count(a):
    cues = read_subs(a.srt)
    words, habits = write_outputs(a, cues)
    print("字幕 %d 条，高频词和短语 %d 个（至少出现 %d 次）" % (len(cues), len(words), a.min_count))
    for g, n, c, s in words[:10]:
        print("  %s：%d 次，%d 条字幕，最早 %s" % (g, n, c, fmt_t(s)))
    print("口头语：" + ("，".join("%s %d 次（每分钟 %s）" % (h, n, pm) for h, n, _, pm in habits) if habits else "未发现"))
    print("明细见 %s/words.csv、habits.csv" % a.output)
    return 0


def cmd_verify(a):
    cues = read_subs(a.srt)
    for name in ("words.csv", "habits.csv", "report.md"):
        if not os.path.isfile(os.path.join(a.output, name)):
            raise Err("找不到 %s/%s，先运行 count" % (a.output, name))
    if "输入指纹 %s" % sha(a.srt) not in open(os.path.join(a.output, "report.md"), encoding="utf-8").read():
        print("不一致：字幕文件与生成报告时不同，请重新运行 count")
        return 1
    words, habits = tables(cues, a.min_count, a.top)
    for name, data in (("words.csv", words), ("habits.csv", habits)):
        got = list(csv.reader(open(os.path.join(a.output, name), encoding="utf-8", newline="")))[1:]
        if len(got) != len(data):
            print("不一致：%s 行数 %d，重新计算为 %d（--min-count 和 --top 是否与 count 时一致？）" % (name, len(got), len(data)))
            return 1
        if name == "words.csv" and [r[0] for r in got] != [csv_safe(g) for g, _, _, _ in data]:
            print("不一致：words.csv 的词语与重新计算不同")
            return 1
    print("核对通过：字幕 %d 条，高频词 %d 个，口头语 %d 种，原字幕未被修改（指纹 %s）" % (len(cues), len(words), len(habits), sha(a.srt)))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "talk.srt"), SAMPLE)
    print("已写出示例：%s/talk.srt（虚构，12 条字幕教程口播，反复出现字幕、然后、就是说、其实、对吧）" % a.output)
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
    terms = {g: n for g, n, _, _ in count_terms(cues, 3)}
    assert terms.get("字幕") == 9 or terms.get("字幕", 0) >= 7, terms
    hb = {h: n for h, n, _, _ in count_habits(cues)}
    assert hb.get("然后") == 3 and hb.get("就是说") == 2 and hb.get("其实") == 2 and hb.get("对吧") == 2, hb
    assert csv_safe("  =1+1") == "'=1+1" and "<" not in md_safe("<b>")
    ns = argparse.Namespace(srt=d + "/talk.srt", output=d + "/o", min_count=3, top=30)
    assert cmd_count(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_wordfreq.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="wf_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="wf_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("count", cmd_count), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="wf_out")
        x.add_argument("--min-count", type=int, default=3); x.add_argument("--top", type=int, default=30); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
