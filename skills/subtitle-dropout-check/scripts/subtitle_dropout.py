#!/usr/bin/env python3
"""Subtitle dropout check (字幕漏识别空档检查): read an SRT or WebVTT and list stretches with no subtitle at all (gaps longer than your limit,
a late first cue, an early last cue when you give the media length), plus a per-block coverage table. `recheck` writes a padded clip list so you can
listen to those stretches or re-recognise only them. Offline, rule based; the limit is your own working value. The input file is never modified.

  python3 scripts/subtitle_dropout.py selftest
  python3 scripts/subtitle_dropout.py transcribe MEDIA -o OUT [--dry-run]     # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_dropout.py demo -o DIR                              # DIR/meeting.srt (fictional), no key, no network
  python3 scripts/subtitle_dropout.py scan SRT -o OUT [--max-gap 4] [--total SECONDS] [--block 60]   # gaps.csv, blocks.csv, report.md
  python3 scripts/subtitle_dropout.py recheck SRT -o OUT [--max-gap 4] [--total SECONDS] [--pad 2]    # recheck.csv + recheck.txt (ffmpeg lines to copy)
  python3 scripts/subtitle_dropout.py verify SRT -o OUT [--max-gap 4] [--total SECONDS] [--block 60]  # outputs match a fresh run, input unchanged

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, hashlib, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (6.0, 9.5, "大家好，今天开周会"),
    (9.6, 14.0, "先看上周的进度"),
    (14.2, 19.0, "前端页面已经全部上线"),
    (19.1, 24.0, "接下来讲后端接口的改动"),
    (47.5, 52.0, "第三条是测试环境的问题"),
    (52.1, 58.0, "这周五之前需要修好"),
    (58.3, 63.0, "下面请小王讲一下数据"),
    (67.6, 72.0, "数据看板已经更新"),
    (72.1, 78.0, "转化率比上周高了一些"),
    (78.2, 83.0, "最后说一下下周的安排"),
    (83.1, 90.0, "周一上午十点开需求评审"),
]
SAMPLE_TOTAL = 120.0


class Err(Exception):
    pass


def ts_parse(s):
    m = re.match(r"\s*(?:(\d+):)?(\d+):(\d+)(?:[,.](\d+))?", s)
    if not m:
        raise Err("时间轴格式不对：%s" % s.strip()[:40])
    frac = m.group(4) or "0"
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(frac) / (10 ** len(frac))


def raw_cues(path):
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
        x, y = lines[idx].split("-->")[:2]
        cues.append((ts_parse(x), ts_parse(y.split()[0] if y.split() else y), " ".join(z.strip() for z in lines[idx + 1:] if z.strip())))
    if not cues:
        raise Err("没有读到字幕：%s" % path)
    return sorted(cues, key=lambda c: (c[0], c[1]))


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


def clock(t):
    t = max(t, 0)
    return "%d:%02d:%02d" % (int(t // 3600), int(t % 3600 // 60), int(t % 60))


def find_gaps(cues, a):
    """Return list of (kind, start, end, prev_idx, next_idx). Indexes are 1-based cue numbers, 0 = none."""
    out = []
    if cues[0][0] > a.max_gap + 1e-6:
        out.append(("开头", 0.0, cues[0][0], 0, 1))
    end = cues[0][1]
    last = 1
    for i in range(1, len(cues)):
        s = cues[i][0]
        if s - end > a.max_gap + 1e-6:
            out.append(("中间", end, s, last, i + 1))
        if cues[i][1] > end:
            end, last = cues[i][1], i + 1
    if a.total and a.total - end > a.max_gap + 1e-6:
        out.append(("结尾", end, a.total, last, 0))
    return out


def blocks_of(cues, a):
    end_all = max(max(c[1] for c in cues), a.total or 0)
    n = int(end_all // a.block) + 1
    rows = []
    for b in range(n):
        lo, hi = b * a.block, min((b + 1) * a.block, end_all if a.total else (b + 1) * a.block)
        if hi <= lo:
            continue
        cov, chars = 0.0, 0
        segs = sorted((max(s, lo), min(e, hi), t) for s, e, t in cues if e > lo and s < hi)
        cur = lo
        for s, e, t in segs:
            chars += len(re.sub(r"\s", "", t)) if lo <= s < hi else 0
            if e > cur:
                cov += e - max(s, cur)
                cur = e
        rows.append((b + 1, lo, hi, cov, 100.0 * cov / (hi - lo), chars))
    return rows


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows([[csv_safe(x) for x in r] for r in rows])


def gap_rows(cues, gaps):
    rows = []
    for n, (k, s, e, p, q) in enumerate(gaps, 1):
        rows.append((n, k, "%.2f" % s, "%.2f" % e, "%.1f" % (e - s), clock(s), clock(e), p or "", cues[p - 1][2] if p else "", q or "", cues[q - 1][2] if q else ""))
    return rows


def write_outputs(a, cues):
    os.makedirs(a.output, exist_ok=True)
    gaps = find_gaps(cues, a)
    rows = gap_rows(cues, gaps)
    write_csv(os.path.join(a.output, "gaps.csv"), ["gap", "kind", "start", "end", "seconds", "from", "to", "prev_cue", "prev_text", "next_cue", "next_text"], rows)
    blk = blocks_of(cues, a)
    write_csv(os.path.join(a.output, "blocks.csv"), ["block", "start", "end", "covered_seconds", "covered_percent", "chars"],
              [(b, "%.0f" % lo, "%.0f" % hi, "%.1f" % c, "%.1f" % p, n) for b, lo, hi, c, p, n in blk])
    lost = sum(e - s for k, s, e, p, q in gaps)
    md = ["# 字幕漏识别空档检查报告", "",
          "字幕 %d 条（输入指纹 %s），找到 %d 段空档，合计 %.1f 秒。" % (len(cues), sha(a.srt), len(gaps), lost),
          "阈值：超过 %g 秒没有任何字幕算空档%s（工作参考值，可用 --max-gap 调整）。" % (a.max_gap, "；媒体总长按 %g 秒检查结尾" % a.total if a.total else "；没有给 --total，不检查结尾"), ""]
    for n, k, s, e, sec, f, t, p, pt, q, qt in rows:
        md.append("- 空档 %s（%s）：%s 到 %s，共 %s 秒；前一条：%s；后一条：%s" % (n, k, f, t, sec, md_safe(pt) or "无", md_safe(qt) or "无"))
    md += ["", "空档不一定是漏识别：音乐、静音、纯画面都会没有字幕。请回听这些时间段确认，脚本只标记、不改原字幕。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    return gaps, rows, blk


def cmd_scan(a):
    cues = raw_cues(a.srt)
    gaps, rows, blk = write_outputs(a, cues)
    print("字幕 %d 条，找到 %d 段空档，合计 %.1f 秒" % (len(cues), len(gaps), sum(e - s for k, s, e, p, q in gaps)))
    for n, k, s, e, sec, f, t, p, pt, q, qt in rows:
        print("  空档 %s（%s）：%s 到 %s，%s 秒" % (n, k, f, t, sec))
    low = [b for b in blk if b[4] < 50]
    if low:
        print("覆盖率低于 50%% 的时间块：%s" % "、".join("第%d块" % b[0] for b in low))
    print("明细见 %s/gaps.csv、blocks.csv、report.md" % a.output)
    return 0


def cmd_recheck(a):
    cues = raw_cues(a.srt)
    os.makedirs(a.output, exist_ok=True)
    gaps = find_gaps(cues, a)
    rows, lines = [], ["# 回听或单独重新识别：把 原音频.wav 换成你的文件名，再复制执行", ""]
    for n, (k, s, e, p, q) in enumerate(gaps, 1):
        lo, hi = max(0.0, s - a.pad), e + a.pad
        if a.total:
            hi = min(hi, a.total)
        rows.append((n, k, "%.2f" % lo, "%.2f" % hi, "%.1f" % (hi - lo), "gap_%02d.wav" % n))
        lines.append("ffmpeg -ss %.2f -to %.2f -i 原音频.wav -vn gap_%02d.wav" % (lo, hi, n))
    write_csv(os.path.join(a.output, "recheck.csv"), ["gap", "kind", "clip_start", "clip_end", "seconds", "clip_file"], rows)
    open(os.path.join(a.output, "recheck.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("生成 %d 个回听片段（每段前后各留 %g 秒）；ffmpeg 命令见 %s/recheck.txt，脚本本身不调用 ffmpeg" % (len(rows), a.pad, a.output))
    for r in rows:
        print("  空档 %s：%s 秒到 %s 秒" % (r[0], r[2], r[3]))
    return 0


def cmd_verify(a):
    cues = raw_cues(a.srt)
    for name in ("gaps.csv", "blocks.csv", "report.md"):
        if not os.path.isfile(os.path.join(a.output, name)):
            raise Err("找不到 %s/%s，先运行 scan" % (a.output, name))
    if "输入指纹 %s" % sha(a.srt) not in open(os.path.join(a.output, "report.md"), encoding="utf-8").read():
        print("不一致：字幕文件与生成报告时不同，请重新运行 scan")
        return 1
    gaps = find_gaps(cues, a)
    got = list(csv.reader(open(os.path.join(a.output, "gaps.csv"), encoding="utf-8", newline="")))[1:]
    if [(r[1], r[2], r[3]) for r in got] != [(k, "%.2f" % s, "%.2f" % e) for k, s, e, p, q in gaps]:
        print("不一致：gaps.csv 与重新计算不同（阈值参数是否与 scan 时一致？）")
        return 1
    print("核对通过：字幕 %d 条，空档 %d 段，原字幕未被修改（指纹 %s）" % (len(cues), len(got), sha(a.srt)))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "meeting.srt"), SAMPLE)
    print("已写出示例：%s/meeting.srt（虚构，11 条周会字幕，媒体总长按 120 秒）" % a.output)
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
    ns = argparse.Namespace(srt=d + "/meeting.srt", output=d + "/o", max_gap=4.0, total=SAMPLE_TOTAL, block=60.0, pad=2.0)
    gaps = find_gaps(raw_cues(d + "/meeting.srt"), ns)
    assert [(g[0], round(g[1], 1), round(g[2], 1)) for g in gaps] == [("开头", 0.0, 6.0), ("中间", 24.0, 47.5), ("中间", 63.0, 67.6), ("结尾", 90.0, 120.0)], gaps
    ns2 = argparse.Namespace(**dict(vars(ns), total=None))
    assert len(find_gaps(raw_cues(d + "/meeting.srt"), ns2)) == 3
    assert csv_safe("  =1+1") == "'=1+1" and "<" not in md_safe("<b>") and clock(3725) == "1:02:05"
    assert cmd_scan(ns) == 0 and cmd_verify(ns) == 0 and cmd_recheck(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_dropout.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="dr_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="dr_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("scan", cmd_scan), ("verify", cmd_verify), ("recheck", cmd_recheck)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="dr_out")
        x.add_argument("--max-gap", type=float, default=4.0); x.add_argument("--total", type=float, default=None)
        x.add_argument("--block", type=float, default=60.0); x.add_argument("--pad", type=float, default=2.0); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
