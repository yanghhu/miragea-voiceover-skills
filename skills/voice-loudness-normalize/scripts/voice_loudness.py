#!/usr/bin/env python3
"""Voiceover loudness (配音响度统一): measure integrated loudness (LUFS, ITU-R BS.1770 with gating) of voiced WAV files and
bring a batch to one target, so every clip sounds equally loud.

  python3 scripts/voice_loudness.py selftest
  python3 scripts/voice_loudness.py demo -o DIR                       # writes three synthetic speech-like WAV files, no key, no network
  python3 scripts/voice_loudness.py measure PATH [PATH ...] [-o OUT]  # LUFS, peak, loudness range of every file, writes loudness_report.csv
  python3 scripts/voice_loudness.py normalize PATH [PATH ...] -o OUT [--target -16] [--peak -1.5] [--tolerance 1]
  python3 scripts/voice_loudness.py verify PATH [PATH ...] [--target -16] [--tolerance 1]

PATH is a WAV file or a folder (its *.wav files, sorted). Files are read with the standard library (PCM 8/16/24/32-bit,
any channel count is down-mixed to mono for measuring). Loudness follows ITU-R BS.1770: K-weighting, 400 ms blocks with 75 %
overlap, absolute gate at -70 LUFS and relative gate 10 LU below the gated mean. normalize applies one constant gain per file
(no compressor, no limiter): when the gain would push the sample peak above --peak the gain is reduced and the file is reported
as peak-limited with the loudness it really reached. Output is mono 16-bit WAV at the input rate. Measured values are for
comparing clips with each other; they are not a certified meter reading, and the target is your choice (the script does not
claim any platform's value). It never changes timing, content or voice, and cannot repair clipping or noise.
Python 3.9+ standard library only. MIT licence (see LICENSE.txt).
"""
import argparse, array, csv, math, os, struct, sys, wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
HEAD = ["文件", "时长秒", "响度LUFS", "样本峰值dBFS", "响度范围LU", "目标LUFS", "增益dB", "结果响度LUFS", "状态"]


# ------------------------------------------------------------------ reading
def read_float(path):
    """-> (mono float samples in -1..1, rate). Down-mixes by averaging channels."""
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


# ------------------------------------------------------------------ BS.1770
def _shelf(rate):
    f0, g, q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    k = math.tan(math.pi * f0 / rate)
    vh = 10 ** (g / 20.0)
    vb = vh ** 0.4996667741545416
    a0 = 1.0 + k / q + k * k
    b = [(vh + vb * k / q + k * k) / a0, 2.0 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0]
    a = [1.0, 2.0 * (k * k - 1.0) / a0, (1.0 - k / q + k * k) / a0]
    return b, a


def _highpass(rate):
    f0, q = 38.13547087602444, 0.5003270373238773
    k = math.tan(math.pi * f0 / rate)
    a0 = 1.0 + k / q + k * k
    b = [1.0, -2.0, 1.0]
    a = [1.0, 2.0 * (k * k - 1.0) / a0, (1.0 - k / q + k * k) / a0]
    return b, a


def _biquad(x, b, a):
    y = [0.0] * len(x)
    x1 = x2 = y1 = y2 = 0.0
    b0, b1, b2 = b
    a1, a2 = a[1], a[2]
    for i, v in enumerate(x):
        o = b0 * v + b1 * x1 + b2 * x2 - a1 * y1 - a2 * y2
        y[i] = o
        x2, x1, y2, y1 = x1, v, y1, o
    return y


def kweight(x, rate):
    b, a = _shelf(rate)
    y = _biquad(x, b, a)
    b, a = _highpass(rate)
    return _biquad(y, b, a)


def _lufs(ms):
    return -120.0 if ms <= 0 else -0.691 + 10 * math.log10(ms)


def block_energies(z, rate, win=0.4, hop=0.1):
    n, step = int(round(win * rate)), int(round(hop * rate))
    if len(z) < n:
        return [sum(v * v for v in z) / max(1, len(z))] if z else []
    sq = [0.0]
    for v in z:
        sq.append(sq[-1] + v * v)
    return [(sq[i + n] - sq[i]) / n for i in range(0, len(z) - n + 1, step)]


def measure_samples(x, rate):
    """-> dict(lufs, peak_db, lra, dur). lufs is -120 when everything is below the absolute gate."""
    dur = len(x) / float(rate)
    pk = max((abs(v) for v in x), default=0.0)
    out = dict(dur=dur, peak=-120.0 if pk <= 0 else 20 * math.log10(pk), lufs=-120.0, lra=0.0)
    if not x:
        return out
    blocks = block_energies(kweight(x, rate), rate)
    loud = [(e, _lufs(e)) for e in blocks]
    g1 = [(e, l) for e, l in loud if l > -70.0]
    if not g1:
        return out
    rel = _lufs(sum(e for e, _ in g1) / len(g1)) - 10.0
    g2 = [(e, l) for e, l in g1 if l > rel]
    if not g2:
        return out
    out["lufs"] = _lufs(sum(e for e, _ in g2) / len(g2))
    # loudness range: 3 s short-term blocks, gated at -70 and 20 LU below their mean, 10th to 95th percentile
    z = kweight(x, rate) if len(x) >= 3 * rate else None
    if z:
        st = [_lufs(e) for e in block_energies(z, rate, win=3.0, hop=1.0)]
        st = [v for v in st if v > -70.0]
        if st:
            mean = _lufs(sum(10 ** ((v + 0.691) / 10.0) for v in st) / len(st))
            st = sorted(v for v in st if v > mean - 20.0)
            if len(st) >= 2:
                out["lra"] = st[int(0.95 * (len(st) - 1))] - st[int(0.10 * (len(st) - 1))]
    return out


# ------------------------------------------------------------------ commands
def collect(paths):
    files = []
    for p in paths:
        if os.path.isdir(p):
            files += [os.path.join(p, f) for f in sorted(os.listdir(p)) if f.lower().endswith(".wav")]
        elif os.path.isfile(p):
            files.append(p)
        else:
            raise K.KitError("找不到：%s" % p)
    if not files:
        raise K.KitError("没有找到 WAV 文件。")
    return files


def fmt(v):
    return "静音" if v <= -119 else "%.1f" % v


def cmd_measure(a):
    rows = []
    for f in collect(a.paths):
        x, rate = read_float(f)
        m = measure_samples(x, rate)
        rows.append([os.path.basename(f), "%.1f" % m["dur"], fmt(m["lufs"]), fmt(m["peak"]), "%.1f" % m["lra"] if m["lra"] else "-", "", "", "", "已测量"])
        print("%s：%s LUFS，峰值 %s dBFS，时长 %.1f 秒" % (os.path.basename(f), fmt(m["lufs"]), fmt(m["peak"]), m["dur"]))
    vals = [float(r[2]) for r in rows if r[2] != "静音"]
    if len(vals) > 1:
        print("最响与最轻相差 %.1f LU（相差越大，连起来听越忽大忽小）" % (max(vals) - min(vals)))
    if a.output:
        os.makedirs(a.output, exist_ok=True)
        write_report(os.path.join(a.output, "loudness_report.csv"), rows)
        print("报告：%s/loudness_report.csv" % a.output)
    return 0


def write_report(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEAD)
        w.writerows(rows)


def cmd_normalize(a):
    if not -50 <= a.target <= -5:
        raise K.KitError("--target 请写在 -50 到 -5 之间（单位 LUFS），例如 -16。")
    os.makedirs(a.output, exist_ok=True)
    rows, bad = [], 0
    for f in collect(a.paths):
        x, rate = read_float(f)
        m = measure_samples(x, rate)
        name = os.path.basename(f)
        if m["lufs"] <= -119:
            rows.append([name, "%.1f" % m["dur"], "静音", fmt(m["peak"]), "-", a.target, "", "", "整段太轻或静音，未处理"])
            print("%s：整段低于测量门限，未处理" % name)
            bad += 1
            continue
        gain = a.target - m["lufs"]
        limited = False
        peak_after = m["peak"] + gain
        if peak_after > a.peak:
            gain -= peak_after - a.peak
            limited = True
        lin = 10 ** (gain / 20.0)
        y = [max(-1.0, min(1.0, v * lin)) for v in x]
        out = os.path.join(a.output, os.path.splitext(name)[0] + ".norm.wav")
        K.write_wav(out, array.array("h", [int(round(v * 32767)) for v in y]), rate)
        back, r2 = read_float(out)
        m2 = measure_samples(back, r2)
        ok = abs(m2["lufs"] - a.target) <= a.tolerance
        state = "达标" if ok else ("受峰值上限限制，未到目标" if limited else "偏差超出容差")
        bad += 0 if ok else 1
        rows.append([name, "%.1f" % m["dur"], fmt(m["lufs"]), fmt(m["peak"]), "%.1f" % m["lra"] if m["lra"] else "-", a.target, "%+.1f" % gain, fmt(m2["lufs"]), state])
        print("%s：%s → %s LUFS（增益 %+.1f dB，峰值 %s dBFS）%s" % (name, fmt(m["lufs"]), fmt(m2["lufs"]), gain, fmt(m2["peak"]), "" if ok else "  [" + state + "]"))
    write_report(os.path.join(a.output, "loudness_report.csv"), rows)
    print("共 %d 个文件，%d 个达标；报告 %s/loudness_report.csv" % (len(rows), len(rows) - bad, a.output))
    return 0


def cmd_verify(a):
    bad = 0
    for f in collect(a.paths):
        x, rate = read_float(f)
        m = measure_samples(x, rate)
        ok = m["lufs"] > -119 and abs(m["lufs"] - a.target) <= a.tolerance
        bad += 0 if ok else 1
        print("%s：%s LUFS，%s（目标 %g ± %g）" % (os.path.basename(f), fmt(m["lufs"]), "达标" if ok else "不达标", a.target, a.tolerance))
    print("全部达标" if not bad else "有 %d 个文件不达标" % bad)
    return 0 if not bad else 1


def speechlike(seconds, level, rate=24000, seed=1):
    """synthetic voice-like test signal: a 140 Hz carrier with harmonics, syllable-rate amplitude bursts and pauses."""
    n = int(seconds * rate)
    out = array.array("h", bytes(2 * n))
    for i in range(n):
        t = i / float(rate)
        syl = max(0.0, math.sin(2 * math.pi * 3.2 * t + seed)) ** 0.7
        gate = 0.0 if (t % 2.5) > 1.9 else 1.0
        s = sum(math.sin(2 * math.pi * 140 * k * t + k) / k for k in (1, 2, 3, 4, 5)) / 2.3
        out[i] = int(32767 * level * syl * gate * s)
    return out


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    for name, level, sd in (("clip_quiet.wav", 0.05, 1), ("clip_normal.wav", 0.14, 2), ("clip_loud.wav", 0.42, 3)):
        K.write_wav(os.path.join(a.output, name), speechlike(6.0, level, seed=sd), 24000)
    print("wrote %s（clip_quiet.wav、clip_normal.wav、clip_loud.wav，合成示例音，各 6 秒，音量故意不同）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile
    rate = 48000
    tone = [0.1 * math.sin(2 * math.pi * 1000 * i / rate) for i in range(rate * 5)]
    m = measure_samples(tone, rate)
    # a 1 kHz sine at amplitude 0.1 has RMS 0.0707 = -23.01 dBFS; K-weighting adds about +0.7 dB at 1 kHz
    assert -23.5 < m["lufs"] < -21.8, m
    louder = [v * 2 for v in tone]
    assert abs(measure_samples(louder, rate)["lufs"] - m["lufs"] - 6.02) < 0.05
    assert measure_samples([0.0] * rate, rate)["lufs"] <= -119
    d = tempfile.mkdtemp()
    p = os.path.join(d, "t.wav")
    K.write_wav(p, array.array("h", [int(v * 32767) for v in tone]), rate)
    x, r = read_float(p)
    assert r == rate and abs(measure_samples(x, r)["lufs"] - m["lufs"]) < 0.05
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_loudness.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="loud_demo"); d.set_defaults(fn=cmd_demo)
    m = s.add_parser("measure"); m.add_argument("paths", nargs="+"); m.add_argument("-o", "--output"); m.set_defaults(fn=cmd_measure)
    n = s.add_parser("normalize"); n.add_argument("paths", nargs="+"); n.add_argument("-o", "--output", default="loud_out")
    n.add_argument("--target", type=float, default=-16.0); n.add_argument("--peak", type=float, default=-1.5)
    n.add_argument("--tolerance", type=float, default=1.0); n.set_defaults(fn=cmd_normalize)
    v = s.add_parser("verify"); v.add_argument("paths", nargs="+"); v.add_argument("--target", type=float, default=-16.0)
    v.add_argument("--tolerance", type=float, default=1.0); v.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
