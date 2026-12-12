#!/usr/bin/env python3
"""Subtitle split, cut and join (字幕拆分合并): split a long SRT into parts, cut a time range, or join several SRT files on one timeline.

  python3 scripts/subtitle_split.py selftest
  python3 scripts/subtitle_split.py demo -o OUT                        # writes demo_long.srt, demo_a.srt, demo_b.srt; no key, no network
  python3 scripts/subtitle_split.py transcribe MEDIA -o OUT [--dry-run]
  python3 scripts/subtitle_split.py info FILE.srt
  python3 scripts/subtitle_split.py split FILE.srt -o OUT (--every 600 | --at 600,1260) [--keep-timecode]
  python3 scripts/subtitle_split.py cut FILE.srt -o OUT --start 90 --end 180 [--keep-timecode]
  python3 scripts/subtitle_split.py join A.srt B.srt [C.srt ...] -o OUT [--gap 0] [--lengths 600,600,...]

Times are seconds (12.5), m:ss, m:ss.s or h:mm:ss. info prints the cue count, the first start, the last end and the longest gap.
split puts each cue into the part where it starts (cues are never cut in half), restarts every part at 00:00:00 unless
--keep-timecode is given, and writes OUT/NAME.part01.srt ... and OUT/split_report.csv (part, first cue, last cue, cues, start, end).
cut keeps the cues that overlap START..END, trims the ones that cross the edges, and restarts at 0 unless --keep-timecode.
join places the files one after another: file N+1 starts at the end of file N (or at the sum of --lengths, your real media
lengths in seconds, one per file) plus --gap, and writes OUT/joined.srt and OUT/join_report.csv. A written file is read back
and its cue count and times are compared; a mismatch stops the run.
It does not change any text, translate, re-time inside a part or judge subtitle quality. transcribe calls the official client's
recognize (srt) and needs a key; --dry-run needs neither a key nor a network. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
ARROW = re.compile(r"(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)")


def sec(s):
    h, m, r = s.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(r)


def tsec(v):
    """'90', '1:30', '1:30.5', '0:01:30' -> seconds"""
    try:
        parts = [float(x) for x in str(v).strip().split(":")]
    except ValueError:
        raise K.KitError("时间 %r 读不懂，请写成秒数（90）、1:30 或 0:01:30。" % v)
    if not 1 <= len(parts) <= 3:
        raise K.KitError("时间 %r 读不懂，请写成秒数（90）、1:30 或 0:01:30。" % v)
    t = 0.0
    for p in parts:
        t = t * 60 + p
    return t


def read_cues(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到字幕文件：%s" % path)
    raw = open(path, "rb").read()
    for enc in ("utf-8-sig", "gb18030"):
        try:
            txt = raw.decode(enc)
            break
        except UnicodeDecodeError:
            txt = None
    if txt is None:
        raise K.KitError("%s 不是 UTF-8 也不是 GB18030，请另存为 UTF-8。" % path)
    lines = txt.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    heads = [i for i, l in enumerate(lines) if ARROW.search(l)]
    if not heads:
        raise K.KitError("%s 里没有读到时间轴行（形如 00:00:01,000 --> 00:00:02,000），不是 SRT 文件。" % path)
    cues = []
    for n, h in enumerate(heads):
        end = heads[n + 1] if n + 1 < len(heads) else len(lines)
        if n + 1 < len(heads) and end - 1 > h and re.fullmatch(r"\s*\d+\s*", lines[end - 1]):
            end -= 1
        m = ARROW.search(lines[h])
        text = "\n".join(l.strip() for l in lines[h + 1:end] if l.strip())
        cues.append((sec(m.group(1)), sec(m.group(2)), text))
    return cues


def write_checked(path, cues):
    """Write an SRT, read it back, and compare cue count, texts and times (within 1 ms)."""
    K.write_srt(path, cues)
    back = read_cues(path)
    ok = len(back) == len(cues) and all(abs(a - c[0]) < 0.002 and abs(b - c[1]) < 0.002 and t == c[2]
                                        for (a, b, t), c in zip(back, cues))
    if not ok:
        raise K.KitError("写出的 %s 回读核对不一致，已停止，请检查输入文件。" % path)


def info_of(cues):
    gaps = [(cues[i + 1][0] - cues[i][1], i + 1) for i in range(len(cues) - 1)]
    gap = max(gaps) if gaps else (0.0, 0)
    return dict(n=len(cues), first=cues[0][0], last=max(c[1] for c in cues), gap=gap[0], gap_at=gap[1])


def split_cues(cues, bounds):
    """bounds: sorted cut times; part k holds cues whose start is in [bounds[k-1], bounds[k])."""
    edges = [0.0] + list(bounds) + [float("inf")]
    parts = []
    for k in range(len(edges) - 1):
        parts.append([c for c in cues if edges[k] <= c[0] < edges[k + 1]])
    return parts, edges


def shift(cues, off):
    return [(max(0.0, a - off), max(0.0, b - off), t) for a, b, t in cues]


def cut_cues(cues, start, end):
    out = []
    for a, b, t in cues:
        if b <= start or a >= end:
            continue
        out.append((max(a, start), min(b, end), t))
    return out


def cmd_info(a):
    cues = read_cues(a.file)
    i = info_of(cues)
    print("%s：%d 条，第一条开始 %s，最后一条结束 %s，最长间隔 %.1f 秒（出现在第 %d 条之前）"
          % (os.path.basename(a.file), i["n"], K.ts(i["first"]), K.ts(i["last"]), i["gap"], i["gap_at"]))
    return 0


def cmd_split(a):
    cues = read_cues(a.file)
    last = max(c[1] for c in cues)
    if bool(a.every) == bool(a.at):
        raise K.KitError("split 需要且只能写一个：--every 每段秒数，或 --at 切点列表（如 600,1260）。")
    if a.every:
        step = tsec(a.every)
        if step <= 0:
            raise K.KitError("--every 必须大于 0。")
        bounds, t = [], step
        while t < last:
            bounds.append(t)
            t += step
    else:
        bounds = sorted(tsec(x) for x in a.at.split(",") if x.strip())
    parts, edges = split_cues(cues, bounds)
    os.makedirs(a.output, exist_ok=True)
    stem = os.path.splitext(os.path.basename(a.file))[0]
    rows, first = [], 1
    for k, p in enumerate(parts, 1):
        if not p:
            print("第 %d 段（%s 起）没有字幕条，跳过" % (k, K.ts(edges[k - 1])[:8]))
            continue
        off = 0.0 if a.keep_timecode else edges[k - 1]
        path = os.path.join(a.output, "%s.part%02d.srt" % (stem, k))
        write_checked(path, shift(p, off))
        idx = [i + 1 for i, c in enumerate(cues) if c in p]
        rows.append((k, idx[0], idx[-1], len(p), K.ts(p[0][0] - off)[:8], K.ts(p[-1][1] - off)[:8], os.path.basename(path)))
        print("%s  第 %d–%d 条，共 %d 条，%s 到 %s" % (os.path.basename(path), idx[0], idx[-1], len(p), rows[-1][4], rows[-1][5]))
    total = sum(r[3] for r in rows)
    if total != len(cues):
        raise K.KitError("拆分后共 %d 条，原文件 %d 条，数量对不上，已停止。" % (total, len(cues)))
    with open(os.path.join(a.output, "split_report.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["段", "首条", "末条", "条数", "开始", "结束", "文件"])
        w.writerows(rows)
    print("共拆成 %d 段，合计 %d 条，与原文件一致；报告 %s/split_report.csv" % (len(rows), total, a.output))
    return 0


def cmd_cut(a):
    cues = read_cues(a.file)
    s, e = tsec(a.start), tsec(a.end)
    if e <= s:
        raise K.KitError("--end 必须大于 --start。")
    out = cut_cues(cues, s, e)
    if not out:
        raise K.KitError("%s 到 %s 之间没有字幕条。" % (K.ts(s)[:8], K.ts(e)[:8]))
    os.makedirs(a.output, exist_ok=True)
    stem = os.path.splitext(os.path.basename(a.file))[0]
    path = os.path.join(a.output, "%s.cut.srt" % stem)
    write_checked(path, out if a.keep_timecode else shift(out, s))
    trimmed = sum(1 for c in out if c not in cues)
    print("%s：%d 条（其中 %d 条在边缘被截短），范围 %s 到 %s%s" % (os.path.basename(path), len(out), trimmed, K.ts(s)[:8], K.ts(e)[:8],
                                                       "，保留原时间码" if a.keep_timecode else "，从 00:00:00 重新开始"))
    return 0


def cmd_join(a):
    if len(a.files) < 2:
        raise K.KitError("join 至少需要两个字幕文件。")
    lens = [tsec(x) for x in a.lengths.split(",")] if a.lengths else None
    if lens and len(lens) != len(a.files):
        raise K.KitError("--lengths 要给 %d 个数（每个文件一个），现在是 %d 个。" % (len(a.files), len(lens)))
    gap = tsec(a.gap)
    joined, rows, off = [], [], 0.0
    for i, p in enumerate(a.files):
        cues = read_cues(p)
        joined += [(x + off, y + off, t) for x, y, t in cues]
        end = max(c[1] for c in cues)
        rows.append((os.path.basename(p), len(cues), K.ts(off)[:8], K.ts(off + end)[:8]))
        print("%s：%d 条，放在 %s 之后，到 %s" % (os.path.basename(p), len(cues), K.ts(off)[:8], K.ts(off + end)[:8]))
        off += (lens[i] if lens else end) + gap
    os.makedirs(a.output, exist_ok=True)
    path = os.path.join(a.output, "joined.srt")
    write_checked(path, joined)
    with open(os.path.join(a.output, "join_report.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["文件", "条数", "起点", "终点"])
        w.writerows(rows)
    print("合并后共 %d 条，写入 %s；报告 %s/join_report.csv" % (len(joined), path, a.output))
    return 0


DEMO = [(0.0, 3.0, "大家好，欢迎来到今天的直播。"), (3.5, 7.0, "先看第一部分。"), (8.0, 12.0, "这一段讲字幕怎么拆。"),
        (14.0, 18.0, "长视频的字幕太长，平台不好上传。"), (18.5, 23.0, "按时间切成几份就行。"), (24.0, 28.0, "每份都从零秒开始。"),
        (31.0, 35.0, "合并的时候再按顺序接起来。"), (35.5, 40.0, "感谢收看，我们下次见。")]
PART_A = [(0.0, 2.5, "第一集开始。"), (3.0, 6.0, "这是上半集的内容。"), (6.5, 9.0, "第一集结束。")]
PART_B = [(0.5, 3.0, "第二集开始。"), (3.5, 6.5, "这是下半集的内容。")]


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "demo_long.srt"), DEMO)
    K.write_srt(os.path.join(a.output, "demo_a.srt"), PART_A)
    K.write_srt(os.path.join(a.output, "demo_b.srt"), PART_B)
    print("wrote %s（demo_long.srt 8 条、demo_a.srt 3 条、demo_b.srt 2 条，示例字幕）" % a.output)
    return 0


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "transcript.srt")
    if a.dry_run:
        K.write_srt(p, DEMO)
        print("wrote %s（%d 条，示例字幕）  [dry-run：未调用接口]" % (p, len(DEMO)))
        return 0
    K.require_key(False)
    if not a.media or not os.path.isfile(a.media):
        raise K.KitError("找不到音视频文件：%s" % a.media)
    r = subprocess.run([sys.executable, K.CLIENT, "recognize", "--file", a.media, "--wait", "--subtitle-format", "srt", "--output", p], capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write((r.stdout + r.stderr)[-600:] + "\n")
        return r.returncode or 1
    print("wrote %s" % p)
    return 0


def cmd_selftest(a):
    import tempfile
    assert tsec("1:30") == 90 and tsec("0:01:30.5") == 90.5 and tsec("12") == 12
    parts, _ = split_cues(DEMO, [20.0])
    assert [len(p) for p in parts] == [5, 3], [len(p) for p in parts]
    assert sum(len(p) for p in split_cues(DEMO, [10.0, 25.0])[0]) == len(DEMO)
    c = cut_cues(DEMO, 10.0, 16.0)
    assert [(x[0], x[1]) for x in c] == [(10.0, 12.0), (14.0, 16.0)], c
    d = tempfile.mkdtemp()
    write_checked(d + "/a.srt", DEMO)
    assert len(read_cues(d + "/a.srt")) == 8
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_split.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="split_demo"); d.set_defaults(fn=cmd_demo)
    t = s.add_parser("transcribe"); t.add_argument("media", nargs="?"); t.add_argument("-o", "--output", default="split_in")
    t.add_argument("--dry-run", action="store_true"); t.set_defaults(fn=cmd_transcribe)
    i = s.add_parser("info"); i.add_argument("file"); i.set_defaults(fn=cmd_info)
    sp = s.add_parser("split"); sp.add_argument("file"); sp.add_argument("-o", "--output", default="split_out")
    sp.add_argument("--every"); sp.add_argument("--at"); sp.add_argument("--keep-timecode", action="store_true"); sp.set_defaults(fn=cmd_split)
    c = s.add_parser("cut"); c.add_argument("file"); c.add_argument("-o", "--output", default="cut_out")
    c.add_argument("--start", required=True); c.add_argument("--end", required=True); c.add_argument("--keep-timecode", action="store_true"); c.set_defaults(fn=cmd_cut)
    j = s.add_parser("join"); j.add_argument("files", nargs="+"); j.add_argument("-o", "--output", default="join_out")
    j.add_argument("--gap", default="0"); j.add_argument("--lengths"); j.set_defaults(fn=cmd_join)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
