#!/usr/bin/env python3
"""Voice-over fix ticket (配音返修单): turn the problems you wrote down while listening (time + kind + note) and the timed subtitle file
(SRT or WebVTT) into a fix list: which subtitle line each problem sits in, sorted by how serious it is, plus a list of the lines to regenerate.
Reads files only; never rewrites your subtitle text and never calls the service (except `transcribe`).

  python3 scripts/voice_fix.py selftest
  python3 scripts/voice_fix.py transcribe MEDIA -o OUT [--dry-run]    # official client `recognize` -> OUT/recognized.srt
  python3 scripts/voice_fix.py demo -o DIR                            # DIR/subs.srt + DIR/notes.txt (fictional), no key, no network
  python3 scripts/voice_fix.py build SUBS NOTES -o OUT                # OUT/fix_list.txt, redo_lines.txt, fix.csv, report.md, ideas.txt
  python3 scripts/voice_fix.py verify SUBS NOTES OUT [--strict]

NOTES is UTF-8 text, one problem per line: `time kind note`, for example `00:12 数字 把二零二六读成了两千零二十六`.
Time is mm:ss, h:mm:ss or seconds (12 or 12.5). Kind is the first word after the time; unknown kinds are kept and ranked last.
Severity: 1 = wrong content (kinds 读错, 数字, 漏读, 错词, 信息), 2 = sound (停顿, 语速, 语气, 杂音, 重音), 3 = wording or other (措辞, 其他).
Each problem is placed in the subtitle line that covers the time; a time in the gap between two lines goes to the next line and is flagged.
Checks: time outside the subtitle file, several problems in one line, unreadable note lines, many lines flagged (over 40%: consider regenerating all).
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SEV = {"读错": 1, "数字": 1, "漏读": 1, "错词": 1, "信息": 1,
       "停顿": 2, "语速": 2, "语气": 2, "杂音": 2, "重音": 2,
       "措辞": 3, "其他": 3}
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
SAMPLE_NOTES = """# 听配音时记的问题：时间 类别 说明
00:17 数字 二十分钟听起来像两十分钟
01:05 读错 蘸读成了zhan，应该是zhàn
01:20 停顿 顽固的油渍后面停太久
00:06 语速 一共四步这句太快
00:32 措辞 中性洗洁精说得拗口，想换成普通洗洁精
00:17 停顿 凉下来后面没有换气
02:30 读错 这个时间在视频之外，示例里故意写的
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


def read_notes(path):
    notes, bad = [], []
    for n, raw in enumerate(read_text(path, "问题记录").split("\n"), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^((?:\d+:)?\d+:\d+(?:[.,]\d+)?|\d+(?:\.\d+)?)\s+(\S+)\s*(.*)$", line)
        if not m:
            bad.append((n, line))
            continue
        t = m.group(1)
        sec = ts_parse(t) if ":" in t else float(t)
        kind = m.group(2)
        notes.append(dict(line=n, t=sec, kind=kind, sev=SEV.get(kind, 4), note=m.group(3).strip()))
    if not notes and not bad:
        raise Err("问题记录里没有内容。")
    return notes, bad


def tc(sec):
    s = int(round(sec))
    return "%02d:%02d:%02d" % (s // 3600, s % 3600 // 60, s % 60)


def place(cues, notes):
    end = cues[-1][1]
    res = []
    for nt in notes:
        t = nt["t"]
        idx, gap = None, False
        for i, (s, e, _) in enumerate(cues):
            if s <= t < e:
                idx = i
                break
        if idx is None and t <= end:
            for i, (s, e, _) in enumerate(cues):
                if s > t:
                    idx, gap = i, True
                    break
        r = dict(nt)
        r.update(idx=idx, gap=gap)
        res.append(r)
    return res


def order(res):
    placed = [r for r in res if r["idx"] is not None]
    return sorted(placed, key=lambda r: (r["sev"], r["t"], r["line"]))


def analyse(res, cues, bad):
    ideas = []
    for n, line in bad:
        ideas.append("问题记录第 %d 行读不出来（格式是“时间 类别 说明”）：%s" % (n, line[:40]))
    for r in res:
        if r["idx"] is None:
            ideas.append("%s「%s」不在字幕范围内（字幕到 %s），没有写进返修单，请核对时间是不是剪辑后的时间。" % (tc(r["t"]), r["kind"], tc(cues[-1][1])))
        elif r["gap"]:
            ideas.append("%s「%s」落在两条字幕之间的空隙，已归到下一条第 %d 句，请确认。" % (tc(r["t"]), r["kind"], r["idx"] + 1))
        if r["sev"] == 4:
            ideas.append("类别「%s」不在常用类别里，已排在最后；可以改成：读错、数字、漏读、错词、信息、停顿、语速、语气、杂音、重音、措辞、其他。" % r["kind"])
    by = {}
    for r in res:
        if r["idx"] is not None:
            by.setdefault(r["idx"], []).append(r)
    for i, rs in sorted(by.items()):
        if len(rs) > 1:
            ideas.append("第 %d 句有 %d 个问题（%s），建议一次改完这一句再重配。" % (i + 1, len(rs), "、".join(x["kind"] for x in rs)))
    if cues and len(by) * 100 > 40 * len(cues):
        ideas.append("有问题的句子 %d 句，占全部 %d 句的一半左右或更多，整段重配可能比逐句返修省事。" % (len(by), len(cues)))
    return by, ideas


def safe(v):
    return "'" + v if v[:1] in ("=", "+", "-", "@") else v


def cmd_build(a):
    cues = read_subs(a.subs)
    notes, bad = read_notes(a.notes)
    res = place(cues, notes)
    ordered = order(res)
    if not ordered:
        raise Err("所有问题的时间都不在字幕范围内，请检查问题记录和字幕是不是同一个版本。")
    by, ideas = analyse(res, cues, bad)
    os.makedirs(a.output, exist_ok=True)
    lines = ["%s 第%d句 %s %s | %s | %s" % ("级别%d" % r["sev"] if r["sev"] < 4 else "级别-", r["idx"] + 1, tc(r["t"]), r["kind"], cues[r["idx"]][2], r["note"]) for r in ordered]
    open(os.path.join(a.output, "fix_list.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    redo = [cues[i][2] for i in sorted(by)]
    open(os.path.join(a.output, "redo_lines.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(redo) + "\n")
    with open(os.path.join(a.output, "fix.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "级别", "时间", "字幕条序号", "类别", "字幕原文", "说明"])
        for n, r in enumerate(ordered, 1):
            w.writerow([n, r["sev"], tc(r["t"]), r["idx"] + 1, safe(r["kind"]), safe(cues[r["idx"]][2]), safe(r["note"])])
    cnt = {}
    for r in ordered:
        cnt[r["kind"]] = cnt.get(r["kind"], 0) + 1
    rep = ["# 配音返修单报告", "",
           "- 字幕 %d 条；问题记录 %d 条，写进返修单 %d 条，涉及 %d 句" % (len(cues), len(notes), len(ordered), len(by)),
           "- 级别 1 = 内容读错，级别 2 = 声音问题，级别 3 = 措辞或其他", "", "## 按类别", ""]
    for k, v in sorted(cnt.items(), key=lambda kv: (SEV.get(kv[0], 4), -kv[1])):
        rep.append("- %s：%d 条" % (k, v))
    rep += ["", "## 怎么用", "",
            "1. fix_list.txt 先改级别 1，再级别 2，最后级别 3；每行有时间、第几句、字幕原文和你写的说明。",
            "2. redo_lines.txt 是要重配的句子原文，一行一句，按在视频里的先后排列；改完稿子的句子，请把 redo_lines.txt 里对应行改成新稿再生成。",
            "3. 时间按你听的那版配音和对应字幕算；重配后时间会变，请用新配音重新识别字幕，再记新的问题。",
            "", "脚本只读文字，不改字幕，不听声音，也不重配；问题是你听出来的。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(rep) + "\n")
    open(os.path.join(a.output, "ideas.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(ideas) + "\n" if ideas else "没有需要调整的地方。\n")
    print("字幕 %d 条，问题记录 %d 条，写入返修单 %d 条（涉及 %d 句），提示 %d 条；wrote %s/fix_list.txt, redo_lines.txt, fix.csv, report.md, ideas.txt"
          % (len(cues), len(notes), len(ordered), len(by), len(ideas), a.output))
    return 0


def cmd_verify(a):
    cues = read_subs(a.subs)
    notes, bad = read_notes(a.notes)
    res = place(cues, notes)
    ordered = order(res)
    by, ideas = analyse(res, cues, bad)
    try:
        got = [l for l in open(os.path.join(a.output, "fix_list.txt"), encoding="utf-8").read().split("\n") if l.strip()]
        redo = [l for l in open(os.path.join(a.output, "redo_lines.txt"), encoding="utf-8").read().split("\n") if l.strip()]
    except OSError:
        raise Err("找不到 %s/fix_list.txt 或 redo_lines.txt，请先运行 build。" % a.output)
    problems = []
    if len(got) != len(ordered):
        problems.append("返修单有 %d 行，按记录应有 %d 行" % (len(got), len(ordered)))
    for line, r in zip(got, ordered):
        if "第%d句" % (r["idx"] + 1) not in line or cues[r["idx"]][2] not in line:
            problems.append("%s「%s」与字幕条不一致" % (tc(r["t"]), r["kind"]))
    if redo != [cues[i][2] for i in sorted(by)]:
        problems.append("redo_lines.txt 与应重配的句子不一致")
    print("返修单 %d 行，重配句子 %d 句" % (len(got), len(redo)))
    if problems:
        print("不通过：" + "；".join(problems))
        return 1
    print("verify ok：每条问题都对上了字幕原文，重配清单一致")
    if ideas:
        print("提示 %d 条（见 ideas.txt）" % len(ideas))
        if a.strict:
            return 1
    else:
        print("没有需要调整的地方")
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "subs.srt"), "w", encoding="utf-8", newline="\n") as fh:
        for n, (s, e, t) in enumerate(SAMPLE, 1):
            fh.write("%d\n%s --> %s\n%s\n\n" % (n, ts_fmt(s), ts_fmt(e), t))
    open(os.path.join(a.output, "notes.txt"), "w", encoding="utf-8", newline="\n").write(SAMPLE_NOTES)
    print("wrote %s/subs.srt, notes.txt（%d 条字幕、%d 条听出的问题，虚构的清洁教程）" % (a.output, len(SAMPLE), len([l for l in SAMPLE_NOTES.split("\n") if l and not l.startswith("#")])))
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
    assert tc(75) == "00:01:15" and ts_parse("1:05") == 65
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(subs=d + "/subs.srt", notes=d + "/notes.txt", output=d + "/o", strict=False)
    assert cmd_build(ns) == 0 and cmd_verify(ns) == 0
    fl = open(d + "/o/fix_list.txt", encoding="utf-8").read().split("\n")
    assert fl[0].startswith("级别1 第4句 00:00:17 数字")
    ideas = open(d + "/o/ideas.txt", encoding="utf-8").read()
    assert "不在字幕范围内" in ideas and "第 4 句有 2 个问题" in ideas
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_fix.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("transcribe"); t.add_argument("media", nargs="?"); t.add_argument("-o", "--output", default="fix_in")
    t.add_argument("--dry-run", action="store_true"); t.set_defaults(fn=cmd_transcribe)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="fix_demo"); d.set_defaults(fn=cmd_demo)
    for name, fn in (("build", cmd_build), ("verify", cmd_verify)):
        c = s.add_parser(name); c.add_argument("subs"); c.add_argument("notes")
        if name == "build":
            c.add_argument("-o", "--output", default="fix_out")
        else:
            c.add_argument("output"); c.add_argument("--strict", action="store_true")
        c.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except (Err, K.KitError) as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
