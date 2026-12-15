#!/usr/bin/env python3
"""Dub coverage check (配音漏配检查): compare a finished dubbing track (one WAV) with the subtitle timeline (one SRT) and list the
subtitle lines that have no voice or too little voice under them, lines whose voice starts late or runs past the line, and voice
that sits where no subtitle line is. Nothing is changed; the result is a report.

  python3 scripts/voice_gap.py selftest
  python3 scripts/voice_gap.py demo -o DIR                       # a 6-line sample SRT and a matching synthetic dub track, no key, no network
  python3 scripts/voice_gap.py check FILE.srt DUB.wav -o OUT [--threshold -45] [--min-cover 0.6] [--margin 0.3] [--strict]
  python3 scripts/voice_gap.py verify FILE.srt DUB.wav OUT [--threshold -45] [--min-cover 0.6] [--margin 0.3]

A 10 ms frame counts as voiced when its RMS is above --threshold dBFS (default -45); voiced stretches separated by less than 0.25 s are
joined, so the breath between two words does not count as a hole. For every subtitle line the script measures how much of the line's
time span is voiced (cover), when the first voice starts after the line begins (late start), and how far voice runs on after the line
ends (overrun). A line is 漏配 when cover is under 10 percent, 偏少 when it is under --min-cover, 超出 when voice runs on more than
--margin seconds past the end, and 正常 otherwise. A voiced stretch that touches no subtitle line (widened by --margin on both sides)
is listed as 字幕外有声音. check writes OUT/coverage.csv, OUT/extra_voice.csv and OUT/report.md; verify recomputes everything and compares
with the files. The script only measures: it does not judge translation or acting, does not move or cut audio, does not edit the SRT.
Mono mix of any PCM WAV (8/16/24/32-bit). Exit code 0 unless --strict is given and a problem was found. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, math, os, re, sys, wave, array

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
FRAME = 0.01
JOIN = 0.25
HEAD = ["序号", "字幕开始秒", "字幕结束秒", "覆盖率", "起声延迟秒", "超出秒", "状态", "字幕文字"]
TS = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")


def read_float(path):
    try:
        w = wave.open(path, "rb")
    except (wave.Error, EOFError, OSError):
        raise K.KitError("%s 不是标准库能读取的 PCM WAV 文件（支持 8/16/24/32 位整数 PCM）。" % path)
    with w:
        ch, sw, rate, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    if sw == 1:
        vals = [(b - 128) / 128.0 for b in raw]
    elif sw == 2:
        vals = [v / 32768.0 for v in array.array("h", raw)]
    elif sw == 3:
        vals = [int.from_bytes(raw[i:i + 3], "little", signed=True) / 8388608.0 for i in range(0, len(raw) - 2, 3)]
    elif sw == 4:
        vals = [v / 2147483648.0 for v in array.array("i", raw)]
    else:
        raise K.KitError("%s 的位深不支持。" % path)
    if ch > 1:
        vals = [sum(vals[i:i + ch]) / ch for i in range(0, len(vals) - ch + 1, ch)]
    return vals, rate


def parse_srt(path):
    try:
        raw = open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n")
    except OSError:
        raise K.KitError("找不到文件：%s" % path)
    except UnicodeDecodeError:
        raise K.KitError("%s 不是 UTF-8 文本，请先另存为 UTF-8。" % path)
    cues = []
    for block in re.split(r"\n\s*\n", raw.strip()):
        lines = [l for l in block.split("\n") if l.strip() != ""]
        for i, l in enumerate(lines):
            m = TS.search(l)
            if m:
                g = [int(v) for v in m.groups()]
                s = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / (10 ** len(m.group(4)))
                e = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / (10 ** len(m.group(8)))
                cues.append((s, e, " ".join(x.strip() for x in lines[i + 1:])))
                break
    if not cues:
        raise K.KitError("%s 里没有读到字幕条（需要标准 SRT 时间行）。" % path)
    return cues


def voiced_spans(x, rate, threshold_db):
    n = max(1, int(round(FRAME * rate)))
    lim = 10 ** (threshold_db / 20.0)
    flags = []
    for i in range(0, len(x), n):
        seg = x[i:i + n]
        flags.append(math.sqrt(sum(v * v for v in seg) / len(seg)) >= lim)
    spans, start = [], None
    for i, f in enumerate(flags + [False]):
        if f and start is None:
            start = i
        if not f and start is not None:
            spans.append([start * FRAME, i * FRAME])
            start = None
    merged = []
    for s, e in spans:
        if merged and s - merged[-1][1] < JOIN:
            merged[-1][1] = e
        else:
            merged.append([s, e])
    total = len(x) / float(rate)
    return [(s, min(e, total)) for s, e in merged]


def overlap(a0, a1, b0, b1):
    return max(0.0, min(a1, b1) - max(a0, b0))


def analyse(cues, spans, min_cover, margin):
    rows = []
    for i, (s, e, text) in enumerate(cues):
        dur = max(1e-6, e - s)
        cov = sum(overlap(s, e, a, b) for a, b in spans) / dur
        inside = [(a, b) for a, b in spans if overlap(s, e, a, b) > 0]
        late = max(0.0, max(s, inside[0][0]) - s) if inside else None
        over = 0.0
        for a, b in spans:
            if a < e + margin and b > e and a >= s - margin:
                over = max(over, b - e)
        if i + 1 < len(cues):
            over = min(over, max(0.0, cues[i + 1][0] - e))  # time that belongs to the next line is not an overrun
        if cov < 0.10:
            st = "漏配"
        elif cov < min_cover:
            st = "偏少"
        elif over > margin:
            st = "超出"
        else:
            st = "正常"
        rows.append([i + 1, "%.2f" % s, "%.2f" % e, "%.0f%%" % (cov * 100), "" if late is None else "%.2f" % late, "%.2f" % over, st, text])
    extra = []
    for a, b in spans:
        if not any(overlap(a, b, s - margin, e + margin) > 0 for s, e, _ in cues):
            extra.append(["%.2f" % a, "%.2f" % b, "%.2f" % (b - a)])
    return rows, extra


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def summary(rows, extra):
    cnt = {}
    for r in rows:
        cnt[r[6]] = cnt.get(r[6], 0) + 1
    return cnt


def cmd_check(a):
    cues = parse_srt(a.srt)
    x, rate = read_float(a.wav)
    spans = voiced_spans(x, rate, a.threshold)
    rows, extra = analyse(cues, spans, a.min_cover, a.margin)
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "coverage.csv"), HEAD, rows)
    write_csv(os.path.join(a.output, "extra_voice.csv"), ["开始秒", "结束秒", "时长秒"], extra)
    cnt = summary(rows, extra)
    md = ["# 配音漏配检查报告", "",
          "字幕 %d 条，配音轨 %.2f 秒；阈值 %g dBFS，覆盖率下限 %d%%，容差 %.2f 秒。" % (len(cues), len(x) / float(rate), a.threshold, int(a.min_cover * 100), a.margin), "",
          "| 状态 | 条数 |", "|---|---|"]
    for k in ("正常", "漏配", "偏少", "超出"):
        md.append("| %s | %d |" % (k, cnt.get(k, 0)))
    md.append("| 字幕外有声音 | %d |" % len(extra))
    md += ["", "## 需要处理的字幕条", ""]
    todo = [r for r in rows if r[6] != "正常"]
    if todo:
        for r in todo:
            md.append("- 第 %s 条（%s 到 %s 秒）%s，覆盖率 %s：%s" % (r[0], r[1], r[2], r[6], r[3], r[7]))
    else:
        md.append("- 没有。")
    md += ["", "## 字幕外有声音", ""]
    md += ["- %s 到 %s 秒（%s 秒）" % tuple(e) for e in extra] or ["- 没有。"]
    md += ["", "说明：只测量声音有没有、在哪里，不判断译文和表演，不改音频，不改字幕。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    for r in rows:
        print("第%s条 %s-%s秒 覆盖率%s 起声延迟%s秒 超出%s秒 %s" % (r[0], r[1], r[2], r[3], r[4] or "-", r[5], r[6]))
    for e in extra:
        print("字幕外有声音：%s-%s秒（%s秒）" % tuple(e))
    bad = len([r for r in rows if r[6] != "正常"]) + len(extra)
    print("共 %d 条字幕：%s；字幕外有声音 %d 段" % (len(rows), "、".join("%s %d" % (k, v) for k, v in cnt.items()), len(extra)))
    print("输出：%s/coverage.csv、extra_voice.csv、report.md" % a.output)
    return 1 if (a.strict and bad) else 0


def read_csv(path):
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            return list(csv.reader(f))[1:]
    except OSError:
        raise K.KitError("找不到：%s" % path)


def cmd_verify(a):
    cues = parse_srt(a.srt)
    x, rate = read_float(a.wav)
    rows, extra = analyse(cues, voiced_spans(x, rate, a.threshold), a.min_cover, a.margin)
    old = read_csv(os.path.join(a.output, "coverage.csv"))
    old_x = read_csv(os.path.join(a.output, "extra_voice.csv"))
    ok = [list(map(str, r)) for r in rows] == old and extra == old_x
    print("字幕 %d 条，报告 %d 行；字幕外有声音 %d 段，报告 %d 段" % (len(rows), len(old), len(extra), len(old_x)))
    print("核对通过：重新测量的结果与报告一致" if ok else "核对失败：重新测量的结果与报告不一致（阈值或文件不同？）")
    return 0 if ok else 1


def speechlike(seconds, rate=24000, seed=1):
    out = []
    for i in range(int(seconds * rate)):
        t = i / float(rate)
        syl = max(0.0, math.sin(2 * math.pi * 3.2 * t + seed)) ** 0.5
        s = sum(math.sin(2 * math.pi * 140 * k * t + k) / k for k in (1, 2, 3, 4, 5)) / 2.3
        out.append(0.3 * syl * s)
    return out


DEMO_CUES = [(0.5, 3.0, "大家好，欢迎收看今天的节目。"), (3.4, 6.4, "先看第一个问题，配音为什么会漏句。"), (6.8, 9.0, "这一句在配音轨里是空的。"),
             (9.4, 12.4, "第四句配得很完整，语速也合适。"), (12.8, 16.0, "第五句只配了前半截，后面没有声音了。"), (16.4, 18.4, "好，今天就到这里，再见。")]
# (start, end) of the voiced stretches placed in the sample dub track: line 3 missing, line 5 half, line 2 runs on, one stray stretch
DEMO_VOICE = [(0.6, 2.9), (3.5, 7.0), (9.5, 12.3), (13.0, 14.4), (14.8, 15.2), (16.5, 18.3)]
DEMO_STRAY = (19.2, 19.8)


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    rate = 24000
    total = 20.2
    x = [0.0] * int(total * rate)
    for k, (s, e) in enumerate(DEMO_VOICE + [DEMO_STRAY]):
        seg = speechlike(e - s, rate, seed=k + 1)
        i0 = int(s * rate)
        for j, v in enumerate(seg):
            x[i0 + j] = v
    K.write_wav(os.path.join(a.output, "dub.wav"), array.array("h", [int(round(max(-1, min(1, v)) * 32767)) for v in x]), rate)
    with open(os.path.join(a.output, "cues.srt"), "w", encoding="utf-8", newline="\n") as f:
        for i, (s, e, t) in enumerate(DEMO_CUES):
            f.write("%d\n%s --> %s\n%s\n\n" % (i + 1, K.ts(s), K.ts(e), t))
    print("wrote %s（cues.srt 6 条字幕，dub.wav 合成示例配音轨：第3条没有声音，第5条只配了一部分，第2条的声音拖过了结尾，字幕外另有一段声音）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile, io, contextlib
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/cues.srt", wav=d + "/dub.wav", output=d + "/o", threshold=-45.0, min_cover=0.6, margin=0.3, strict=False)
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_check(ns)
    rows = read_csv(d + "/o/coverage.csv")
    st = [r[6] for r in rows]
    assert st == ["正常", "超出", "漏配", "正常", "偏少", "正常"], st
    assert len(read_csv(d + "/o/extra_voice.csv")) == 1
    assert [t for _, _, t in parse_srt(d + "/cues.srt")][0].startswith("大家好")
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_gap.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="gap_demo"); d.set_defaults(fn=cmd_demo)
    for name, fn in (("check", cmd_check), ("verify", cmd_verify)):
        c = s.add_parser(name); c.add_argument("srt"); c.add_argument("wav")
        if name == "check":
            c.add_argument("-o", "--output", default="gap_out"); c.add_argument("--strict", action="store_true")
        else:
            c.add_argument("output")
        c.add_argument("--threshold", type=float, default=-45.0); c.add_argument("--min-cover", type=float, default=0.6)
        c.add_argument("--margin", type=float, default=0.3); c.set_defaults(fn=fn)
    a = p.parse_args()
    if hasattr(a, "threshold") and not -80 <= a.threshold <= -10:
        raise K.KitError("--threshold 请写在 -80 到 -10 之间（单位 dBFS），例如 -45。")
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
