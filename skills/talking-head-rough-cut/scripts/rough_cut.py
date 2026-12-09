#!/usr/bin/env python3
"""Talking-head rough cut list (口播粗剪清单): find filler-only cues, retakes and long pauses in a transcript SRT
and write a cut list, the ranges to keep, and the subtitles on the shortened timeline.

  python3 scripts/rough_cut.py selftest
  python3 scripts/rough_cut.py transcribe MEDIA -o OUT [--dry-run]
  python3 scripts/rough_cut.py check SRT [--gap 1.0] [--fillers 嗯,啊,呃,额,那个,就是] [--similar 0.75]
  python3 scripts/rough_cut.py cutlist SRT -o OUT [--gap 1.0] [--keep-gap 0.3] [--fillers ...] [--similar 0.75]

SRT is any UTF-8 file in SubRip format (your own, or the one `transcribe` writes with the official client's `recognize`;
with --dry-run it writes a demo transcript and needs no key or network).
Granularity is one subtitle cue. A cue is proposed for cutting when (1) it holds nothing but filler words (--fillers),
(2) it is a retake: the next cue within --retake-window seconds is at least --similar alike or starts with the same text,
so the earlier try is dropped and the later one kept, or (3) the silence between two kept cues is longer than --gap seconds,
in which case the silence is cut so only --keep-gap seconds remain at the join (half before, half after each kept range). Fillers inside a longer
cue are listed for you to look at, never cut. cutlist writes OUT/cutlist.csv (what to remove and why), OUT/keep.csv (what to
keep, with its start on the shortened timeline), OUT/subtitles_cut.srt (kept cues re-timed to the shortened timeline) and
OUT/cut_report.md. It does not cut the video, judge what is worth keeping, or look at the audio: times come only from the
transcript. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, difflib, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
DEFAULT_FILLERS = "嗯,啊,呃,额,哦,诶,那个,就是,然后呢,um,uh,er,hmm"
SAMPLE = [
    (0.0, 1.2, "嗯。"),
    (2.6, 6.0, "大家好，今天跟大家聊聊口播视频怎么剪得快一点。"),
    (6.4, 8.2, "第一步先把口播稿读一遍。"),
    (11.6, 14.2, "第一步先把口播稿完整读一遍。"),
    (14.5, 18.4, "那个，就是，然后我们再看第二步，找出重复的句子。"),
    (21.0, 21.9, "呃……"),
    (22.3, 26.0, "第三步是把停顿太长的地方压短，剩下的交给你自己判断。"),
    (33.0, 36.5, "好，今天就到这里，我们下期再见。"),
]


def parse_ts(s):
    m = re.match(r"\s*(\d+):(\d+):(\d+)[,.](\d+)", s)
    if not m:
        raise K.KitError("时间轴格式不对：%s" % s.strip()[:40])
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4).ljust(3, "0")[:3]) / 1000.0


def read_srt(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到字幕文件：%s（可先运行 transcribe --dry-run 看示例）" % path)
    txt = open(path, encoding="utf-8-sig").read().replace("\r", "")
    cues = []
    for blk in re.split(r"\n\s*\n", txt.strip()):
        ls = [l for l in blk.split("\n") if l.strip()]
        for i, l in enumerate(ls):
            if "-->" in l:
                a, b = l.split("-->")
                cues.append((parse_ts(a), parse_ts(b), " ".join(x.strip() for x in ls[i + 1:])))
                break
    if not cues:
        raise K.KitError("没有读到带时间轴的字幕：文件需要是 SRT 格式（序号、时间轴、文字）。可先运行 transcribe --dry-run 看示例。")
    return sorted(cues, key=lambda c: c[0])


def norm(t):
    return re.sub(r"[\W_]+", "", t.lower())


def filler_list(s):
    return sorted([x.strip().lower() for x in s.split(",") if x.strip()], key=len, reverse=True)


def strip_fillers(t, fillers):
    n = norm(t)
    for f in fillers:
        n = n.replace(norm(f), "")
    return n


def count_fillers(t, fillers):
    n, c = norm(t), 0
    for f in fillers:
        k = norm(f)
        if k:
            c += n.count(k)
            n = n.replace(k, "")
    return c


def analyse(cues, a):
    fillers = filler_list(a.fillers)
    drop = {}
    for i, (s, e, t) in enumerate(cues):
        if not strip_fillers(t, fillers):
            drop[i] = ("口癖整句", "整条只有语气词")
    for i in range(len(cues) - 1):
        if i in drop:
            continue
        j = i + 1
        while j in drop and j < len(cues) - 1:
            j += 1
        if j in drop:
            continue
        ni, nj = norm(cues[i][2]), norm(cues[j][2])
        if len(ni) < 4 or cues[j][0] - cues[i][1] > a.retake_window:
            continue
        r = difflib.SequenceMatcher(None, ni, nj).ratio()
        if r >= a.similar or (nj.startswith(ni) and len(nj) > len(ni)):
            drop[i] = ("疑似重录", "与第 %d 条相似度 %.2f，保留后一条" % (j + 1, r))
    review = []
    for i, (s, e, t) in enumerate(cues):
        if i not in drop:
            c = count_fillers(t, fillers)
            if c:
                review.append((i, c))
    return drop, review


def segments(cues, drop, a):
    """kept ranges: [start, end, [cue indexes]]; neighbours merge only when nothing was dropped between them and the pause is short."""
    kept = [i for i in range(len(cues)) if i not in drop]
    segs, last = [], None
    for i in kept:
        s, e = cues[i][0], cues[i][1]
        dropped_between = last is not None and any(k in drop for k in range(last + 1, i))
        if segs and not dropped_between and s - segs[-1][1] <= a.gap:
            segs[-1][1] = max(segs[-1][1], e)
            segs[-1][2].append(i)
        else:
            segs.append([s, e, [i]])
        last = i
    out = []
    for n, (s, e, ix) in enumerate(segs):
        lo = out[-1][1] if out else 0.0
        hi = segs[n + 1][0] if n + 1 < len(segs) else e + a.pad
        out.append([max(lo, s - a.pad), min(hi, e + a.pad) if n + 1 < len(segs) else e + a.pad, ix])
    return out


def build(cues, a):
    a.pad = a.keep_gap / 2
    drop, review = analyse(cues, a)
    segs = segments(cues, drop, a)
    end_all = max(c[1] for c in cues)
    cuts, t = [], 0.0
    for n, (s, e, ix) in enumerate(segs + [[end_all, end_all, []]]):
        if s - t > 0.05:
            inside = [k for k in range(len(cues)) if k in drop and cues[k][0] >= t - 1e-6 and cues[k][1] <= s + 1e-6]
            if inside:
                kinds = sorted({drop[k][0] for k in inside})
                txt = " / ".join(cues[k][2] for k in inside)
                cuts.append((t, s, "删除", "、".join(kinds), txt))
            elif n == 0:
                cuts.append((t, s, "删除", "开头空白", ""))
            else:
                cuts.append((t, s, "压短", "长停顿", ""))
        t = max(t, e)
    adj = cuts
    return drop, review, segs, adj


def write_outputs(cues, a):
    drop, review, segs, cuts = build(cues, a)
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "cutlist.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "开始", "结束", "时长秒", "动作", "原因", "文字"])
        for n, (s, e, act, why, txt) in enumerate(cuts, 1):
            w.writerow([n, K.ts(s, "."), K.ts(e, "."), "%.2f" % (e - s), act, why, txt])
    final_keep, pos = [], 0.0
    for n, (ps, pe, ix) in enumerate(segs, 1):
        final_keep.append((n, ps, pe, pe - ps, pos))
        pos += pe - ps
    def newt(t):
        for _, ps, pe, d, p0 in final_keep:
            if ps - 1e-6 <= t <= pe + 1e-6:
                return p0 + t - ps
        for _, ps, pe, d, p0 in final_keep:
            if t < ps:
                return p0
        return final_keep[-1][4] + final_keep[-1][3]
    out_srt = []
    for s, e, ix in segs:
        for i in ix:
            cs, ce, ct = cues[i]
            out_srt.append((newt(cs), newt(ce), ct))
    with open(os.path.join(a.output, "keep.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "原开始", "原结束", "时长秒", "剪后开始"])
        for n, ps, pe, d, p0 in final_keep:
            w.writerow([n, K.ts(ps, "."), K.ts(pe, "."), "%.2f" % d, K.ts(p0, ".")])
    K.write_srt(os.path.join(a.output, "subtitles_cut.srt"), out_srt)
    total = max(c[1] for c in cues)
    after = sum(d for _, _, _, d, _ in final_keep)
    L = ["# 口播粗剪报告", "",
         "- 设置：长停顿 %g 秒，剪开处保留 %g 秒停顿，相似度 %g" % (a.gap, a.keep_gap, a.similar),
         "- 字幕 %d 条，保留 %d 条，删除 %d 条" % (len(cues), len(cues) - len(drop), len(drop)),
         "- 字幕覆盖时长 %.1f 秒 → 剪后约 %.1f 秒（只按字幕时间计算，媒体尾部空白不计）" % (total, after), ""]
    if drop:
        L += ["## 建议删除的字幕条", ""] + ["- 第 %d 条（%s）%s：%s（%s）" % (i + 1, K.ts(cues[i][0], ".")[:8], k, cues[i][2], why) for i, (k, why) in sorted(drop.items())] + [""]
    if review:
        L += ["## 条内有语气词（没有自动删，请自己听）", ""] + ["- 第 %d 条（%s）约 %d 处：%s" % (i + 1, K.ts(cues[i][0], ".")[:8], c, cues[i][2]) for i, c in review] + [""]
    L += ["说明：时间都来自字幕，粒度是一条字幕；本脚本不剪视频，也不判断内容，请在剪辑软件里按 cutlist.csv 对照后手动或批量处理。"]
    open(os.path.join(a.output, "cut_report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    return drop, review, cuts, final_keep, total, after


def run_recognize(media, out):
    p = os.path.join(out, "transcript.srt")
    if os.path.exists(p):
        os.remove(p)
    r = subprocess.run([sys.executable, K.CLIENT, "recognize", "--file", media, "--wait", "--subtitle-format", "srt", "--output", p],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write((r.stdout + r.stderr)[-600:] + "\n")
        raise SystemExit(r.returncode or 1)
    return p


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    if a.dry_run:
        K.write_srt(os.path.join(a.output, "transcript.srt"), SAMPLE)
        print("wrote %s/transcript.srt（%d 条，示例口播字幕）  [dry-run：未调用接口]" % (a.output, len(SAMPLE)))
        return 0
    K.require_key(False)
    if not a.media or not os.path.isfile(a.media):
        raise K.KitError("找不到音视频文件：%s" % a.media)
    run_recognize(a.media, a.output)
    print("wrote %s/transcript.srt" % a.output)
    return 0


def cmd_check(a):
    cues = read_srt(a.srt)
    drop, review, segs, cuts = build(cues, a)
    print("共 %d 条字幕，建议删除 %d 条，压短长停顿 %d 处，另有 %d 条条内有语气词待你听" % (len(cues), len(drop), sum(1 for c in cuts if c[2] == "压短"), len(review)))
    for i, (k, why) in sorted(drop.items()):
        print("%s：第 %d 条（%s）%s（%s）" % (k, i + 1, K.ts(cues[i][0], ".")[:8], cues[i][2][:24], why))
    for i, c in review:
        print("语气词：第 %d 条约 %d 处：%s" % (i + 1, c, cues[i][2][:24]))
    return 0


def cmd_cutlist(a):
    cues = read_srt(a.srt)
    drop, review, cuts, keep, total, after = write_outputs(cues, a)
    print("字幕 %d 条，建议删除 %d 条；剪去 %d 段；字幕时长 %.1f 秒 → 约 %.1f 秒" % (len(cues), len(drop), len(cuts), total, after))
    print("wrote %s/cutlist.csv、keep.csv、subtitles_cut.srt 和 cut_report.md" % a.output)
    return 0


def cmd_selftest(a):
    class A: pass
    o = A(); o.fillers = DEFAULT_FILLERS; o.similar = 0.75; o.retake_window = 10.0; o.gap = 1.0; o.keep_gap = 0.3
    drop, review, segs, cuts = build([(c[0], c[1], c[2]) for c in SAMPLE], o)
    assert 0 in drop and drop[0][0] == "口癖整句" and 5 in drop, drop
    assert 2 in drop and drop[2][0] == "疑似重录" and 3 not in drop, drop
    assert 4 not in drop and any(i == 4 for i, _ in review), review
    assert norm("嗯，你好。") == "嗯你好" and strip_fillers("嗯。", filler_list(DEFAULT_FILLERS)) == ""
    assert all(c[1] > c[0] for c in cuts) and segs[0][0] >= 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="rough_cut.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("transcribe")
    t.add_argument("media", nargs="?")
    t.add_argument("-o", "--output", default="cut_out")
    t.add_argument("--dry-run", action="store_true")
    t.set_defaults(fn=cmd_transcribe)

    def opts(x):
        x.add_argument("--gap", type=float, default=1.0, help="停顿超过多少秒就压短")
        x.add_argument("--keep-gap", type=float, default=0.3, help="剪开处保留的停顿秒数（每段前后各留一半）")
        x.add_argument("--fillers", default=DEFAULT_FILLERS, help="语气词，逗号分隔")
        x.add_argument("--similar", type=float, default=0.75, help="相邻两条相似度达到多少算重录")
        x.add_argument("--retake-window", type=float, default=10.0, help="两条相隔多少秒内才比较重录")
    c = s.add_parser("check")
    c.add_argument("srt")
    opts(c)
    c.set_defaults(fn=cmd_check)
    r = s.add_parser("cutlist")
    r.add_argument("srt")
    r.add_argument("-o", "--output", default="cut_out")
    opts(r)
    r.set_defaults(fn=cmd_cutlist)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
