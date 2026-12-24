#!/usr/bin/env python3
"""Video chapter stamps (视频章节时间戳): turn a timed subtitle file (SRT or WebVTT) plus your chapter list into a
chapter list you can paste into a video description, and check it against the published chapter rules before you upload.
Reads files only; never rewrites your subtitle text and never calls the service (except `transcribe`).

  python3 scripts/voice_chapters.py selftest
  python3 scripts/voice_chapters.py transcribe MEDIA -o OUT [--dry-run]     # official client `recognize` -> OUT/recognized.srt
  python3 scripts/voice_chapters.py demo -o DIR                             # DIR/subs.srt + DIR/chapters.txt (fictional), no key, no network
  python3 scripts/voice_chapters.py build SUBS CHAPTERS -o OUT [--total SEC] [--first-zero]
                                                                            # OUT/chapters_youtube.txt, chapters.csv, report.md, ideas.txt
  python3 scripts/voice_chapters.py verify SUBS CHAPTERS OUT [--strict]     # output times == subtitle start times; --strict also fails on rule problems

CHAPTERS is UTF-8 text, one chapter per line: `title | words that the chapter's first subtitle line contains`.
Without the `|` part, the title itself is searched. Chapters must be listed in video order. A chapter starts at the first subtitle line
(after the previous chapter's line) whose text contains those words (punctuation and spaces ignored). Times are cut down to whole seconds.
Rules checked (from the video platform's help page): first stamp 00:00, at least three stamps, ascending, every chapter at least 10 seconds.
The end of the last chapter is --total or, without it, the end of the last subtitle line.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
MIN_LEN = 10
MIN_COUNT = 3
SAMPLE = [
    (0.0, 4.0, "大家好，今天讲怎么清洁家里的空气炸锅。"),
    (4.4, 9.0, "一共四步，每一步都不难。"),
    (9.5, 16.0, "第一步，断电放凉，别带着余热去洗。"),
    (16.5, 30.0, "等机器凉下来，大概要二十分钟，这段时间可以先准备工具。"),
    (30.5, 40.0, "准备软毛刷、中性洗洁精和一块干布。"),
    (40.5, 55.0, "第二步，拆下内锅和炸篮，分开泡水。"),
    (55.5, 61.0, "注意别泡电源线和加热部分。"),
    (61.5, 75.0, "第三步，处理油垢，用软毛刷蘸洗洁精刷。"),
    (75.5, 92.0, "顽固的油渍泡十分钟再刷，别用钢丝球。"),
    (92.5, 98.0, "第四步，擦干装回，晾干再装。"),
]
SAMPLE_CHAPTERS = """开场 | 大家好
断电放凉 | 断电放凉
拆下内锅 | 拆下内锅
处理油垢 | 处理油垢
擦干装回 | 擦干装回
常见问题 | 常见问题
"""


class Err(Exception):
    pass


def ts_fmt(sec):
    ms = int(round(max(sec, 0) * 1000))
    h, r = divmod(ms, 3600000)
    m, r = divmod(r, 60000)
    s, ms = divmod(r, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def ts_parse(s):
    m = re.match(r"\s*(?:(\d+):)?(\d+):(\d+)(?:[,.](\d+))?", s)
    if not m:
        raise Err("时间轴格式不对：%s" % s.strip()[:40])
    frac = m.group(4) or "0"
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(frac) / (10 ** len(frac))


def read_text(path, what):
    if not os.path.isfile(path):
        raise Err("找不到%s：%s" % (what, path))
    try:
        return open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    except UnicodeDecodeError:
        raise Err("%s不是 UTF-8 编码，请先另存为 UTF-8：%s" % (what, path))


def read_cues(path):
    cues = []
    for block in re.split(r"\n\s*\n", read_text(path, "字幕文件").strip()):
        lines = [x for x in block.split("\n") if x.strip()]
        for i, ln in enumerate(lines):
            if "-->" in ln:
                a, b = ln.split("-->", 1)
                body = [re.sub(r"<[^>]+>", "", x).strip() for x in lines[i + 1:]]
                cues.append((ts_parse(a), ts_parse(b.split()[0]), " ".join(x for x in body if x)))
                break
    if not cues:
        raise Err("没有读到字幕条（支持 SRT 和 WebVTT，UTF-8）：%s" % path)
    return cues


def norm(t):
    return re.sub(r"[\W_]+", "", t.lower())


def read_chapters(path):
    out = []
    for n, raw in enumerate(read_text(path, "章节表").split("\n"), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        title, _, key = line.partition("|")
        title, key = title.strip(), key.strip() or title.strip()
        if not title:
            raise Err("章节表第 %d 行没有标题。" % n)
        if not norm(key):
            raise Err("章节表第 %d 行的查找词里没有文字。" % n)
        out.append((title, key))
    if not out:
        raise Err("章节表里没有章节。")
    return out


def stamp(sec, long_form):
    sec = int(sec)
    h, r = divmod(sec, 3600)
    m, s = divmod(r, 60)
    return "%d:%02d:%02d" % (h, m, s) if long_form else "%02d:%02d" % (h * 60 + m, s)


def locate(cues, chapters, first_zero):
    """return list of dict(title, key, idx, start) ; start None when not found"""
    res, pos = [], 0
    for title, key in chapters:
        k = norm(key)
        hit = None
        for i in range(pos, len(cues)):
            if k in norm(cues[i][2]):
                hit = i
                break
        if hit is None:
            res.append(dict(title=title, key=key, idx=None, start=None))
        else:
            res.append(dict(title=title, key=key, idx=hit, start=int(cues[hit][0])))
            pos = hit + 1
    found = [r for r in res if r["idx"] is not None]
    note = None
    if first_zero and found and found[0]["start"] != 0:
        note = "第一个章节原来从 %s 开始，已按 --first-zero 改成 00:00。" % stamp(found[0]["start"], False)
        found[0]["start"] = 0
    return res, note


def analyse(res, total):
    ideas = []
    found = [r for r in res if r["idx"] is not None]
    for r in res:
        if r["idx"] is None:
            ideas.append("章节「%s」：字幕里没有找到「%s」（或它出现在上一章之前），没有写进列表。检查查找词，或这一章视频里不存在。" % (r["title"], r["key"]))
    if found and found[0]["start"] != 0:
        ideas.append("第一个章节从 %s 开始，不是 00:00：平台要求第一个时间戳必须是 00:00。把开场也列成一章，或加 --first-zero。" % stamp(found[0]["start"], False))
    if len(found) < MIN_COUNT:
        ideas.append("只有 %d 个章节：平台要求至少 %d 个时间戳。" % (len(found), MIN_COUNT))
    for a, b in zip(found, found[1:]):
        if b["start"] <= a["start"]:
            ideas.append("章节「%s」和「%s」的时间没有递增（%s、%s）。" % (a["title"], b["title"], stamp(a["start"], False), stamp(b["start"], False)))
    for i, r in enumerate(found):
        end = found[i + 1]["start"] if i + 1 < len(found) else total
        r["len"] = int(end) - r["start"]
        if r["len"] < MIN_LEN:
            ideas.append("章节「%s」（%s）只有 %d 秒，不足 %d 秒：和相邻章节合并，或把这一章删掉。" % (r["title"], stamp(r["start"], False), r["len"], MIN_LEN))
    return found, ideas


def cmd_build(a):
    cues = read_cues(a.subs)
    chapters = read_chapters(a.chapters)
    total = a.total if a.total is not None else cues[-1][1]
    if total <= 0:
        raise Err("--total 必须大于 0。")
    res, note = locate(cues, chapters, a.first_zero)
    found, ideas = analyse(res, total)
    if not found:
        raise Err("所有章节的查找词都没有在字幕里找到，请检查章节表。")
    if note:
        ideas.insert(0, note)
    long_form = total >= 3600
    os.makedirs(a.output, exist_ok=True)
    lines = ["%s %s" % (stamp(r["start"], long_form), r["title"]) for r in found]
    open(os.path.join(a.output, "chapters_youtube.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    with open(os.path.join(a.output, "chapters.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "时间", "秒", "标题", "字幕条序号", "命中字幕", "章节时长秒"])
        for n, r in enumerate(found, 1):
            t = cues[r["idx"]][2]
            w.writerow([n, stamp(r["start"], long_form), r["start"], "'" + r["title"] if r["title"][:1] in "=+-@" else r["title"], r["idx"] + 1,
                        "'" + t if t[:1] in "=+-@" else t, r["len"]])
    rep = ["# 视频章节时间戳报告", "",
           "- 字幕 %d 条，视频总长按 %.0f 秒计（%s）" % (len(cues), total, "来自 --total" if a.total is not None else "最后一条字幕的结束时间"),
           "- 章节表 %d 行，写进列表 %d 个" % (len(chapters), len(found)), "", "## 章节列表", ""]
    for r in found:
        rep.append("- %s %s（%d 秒）" % (stamp(r["start"], long_form), r["title"].replace("\\", "\\\\"), r["len"]))
    rep += ["", "## 怎么用", "",
            "1. chapters_youtube.txt 可以整段复制到视频说明里，一行一个时间加标题。",
            "2. ideas.txt 列出不符合章节规则或没找到的章节；改不改由你决定，脚本不改字幕。",
            "3. 时间取字幕条的开始时间并去掉小数；如果成片剪辑后时间变了，用成片重新识别字幕再运行 build。",
            "", "规则以平台帮助页为准；本脚本只检查格式，不保证平台一定显示章节（还取决于频道资格等条件）。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(rep) + "\n")
    open(os.path.join(a.output, "ideas.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(ideas) + "\n" if ideas else "没有需要调整的地方。\n")
    print("字幕 %d 条，章节表 %d 行，写入 %d 个章节，提示 %d 条；wrote %s/chapters_youtube.txt, chapters.csv, report.md, ideas.txt"
          % (len(cues), len(chapters), len(found), len(ideas), a.output))
    return 0


def parse_stamp(s):
    p = [int(x) for x in s.split(":")]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]


def cmd_verify(a):
    cues = read_cues(a.subs)
    chapters = read_chapters(a.chapters)
    total = a.total if a.total is not None else cues[-1][1]
    res, note = locate(cues, chapters, a.first_zero)
    found = [r for r in res if r["idx"] is not None]
    try:
        got = [l for l in open(os.path.join(a.output, "chapters_youtube.txt"), encoding="utf-8").read().split("\n") if l.strip()]
    except OSError:
        raise Err("找不到 %s/chapters_youtube.txt，请先运行 build。" % a.output)
    problems, rules = [], []
    if len(got) != len(found):
        problems.append("列表有 %d 行，按字幕应有 %d 行" % (len(got), len(found)))
    secs = []
    for line, r in zip(got, found):
        m = re.match(r"^((?:\d+:)?\d{1,2}:\d{2}) (.+)$", line)
        if not m:
            problems.append("格式不对：%s" % line[:40])
            continue
        sec = parse_stamp(m.group(1))
        secs.append(sec)
        if sec != r["start"]:
            problems.append("「%s」的时间 %s 与字幕不一致" % (r["title"], m.group(1)))
        if m.group(2) != r["title"]:
            problems.append("标题「%s」与章节表不一致" % m.group(2))
    if secs:
        if secs[0] != 0:
            rules.append("第一个时间戳不是 00:00")
        if len(secs) < MIN_COUNT:
            rules.append("少于 %d 个时间戳" % MIN_COUNT)
        for i, s in enumerate(secs):
            e = secs[i + 1] if i + 1 < len(secs) else int(total)
            if i + 1 < len(secs) and e <= s:
                rules.append("第 %d 行时间没有递增" % (i + 2))
            elif e - s < MIN_LEN:
                rules.append("第 %d 章不足 %d 秒" % (i + 1, MIN_LEN))
    print("列表 %d 行，字幕里找到 %d 个章节" % (len(got), len(found)))
    if problems:
        print("不通过：" + "；".join(problems))
        return 1
    print("verify ok：列表里的时间与字幕条的开始时间一致")
    if rules:
        print("章节规则提示：" + "；".join(rules))
        if a.strict:
            return 1
    else:
        print("章节规则检查通过（00:00 开头、至少 %d 个、递增、每章至少 %d 秒）" % (MIN_COUNT, MIN_LEN))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "subs.srt"), "w", encoding="utf-8", newline="\n") as fh:
        for n, (s, e, t) in enumerate(SAMPLE, 1):
            fh.write("%d\n%s --> %s\n%s\n\n" % (n, ts_fmt(s), ts_fmt(e), t))
    open(os.path.join(a.output, "chapters.txt"), "w", encoding="utf-8", newline="\n").write(SAMPLE_CHAPTERS)
    print("wrote %s/subs.srt, chapters.txt（%d 条字幕、%d 个章节，虚构的清洁教程）" % (a.output, len(SAMPLE), len(SAMPLE_CHAPTERS.strip().split("\n"))))
    return 0


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "recognized.srt")
    if a.dry_run:
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            for n, (s, e, t) in enumerate(SAMPLE, 1):
                fh.write("%d\n%s --> %s\n%s\n\n" % (n, ts_fmt(s), ts_fmt(e), t))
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
    assert stamp(75, False) == "01:15" and stamp(3725, True) == "1:02:05" and stamp(3725, False) == "62:05"
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(subs=d + "/subs.srt", chapters=d + "/chapters.txt", output=d + "/o", total=None, first_zero=False, strict=False)
    assert cmd_build(ns) == 0 and cmd_verify(ns) == 0
    ideas = open(d + "/o/ideas.txt", encoding="utf-8").read()
    assert "常见问题" in ideas and "擦干装回" in ideas
    assert open(d + "/o/chapters_youtube.txt", encoding="utf-8").read().startswith("00:00 开场\n")
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_chapters.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("transcribe"); t.add_argument("media", nargs="?"); t.add_argument("-o", "--output", default="chap_in")
    t.add_argument("--dry-run", action="store_true"); t.set_defaults(fn=cmd_transcribe)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="chap_demo"); d.set_defaults(fn=cmd_demo)
    for name, fn in (("build", cmd_build), ("verify", cmd_verify)):
        c = s.add_parser(name); c.add_argument("subs"); c.add_argument("chapters")
        if name == "build":
            c.add_argument("-o", "--output", default="chap_out")
            c.add_argument("--first-zero", action="store_true")
        else:
            c.add_argument("output"); c.add_argument("--strict", action="store_true"); c.add_argument("--first-zero", action="store_true")
        c.add_argument("--total", type=float); c.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except (Err, K.KitError) as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
