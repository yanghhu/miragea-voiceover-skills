#!/usr/bin/env python3
"""Bilingual subtitle merge (双语字幕合并): put an original-language subtitle file and a translated subtitle file on the same
time line as one two-line subtitle file, and report cues that do not pair up cleanly.

  python3 scripts/subtitle_bilingual.py selftest
  python3 scripts/subtitle_bilingual.py transcribe MEDIA -o OUT [--dry-run]
  python3 scripts/subtitle_bilingual.py check ORIGINAL TRANSLATED -o OUT [--pair auto|index|time] [--tol SECONDS] [--max-width N]
  python3 scripts/subtitle_bilingual.py merge ORIGINAL TRANSLATED -o OUT [--pair auto|index|time] [--timing original|translated]
                                         [--first original|translated] [--tol SECONDS] [--max-width N]

transcribe calls the official client's `recognize` (srt) to get the original-language subtitles from audio or video; it needs a
key, and with --dry-run it writes a demo pair of files and needs neither a key nor a network. check and merge read two UTF-8
subtitle files in SRT or WebVTT form and never use the network. The translation is supplied by you or your Agent: this tool
does not translate. Pairing: --pair index pairs cue N with cue N; --pair time pairs each translated cue with the original cue
that overlaps it most (several translated cues on one original cue are joined); auto uses index when both files have the
same number of cues and the start times agree within --tol (default 0.50 s), otherwise time. merge writes bilingual.srt (the
timing of --timing, default original; the two languages on two lines, --first decides which is on top), bilingual.csv and
bilingual_report.md. The report lists cues with no partner, pairs whose start times differ by more than --tol, and lines
wider than --max-width (a CJK character counts 1, other characters 0.5; default 0, meaning no width check). Cue text is
copied as it is. It does not translate, re-time, split or merge cues. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.4, 3.0, "大家好，欢迎收看今天的视频。"),
    (3.4, 6.8, "这一期我们聊聊双语字幕怎么做。"),
    (7.2, 10.1, "原文在上，译文在下，"),
    (10.4, 13.6, "两种语言放在同一条字幕里。"),
    (14.2, 17.0, "先合并，再检查有没有对不上的。"),
]
SAMPLE_TR = [
    (0.4, 3.0, "Hello, welcome to today's video."),
    (3.5, 6.9, "This time we talk about making bilingual subtitles."),
    (7.2, 13.6, "Original on top, translation below, both languages in one cue."),
    (14.3, 17.0, "Merge first, then check for mismatches."),
]


def ts_fmt(sec):
    ms = int(round(max(sec, 0) * 1000))
    h, r = divmod(ms, 3600000)
    m, r = divmod(r, 60000)
    s, ms = divmod(r, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def ts_parse(s):
    m = re.match(r"\s*(?:(\d+):)?(\d+):(\d+)(?:[,.](\d+))?", s)
    if not m:
        raise K.KitError("时间轴格式不对：%s" % s.strip()[:40])
    frac = m.group(4) or "0"
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(frac) / (10 ** len(frac))


def read_cues(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到字幕文件：%s" % path)
    try:
        text = open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    except UnicodeDecodeError:
        raise K.KitError("文件不是 UTF-8 编码，请先另存为 UTF-8（本工具不猜测其他编码）：%s" % path)
    cues = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [x for x in block.split("\n") if x.strip()]
        for i, ln in enumerate(lines):
            if "-->" in ln:
                a, b = ln.split("-->", 1)
                body = [re.sub(r"<[^>]+>", "", x).strip() for x in lines[i + 1:]]
                cues.append([ts_parse(a), ts_parse(b.split()[0]), " ".join(x for x in body if x)])
                break
    if not cues:
        raise K.KitError("没有读到字幕条（支持 SRT 和 WebVTT，UTF-8）：%s" % path)
    return cues


def width(t):
    return sum(1.0 if unicodedata.east_asian_width(c) in "WF" else 0.5 for c in t)


def overlap(a, b):
    return max(0.0, min(a[1], b[1]) - max(a[0], b[0]))


def pair(orig, tr, mode, tol):
    """Return ([([orig indexes], [translated indexes])], used_mode) in time order."""
    if mode == "auto":
        same = len(orig) == len(tr) and all(abs(o[0] - t[0]) <= tol for o, t in zip(orig, tr))
        mode = "index" if same else "time"
    out = []
    if mode == "index":
        for i in range(max(len(orig), len(tr))):
            out.append(([i] if i < len(orig) else [], [i] if i < len(tr) else []))
        return out, mode
    # time: each original cue goes with the translated cue it overlaps most; originals that share one
    # translated cue become one row (original texts joined); translated cues nobody picked stand alone
    pick = []
    for o in orig:
        best, bo = None, 0.0
        for j, t in enumerate(tr):
            ov = overlap(o, t)
            if ov > bo:
                best, bo = j, ov
        pick.append(best)
    taken = set(x for x in pick if x is not None)
    for i, j in enumerate(pick):
        if out and j is not None and out[-1][1] == [j]:
            out[-1][0].append(i)
        else:
            out.append(([i], [] if j is None else [j]))
    for j in range(len(tr)):
        if j not in taken:
            out.append(([], [j]))
    out.sort(key=lambda p: (orig[p[0][0]][0] if p[0] else tr[p[1][0]][0]))
    return out, mode


def build(orig, tr, args):
    pairs, used = pair(orig, tr, args.pair, args.tol)
    rows = []
    for iss, js in pairs:
        o_span = [orig[iss[0]][0], orig[iss[-1]][1]] if iss else None
        t_span = [min(tr[j][0] for j in js), max(tr[j][1] for j in js)] if js else None
        span = o_span if (o_span and (args.timing == "original" or t_span is None)) else t_span
        rows.append(dict(i=[i + 1 for i in iss], js=[j + 1 for j in js], span=span,
                         o=" ".join(orig[i][2] for i in iss), t=" ".join(tr[j][2] for j in js),
                         dstart=(t_span[0] - o_span[0]) if (o_span and t_span) else None, ostart=o_span[0] if o_span else None))
    return rows, used


def cmd_run(args, write):
    orig, tr = read_cues(args.original), read_cues(args.translated)
    rows, used = build(orig, tr, args)
    os.makedirs(args.output, exist_ok=True)
    no_t = [x for r in rows if not r["js"] for x in r["i"]]
    no_o = [r["js"][0] for r in rows if not r["i"]]
    late = [r for r in rows if r["dstart"] is not None and abs(r["dstart"]) > args.tol]
    wide = []
    if args.max_width:
        for k, r in enumerate(rows, 1):
            for lab, txt in (("原文", r["o"]), ("译文", r["t"])):
                if txt and width(txt) > args.max_width:
                    wide.append((k, lab, width(txt)))
    lines = ["# 双语字幕合并报告", "",
             "- 原文 %d 条，译文 %d 条，配对方式：%s" % (len(orig), len(tr), "按序号" if used == "index" else "按时间重叠"),
             "- 合并后 %d 条；原文没有译文 %d 条；译文没有原文 %d 条" % (len(rows), len(no_t), len(no_o)),
             "- 开始时间相差超过 %.2f 秒的配对 %d 条" % (args.tol, len(late))]
    if args.max_width:
        lines.append("- 单行宽度超过 %g 的 %d 处（汉字算 1，其他字符算 0.5）" % (args.max_width, len(wide)))
    lines.append("")
    if no_t:
        lines += ["## 原文没有译文的字幕序号", "", "、".join(str(x) for x in no_t), ""]
    if no_o:
        lines += ["## 没有对应原文的译文序号", "", "、".join(str(x) for x in no_o), ""]
    if late:
        lines += ["## 开始时间相差较大的配对", "", "| 原文序号 | 原文开始 | 译文开始 | 相差 | 原文 |", "|---|---|---|---|---|"]
        for r in late:
            lines.append("| %d | %s | %s | %+.2f | %s |" % (r["i"][0], ts_fmt(r["ostart"]), ts_fmt(r["ostart"] + r["dstart"]), r["dstart"], r["o"][:24]))
        lines.append("")
    if wide:
        lines += ["## 偏宽的行", "", "| 合并后序号 | 语言 | 宽度 |", "|---|---|---|"]
        lines += ["| %d | %s | %.1f |" % w for w in wide]
        lines.append("")
    lines.append("译文由你或 Agent 提供，本工具不翻译、不改文字；请抽查几条确认意思对应。")
    open(os.path.join(args.output, "bilingual_report.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    with open(os.path.join(args.output, "bilingual.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "原文序号", "译文序号", "开始", "结束", "原文", "译文"])
        for k, r in enumerate(rows, 1):
            w.writerow([k, "+".join(map(str, r["i"])), "+".join(map(str, r["js"])), ts_fmt(r["span"][0]), ts_fmt(r["span"][1]), r["o"], r["t"]])
    print("原文 %d 条  译文 %d 条  配对：%s  合并后 %d 条" % (len(orig), len(tr), "按序号" if used == "index" else "按时间重叠", len(rows)))
    print("原文无译文 %d 条；译文无原文 %d 条；开始相差超 %.2f 秒 %d 条" % (len(no_t), len(no_o), args.tol, len(late)))
    if args.max_width:
        print("偏宽的行 %d 处" % len(wide))
    if write:
        p = os.path.join(args.output, "bilingual.srt")
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            for k, r in enumerate(rows, 1):
                a, b = (r["o"], r["t"]) if args.first == "original" else (r["t"], r["o"])
                body = "\n".join(x for x in (a, b) if x)
                fh.write("%d\n%s --> %s\n%s\n\n" % (k, ts_fmt(r["span"][0]), ts_fmt(r["span"][1]), body))
        print("wrote %s, bilingual.csv, bilingual_report.md" % p)
    else:
        print("wrote %s/bilingual_report.md, bilingual.csv（check 不写字幕）" % args.output)
    return 0


def _write(path, cues):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        for n, (s, e, t) in enumerate(cues, 1):
            fh.write("%d\n%s --> %s\n%s\n\n" % (n, ts_fmt(s), ts_fmt(e), t))


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "original.srt")
    if a.dry_run:
        _write(p, SAMPLE)
        _write(os.path.join(a.output, "translated.srt"), SAMPLE_TR)
        print("wrote %s 和 translated.srt（示例字幕）  [dry-run：未调用接口]" % p)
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
    print("wrote %s（原文字幕；译文请自行提供）" % p)
    return 0


def cmd_selftest(a):
    assert ts_fmt(3661.5) == "01:01:01,500" and abs(ts_parse("00:01:02,500") - 62.5) < 1e-9
    assert width("ab") == 1.0 and width("字幕") == 2.0
    o = [list(x) for x in SAMPLE]
    t = [list(x) for x in SAMPLE_TR]
    pr, used = pair(o, t, "auto", 0.5)
    assert used == "time" and pr[2] == ([2, 3], [2]) and pr[3] == ([4], [3]), pr
    same = [[s + 0.1, e, x] for s, e, x in o]
    pr, used = pair(o, same, "auto", 0.5)
    assert used == "index" and len(pr) == 5
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_bilingual.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("transcribe")
    t.add_argument("media", nargs="?")
    t.add_argument("-o", "--output", default="bi_out")
    t.add_argument("--dry-run", action="store_true")
    t.set_defaults(fn=cmd_transcribe)
    for name in ("check", "merge"):
        c = s.add_parser(name)
        c.add_argument("original", help="原文字幕（SRT 或 WebVTT）")
        c.add_argument("translated", help="译文字幕（SRT 或 WebVTT）")
        c.add_argument("-o", "--output", default="bi_out")
        c.add_argument("--pair", choices=["auto", "index", "time"], default="auto")
        c.add_argument("--tol", type=float, default=0.50, help="开始时间容差秒数，默认 0.50")
        c.add_argument("--max-width", type=float, default=0, help="单行宽度上限（汉字 1，其他 0.5），默认 0 不检查")
        c.add_argument("--timing", choices=["original", "translated"], default="original")
        c.add_argument("--first", choices=["original", "translated"], default="original")
        c.set_defaults(fn=(lambda a, w=(name == "merge"): cmd_run(a, w)))
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
