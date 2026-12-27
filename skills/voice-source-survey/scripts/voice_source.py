#!/usr/bin/env python3
"""Source-audio survey (配音前原声体检): before dubbing or translating a video, map which stretches of its original audio carry sound
and which are silent, and report peak, clipping and noise floor. It measures loudness only: it cannot tell speech from music.
It never changes the media file. Reads a WAV directly; other media are converted through a local ffmpeg when one is installed.

  python3 scripts/voice_source.py selftest
  python3 scripts/voice_source.py demo -o DIR                              # DIR/source.wav, a synthetic 40 s clip, no key, no network
  python3 scripts/voice_source.py survey MEDIA -o OUT [--min-silence 1.5] [--frame 0.05] [--margin-db 12]
  python3 scripts/voice_source.py verify MEDIA -o OUT                      # spans.csv matches a fresh survey

Frame loudness is RMS in dBFS; the sound threshold is the noise floor (10th percentile of frame loudness) plus --margin-db, never below -60 dBFS.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, array, csv, math, os, random, shutil, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
RATE = K.RATE


class Err(Exception):
    pass


def load(path):
    if not os.path.isfile(path):
        raise Err("找不到音视频文件：%s" % path)
    head = open(path, "rb").read(12)
    if head[:4] == b"RIFF" and head[8:12] == b"WAVE":
        try:
            return K.read_wav_file(path, RATE)
        except K.KitError as e:
            raise Err(str(e))
    ff = shutil.which("ffmpeg")
    if not ff:
        raise Err("这不是 WAV 文件，而本机没有 ffmpeg 可用来转换：请先用剪辑软件导出 WAV，或安装 ffmpeg 后重试")
    tmp = tempfile.mkdtemp()
    out = os.path.join(tmp, "src.wav")
    r = subprocess.run([ff, "-v", "error", "-y", "-i", path, "-vn", "-ac", "1", "-ar", str(RATE), "-acodec", "pcm_s16le", out], capture_output=True, text=True)
    if r.returncode != 0 or not os.path.isfile(out):
        raise Err("ffmpeg 没能读出音轨（%s）" % (r.stderr.strip().splitlines()[-1][:120] if r.stderr.strip() else "未知原因"))
    s = K.read_wav_file(out, RATE)
    shutil.rmtree(tmp, ignore_errors=True)
    return s


def frame_db(s, frame):
    n = max(1, int(frame * RATE))
    out = []
    for i in range(0, len(s), n):
        seg = s[i:i + n]
        if not seg:
            break
        ms = sum(v * v for v in seg) / len(seg)
        out.append(10 * math.log10(ms / (32768.0 ** 2)) if ms > 0 else -120.0)
    return out


def analyse(s, frame, margin_db, min_silence):
    if len(s) < RATE * 0.5:
        raise Err("音频太短（不到 0.5 秒），无法分析")
    db = frame_db(s, frame)
    srt = sorted(db)
    floor = srt[int(len(srt) * 0.10)]
    thr = max(floor + margin_db, -60.0)
    flags = [d >= thr for d in db]
    # close tiny holes (< 0.3 s) inside a sounding stretch
    hole = max(1, int(round(0.3 / frame)))
    i = 0
    while i < len(flags):
        if not flags[i]:
            j = i
            while j < len(flags) and not flags[j]:
                j += 1
            if 0 < i and j < len(flags) and (j - i) < hole:
                for k in range(i, j):
                    flags[k] = True
            i = j
        else:
            i += 1
    spans = []
    i = 0
    while i < len(flags):
        j = i
        while j < len(flags) and flags[j] == flags[i]:
            j += 1
        spans.append(["有声" if flags[i] else "静音", i * frame, min(j * frame, len(s) / RATE)])
        i = j
    rows = []
    for k, a, b in spans:
        if k == "静音" and (b - a) < min_silence:
            k = "短停顿"
        rows.append((k, a, b))
    pk = K.peak(s)
    clip = sum(1 for v in s if abs(v) >= 32700)
    total = len(s) / RATE
    voiced = sum(b - a for k, a, b in rows if k == "有声")
    return dict(rows=rows, total=total, voiced=voiced, floor=floor, thr=thr,
                peak_db=20 * math.log10(max(pk, 1) / 32768.0), clip=clip,
                snr=(sum(d for d, f in zip(db, flags) if f) / max(1, sum(flags))) - floor)


def fmt(x):
    return "%.2f" % x


def write_out(out, r, src):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "spans.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["start", "end", "seconds", "type"])
        for k, a, b in r["rows"]:
            w.writerow([fmt(a), fmt(b), fmt(b - a), k])
    longs = [(a, b) for k, a, b in r["rows"] if k == "静音"]
    notes = []
    if r["clip"]:
        notes.append("有 %d 个采样点贴近满幅（可能削波）：原声本身失真时，转写和配音对齐都更容易出错，先确认来源" % r["clip"])
    if r["snr"] < 15:
        notes.append("有声段比底噪只高约 %.0f dB：底噪偏大或人声偏小，转写前可先降噪或换更干净的素材" % r["snr"])
    if longs:
        notes.append("有 %d 段不短于设定的静音，这些位置可能是无人说话的画面，配音时可以不放台词（请自己听一下确认）" % len(longs))
    if r["voiced"] / r["total"] > 0.95:
        notes.append("几乎全程有声，没有明显的停顿位置可放台词，译文需要压缩时先考虑改稿而不是加速")
    if not notes:
        notes.append("没有发现需要特别处理的地方")
    lines = ["# 原声体检报告", "", "- 来源：%s" % os.path.basename(src),
             "- 总时长 %.1f 秒，有声约 %.1f 秒（%.0f%%）" % (r["total"], r["voiced"], 100 * r["voiced"] / r["total"]),
             "- 峰值 %.1f dBFS，贴近满幅的采样点 %d 个" % (r["peak_db"], r["clip"]),
             "- 底噪约 %.1f dBFS，判定有声的门限 %.1f dBFS，有声段比底噪高约 %.0f dB" % (r["floor"], r["thr"], r["snr"]),
             "- 不短于设定长度的静音 %d 段" % len(longs), ""]
    lines += ["- " + n for n in notes]
    lines += ["", "静音段（秒）：" + ("、".join("%.1f-%.1f" % ab for ab in longs) if longs else "无"), "",
              "这是按响度做的测量，分不出人声和音乐；有声段里可能是音乐或环境声，请自己听一下。媒体文件没有被修改。"]
    open(os.path.join(out, "report.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    open(os.path.join(out, "ideas.txt"), "w", encoding="utf-8").write("\n".join(notes) + "\n")


def cmd_survey(a):
    s = load(a.media)
    r = analyse(s, a.frame, a.margin_db, a.min_silence)
    write_out(a.output, r, a.media)
    print("总时长 %.1f 秒，有声约 %.1f 秒，底噪 %.1f dBFS，峰值 %.1f dBFS，贴近满幅 %d 点" % (r["total"], r["voiced"], r["floor"], r["peak_db"], r["clip"]))
    for k, x, y in r["rows"]:
        if k == "静音":
            print("  静音 %.1f-%.1f 秒（%.1f 秒）" % (x, y, y - x))
    print("明细见 %s/spans.csv，汇总见 %s/report.md" % (a.output, a.output))
    return 0


def cmd_verify(a):
    s = load(a.media)
    r = analyse(s, a.frame, a.margin_db, a.min_silence)
    p = os.path.join(a.output, "spans.csv")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 survey" % p)
    got = list(csv.reader(open(p, encoding="utf-8", newline="")))[1:]
    want = [[fmt(x), fmt(y), fmt(y - x), k] for k, x, y in r["rows"]]
    if got != want:
        print("不一致：spans.csv 与重新测量的结果不同（媒体文件可能换过，请重新 survey）")
        return 1
    print("核对通过：spans.csv 共 %d 段，与重新测量一致，媒体文件未被改动" % len(got))
    return 0


def make_demo():
    rnd = random.Random(7)
    parts = []

    def noise(sec, lvl):
        return array.array("h", (int(rnd.uniform(-1, 1) * 32767 * lvl) for _ in range(int(sec * RATE))))

    def mix(a, b):
        return array.array("h", (max(-32768, min(32767, x + y)) for x, y in zip(a, b)))

    def talk(sec, f):
        t = K.tone(f, sec, level=0.3)
        return mix(t, noise(sec, 0.004))

    parts += [noise(1.0, 0.004), talk(6.0, 180), noise(0.4, 0.004), talk(5.0, 220), noise(3.5, 0.004),
              talk(8.0, 200), noise(2.0, 0.004), K.tone(150, 4.0, level=1.0, fade=0.0), noise(1.5, 0.004), talk(5.0, 210), noise(3.6, 0.004)]
    out = array.array("h")
    for p in parts:
        out.extend(p)
    return out


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    s = make_demo()
    p = os.path.join(a.output, "source.wav")
    K.write_wav(p, s)
    print("已写出示例：%s（%.0f 秒的合成音频：有声段、静音段、一段削波，没有真人声音）" % (p, len(s) / RATE))
    return 0


def cmd_selftest(a):
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(media=d + "/source.wav", output=d + "/o", frame=0.05, margin_db=12.0, min_silence=1.5)
    assert cmd_survey(ns) == 0 and cmd_verify(ns) == 0
    r = analyse(load(ns.media), 0.05, 12.0, 1.5)
    sil = [(round(x), round(y)) for k, x, y in r["rows"] if k == "静音"]
    assert len(sil) >= 3, sil
    assert r["clip"] > 0 and r["voiced"] > 20
    assert any(k == "短停顿" for k, _, _ in r["rows"]), r["rows"]
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_source.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="source_demo"); x.set_defaults(fn=cmd_demo)
    for nm, fn in (("survey", cmd_survey), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("media"); x.add_argument("-o", "--output", default="source_out")
        x.add_argument("--frame", type=float, default=0.05); x.add_argument("--margin-db", type=float, default=12.0)
        x.add_argument("--min-silence", type=float, default=1.5); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
