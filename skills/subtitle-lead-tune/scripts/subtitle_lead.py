#!/usr/bin/env python3
"""Subtitle lead tuner (字幕提前量调整): show each subtitle a little before the voice starts and keep it a little after the voice ends,
without overlapping its neighbours. Reads an SRT or WebVTT file and writes tuned.srt; subtitle text is never changed.
Reads files only (except `transcribe`).

  python3 scripts/subtitle_lead.py selftest
  python3 scripts/subtitle_lead.py transcribe MEDIA -o OUT [--dry-run]       # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_lead.py demo -o DIR                                # DIR/subs.srt (fictional), no key, no network
  python3 scripts/subtitle_lead.py check SUBS [--max-cps 8] [--min-dur 0.8]   # overlaps, too short, too fast to read
  python3 scripts/subtitle_lead.py tune SUBS -o OUT [--lead 0.15] [--hold 0.15] [--min-gap 0.08] [--max-cps 8]
  python3 scripts/subtitle_lead.py verify SUBS OUT [--lead 0.15] [--hold 0.15] [--min-gap 0.08] [--strict]

Start moves earlier by --lead seconds, end moves later by --hold seconds. A cue is never moved past its neighbour: a gap of at least
--min-gap seconds is kept, so a cue that cannot be moved the full amount is shifted only as far as it can and flagged. The start never goes below 0.
Reading speed = characters without spaces per second of display time; --max-cps is a threshold you choose, not a standard.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.00, 2.60, "大家好，今天讲怎么给视频字幕设置提前量。"),
    (2.70, 5.20, "字幕比声音早出现一点点，眼睛会更舒服。"),
    (5.25, 7.00, "又不能太早，不然会剧透。"),
    (7.05, 8.20, "好的。"),
    (9.40, 13.10, "第一步，先把识别出来的字幕导出成文件。"),
    (13.15, 14.30, "第二步，运行提前量调整，这一句比较长所以读起来很赶。"),
    (16.00, 19.50, "第三步，核对前后两条字幕没有叠在一起。"),
    (19.55, 22.00, "最后一步，导入剪辑软件。"),
]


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


def read_subs(path):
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



def tc(sec):
    return "%02d:%02d.%02d" % (int(sec) // 60, int(sec) % 60, int(round((sec - int(sec)) * 100)) % 100)


def nchars(t):
    return len(re.sub(r"\s+", "", t))


def cps(c):
    d = c[1] - c[0]
    return nchars(c[2]) / d if d > 0 else 99.0


def check_cues(cues, max_cps, min_dur):
    out = []
    for i, c in enumerate(cues):
        n = i + 1
        if c[1] <= c[0]:
            out.append("第 %d 句结束时间不晚于开始时间（%s）。" % (n, tc(c[0])))
        elif c[1] - c[0] < min_dur:
            out.append("第 %d 句只显示 %.2f 秒，短于 %.2f 秒（%s）。" % (n, c[1] - c[0], min_dur, tc(c[0])))
        if c[1] > c[0] and cps(c) > max_cps:
            out.append("第 %d 句每秒 %.1f 个字，高于 %.1f（%s），观众可能读不完，考虑拆句或延长。" % (n, cps(c), max_cps, tc(c[0])))
        if i + 1 < len(cues) and cues[i + 1][0] < c[1]:
            out.append("第 %d 句和第 %d 句时间重叠 %.2f 秒（%s）。" % (n, n + 1, c[1] - cues[i + 1][0], tc(cues[i + 1][0])))
    return out


def tune_cues(cues, lead, hold, gap):
    """returns list of (start, end, text, lead_used, hold_used)"""
    res = []
    prev_end = None
    for i, (s, e, t) in enumerate(cues):
        ns = max(0.0, s - lead)
        if prev_end is not None:
            ns = max(ns, prev_end + gap)
        ns = min(ns, s)
        ne = e + hold
        if i + 1 < len(cues):
            nxt = max(0.0, cues[i + 1][0] - lead)
            limit = max(nxt - gap, e)
            ne = min(ne, limit)
        ne = max(ne, e)
        res.append((ns, ne, t, s - ns, ne - e))
        prev_end = ne
    return res


def write_srt(path, rows):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for n, r in enumerate(rows, 1):
            fh.write("%d\n%s --> %s\n%s\n\n" % (n, ts_fmt(r[0]), ts_fmt(r[1]), r[2]))


def cmd_check(a):
    cues = read_subs(a.subs)
    iss = check_cues(cues, a.max_cps, a.min_dur)
    print("字幕 %d 条，发现 %d 个问题" % (len(cues), len(iss)))
    for x in iss:
        print("- " + x)
    return 0


def cmd_tune(a):
    cues = read_subs(a.subs)
    if a.lead < 0 or a.hold < 0 or a.min_gap < 0:
        raise Err("--lead、--hold、--min-gap 不能是负数。")
    bad = [x for x in check_cues(cues, 99, 0) if "重叠" in x or "结束时间不晚于" in x]
    rows = tune_cues(cues, a.lead, a.hold, a.min_gap)
    os.makedirs(a.output, exist_ok=True)
    write_srt(os.path.join(a.output, "tuned.srt"), rows)
    ideas = list(bad)
    short_l = [i + 1 for i, r in enumerate(rows) if r[3] < a.lead - 1e-6]
    short_h = [i + 1 for i, r in enumerate(rows) if r[4] < a.hold - 1e-6]
    if short_l:
        ideas.append("第 %s 句的提前量没能用满 %.2f 秒（前一句离得太近或已在开头），只移动了能移动的部分。" % ("、".join(map(str, short_l)), a.lead))
    if short_h:
        ideas.append("第 %s 句的延后量没能用满 %.2f 秒（后一句离得太近），只延后了能延后的部分。" % ("、".join(map(str, short_h)), a.hold))
    fast = [(i + 1, cps((r[0], r[1], r[2]))) for i, r in enumerate(rows) if cps((r[0], r[1], r[2])) > a.max_cps]
    for n, v in fast:
        ideas.append("第 %d 句调整后仍是每秒 %.1f 个字，高于 %.1f，延长显示不够，考虑拆句。" % (n, v, a.max_cps))
    with open(os.path.join(a.output, "changes.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "原开始", "新开始", "提前秒", "原结束", "新结束", "延后秒", "每秒字数(新)", "字幕原文"])
        for i, (c, r) in enumerate(zip(cues, rows), 1):
            txt = r[2]
            if txt[:1] in ("=", "+", "-", "@"):
                txt = "'" + txt
            w.writerow([i, ts_fmt(c[0]), ts_fmt(r[0]), "%.2f" % r[3], ts_fmt(c[1]), ts_fmt(r[1]), "%.2f" % r[4], "%.1f" % cps((r[0], r[1], r[2])), txt])
    moved = sum(1 for r in rows if r[3] > 1e-6 or r[4] > 1e-6)
    rep = ["# 字幕提前量调整报告", "",
           "- 字幕 %d 条，调整了 %d 条；提前 %.2f 秒、延后 %.2f 秒、最小间隔 %.2f 秒" % (len(cues), moved, a.lead, a.hold, a.min_gap),
           "- 提前量没用满：%d 条；延后量没用满：%d 条" % (len(short_l), len(short_h)),
           "- 调整后仍偏快（每秒超过 %.1f 字）：%d 条" % (a.max_cps, len(fast)), "",
           "## 怎么用", "",
           "1. tuned.srt 是调整后的字幕，文字与原字幕逐条一致；导入剪辑软件前先抽看开头、中间、结尾三处。",
           "2. changes.csv 逐条列出新旧时间和每秒字数；ideas.txt 列出需要你判断的地方。",
           "3. 提前量是个人或平台偏好，不是标准；先用 0.1 到 0.2 秒试，再按成片观感微调。",
           "", "脚本只改时间，不改字幕文字，也不重新识别。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(rep) + "\n")
    open(os.path.join(a.output, "ideas.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(ideas) + "\n" if ideas else "没有需要调整的地方。\n")
    print("字幕 %d 条，调整 %d 条，提示 %d 条；wrote %s/tuned.srt, changes.csv, report.md, ideas.txt" % (len(cues), moved, len(ideas), a.output))
    return 0


def cmd_verify(a):
    cues = read_subs(a.subs)
    p = os.path.join(a.output, "tuned.srt")
    if not os.path.isfile(p):
        raise Err("找不到 %s，请先运行 tune。" % p)
    out = read_subs(p)
    problems = []
    if len(out) != len(cues):
        problems.append("条数不同：原 %d 条，调整后 %d 条" % (len(cues), len(out)))
    else:
        eps = 0.0015
        for i, (c, o) in enumerate(zip(cues, out), 1):
            if c[2] != o[2]:
                problems.append("第 %d 句文字被改动" % i)
            if o[0] > c[0] + eps or c[0] - o[0] > a.lead + eps:
                problems.append("第 %d 句开始时间超出提前范围" % i)
            if o[1] < c[1] - eps or o[1] - c[1] > a.hold + eps:
                problems.append("第 %d 句结束时间超出延后范围" % i)
            if o[1] <= o[0]:
                problems.append("第 %d 句结束不晚于开始" % i)
        for i in range(len(out) - 1):
            if out[i + 1][0] < out[i][1] - eps and cues[i + 1][0] >= cues[i][1] - eps:
                problems.append("调整后第 %d 句与第 %d 句叠在一起" % (i + 1, i + 2))
    print("原 %d 条，调整后 %d 条" % (len(cues), len(out)))
    if problems:
        print("不通过：" + "；".join(problems[:8]))
        return 1
    ideas = [l for l in open(os.path.join(a.output, "ideas.txt"), encoding="utf-8").read().split("\n") if l.strip() and not l.startswith("没有")] if os.path.isfile(os.path.join(a.output, "ideas.txt")) else []
    print("verify ok：文字一致，时间只在范围内移动，没有新增叠在一起的字幕")
    if ideas:
        print("提示 %d 条（见 ideas.txt）" % len(ideas))
        if a.strict:
            return 1
    else:
        print("没有需要调整的地方")
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    write_srt(os.path.join(a.output, "subs.srt"), SAMPLE)
    print("wrote %s/subs.srt（%d 条字幕，虚构的字幕教程）" % (a.output, len(SAMPLE)))
    return 0


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "recognized.srt")
    if a.dry_run:
        write_srt(p, SAMPLE)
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
    ns = argparse.Namespace(subs=d + "/subs.srt", output=d + "/o", lead=0.15, hold=0.15, min_gap=0.08, max_cps=8.0, min_dur=0.8, strict=False)
    assert cmd_tune(ns) == 0 and cmd_verify(ns) == 0
    cues = read_subs(d + "/o/tuned.srt")
    assert abs(cues[0][0] - 0.0) < 1e-6 and abs(cues[4][0] - 9.25) < 1e-6
    assert cues[0][1] <= cues[1][0] - 0.0799
    assert "没能用满" in open(d + "/o/ideas.txt", encoding="utf-8").read()
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_lead.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("transcribe"); t.add_argument("media", nargs="?"); t.add_argument("-o", "--output", default="lead_in")
    t.add_argument("--dry-run", action="store_true"); t.set_defaults(fn=cmd_transcribe)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="lead_demo"); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("check"); c.add_argument("subs"); c.add_argument("--max-cps", type=float, default=8.0); c.add_argument("--min-dur", type=float, default=0.8); c.set_defaults(fn=cmd_check)
    for name, fn in (("tune", cmd_tune), ("verify", cmd_verify)):
        c = s.add_parser(name); c.add_argument("subs")
        if name == "tune":
            c.add_argument("-o", "--output", default="lead_out"); c.add_argument("--max-cps", type=float, default=8.0)
        else:
            c.add_argument("output"); c.add_argument("--strict", action="store_true")
        c.add_argument("--lead", type=float, default=0.15); c.add_argument("--hold", type=float, default=0.15); c.add_argument("--min-gap", type=float, default=0.08)
        c.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except (Err, K.KitError) as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
