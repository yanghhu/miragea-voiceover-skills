#!/usr/bin/env python3
"""Dub speaking-rate check (配音语速检查): compare a finished dubbing track (one WAV) with the subtitle timeline (one SRT), measure how
fast each subtitle line is spoken (units per voiced second), and list the lines that are much faster or slower than the rest of the track,
with the --speed value to try when regenerating that line. Nothing is changed; the result is a report.

  python3 scripts/voice_speed.py selftest
  python3 scripts/voice_speed.py demo -o DIR                      # a 6-line sample SRT and a matching synthetic dub track, no key, no network
  python3 scripts/voice_speed.py check FILE.srt DUB.wav -o OUT [--fast 1.25] [--slow 0.8] [--base-speed 1.0] [--strict]
  python3 scripts/voice_speed.py verify FILE.srt DUB.wav OUT [--fast 1.25] [--slow 0.8] [--base-speed 1.0]

Units of a line = Chinese characters + English words + digit groups (punctuation and spaces are ignored). Voiced time = the part of the
line's window (the cue widened by --margin, never into the neighbouring line) where the 10 ms RMS is above --threshold dBFS, with stretches
closer than 0.25 s joined. Rate = units / voiced seconds. The track median is the reference: ratio = rate / median; ratio above --fast is
快, below --slow is 慢, otherwise 正常. Lines with fewer than --min-units units or under 0.5 voiced seconds are 跳过. Suggested speed =
--base-speed * median / rate (the value you gave when you generated the track, 1.0 if you did not set one), kept within 0.25 to 4, only shown
for lines that are off. check writes OUT/speeds.csv and OUT/report.md; verify recomputes and compares. It only measures: it does not judge
the voice, the translation or the acting, and does not touch the audio or the SRT. Mono mix of any PCM WAV. Exit 0 unless --strict is given
and a line is off. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, math, os, re, sys, wave, array

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
FRAME = 0.01
JOIN = 0.25
HEAD = ["序号", "字幕开始秒", "字幕结束秒", "字数", "有声秒", "语速字每秒", "相对中位数", "状态", "建议speed", "字幕文字"]
TS = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")
UNIT = re.compile(r"[\u3400-\u9fff]|[A-Za-z]+(?:'[A-Za-z]+)?|\d+(?:[.,]\d+)*")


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


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def read_csv(path):
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            return list(csv.reader(f))[1:]
    except OSError:
        raise K.KitError("找不到：%s" % path)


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


def units(text):
    return len(UNIT.findall(text))


def analyse(cues, spans, fast, slow, min_units, base, margin):
    meas = []
    for i, (s, e, text) in enumerate(cues):
        lo = s - margin if i == 0 else max(s - margin, (cues[i - 1][1] + s) / 2.0)
        hi = e + margin if i + 1 == len(cues) else min(e + margin, (e + cues[i + 1][0]) / 2.0)
        voiced = sum(overlap(lo, hi, a, b) for a, b in spans)
        n = units(text)
        meas.append((n, voiced))
    rates = sorted(n / v for n, v in meas if n >= min_units and v >= 0.5)
    if not rates:
        raise K.KitError("没有可以测量的字幕条（字数不足或下面没有声音），请换文件或调低 --min-units。")
    mid = len(rates) // 2
    median = rates[mid] if len(rates) % 2 else (rates[mid - 1] + rates[mid]) / 2.0
    rows = []
    for i, ((s, e, text), (n, v)) in enumerate(zip(cues, meas)):
        if n < min_units or v < 0.5:
            rows.append([i + 1, "%.2f" % s, "%.2f" % e, n, "%.2f" % v, "", "", "跳过", "", text])
            continue
        r = n / v
        ratio = r / median
        st = "快" if ratio > fast else ("慢" if ratio < slow else "正常")
        sug = "" if st == "正常" else "%.2f" % max(0.25, min(4.0, base * median / r))
        rows.append([i + 1, "%.2f" % s, "%.2f" % e, n, "%.2f" % v, "%.2f" % r, "%.2f" % ratio, st, sug, text])
    return rows, median


def cmd_check(a):
    cues = parse_srt(a.srt)
    x, rate = read_float(a.wav)
    rows, median = analyse(cues, voiced_spans(x, rate, a.threshold), a.fast, a.slow, a.min_units, a.base_speed, a.margin)
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "speeds.csv"), HEAD, rows)
    cnt = {}
    for r in rows:
        cnt[r[7]] = cnt.get(r[7], 0) + 1
    md = ["# 配音语速检查报告", "",
          "字幕 %d 条，配音轨 %.2f 秒；全轨中位数语速 %.2f 字每秒；偏快线 %.2f 倍，偏慢线 %.2f 倍；基准 speed %g。" % (len(cues), len(x) / float(rate), median, a.fast, a.slow, a.base_speed), "",
          "| 状态 | 条数 |", "|---|---|"]
    for k in ("正常", "快", "慢", "跳过"):
        md.append("| %s | %d |" % (k, cnt.get(k, 0)))
    md += ["", "## 需要处理的字幕条", ""]
    todo = [r for r in rows if r[7] in ("快", "慢")]
    for r in todo:
        md.append("- 第 %s 条（%s 到 %s 秒）偏%s：%s 字每秒，是中位数的 %s 倍，重配可试 --speed %s：%s" % (r[0], r[1], r[2], r[7], r[5], r[6], r[8], r[9]))
    if not todo:
        md.append("- 没有。")
    md += ["", "说明：字数 = 汉字 + 英文单词 + 数字串；只测量速度，不判断音色、译文和表演，不改音频，不改字幕。建议 speed 只是起点，重配后要再测一遍。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    for r in rows:
        print("第%s条 %s-%s秒 %s字 有声%s秒 %s字每秒 相对%s %s%s" % (r[0], r[1], r[2], r[3], r[4], r[5] or "-", r[6] or "-", r[7], (" 建议speed " + r[8]) if r[8] else ""))
    print("共 %d 条字幕：%s；中位数语速 %.2f 字每秒" % (len(rows), "、".join("%s %d" % (k, v) for k, v in cnt.items()), median))
    print("输出：%s/speeds.csv、report.md" % a.output)
    return 1 if (a.strict and todo) else 0


def cmd_verify(a):
    cues = parse_srt(a.srt)
    x, rate = read_float(a.wav)
    rows, median = analyse(cues, voiced_spans(x, rate, a.threshold), a.fast, a.slow, a.min_units, a.base_speed, a.margin)
    old = read_csv(os.path.join(a.output, "speeds.csv"))
    ok = [list(map(str, r)) for r in rows] == old
    print("字幕 %d 条，报告 %d 行；中位数语速 %.2f 字每秒" % (len(rows), len(old), median))
    print("核对通过：重新测量的结果与报告一致" if ok else "核对失败：重新测量的结果与报告不一致（阈值或文件不同？）")
    return 0 if ok else 1


DEMO_CUES = [(0.5, 3.0, "大家好，欢迎收看今天的节目。"), (3.4, 6.0, "先看第一个问题，配音语速。"), (6.4, 8.8, "这一句字数很多但是配得非常快所以听起来很急促不容易听清。"),
             (9.2, 14.0, "这一句很短，配得很慢。"), (14.4, 17.0, "第五句速度正常，节奏合适。"), (17.4, 19.8, "好，今天就到这里，再见。")]


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    rate = 24000
    x = [0.0] * int(20.4 * rate)
    for k, (s, e, _) in enumerate(DEMO_CUES):
        seg = speechlike(e - s - 0.2, rate, seed=k + 1)
        i0 = int((s + 0.1) * rate)
        for j, v in enumerate(seg):
            x[i0 + j] = v
    K.write_wav(os.path.join(a.output, "dub.wav"), array.array("h", [int(round(max(-1, min(1, v)) * 32767)) for v in x]), rate)
    with open(os.path.join(a.output, "cues.srt"), "w", encoding="utf-8", newline="\n") as f:
        for i, (s, e, t) in enumerate(DEMO_CUES):
            f.write("%d\n%s --> %s\n%s\n\n" % (i + 1, K.ts(s), K.ts(e), t))
    print("wrote %s（cues.srt 6 条字幕，dub.wav 合成示例配音轨：第3条字数多、声音短，偏快；第4条字数少、声音长，偏慢）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile, io, contextlib
    d = tempfile.mkdtemp()
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/cues.srt", wav=d + "/dub.wav", output=d + "/o", threshold=-45.0, fast=1.25, slow=0.8, min_units=4, base_speed=1.0, margin=0.3, strict=False)
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_check(ns)
    st = [r[7] for r in read_csv(d + "/o/speeds.csv")]
    assert st == ["正常", "正常", "快", "慢", "正常", "正常"], st
    assert units("Hello world 2026年12月") == 6
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_speed.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="speed_demo"); d.set_defaults(fn=cmd_demo)
    for name, fn in (("check", cmd_check), ("verify", cmd_verify)):
        c = s.add_parser(name); c.add_argument("srt"); c.add_argument("wav")
        if name == "check":
            c.add_argument("-o", "--output", default="speed_out"); c.add_argument("--strict", action="store_true")
        else:
            c.add_argument("output")
        c.add_argument("--threshold", type=float, default=-45.0); c.add_argument("--fast", type=float, default=1.25)
        c.add_argument("--slow", type=float, default=0.8); c.add_argument("--min-units", type=int, default=4)
        c.add_argument("--base-speed", type=float, default=1.0); c.add_argument("--margin", type=float, default=0.3); c.set_defaults(fn=fn)
    a = p.parse_args()
    if hasattr(a, "threshold") and not -80 <= a.threshold <= -10:
        raise K.KitError("--threshold 请写在 -80 到 -10 之间（单位 dBFS），例如 -45。")
    if hasattr(a, "fast") and not (a.slow < 1.0 < a.fast and 0.25 <= a.base_speed <= 4):
        raise K.KitError("--slow 要小于 1、--fast 要大于 1，--base-speed 写在 0.25 到 4 之间。")
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
