#!/usr/bin/env python3
"""Voiceover pause tuning (配音停顿统一): measure the silence at the start and end of every voiced WAV clip and the longest
pause inside it, trim the clips to one fixed lead and tail, and join them with one fixed gap, so a batch of sentence-by-sentence
clips sounds evenly paced instead of lurching between long and short silences.

  python3 scripts/voice_pause.py selftest
  python3 scripts/voice_pause.py demo -o DIR                       # four synthetic clips with uneven silences, no key, no network
  python3 scripts/voice_pause.py measure PATH [PATH ...] [-o OUT]  # lead / tail / longest inner pause, writes pause_report.csv
  python3 scripts/voice_pause.py tune PATH [PATH ...] -o OUT [--lead 0.05] [--tail 0.10] [--gap 0.35] [--threshold -45]
  python3 scripts/voice_pause.py verify PATH [PATH ...] [--lead-max 0.15] [--tail-max 0.20]

PATH is a WAV file or a folder (its *.wav files, sorted by name). Files are read with the standard library (PCM 8/16/24/32-bit,
channels are averaged to mono). A 10 ms frame counts as silence when its RMS is below --threshold dBFS (default -45). tune cuts
each clip so exactly --lead seconds of quiet remain before the first voiced frame and --tail seconds after the last one (it only
removes silence, it never adds any inside a clip and never touches the voiced part), writes the trimmed clips to OUT/trimmed/
and joins them in file order with --gap seconds of digital silence into OUT/joined.wav, plus OUT/timeline.csv (start and end of
every clip in the joined file) and pause_report.csv. Everything written is read back and the lead, tail and total length are
checked. Output is mono 16-bit WAV at the input rate; clips of different sample rates are refused (no resampling). Pauses inside
a sentence are only reported, never shortened. The script does not judge what a good pause is: the numbers are yours to choose.
Python 3.9+ standard library only. MIT licence (see LICENSE.txt).
"""
import argparse, array, csv, math, os, sys, wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
FRAME = 0.01
HEAD = ["文件", "时长秒", "开头静音秒", "结尾静音秒", "句中最长停顿秒", "处理后开头秒", "处理后结尾秒", "状态"]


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


def voiced_flags(x, rate, threshold_db):
    """-> list of booleans, one per 10 ms frame: True when the frame is louder than the threshold."""
    n = max(1, int(round(FRAME * rate)))
    lim = 10 ** (threshold_db / 20.0)
    flags = []
    for i in range(0, len(x), n):
        seg = x[i:i + n]
        rms = math.sqrt(sum(v * v for v in seg) / len(seg))
        flags.append(rms >= lim)
    return flags, n


def analyse(x, rate, threshold_db):
    """-> dict(dur, first, last, lead, tail, inner) in seconds; first/last are None when nothing is voiced."""
    dur = len(x) / float(rate)
    flags, n = voiced_flags(x, rate, threshold_db)
    idx = [i for i, f in enumerate(flags) if f]
    if not idx:
        return dict(dur=dur, first=None, last=None, lead=dur, tail=dur, inner=0.0)
    first, last = idx[0], idx[-1]
    inner, run = 0, 0
    for f in flags[first:last + 1]:
        run = 0 if f else run + 1
        inner = max(inner, run)
    return dict(dur=dur, first=first * n / float(rate), last=min(len(x), (last + 1) * n) / float(rate),
                lead=first * n / float(rate), tail=dur - min(len(x), (last + 1) * n) / float(rate), inner=inner * n / float(rate))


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


def write_report(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEAD)
        w.writerows(rows)


def cmd_measure(a):
    rows = []
    for f in collect(a.paths):
        x, rate = read_float(f)
        m = analyse(x, rate, a.threshold)
        name = os.path.basename(f)
        if m["first"] is None:
            rows.append([name, "%.2f" % m["dur"], "", "", "", "", "", "整段低于阈值，当作静音"])
            print("%s：整段低于 %g dBFS，当作静音" % (name, a.threshold))
            continue
        rows.append([name, "%.2f" % m["dur"], "%.2f" % m["lead"], "%.2f" % m["tail"], "%.2f" % m["inner"], "", "", "已测量"])
        print("%s：开头静音 %.2f 秒，结尾静音 %.2f 秒，句中最长停顿 %.2f 秒（共 %.2f 秒）" % (name, m["lead"], m["tail"], m["inner"], m["dur"]))
    leads = [float(r[2]) for r in rows if r[2] != ""]
    tails = [float(r[3]) for r in rows if r[3] != ""]
    if len(leads) > 1:
        print("相邻两句之间的停顿 = 前一句结尾静音 + 后一句开头静音，现在最短约 %.2f 秒，最长约 %.2f 秒" % (
            min(tails[i] + leads[i + 1] for i in range(len(leads) - 1)), max(tails[i] + leads[i + 1] for i in range(len(leads) - 1))))
    if a.output:
        os.makedirs(a.output, exist_ok=True)
        write_report(os.path.join(a.output, "pause_report.csv"), rows)
        print("报告：%s/pause_report.csv" % a.output)
    return 0


def to_i16(x):
    return array.array("h", [int(round(max(-1.0, min(1.0, v)) * 32767)) for v in x])


def cmd_tune(a):
    for nm, v in (("--lead", a.lead), ("--tail", a.tail), ("--gap", a.gap)):
        if not 0 <= v <= 5:
            raise K.KitError("%s 请写在 0 到 5 秒之间。" % nm)
    if not -80 <= a.threshold <= -10:
        raise K.KitError("--threshold 请写在 -80 到 -10 之间（单位 dBFS），例如 -45。")
    files = collect(a.paths)
    out_dir = os.path.join(a.output, "trimmed")
    os.makedirs(out_dir, exist_ok=True)
    rows, clips, rate0, skipped = [], [], None, 0
    for f in files:
        x, rate = read_float(f)
        if rate0 is None:
            rate0 = rate
        if rate != rate0:
            raise K.KitError("%s 的采样率是 %d，和第一个文件的 %d 不同；本脚本不重采样，请先统一采样率。" % (os.path.basename(f), rate, rate0))
        m = analyse(x, rate, a.threshold)
        name = os.path.basename(f)
        if m["first"] is None:
            rows.append([name, "%.2f" % m["dur"], "", "", "", "", "", "整段低于阈值，已跳过"])
            print("%s：整段低于 %g dBFS，已跳过" % (name, a.threshold))
            skipped += 1
            continue
        start = max(0, int(round((m["first"] - a.lead) * rate)))
        end = min(len(x), int(round((m["last"] + a.tail) * rate)))
        seg = x[start:end]
        # when the clip had less quiet than requested, pad with digital silence so every clip ends up with exactly lead/tail
        pre = int(round(a.lead * rate)) - int(round((m["first"] * rate))) + start if start == 0 else 0
        post = int(round((m["last"] + a.tail) * rate)) - len(x) if end == len(x) else 0
        seg = [0.0] * max(0, pre) + seg + [0.0] * max(0, post)
        path = os.path.join(out_dir, os.path.splitext(name)[0] + ".trim.wav")
        K.write_wav(path, to_i16(seg), rate)
        back, r2 = read_float(path)
        m2 = analyse(back, r2, a.threshold)
        ok = abs(m2["lead"] - a.lead) <= 0.011 and abs(m2["tail"] - a.tail) <= 0.011
        rows.append([name, "%.2f" % m["dur"], "%.2f" % m["lead"], "%.2f" % m["tail"], "%.2f" % m["inner"], "%.2f" % m2["lead"], "%.2f" % m2["tail"],
                     "已统一" if ok else "回读不符"])
        print("%s：开头 %.2f→%.2f 秒，结尾 %.2f→%.2f 秒，句中最长停顿 %.2f 秒（未改动）%s" % (
            name, m["lead"], m2["lead"], m["tail"], m2["tail"], m["inner"], "" if ok else "  [回读不符]"))
        if not ok:
            raise K.KitError("%s 回读核对没通过，已停止。" % name)
        clips.append((name, back))
    if not clips:
        raise K.KitError("没有可处理的有声片段。")
    gap = [0.0] * int(round(a.gap * rate0))
    joined, tl, t = [], [], 0.0
    for i, (name, seg) in enumerate(clips):
        if i:
            joined += gap
            t += a.gap
        tl.append([i + 1, name, "%.3f" % t, "%.3f" % (t + len(seg) / float(rate0))])
        joined += seg
        t += len(seg) / float(rate0)
    jp = os.path.join(a.output, "joined.wav")
    K.write_wav(jp, to_i16(joined), rate0)
    back, r3 = read_float(jp)
    expect = sum(len(s) for _, s in clips) + len(gap) * (len(clips) - 1)
    if abs(len(back) - expect) > 1:
        raise K.KitError("joined.wav 回读长度与预期不符，已停止。")
    with open(os.path.join(a.output, "timeline.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "文件", "开始秒", "结束秒"])
        w.writerows(tl)
    write_report(os.path.join(a.output, "pause_report.csv"), rows)
    print("共 %d 段，相邻两句停顿统一为 %.2f 秒（句尾 %.2f + 间隔 %.2f + 句首 %.2f）；总长 %.2f 秒" % (
        len(clips), a.tail + a.gap + a.lead, a.tail, a.gap, a.lead, len(back) / float(r3)))
    print("输出：%s/joined.wav、timeline.csv、pause_report.csv、trimmed/（%d 个文件）" % (a.output, len(clips)))
    if skipped:
        print("有 %d 个文件整段静音，没有放进 joined.wav" % skipped)
    return 0


def cmd_verify(a):
    bad = 0
    for f in collect(a.paths):
        x, rate = read_float(f)
        m = analyse(x, rate, a.threshold)
        name = os.path.basename(f)
        if m["first"] is None:
            print("%s：整段低于阈值，当作静音，不达标" % name)
            bad += 1
            continue
        ok = m["lead"] <= a.lead_max and m["tail"] <= a.tail_max
        bad += 0 if ok else 1
        print("%s：开头 %.2f 秒，结尾 %.2f 秒，%s（上限 %.2f / %.2f）" % (name, m["lead"], m["tail"], "达标" if ok else "不达标", a.lead_max, a.tail_max))
    print("全部达标" if not bad else "有 %d 个文件不达标" % bad)
    return 0 if not bad else 1


def speechlike(seconds, rate=24000, seed=1):
    n = int(seconds * rate)
    out = []
    for i in range(n):
        t = i / float(rate)
        syl = max(0.0, math.sin(2 * math.pi * 3.2 * t + seed)) ** 0.7
        s = sum(math.sin(2 * math.pi * 140 * k * t + k) / k for k in (1, 2, 3, 4, 5)) / 2.3
        out.append(0.3 * syl * s)
    return out


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    rate = 24000
    spec = [("line1.wav", 1.20, 2.5, 0.10), ("line2.wav", 0.05, 3.0, 1.40), ("line3.wav", 0.60, 2.0, 0.60), ("line4.wav", 0.15, 2.8, 0.90)]
    for name, lead, body, tail in spec:
        x = [0.0] * int(lead * rate) + speechlike(body, rate) + [0.0] * int(tail * rate)
        K.write_wav(os.path.join(a.output, name), to_i16(x), rate)
    print("wrote %s（line1.wav 到 line4.wav，合成示例音，开头和结尾的静音长短不一）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile
    rate = 24000
    body = speechlike(2.0, rate)
    x = [0.0] * int(0.8 * rate) + body + [0.0] * int(0.5 * rate)
    m = analyse(x, rate, -45)
    assert abs(m["lead"] - 0.8) < 0.06 and abs(m["tail"] - 0.5) < 0.06, m
    assert analyse([0.0] * rate, rate, -45)["first"] is None
    d = tempfile.mkdtemp()
    p = os.path.join(d, "a.wav")
    K.write_wav(p, to_i16(x), rate)
    ns = argparse.Namespace(paths=[p], output=os.path.join(d, "o"), lead=0.05, tail=0.1, gap=0.3, threshold=-45.0)
    import io, contextlib
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_tune(ns)
    back, r = read_float(os.path.join(d, "o", "joined.wav"))
    m2 = analyse(back, r, -45)
    assert abs(m2["lead"] - 0.05) < 0.02 and abs(m2["tail"] - 0.1) < 0.02, m2
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_pause.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="pause_demo"); d.set_defaults(fn=cmd_demo)
    m = s.add_parser("measure"); m.add_argument("paths", nargs="+"); m.add_argument("-o", "--output")
    m.add_argument("--threshold", type=float, default=-45.0); m.set_defaults(fn=cmd_measure)
    t = s.add_parser("tune"); t.add_argument("paths", nargs="+"); t.add_argument("-o", "--output", default="pause_out")
    t.add_argument("--lead", type=float, default=0.05); t.add_argument("--tail", type=float, default=0.10)
    t.add_argument("--gap", type=float, default=0.35); t.add_argument("--threshold", type=float, default=-45.0); t.set_defaults(fn=cmd_tune)
    v = s.add_parser("verify"); v.add_argument("paths", nargs="+"); v.add_argument("--lead-max", type=float, default=0.15)
    v.add_argument("--tail-max", type=float, default=0.20); v.add_argument("--threshold", type=float, default=-45.0); v.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
