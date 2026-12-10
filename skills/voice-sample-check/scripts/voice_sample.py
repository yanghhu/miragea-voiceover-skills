#!/usr/bin/env python3
"""Voice sample check (克隆录音体检): look at a recording BEFORE you turn it into a private role with create-actor.

  python3 scripts/voice_sample.py selftest
  python3 scripts/voice_sample.py demo -o DEMO_DIR
  python3 scripts/voice_sample.py check PATH [PATH ...] [-o OUT] [--min-sec 3] [--max-sec 60] [--max-mb N]
        [--min-snr 25] [--max-noise -50] [--clip-limit 3] [--strict]
  python3 scripts/voice_sample.py pick FILE -o OUT [--seconds 30]
  python3 scripts/voice_sample.py prepare FILE -o OUT [--target-rms -20] [--peak -1] [--keep 0.3]

PATH is a WAV file or a folder (its *.wav files). check measures each file locally (no network, no key): length, file size, sample
rate, channels, peak, speech level (RMS of the active frames, dBFS, not LUFS), clipped samples, background-noise floor (the quiet
frames) and the speech-to-noise gap, silence at the head and tail, the longest pause, and how much of the file is speech. It prints
ok / watch / redo for each file and writes sample_report.md and sample_report.csv. The length and size limits are your own: the
real limits of the service come from `miragea_audio.py capabilities` (actors.creation), pass them in with --min-sec/--max-sec/--max-mb.
pick cuts the cleanest continuous window of N seconds out of a long recording. prepare writes a mono copy with head/tail silence
trimmed and the speech level moved toward the target (never past the peak ceiling); it cannot remove noise, echo or clipping.
Nothing here judges whether a voice is yours or authorised, and nothing calls the service. Python 3.9+ standard library only. MIT licence.
"""
import argparse, array, csv, io, math, os, random, sys, tempfile, wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
FRAME = 0.02
ACTIVE_DB = -45.0       # frames above this count as sound
CLIP_LEVEL = 32700
HEAD = ["文件", "结论", "时长秒", "大小MB", "采样率Hz", "声道", "峰值dBFS", "语音电平dBFS", "底噪dBFS", "信噪差dB", "削波点数", "开头静音秒", "结尾静音秒", "最长停顿秒", "语音占比", "问题"]


def db(x):
    return -120.0 if x <= 0 else max(-120.0, 20 * math.log10(x / 32768.0))


def read_native(path):
    with open(path, "rb") as f:
        data = f.read()
    try:
        with wave.open(io.BytesIO(data)) as w:
            sr, ch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
    except (wave.Error, EOFError) as e:
        raise K.KitError("%s 不是标准库能读取的 PCM WAV（%s）。mp3、m4a 请先转成 WAV。" % (path, str(e) or "文件不完整"))
    return K.to_mono16(data, sr), sr, ch, sw * 8, len(data)


def levels_of(s, rate):
    fl = max(1, int(FRAME * rate))
    out = []
    for i in range(0, len(s), fl):
        seg = s[i:i + fl]
        out.append(db(math.sqrt(sum(v * v for v in seg) / len(seg))) if seg else -120.0)
    return out, fl


def analyse(s, rate):
    n = len(s)
    lv, fl = levels_of(s, rate)
    r = dict(dur=n / float(rate), peak=db(K.peak(s)), clip=sum(1 for v in s if abs(v) >= CLIP_LEVEL))
    active = [i for i, v in enumerate(lv) if v > ACTIVE_DB]
    if not active or not lv:
        r.update(rms=-120.0, noise=-120.0, snr=0.0, lead=r["dur"], tail=0.0, gap=0.0, ratio=0.0, first=0, last=0)
        return r
    first, last = active[0], active[-1]
    sq = cnt = 0
    for i in active:
        seg = s[i * fl:(i + 1) * fl]
        sq += sum(v * v for v in seg)
        cnt += len(seg)
    rms = db(math.sqrt(sq / cnt))
    # the noise floor is the mean level of the quietest fifth of all frames
    ordered = sorted(lv)
    quiet = ordered[:max(1, len(ordered) // 5)]
    noise = sum(quiet) / len(quiet)
    gap = run = 0
    for v in lv[first:last + 1]:
        run = run + 1 if v <= rms - 20 else 0
        gap = max(gap, run)
    r.update(rms=rms, noise=noise, snr=rms - noise, lead=first * FRAME, tail=max(0.0, r["dur"] - (last + 1) * FRAME),
             gap=gap * FRAME, ratio=len([v for v in lv if v > rms - 20]) / float(len(lv)), first=first * fl, last=min(n, (last + 1) * fl))
    return r


def judge(r, a):
    redo, watch = [], []
    if r["rms"] <= -100:
        return ["几乎无声"], []
    if r["dur"] < a.min_sec:
        redo.append("太短（%.1f 秒，下限 %.1f）" % (r["dur"], a.min_sec))
    if r["dur"] > a.max_sec:
        redo.append("太长（%.1f 秒，上限 %.1f，可用 pick 截取）" % (r["dur"], a.max_sec))
    if a.max_mb and r["mb"] > a.max_mb:
        redo.append("文件过大（%.1f MB，上限 %.1f）" % (r["mb"], a.max_mb))
    if r["clip"] >= a.clip_limit:
        redo.append("削波 %d 点（声音爆了，需重录）" % r["clip"])
    if r["snr"] < a.min_snr:
        (redo if r["snr"] < a.min_snr - 10 else watch).append("信噪差 %.0f dB 偏低（环境噪声大或说话轻）" % r["snr"])
    if r["noise"] > a.max_noise:
        watch.append("底噪 %.0f dBFS 偏高" % r["noise"])
    if r["rms"] < -32:
        watch.append("语音偏轻（%.0f dBFS）" % r["rms"])
    if r["rms"] > -10:
        watch.append("语音偏响（%.0f dBFS）" % r["rms"])
    if r["lead"] > 1.0 or r["tail"] > 1.5:
        watch.append("首尾静音偏长")
    if r["gap"] > 1.5:
        watch.append("中间停顿 %.1f 秒" % r["gap"])
    if r["ratio"] < 0.5:
        watch.append("语音占比只有 %d%%" % round(r["ratio"] * 100))
    if r["sr"] < 16000:
        watch.append("采样率 %d Hz 偏低" % r["sr"])
    return redo, watch


def list_wavs(paths):
    files = []
    for p in paths:
        if os.path.isdir(p):
            files += [os.path.join(p, f) for f in sorted(os.listdir(p)) if f.lower().endswith(".wav")]
        elif os.path.isfile(p):
            files.append(p)
        else:
            raise K.KitError("找不到 %s，请检查路径（可先运行 demo 生成示例音频）。" % p)
    if not files:
        raise K.KitError("没有找到 WAV 文件。本脚本读取标准 PCM WAV；mp3、m4a 请先转成 WAV。")
    return files


def cmd_check(a):
    files = list_wavs(a.path)
    rows = []
    for p in files:
        s, sr, ch, bits, size = read_native(p)
        r = analyse(s, sr)
        r.update(file=os.path.basename(p), sr=sr, ch=ch, bits=bits, mb=size / 1048576.0)
        r["redo"], r["watch"] = judge(r, a)
        r["verdict"] = "redo" if r["redo"] else ("watch" if r["watch"] else "ok")
        rows.append(r)
    out = a.output or "sample_out"
    os.makedirs(out, exist_ok=True)
    cn = {"ok": "可用", "watch": "注意", "redo": "建议重录"}
    with open(out + "/sample_report.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEAD)
        for r in rows:
            w.writerow([r["file"], cn[r["verdict"]], "%.2f" % r["dur"], "%.2f" % r["mb"], r["sr"], r["ch"], "%.1f" % r["peak"], "%.1f" % r["rms"],
                        "%.1f" % r["noise"], "%.1f" % r["snr"], r["clip"], "%.2f" % r["lead"], "%.2f" % r["tail"], "%.2f" % r["gap"],
                        "%d%%" % round(r["ratio"] * 100), " / ".join(r["redo"] + r["watch"])])
    md = ["# 克隆录音体检报告", "", "阈值是经验值，可用参数修改；服务端真实的时长和大小限制以 `capabilities` 的 `actors.creation` 为准。", "",
          "| " + " | ".join(HEAD) + " |", "|" + "---|" * len(HEAD)]
    for r in rows:
        md.append("| %s | %s | %.2f | %.2f | %d | %d | %.1f | %.1f | %.1f | %.1f | %d | %.2f | %.2f | %.2f | %d%% | %s |" % (
            r["file"], cn[r["verdict"]], r["dur"], r["mb"], r["sr"], r["ch"], r["peak"], r["rms"], r["noise"], r["snr"], r["clip"],
            r["lead"], r["tail"], r["gap"], round(r["ratio"] * 100), "；".join(r["redo"] + r["watch"]) or "未发现问题"))
    open(out + "/sample_report.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("checked %d files" % len(rows))
    for r in rows:
        print("%-18s %-5s %6.1fs level %6.1f noise %6.1f gap-to-noise %5.1f dB  %s" % (
            r["file"], r["verdict"], r["dur"], r["rms"], r["noise"], r["snr"], "；".join(r["redo"] + r["watch"]) or "ok"))
    bad = [r for r in rows if r["verdict"] == "redo"]
    print("redo %d, watch %d, ok %d; wrote %s/sample_report.csv, sample_report.md" % (
        len(bad), sum(1 for r in rows if r["verdict"] == "watch"), sum(1 for r in rows if r["verdict"] == "ok"), out))
    return 1 if (a.strict and bad) else 0


def cmd_pick(a):
    s, sr, ch, bits, size = read_native(a.path)
    lv, fl = levels_of(s, sr)
    need = int(a.seconds / FRAME)
    if need >= len(lv):
        raise K.KitError("录音只有 %.1f 秒，不比要截取的 %.1f 秒长，不需要截取。" % (len(s) / float(sr), a.seconds))
    ref = [v for v in lv if v > ACTIVE_DB]
    rms_ref = sorted(ref)[len(ref) // 2] if ref else -40.0
    best, best_i = None, 0
    step = max(1, int(0.5 / FRAME))
    for i in range(0, len(lv) - need + 1, step):
        w = lv[i:i + need]
        speech = sum(1 for v in w if v > rms_ref - 15) / float(need)
        gap = run = 0
        for v in w:
            run = run + 1 if v <= rms_ref - 15 else 0
            gap = max(gap, run)
        clip = sum(1 for k in range(i * fl, min(len(s), (i + need) * fl)) if abs(s[k]) >= CLIP_LEVEL)
        score = speech - 0.15 * (gap * FRAME) - 0.5 * min(1.0, clip / 10.0)
        if best is None or score > best:
            best, best_i = score, i
    seg = s[best_i * fl:(best_i + need) * fl]
    os.makedirs(a.output, exist_ok=True)
    name = os.path.splitext(os.path.basename(a.path))[0] + "_pick.wav"
    K.write_wav(os.path.join(a.output, name), seg, sr)
    print("picked %.1f s from %.1f s to %.1f s -> %s/%s (run check on it before create-actor)" % (
        a.seconds, best_i * FRAME, (best_i + need) * FRAME, a.output, name))
    return 0


def cmd_prepare(a):
    s, sr, ch, bits, size = read_native(a.path)
    r = analyse(s, sr)
    if r["rms"] <= -100:
        raise K.KitError("这段录音几乎无声，无法处理。")
    keep = int(a.keep * sr)
    start, end = max(0, r["first"] - keep), min(len(s), r["last"] + keep)
    t = s[start:end]
    want = a.target_rms - r["rms"]
    g = min(want, a.peak - db(K.peak(t)))
    t = K.gain(t, g) if abs(g) > 0.05 else t
    os.makedirs(a.output, exist_ok=True)
    name = os.path.splitext(os.path.basename(a.path))[0] + "_prepared.wav"
    K.write_wav(os.path.join(a.output, name), t, sr)
    note = "" if g >= want - 0.05 else "（受峰值上限限制，未达目标电平）"
    print("wrote %s/%s: mono, %d Hz, gain %+.1f dB, head trimmed %.2f s, tail trimmed %.2f s%s" % (
        a.output, name, sr, g, start / float(sr), (len(s) - end) / float(sr), note))
    print("noise, echo and clipping are not repaired: if check still says redo, record again")
    return 0


def speechlike(seconds, level, seed=1.0, rate=24000, syll=4.0, noise=0.0, rng=None):
    n = int(seconds * rate)
    out = array.array("h", bytes(2 * n))
    for i in range(n):
        t = i / float(rate)
        env = (0.5 + 0.5 * math.sin(2 * math.pi * syll * t + seed)) ** 0.6
        v = math.sin(2 * math.pi * 180 * t) + 0.5 * math.sin(2 * math.pi * 360 * t + seed) + 0.3 * math.sin(2 * math.pi * 900 * t)
        x = 32767 * level * env * v / 1.8
        if noise:
            x += 32767 * noise * (rng.random() * 2 - 1)
        out[i] = int(max(-32768, min(32767, x)))
    return out


def noise_only(seconds, level, rate, rng):
    return array.array("h", (int(32767 * level * (rng.random() * 2 - 1)) for _ in range(int(seconds * rate))))


def talk(seconds, level, seed, rate, bg, rng, clip=1.0):
    """stand-in speech: 3 s phrases separated by 0.5 s pauses carrying only background noise `bg`."""
    out = array.array("h")
    t = 0.0
    k = 0
    while t < seconds:
        d = min(3.0, seconds - t)
        ph = speechlike(d, level, seed + k, rate, noise=bg, rng=rng)
        if clip != 1.0:
            ph = array.array("h", (max(-32768, min(32767, int(v * clip))) for v in ph))
        out += ph
        t += d
        if t < seconds:
            out += noise_only(0.5, bg, rate, rng)
            t += 0.5
        k += 1
    return out


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    rng = random.Random(7)
    R = 24000
    q = lambda x: noise_only(x, 0.0008, R, rng)
    n = lambda x: noise_only(x, 0.06, R, rng)
    parts = [
        ("sample_good.wav", q(0.4) + talk(14.0, 0.45, 1, R, 0.0008, rng) + q(0.5)),
        ("sample_noisy.wav", n(0.4) + talk(14.0, 0.2, 2, R, 0.06, rng) + n(0.5)),
        ("sample_clipped.wav", q(0.4) + talk(12.0, 0.5, 4, R, 0.0008, rng, clip=6.0) + q(0.5)),
        ("sample_quiet.wav", q(0.4) + talk(14.0, 0.012, 3, R, 0.0008, rng) + q(0.5)),
        ("sample_short.wav", q(0.3) + speechlike(1.6, 0.45, 5, R) + q(0.3)),
        ("sample_long.wav", q(0.4) + talk(72.0, 0.45, 6, R, 0.0008, rng) + q(0.5)),
    ]
    for name, s in parts:
        K.write_wav(os.path.join(a.output, name), s, R)
    print("wrote %d demo WAV files to %s (stand-in tones, not speech)" % (len(parts), a.output))
    return 0


def _ns(**kw):
    base = dict(min_sec=3.0, max_sec=60.0, max_mb=0.0, min_snr=25.0, max_noise=-50.0, clip_limit=3, strict=False, output=None)
    base.update(kw)
    return argparse.Namespace(**base)


def cmd_selftest(a):
    import contextlib
    s = speechlike(2.0, 0.45, 1, 24000)
    r = analyse(K.silence(0.5, 24000) + s + K.silence(1.0, 24000), 24000)
    assert abs(r["lead"] - 0.5) < 0.05 and abs(r["tail"] - 1.0) < 0.05 and r["clip"] == 0
    d = tempfile.mkdtemp()
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_demo(argparse.Namespace(output=d + "/demo"))
        cmd_check(_ns(path=[d + "/demo"], output=d + "/rep"))
        cmd_pick(argparse.Namespace(path=d + "/demo/sample_long.wav", output=d + "/pick", seconds=20.0))
        cmd_prepare(argparse.Namespace(path=d + "/demo/sample_quiet.wav", output=d + "/prep", target_rms=-20.0, peak=-1.0, keep=0.3))
    txt = open(d + "/rep/sample_report.csv", encoding="utf-8-sig").read()
    assert "建议重录" in txt and "可用" in txt
    s2, sr2, _, _, _ = read_native(d + "/pick/sample_long_pick.wav")
    assert abs(len(s2) / float(sr2) - 20.0) < 0.1
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_sample.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", required=True); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("check"); c.add_argument("path", nargs="+"); c.add_argument("-o", "--output")
    c.add_argument("--min-sec", type=float, default=3.0, dest="min_sec"); c.add_argument("--max-sec", type=float, default=60.0, dest="max_sec")
    c.add_argument("--max-mb", type=float, default=0.0, dest="max_mb"); c.add_argument("--min-snr", type=float, default=25.0, dest="min_snr")
    c.add_argument("--max-noise", type=float, default=-50.0, dest="max_noise"); c.add_argument("--clip-limit", type=int, default=3, dest="clip_limit")
    c.add_argument("--strict", action="store_true"); c.set_defaults(fn=cmd_check)
    k = s.add_parser("pick"); k.add_argument("path"); k.add_argument("-o", "--output", required=True); k.add_argument("--seconds", type=float, default=30.0)
    k.set_defaults(fn=cmd_pick)
    f = s.add_parser("prepare"); f.add_argument("path"); f.add_argument("-o", "--output", required=True)
    f.add_argument("--target-rms", type=float, default=-20.0, dest="target_rms"); f.add_argument("--peak", type=float, default=-1.0)
    f.add_argument("--keep", type=float, default=0.3); f.set_defaults(fn=cmd_prepare)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
