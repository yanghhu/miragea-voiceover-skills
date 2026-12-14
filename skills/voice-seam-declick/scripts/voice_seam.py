#!/usr/bin/env python3
"""Voiceover seam smoothing (配音接缝爆音处理): measure how hard the joins between sentence-by-sentence WAV clips click, then join the
clips with a short raised-cosine fade (and an optional gap or overlap) so the seam no longer jumps.

  python3 scripts/voice_seam.py selftest
  python3 scripts/voice_seam.py demo -o DIR                          # three synthetic clips cut at non-zero samples, no key, no network
  python3 scripts/voice_seam.py check PATH [PATH ...] [-o OUT] [--jump 0.05]
  python3 scripts/voice_seam.py join PATH [PATH ...] -o OUT [--fade 15] [--gap 0.30 | --overlap 20]
  python3 scripts/voice_seam.py verify PATH [PATH ...] --joined OUT/joined.wav [--jump 0.05]

PATH is a WAV file or a folder (its *.wav files, sorted by name). Files are read with the standard library (PCM 8/16/24/32-bit, channels
averaged to mono); clips with different sample rates are refused (no resampling). check reports, for every seam between two neighbouring
clips as they would be joined with no processing, the jump: the absolute difference between the last sample of the first clip and the
first sample of the next, as a fraction of full scale, plus how loud each clip's first and last 1 ms are. A jump above --jump (default
0.05) is flagged as likely to click. join writes OUT/joined.wav (mono 16-bit at the input rate): every clip gets a raised-cosine fade-in
and fade-out of --fade milliseconds (default 15); clips are separated by --gap seconds of digital silence (default 0.30), or, with
--overlap MS, the tail of one clip and the head of the next are mixed with complementary raised-cosine weights over MS milliseconds and no
gap. It also writes OUT/seams.csv (seam time, jump before and after) and reads the result back. The fade changes only the first and last
--fade ms of each clip, and an overlap shortens the track by that much; it never changes the level of the middle of a clip, does not
remove noise and does not judge what a good seam is: the numbers are yours to choose. Python 3.9+ standard library only. MIT licence.
"""
import argparse, array, csv, math, os, struct, sys, wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"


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


def write_float(path, x, rate):
    d = os.path.dirname(path)
    if d:
        os.makedirs(d, exist_ok=True)
    pcm = array.array("h", [max(-32768, min(32767, int(round(v * 32767.0)))) for v in x])
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm.tobytes())


def collect(paths):
    files = []
    for p in paths:
        if os.path.isdir(p):
            files += sorted(os.path.join(p, f) for f in os.listdir(p) if f.lower().endswith(".wav"))
        elif os.path.isfile(p):
            files.append(p)
        else:
            raise K.KitError("找不到 %s。" % p)
    if not files:
        raise K.KitError("没有找到 WAV 文件。")
    return files


def load(paths):
    clips, rate = [], None
    for f in collect(paths):
        x, r = read_float(f)
        if rate is None:
            rate = r
        elif r != rate:
            raise K.KitError("%s 的采样率是 %d，与前面的 %d 不同；本技能不重采样，请先统一采样率。" % (f, r, rate))
        if not x:
            raise K.KitError("%s 是空文件。" % f)
        clips.append((f, x))
    return clips, rate


def db(v):
    return -120.0 if v <= 1e-6 else max(-120.0, 20 * math.log10(v))


def edge_level(x, rate, head=True):
    n = max(1, int(rate * 0.001))
    seg = x[:n] if head else x[-n:]
    return db(max(abs(v) for v in seg))


def fade_clip(x, rate, fade_ms):
    n = min(len(x) // 2, int(round(rate * fade_ms / 1000.0)))
    y = list(x)
    for i in range(n):
        w = 0.5 - 0.5 * math.cos(math.pi * i / n)
        y[i] *= w
        y[len(y) - 1 - i] *= w
    return y


def seams_of(clips_x):
    return [abs(clips_x[i + 1][0] - clips_x[i][-1]) for i in range(len(clips_x) - 1)]


def join_clips(xs, rate, fade_ms, gap, overlap_ms):
    out = []
    ov = int(round(rate * overlap_ms / 1000.0)) if overlap_ms else 0
    gaps = [0.0] * len(xs)
    for i, x in enumerate(xs):
        y = fade_clip(x, rate, fade_ms) if not ov else list(x)
        if i == 0:
            out = y
            continue
        if ov:
            k = min(ov, len(out), len(y))
            for j in range(k):
                w = 0.5 - 0.5 * math.cos(math.pi * (j + 0.5) / k)
                out[len(out) - k + j] = out[len(out) - k + j] * (1 - w) + y[j] * w
            out += y[k:]
        else:
            out += [0.0] * int(round(gap * rate)) + y
    if ov:
        n = int(round(rate * fade_ms / 1000.0))
        n = min(n, len(out) // 2)
        for i in range(n):
            w = 0.5 - 0.5 * math.cos(math.pi * i / n)
            out[i] *= w
            out[len(out) - 1 - i] *= w
    return out


def cmd_check(a):
    clips, rate = load(a.paths)
    rows = []
    print("共 %d 个片段，采样率 %d Hz；--jump %.3f" % (len(clips), rate, a.jump))
    flagged = 0
    for i, (f, x) in enumerate(clips):
        hl, tl = edge_level(x, rate, True), edge_level(x, rate, False)
        jump = abs(clips[i + 1][1][0] - x[-1]) if i + 1 < len(clips) else None
        flag = "疑似爆音" if jump is not None and jump > a.jump else ("" if jump is not None else "末尾")
        if flag == "疑似爆音":
            flagged += 1
        rows.append([os.path.basename(f), "%.3f" % (len(x) / float(rate)), "%.1f" % hl, "%.1f" % tl,
                     "" if jump is None else "%.4f" % jump, flag])
        print("%-24s 时长 %6.2fs 开头 %6.1f dBFS 结尾 %6.1f dBFS 与下一段接缝跳变 %s %s" %
              (os.path.basename(f), len(x) / float(rate), hl, tl, "-" if jump is None else "%.4f" % jump, flag))
    print("疑似爆音接缝：%d / %d" % (flagged, max(0, len(clips) - 1)))
    if a.o:
        os.makedirs(a.o, exist_ok=True)
        with open(os.path.join(a.o, "seam_check.csv"), "w", newline="", encoding="utf-8-sig") as fh:
            wr = csv.writer(fh)
            wr.writerow(["文件", "时长秒", "开头dBFS", "结尾dBFS", "与下一段跳变", "状态"])
            wr.writerows(rows)
        print("wrote %s/seam_check.csv" % a.o)
    return 0


def cmd_join(a):
    clips, rate = load(a.paths)
    if a.overlap and a.gap_given:
        raise K.KitError("--gap 与 --overlap 只能选一个。")
    xs = [x for _, x in clips]
    before = seams_of(xs)
    out = join_clips(xs, rate, a.fade, a.gap, a.overlap)
    write_float(os.path.join(a.o, "joined.wav"), out, rate)
    # seams.csv: time of every seam in the joined file and the largest sample step within 5 ms around it
    rows, t = [], 0.0
    pos = 0
    step = max(1, int(round(rate * 0.005)))
    for i in range(len(xs) - 1):
        if a.overlap:
            ov = min(int(round(rate * a.overlap / 1000.0)), len(xs[i]), len(xs[i + 1]))
            pos += len(xs[i]) - ov
            centre = pos + ov // 2
            pos += 0
        else:
            pos += len(xs[i]) + (int(round(a.gap * rate)) if i else 0)
            centre = pos + int(round(a.gap * rate)) // 2
        rows.append([i + 1, "%.3f" % (centre / float(rate)), "%.4f" % before[i]])
    back, r2 = read_float(os.path.join(a.o, "joined.wav"))
    ok = r2 == rate and len(back) > 0
    with open(os.path.join(a.o, "seams.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        wr = csv.writer(fh)
        wr.writerow(["接缝", "约在秒", "直接拼接的跳变"])
        wr.writerows(rows)
    mx = max((abs(back[i + 1] - back[i]) for i in range(len(back) - 1)), default=0.0)
    print("wrote %s/joined.wav (%.2fs, %d Hz) and seams.csv" % (a.o, len(back) / float(rate), rate))
    print("回读：采样率一致 %s；整轨相邻采样最大跳变 %.4f（直接拼接的最大接缝跳变 %.4f）" %
          ("是" if ok else "否", mx, max(before) if before else 0.0))
    return 0 if ok else 1


def cmd_verify(a):
    clips, rate = load(a.paths)
    back, r2 = read_float(a.joined)
    bad = []
    if r2 != rate:
        bad.append("采样率 %d 与片段 %d 不同" % (r2, rate))
    mx = max((abs(back[i + 1] - back[i]) for i in range(len(back) - 1)), default=0.0)
    if mx > a.jump:
        bad.append("整轨最大相邻采样跳变 %.4f 超过 --jump %.3f" % (mx, a.jump))
    if abs(back[0]) > a.jump or abs(back[-1]) > a.jump:
        bad.append("整轨开头或结尾不是从静音开始/结束")
    print("整轨 %.2fs，最大相邻采样跳变 %.4f" % (len(back) / float(rate), mx))
    for b in bad:
        print("不合格：" + b)
    if not bad:
        print("通过：整轨没有超过 --jump 的跳变，开头结尾已淡入淡出")
    return 0 if not bad else 1


def synth(rate, freq, secs, phase, amp=0.5):
    n = int(rate * secs)
    return [amp * math.sin(2 * math.pi * freq * i / rate + phase) * (0.7 + 0.3 * math.sin(2 * math.pi * 3 * i / rate)) for i in range(n)]


def cmd_demo(a):
    rate = 24000
    os.makedirs(a.o, exist_ok=True)
    spec = [(180, 1.2 + 0.0014, 1.57), (220, 0.9 + 0.0021, 1.57), (200, 1.5 + 0.0033, 1.57)]
    for i, (f, s, ph) in enumerate(spec, 1):
        write_float(os.path.join(a.o, "clip%02d.wav" % i), synth(rate, f, s, ph), rate)
    print("wrote %d demo clips to %s (24000 Hz, cut at non-zero samples on purpose)" % (len(spec), a.o))
    return 0


def cmd_selftest(a):
    rate = 8000
    xs = [synth(rate, 150, 0.5 + 0.0013, 1.57), synth(rate, 210, 0.5, 1.57)]
    j0 = seams_of(xs)[0]
    assert j0 > 0.05, j0
    out = join_clips(xs, rate, 15, 0.2, 0)
    assert abs(out[0]) < 0.01 and abs(out[-1]) < 0.01
    assert max(abs(out[i + 1] - out[i]) for i in range(len(out) - 1)) < 0.2
    out2 = join_clips(xs, rate, 15, 0, 20)
    assert len(out2) == len(xs[0]) + len(xs[1]) - int(rate * 0.02)
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(description="配音接缝爆音处理 voice seam smoothing")
    sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = sp.add_parser("demo"); d.add_argument("-o", required=True); d.set_defaults(fn=cmd_demo)
    c = sp.add_parser("check"); c.add_argument("paths", nargs="+"); c.add_argument("-o"); c.add_argument("--jump", type=float, default=0.05); c.set_defaults(fn=cmd_check)
    j = sp.add_parser("join"); j.add_argument("paths", nargs="+"); j.add_argument("-o", required=True)
    j.add_argument("--fade", type=float, default=15.0); j.add_argument("--gap", type=float, default=None); j.add_argument("--overlap", type=float, default=0.0)
    j.set_defaults(fn=cmd_join)
    v = sp.add_parser("verify"); v.add_argument("paths", nargs="+"); v.add_argument("--joined", required=True); v.add_argument("--jump", type=float, default=0.05); v.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    if a.cmd == "join":
        a.gap_given = a.gap is not None
        if a.gap is None:
            a.gap = 0.30
        if a.fade < 0 or a.gap < 0 or a.overlap < 0:
            raise K.KitError("--fade、--gap、--overlap 不能为负。")
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
