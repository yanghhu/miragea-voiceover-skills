#!/usr/bin/env python3
"""Script timeline estimator (台词本估算时间轴): before any audio exists, turn a dialogue or narration script (one line per sentence,
optionally "角色：台词") into an ESTIMATED subtitle timeline: each line gets a start and end time from its character count and
punctuation pauses. Use it to see the total running time, to draft subtitles early, and to compare later with the real generated audio.
Local and rule based: no audio, no network, nothing is generated, the script text is never changed. Times are estimates, not measurements.

  python3 scripts/voice_timeline.py selftest
  python3 scripts/voice_timeline.py demo -o DIR                      # sample script; no key, no network
  python3 scripts/voice_timeline.py plan SCRIPT.txt -o OUT [--cps 4.5] [--gap 0.4] [--min-dur 1.0]
  python3 scripts/voice_timeline.py verify SCRIPT.txt -o OUT [--cps 4.5] [--gap 0.4] [--min-dur 1.0]   # draft text equals the script; times rise; same as a fresh plan

Outputs: draft.srt (estimated subtitles), timeline.csv, report.md (total time, longest lines). Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.1"
PAUSE = {"，": 0.25, ",": 0.25, "、": 0.15, "；": 0.35, ";": 0.35, "：": 0.25, ":": 0.25, "。": 0.45, ".": 0.45, "！": 0.45, "!": 0.45, "？": 0.45, "?": 0.45, "…": 0.6, "—": 0.3}
SPLIT = re.compile(r"^\s*([^：:\s]{1,12})[：:]\s*(.+)$")
SKIP = re.compile(r"[\s，,、；;：:。.！!？?…—\-“”\"'‘’（）()《》【】]")


class Err(Exception):
    pass


def safe(v):
    """Neutralise spreadsheet formula prefixes (= + - @) in text written to CSV."""
    v = str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


def md_safe(v):
    return re.sub(r"([\\`*_{}\[\]()#+!|<>~&])", r"\\\1", v)


def parse(text):
    rows = []
    for raw in text.replace("\r\n", "\n").split("\n"):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = SPLIT.match(line)
        who, body = (m.group(1), m.group(2).strip()) if m else ("", line)
        rows.append((who, body))
    return rows


def estimate(body, cps, min_dur):
    chars = len(SKIP.sub("", body))
    pause = sum(PAUSE.get(ch, 0.0) for ch in body)
    return max(min_dur, chars / cps + pause), chars


def plan_rows(rows, cps, gap, min_dur):
    t, out = 0.0, []
    for i, (who, body) in enumerate(rows, 1):
        dur, chars = estimate(body, cps, min_dur)
        out.append(dict(n=i, who=who, text=body, start=round(t, 2), end=round(t + dur, 2), chars=chars))
        t += dur + gap
    return out


def stamp(x):
    ms = int(round(x * 1000))
    return "%02d:%02d:%02d,%03d" % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


def srt_text(items):
    blocks = []
    for r in items:
        line = ("%s：%s" % (r["who"], r["text"])) if r["who"] else r["text"]
        blocks.append("%d\n%s --> %s\n%s\n" % (r["n"], stamp(r["start"]), stamp(r["end"]), line))
    return "\n".join(blocks)


def load(a):
    if not os.path.isfile(a.script):
        raise Err("找不到文件：%s" % a.script)
    rows = parse(open(a.script, encoding="utf-8-sig").read())
    if not rows:
        raise Err("台词本里没有可用的行（空行和 # 开头的行会被跳过）")
    if a.cps <= 0 or a.gap < 0 or a.min_dur <= 0:
        raise Err("--cps 要大于 0，--gap 不能为负，--min-dur 要大于 0")
    return rows


def write_all(a, items):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "draft.srt"), "w", encoding="utf-8", newline="\n").write(srt_text(items))
    with open(os.path.join(a.output, "timeline.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["n", "speaker", "start_s", "end_s", "est_seconds", "chars", "text"])
        for r in items:
            w.writerow([r["n"], safe(r["who"]), r["start"], r["end"], round(r["end"] - r["start"], 2), r["chars"], safe(r["text"])])
    total = items[-1]["end"]
    longest = sorted(items, key=lambda r: r["end"] - r["start"], reverse=True)[:3]
    md = ["# 台词本估算时间轴报告", "", "共 %d 行，估算总时长约 %.1f 秒（%d 分 %02d 秒）。参数：每秒 %.1f 字，行间空隙 %.2f 秒，每行至少 %.1f 秒。" % (
        len(items), total, int(total) // 60, int(total) % 60, a.cps, a.gap, a.min_dur), "",
        "最长的 3 行：", ""]
    md += ["- 第 %d 行 约 %.1f 秒：%s" % (r["n"], r["end"] - r["start"], md_safe(r["text"][:30])) for r in longest]
    md += ["", "这是按字数和标点估算的时间，不是实测。生成配音后，用真实音频时长替换，再核对。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_plan(a):
    rows = load(a)
    items = plan_rows(rows, a.cps, a.gap, a.min_dur)
    write_all(a, items)
    print("共 %d 行，估算总时长约 %.1f 秒" % (len(items), items[-1]["end"]))
    print("估算字幕见 %s/draft.srt；明细见 %s/timeline.csv" % (a.output, a.output))
    return 0


def parse_srt(s):
    out = []
    for blk in re.split(r"\n\s*\n", s.strip()):
        ls = blk.split("\n")
        m = re.match(r"(\d+):(\d+):(\d+),(\d+) --> (\d+):(\d+):(\d+),(\d+)$", ls[1].strip()) if len(ls) >= 3 else None
        if not m:
            raise Err("draft.srt 格式不对：%r" % blk[:40])
        v = [int(x) for x in m.groups()]
        out.append((v[0] * 3600 + v[1] * 60 + v[2] + v[3] / 1000, v[4] * 3600 + v[5] * 60 + v[6] + v[7] / 1000, "\n".join(ls[2:])))
    return out


def cmd_verify(a):
    rows = load(a)
    p = os.path.join(a.output, "draft.srt")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 plan" % p)
    got = parse_srt(open(p, encoding="utf-8").read())
    if len(got) != len(rows):
        print("不一致：台词本 %d 行，draft.srt %d 条" % (len(rows), len(got)))
        return 1
    last = -1.0
    for i, ((s, e, t), (who, body)) in enumerate(zip(got, rows), 1):
        want = ("%s：%s" % (who, body)) if who else body
        if t != want:
            print("不一致：第 %d 条文字与台词本不同" % i)
            return 1
        if not (s < e and s > last):
            print("不一致：第 %d 条时间没有递增" % i)
            return 1
        last = e
    fresh = srt_text(plan_rows(rows, a.cps, a.gap, a.min_dur))
    note = "与重新估算一致" if fresh == open(p, encoding="utf-8").read() else "时间已被你改过（与重新估算不同），文字和顺序仍与台词本一致"
    print("核对通过：%d 条文字与台词本逐行相同，时间递增，%s" % (len(got), note))
    return 0


DEMO = """# 虚构的两人对话，用来演示流程
小林：大家好，欢迎来到今天的节目。
阿哲：今天我们聊聊，怎么在配音之前，先估一估一段稿子要说多久。
小林：先数字数，再看标点，对吗？
阿哲：对。逗号、句号都要留一点停顿，所以不能只看字数。
小林：那我估出来的时间准不准？
阿哲：只是估算，真正生成之后，要用实际音频的长度去核对。
"""


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8", newline="\n").write(DEMO)
    print("已写出示例：%s/script.txt（虚构的两人对话）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(script=d + "/script.txt", output=d + "/o", cps=4.5, gap=0.4, min_dur=1.0)
    rows = load(ns)
    assert len(rows) == 6 and rows[0][0] == "小林", rows
    items = plan_rows(rows, 4.5, 0.4, 1.0)
    assert all(items[i]["start"] > items[i - 1]["end"] for i in range(1, len(items)))
    write_all(ns, items)
    assert cmd_verify(ns) == 0
    assert stamp(3661.5) == "01:01:01,500"
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_timeline.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="tl_demo"); x.set_defaults(fn=cmd_demo)
    for nm, fn in (("plan", cmd_plan), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("script"); x.add_argument("-o", "--output", default="tl_out")
        x.add_argument("--cps", type=float, default=4.5, help="每秒几个字"); x.add_argument("--gap", type=float, default=0.4, help="行间空隙秒")
        x.add_argument("--min-dur", type=float, default=1.0, help="每行最短秒数"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
