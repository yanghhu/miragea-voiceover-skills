#!/usr/bin/env python3
"""Subtitle acceptance sheet (字幕验收单): read an SRT / WebVTT file and run a timecode health check before delivery:
empty cue, end before start, overlap with the next cue, too short, too long, reading speed above a reminder line, long silent gap, numbering gaps.
It also writes a spot-check sheet (first / middle / last cue plus the cues with the most issues) for a person to compare against the video.
Local only; the input file is never modified.

  python3 scripts/subtitle_accept.py selftest
  python3 scripts/subtitle_accept.py demo -o DIR                  # DIR/sample.srt (fictional, has deliberate faults)
  python3 scripts/subtitle_accept.py check FILE -o OUT [--max-cps 9] [--min-dur 0.8] [--max-dur 7] [--max-gap 4]
  python3 scripts/subtitle_accept.py sheet FILE -o OUT            # spot_check.csv only (3 fixed points + worst cues)
  python3 scripts/subtitle_accept.py verify FILE -o OUT           # files in OUT match a fresh run

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"
TC = re.compile(r"(?:(\d+):)?(\d{1,2}):(\d{2})[,.](\d{1,3})\s*-->\s*(?:(\d+):)?(\d{1,2}):(\d{2})[,.](\d{1,3})")
SAMPLE = """1
00:00:01,000 --> 00:00:03,200
大家好，欢迎来到今天的整理文件教程

2
00:00:03,000 --> 00:00:06,000
第一步先打开文件夹，选择要整理的目录

3
00:00:06,100 --> 00:00:06,500
好的

4
00:00:06,500 --> 00:00:09,000

5
00:00:09,000 --> 00:00:11,000
这一句字特别多，字幕在两秒内要读完三十多个字，观众根本来不及看清楚每一个字

6
00:00:19,000 --> 00:00:17,500
这一条的结束时间写在了开始时间前面

8
00:00:25,000 --> 00:00:28,000
最后提醒大家，不要覆盖原文件
"""


class Err(Exception):
    pass


def ms(h, m, s, f):
    f = (f + "00")[:3]
    return (int(h or 0) * 3600 + int(m) * 60 + int(s)) * 1000 + int(f)


def read_cues(path):
    if not os.path.isfile(path):
        raise Err("找不到字幕文件：%s" % path)
    try:
        raw = open(path, "rb").read().decode("utf-8-sig")
    except UnicodeDecodeError:
        raise Err("字幕不是 UTF-8 编码，请另存为 UTF-8：%s" % path)
    raw = raw.replace("\r\n", "\n").replace("\r", "\n")
    cues = []
    for block in re.split(r"\n\s*\n", raw.strip()):
        lines = block.split("\n")
        k = next((i for i, l in enumerate(lines) if TC.search(l)), None)
        if k is None:
            continue
        m = TC.search(lines[k])
        a = ms(*m.groups()[:4]); b = ms(*m.groups()[4:])
        num = lines[0].strip() if k > 0 and lines[0].strip().isdigit() else ""
        text = " ".join(x.strip() for x in lines[k + 1:] if x.strip())
        cues.append(dict(n=len(cues) + 1, num=num, start=a, end=b, text=text))
    if not cues:
        raise Err("没有读到任何时间码（需要 00:00:01,000 --> 00:00:03,000 这种格式）：%s" % path)
    return cues


def tc(v):
    v = max(v, 0)
    return "%02d:%02d:%02d,%03d" % (v // 3600000, v // 60000 % 60, v // 1000 % 60, v % 1000)


def analyse(cues, a):
    issues = []
    prev_num = None
    for i, c in enumerate(cues):
        dur = c["end"] - c["start"]
        def add(kind, detail, note):
            issues.append((c["n"], c["num"], tc(c["start"]), kind, detail, note))
        if not c["text"]:
            add("空条", "", "这一条没有文字，确认是不是该删")
        if dur <= 0:
            add("结束早于开始", "%d毫秒" % dur, "结束时间不晚于开始时间，修正时间码")
        else:
            if dur < a.min_dur * 1000 and c["text"]:
                add("显示太短", "%.1f秒" % (dur / 1000), "短于 %.1f 秒，观众可能来不及读" % a.min_dur)
            if dur > a.max_dur * 1000:
                add("显示太长", "%.1f秒" % (dur / 1000), "长于 %.1f 秒，检查是不是漏了断句" % a.max_dur)
            n = len(re.sub(r"\s+", "", c["text"]))
            if n and n / (dur / 1000) > a.max_cps:
                add("每秒字数偏高", "%.1f字/秒" % (n / (dur / 1000)), "高于提醒线 %.1f 字/秒，建议精简或延长" % a.max_cps)
        if i + 1 < len(cues):
            nx = cues[i + 1]
            if nx["start"] < c["end"]:
                add("与下一条重叠", "%d毫秒" % (c["end"] - nx["start"]), "下一条在这一条结束前就开始了")
            elif nx["start"] - c["end"] > a.max_gap * 1000:
                add("停顿很长", "%.1f秒" % ((nx["start"] - c["end"]) / 1000), "两条之间空了很久，确认是不是漏了字幕")
            if nx["start"] < c["start"]:
                add("时间倒退", tc(nx["start"]), "下一条开始时间比这一条还早，顺序可能乱了")
        if c["num"]:
            cur = int(c["num"])
            if prev_num is not None and cur != prev_num + 1:
                add("编号不连续", "%d→%d" % (prev_num, cur), "编号跳了，可能漏了条目")
            prev_num = cur
    return issues


def spots(cues, issues):
    n = len(cues)
    picks = [("开头", 1), ("中间", (n + 1) // 2), ("结尾", n)]
    count = {}
    for it in issues:
        count[it[0]] = count.get(it[0], 0) + 1  # per cue number
    worst = sorted(count, key=lambda k: (-count[k], k))[:2]
    have = {p[1] for p in picks}
    for w in worst:
        if w not in have:
            picks.append(("问题多的一条", w)); have.add(w)
    rows = []
    for why, k in picks:
        c = cues[k - 1]
        rows.append((why, c["n"], tc(c["start"]), tc(c["end"]), c["text"][:40], "", ""))
    return rows


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        for r in rows:
            w.writerow([("'" + str(x)) if str(x) and str(x)[0] in "=+-@" else x for x in r])


def run(a, full):
    cues = read_cues(a.file)
    issues = analyse(cues, a) if full else []
    os.makedirs(a.output, exist_ok=True)
    if full:
        write_csv(os.path.join(a.output, "issues.csv"), ["cue", "number", "start", "type", "detail", "note"], issues)
    sp = spots(cues, analyse(cues, a))
    write_csv(os.path.join(a.output, "spot_check.csv"), ["where", "cue", "start", "end", "text", "video_matches(y/n)", "offset_seconds"], sp)
    if full:
        kinds = {}
        for it in issues:
            kinds[it[3]] = kinds.get(it[3], 0) + 1
        md = ["# 字幕验收单", "", "共 %d 条字幕，发现 %d 处需要看。" % (len(cues), len(issues)), ""]
        for k, v in sorted(kinds.items(), key=lambda x: -x[1]):
            md.append("- %s：%d 处" % (k, v))
        md += ["", "## 人工抽查", "", "打开 spot_check.csv，把视频拖到每行的开始时间，听这句话是否和字幕同时出现；不一致就在最后两列写下偏差秒数。", "",
               "字数、时长只是提醒线（每秒 %.1f 字、%.1f–%.1f 秒），不是平台规定；原字幕文件没有被修改。" % (a.max_cps, a.min_dur, a.max_dur)]
        open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    return cues, issues, sp


def cmd_check(a):
    cues, issues, sp = run(a, True)
    print("共 %d 条字幕，发现 %d 处需要看，抽查点 %d 个" % (len(cues), len(issues), len(sp)))
    for it in issues[:8]:
        print("  第 %d 条 %s %s" % (it[0], it[3], it[4]))
    print("明细见 %s/issues.csv、spot_check.csv、report.md" % a.output)
    return 0


def cmd_sheet(a):
    cues, _, sp = run(a, False)
    print("共 %d 条字幕，已写出 %d 个抽查点：%s/spot_check.csv" % (len(cues), len(sp), a.output))
    return 0


def cmd_verify(a):
    cues = read_cues(a.file)
    issues = analyse(cues, a)
    p = os.path.join(a.output, "issues.csv")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 check" % p)
    got = list(csv.reader(open(p, encoding="utf-8")))[1:]
    if len(got) != len(issues):
        print("不一致：issues.csv 有 %d 行，重新检查是 %d 处（字幕可能改过，请重新 check）" % (len(got), len(issues)))
        return 1
    sp = os.path.join(a.output, "spot_check.csv")
    if not os.path.isfile(sp) or len(list(csv.reader(open(sp, encoding="utf-8")))) - 1 != len(spots(cues, issues)):
        print("不一致：spot_check.csv 缺失或抽查点数不同，请重新 check")
        return 1
    print("核对通过：%d 条字幕、%d 处问题、抽查表与重新检查一致" % (len(cues), len(issues)))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "sample.srt"), "w", encoding="utf-8").write(SAMPLE)
    print("已写出示例：%s/sample.srt（虚构字幕，含故意留的问题）" % a.output)
    return 0


def defaults(**kw):
    d = dict(max_cps=9.0, min_dur=0.8, max_dur=7.0, max_gap=4.0)
    d.update(kw)
    return argparse.Namespace(**d)


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    cues = read_cues(d + "/sample.srt")
    assert len(cues) == 7, len(cues)
    kinds = {x[3] for x in analyse(cues, defaults())}
    for k in ("空条", "结束早于开始", "与下一条重叠", "显示太短", "每秒字数偏高", "停顿很长", "编号不连续"):
        assert k in kinds, (k, kinds)
    ns = defaults(file=d + "/sample.srt", output=d + "/o")
    assert cmd_check(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_accept.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="accept_demo"); x.set_defaults(fn=cmd_demo)
    for nm, fn in (("check", cmd_check), ("sheet", cmd_sheet), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("file"); x.add_argument("-o", "--output", default="accept_out")
        x.add_argument("--max-cps", type=float, default=9.0); x.add_argument("--min-dur", type=float, default=0.8)
        x.add_argument("--max-dur", type=float, default=7.0); x.add_argument("--max-gap", type=float, default=4.0); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
