#!/usr/bin/env python3
"""Subtitle drift check (字幕不同步检查): compare your subtitle file with the timing recognised from the audio and say whether
the subtitles are shifted as a whole, drift later and later, or are wrong only in places; optionally write a corrected file.

  python3 scripts/subtitle_drift.py selftest
  python3 scripts/subtitle_drift.py transcribe MEDIA -o OUT [--dry-run]
  python3 scripts/subtitle_drift.py check MY_SUBS RECOGNIZED_SUBS -o OUT [--tol SECONDS] [--min-sim RATIO]
  python3 scripts/subtitle_drift.py fix MY_SUBS RECOGNIZED_SUBS -o OUT [--mode auto|offset|linear] [--tol SECONDS]

transcribe calls the official client's `recognize` (srt) and needs a key; with --dry-run it writes a demo file and needs
neither a key nor a network. check reads two UTF-8 subtitle files in SRT or WebVTT form (recognised from the content, not the
file name), matches each of your cues to the recognised cue with the most similar text (punctuation and spaces ignored, order
kept), and measures start-time difference = your start minus the recognised start, in seconds. It then reports the median
difference, the change of the difference from the first to the last matched cue, and which cues stand away from the trend by
more than --tol (default 0.30 s). Verdict: "整体偏移" when the difference is roughly constant, "逐渐漂移" when it grows or
shrinks along the video, "局部错位" when only some cues are off, "基本对齐" otherwise. It writes drift_report.md and drift.csv.
fix writes fixed_subs.srt with every time moved by the median (offset) or by a straight-line fit
(linear); auto picks linear only when the verdict is 逐渐漂移. Recognised timing is itself an estimate: treat results as a
lead and check a few cues by ear. Cues that match no recognised cue are listed and left unchanged. It does not rewrite
text, split or merge cues, or align to the picture. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, difflib, os, re, statistics, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.4, 3.0, "大家好，欢迎收看今天的视频。"),
    (3.4, 6.8, "这一期我们聊聊字幕为什么对不上声音。"),
    (7.2, 10.1, "有的是整体快了半秒，"),
    (10.4, 13.6, "有的是越往后越对不上。"),
    (14.2, 17.0, "先量一量，再决定怎么修。"),
    (17.6, 20.5, "好，我们现在就开始。"),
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


def norm(t):
    return re.sub(r"[\W_]+", "", t.lower())


def match(mine, rec, min_sim):
    """-> list of (my_index, rec_index, similarity), order kept (increasing in both)."""
    nm = [norm(c[2]) for c in mine]
    nr = [norm(c[2]) for c in rec]
    cand = []
    for i, a in enumerate(nm):
        if not a:
            continue
        best = (0.0, -1)
        for j, b in enumerate(nr):
            if not b:
                continue
            r = difflib.SequenceMatcher(None, a, b).ratio()
            if r > best[0]:
                best = (r, j)
        if best[1] >= 0 and best[0] >= min_sim:
            cand.append((i, best[1], best[0]))
    # keep the longest chain that is increasing in rec index
    n = len(cand)
    if not n:
        return []
    dp = [1] * n
    prev = [-1] * n
    for x in range(n):
        for y in range(x):
            if cand[y][1] < cand[x][1] and dp[y] + 1 > dp[x]:
                dp[x], prev[x] = dp[y] + 1, y
    k = max(range(n), key=lambda z: dp[z])
    out = []
    while k != -1:
        out.append(cand[k])
        k = prev[k]
    return out[::-1]


def linfit(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    den = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den if den > 1e-9 else 0.0
    return my - b * mx, b


def analyse(mine, rec, tol, min_sim):
    pairs = match(mine, rec, min_sim)
    if len(pairs) < 3:
        raise K.KitError("只匹配到 %d 条文字相近的字幕（至少需要 3 条）。请确认两份字幕是同一段音频，或用 --min-sim 降低相似度门槛。" % len(pairs))
    rows = []
    for i, j, s in pairs:
        rows.append(dict(i=i + 1, j=j + 1, sim=s, mine=mine[i][0], rec=rec[j][0], diff=mine[i][0] - rec[j][0], text=mine[i][2]))
    xs = [r["rec"] for r in rows]
    ys = [r["diff"] for r in rows]
    med = statistics.median(ys)
    a, b = linfit(xs, ys)
    span = xs[-1] - xs[0]
    change = b * span                      # how much the difference changes from first to last matched cue
    resid_line = [abs(y - (a + b * x)) for x, y in zip(xs, ys)]
    resid_med = [abs(y - med) for y in ys]
    if abs(change) >= tol and sum(1 for r in resid_line if r <= tol) >= 0.8 * len(rows):
        verdict = "逐渐漂移"
    elif abs(med) > tol and sum(1 for r in resid_med if r <= tol) >= 0.8 * len(rows):
        verdict = "整体偏移"
    elif sum(1 for r in resid_med if r > tol) > 0 and abs(med) <= tol:
        verdict = "局部错位"
    elif abs(med) <= tol and abs(change) < tol:
        verdict = "基本对齐"
    else:
        verdict = "局部错位"
    return rows, dict(med=med, a=a, b=b, change=change, span=span, verdict=verdict)


def cmd_check(args):
    mine, rec = read_cues(args.mine), read_cues(args.recognized)
    rows, st = analyse(mine, rec, args.tol, args.min_sim)
    os.makedirs(args.output, exist_ok=True)
    matched = {r["i"] for r in rows}
    unmatched = [i + 1 for i in range(len(mine)) if i + 1 not in matched]
    med, tol = st["med"], args.tol
    off = [r for r in rows if abs(r["diff"] - (st["a"] + st["b"] * r["rec"] if st["verdict"] == "逐渐漂移" else med)) > tol]
    with open(os.path.join(args.output, "drift.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["我的字幕序号", "识别字幕序号", "文字相似度", "我的开始秒", "识别开始秒", "差值秒", "文字"])
        for r in rows:
            w.writerow([r["i"], r["j"], "%.2f" % r["sim"], "%.2f" % r["mine"], "%.2f" % r["rec"], "%+.2f" % r["diff"], r["text"]])
    lines = ["# 字幕不同步检查报告", "",
             "- 我的字幕 %d 条，识别字幕 %d 条，文字相近并配上 %d 条，未配上 %d 条" % (len(mine), len(rec), len(rows), len(unmatched)),
             "- 差值 = 我的开始时间 减 识别开始时间（正数表示我的字幕比声音晚）",
             "- 差值中位数 %+.2f 秒；从第一条到最后一条配上的字幕，差值变化 %+.2f 秒（跨 %.1f 秒）" % (med, st["change"], st["span"]),
             "- 判断：**%s**（容差 %.2f 秒）" % (st["verdict"], tol), ""]
    advice = {"基本对齐": "差值都在容差内，不需要修。", "整体偏移": "整体差了一个近似固定的值，用 fix --mode offset 整体平移 %+.2f 秒。" % -med,
              "逐渐漂移": "差值沿视频逐渐变大或变小，多半是帧率或时间基准不一致，用 fix --mode linear 按直线校正。",
              "局部错位": "大部分对得上，只有少数几条偏离，请到下面列出的位置回听；整体平移解决不了。"}
    lines += [advice[st["verdict"]], ""]
    if off:
        lines += ["## 偏离趋势超过容差的字幕", "", "| 我的序号 | 开始 | 差值 | 文字 |", "|---|---|---|---|"]
        for r in off:
            lines.append("| %d | %s | %+.2f | %s |" % (r["i"], ts_fmt(r["mine"]), r["diff"], r["text"][:30]))
        lines.append("")
    if unmatched:
        lines += ["## 没有配上的字幕序号", "", "、".join(str(x) for x in unmatched), "",
                  "没配上多半是识别漏字或字幕改过文字，这些条在 fix 时保持原时间。", ""]
    lines += ["识别时间本身是估计值，请抽查几条用耳朵确认。"]
    open(os.path.join(args.output, "drift_report.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("配上 %d/%d 条  差值中位数 %+.2f 秒  首尾变化 %+.2f 秒" % (len(rows), len(mine), med, st["change"]))
    print("判断：%s" % st["verdict"])
    print("偏离趋势超过 %.2f 秒：%d 条；未配上：%d 条" % (tol, len(off), len(unmatched)))
    print("wrote %s/drift_report.md, drift.csv" % args.output)
    return 0


def cmd_fix(args):
    mine, rec = read_cues(args.mine), read_cues(args.recognized)
    rows, st = analyse(mine, rec, args.tol, args.min_sim)
    mode = args.mode
    if mode == "auto":
        mode = "linear" if st["verdict"] == "逐渐漂移" else "offset"
    f = lambda t: t - st["med"]
    # linear: difference d(t_rec) = a + b*t_rec and t_mine = t_rec + d  ->  t_rec = (t_mine - a) / (1 + b)
    if mode == "linear":
        f = lambda t: (t - st["a"]) / (1.0 + st["b"])
    os.makedirs(args.output, exist_ok=True)
    out, clamped = [], 0
    for s, e, t in mine:
        ns, ne = f(s), f(e)
        if ns < 0:
            clamped += 1
        out.append((max(ns, 0.0), max(ne, 0.0), t))
    p = os.path.join(args.output, "fixed_subs.srt")
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        for n, (s, e, t) in enumerate(out, 1):
            fh.write("%d\n%s --> %s\n%s\n\n" % (n, ts_fmt(s), ts_fmt(e), t))
    after = [(f(r["mine"]) - r["rec"]) for r in rows]
    worst = max(abs(x) for x in after)
    print("模式：%s  判断：%s  差值中位数 %+.2f 秒" % (mode, st["verdict"], st["med"]))
    print("校正后，配上的 %d 条里最大残余差值 %.2f 秒%s" % (len(rows), worst, ("；%d 条被截到 0 秒" % clamped) if clamped else ""))
    print("wrote %s" % p)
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


def _mk(cues):
    return [list(c) for c in cues]


def cmd_selftest(a):
    assert ts_fmt(3661.5) == "01:01:01,500" and abs(ts_parse("00:01:02,500") - 62.5) < 1e-9
    base = _mk(SAMPLE)
    # whole shift +0.8
    sh = [[s + 0.8, e + 0.8, t] for s, e, t in base]
    rows, st = analyse(sh, base, 0.3, 0.5)
    assert st["verdict"] == "整体偏移" and abs(st["med"] - 0.8) < 1e-6, st
    # drift: 1.5 % slower
    dr = [[s * 1.04 + 0.2, e * 1.04 + 0.2, t] for s, e, t in base]
    rows, st = analyse(dr, base, 0.3, 0.5)
    assert st["verdict"] == "逐渐漂移", st
    f = lambda t: (t - st["a"]) / (1.0 + st["b"])
    assert max(abs(f(r["mine"]) - r["rec"]) for r in rows) < 1e-6
    # local: one cue off by 1.5 s
    lo = _mk(base)
    lo[2][0] += 1.5
    rows, st = analyse(lo, base, 0.3, 0.5)
    assert st["verdict"] == "局部错位", st
    rows, st = analyse(base, base, 0.3, 0.5)
    assert st["verdict"] == "基本对齐"
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_drift.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("transcribe")
    t.add_argument("media", nargs="?")
    t.add_argument("-o", "--output", default="drift_out")
    t.add_argument("--dry-run", action="store_true")
    t.set_defaults(fn=cmd_transcribe)
    for name, fn in (("check", cmd_check), ("fix", cmd_fix)):
        c = s.add_parser(name)
        c.add_argument("mine", help="你的字幕文件（SRT 或 WebVTT）")
        c.add_argument("recognized", help="识别出的字幕（transcribe 输出的 recognized.srt）")
        c.add_argument("-o", "--output", default="drift_out")
        c.add_argument("--tol", type=float, default=0.30, help="容差秒数，默认 0.30")
        c.add_argument("--min-sim", type=float, default=0.5, help="文字相似度门槛，默认 0.5")
        if name == "fix":
            c.add_argument("--mode", choices=["auto", "offset", "linear"], default="auto")
        c.set_defaults(fn=fn)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
