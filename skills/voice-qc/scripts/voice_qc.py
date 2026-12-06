#!/usr/bin/env python3
"""Voiceover QC (配音质检): check a folder of voiced WAV files for level, clipping, silence and odd length, then fix the easy ones.

  python3 scripts/voice_qc.py selftest
  python3 scripts/voice_qc.py demo -o DEMO_DIR
  python3 scripts/voice_qc.py check PATH [PATH ...] [-o OUT] [--script SCRIPT.txt] [--target-rms -20] [--tolerance 4]
        [--max-lead 0.6] [--max-tail 1.2] [--max-gap 1.6] [--dur-tol 0.4] [--strict]
  python3 scripts/voice_qc.py fix PATH [PATH ...] -o OUT [--target-rms -20] [--peak -1] [--keep 0.15]

PATH is a WAV file or a folder (its *.wav files, sorted by name). check measures every file locally (no network, no key): length,
peak, active-speech level (RMS in dBFS, not LUFS), clipped samples, silence before the first and after the last sound, the longest
pause inside, and flags files that stand out. With --script (one non-comment line per file, same order as the sorted names) it also
flags lines whose seconds per character differ a lot from the batch median and writes redo.txt with the flagged lines.
fix writes copies with the level moved toward the target (never above the peak ceiling) and the head and tail silence trimmed.
It cannot repair clipping, long internal pauses or wrong readings: re-voice those lines. Thresholds are rules of thumb you can change.
Python 3.9+ standard library only. MIT licence (see LICENSE.txt).
"""
import argparse, array, csv, math, os, re, statistics, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
FRAME = 0.02            # seconds per analysis frame
ACTIVE_DB = -45.0       # a frame quieter than this counts as silence
CLIP_LEVEL = 32700
HEAD = ["文件", "时长秒", "峰值dBFS", "语音电平dBFS", "削波点数", "开头静音秒", "结尾静音秒", "最长句中停顿秒", "每字秒数", "问题"]


def db(x):
    return -120.0 if x <= 0 else max(-120.0, 20 * math.log10(x / 32768.0))


def analyse(s, rate=K.RATE):
    """-> dict of measurements for a mono 16-bit sample array."""
    n = len(s)
    fl = max(1, int(FRAME * rate))
    levels = []
    for i in range(0, n, fl):
        seg = s[i:i + fl]
        levels.append(db(math.sqrt(sum(v * v for v in seg) / len(seg))) if seg else -120.0)
    active = [i for i, v in enumerate(levels) if v > ACTIVE_DB]
    out = dict(dur=n / float(rate), peak=db(K.peak(s)), clip=sum(1 for v in s if abs(v) >= CLIP_LEVEL))
    if not active:
        out.update(rms=-120.0, lead=out["dur"], tail=0.0, gap=0.0, active_ratio=0.0, first=0, last=0)
        return out
    first, last = active[0], active[-1]
    sq = 0.0
    cnt = 0
    for i in active:
        seg = s[i * fl:(i + 1) * fl]
        sq += sum(v * v for v in seg)
        cnt += len(seg)
    gap, run = 0, 0
    for v in levels[first:last + 1]:
        run = run + 1 if v <= ACTIVE_DB else 0
        gap = max(gap, run)
    out.update(rms=db(math.sqrt(sq / cnt)), lead=first * FRAME, tail=max(0.0, out["dur"] - (last + 1) * FRAME),
               gap=gap * FRAME, active_ratio=len(active) / float(len(levels)), first=first * fl, last=min(n, (last + 1) * fl))
    return out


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
        raise K.KitError("没有找到 WAV 文件。本脚本读取标准 PCM WAV；mp3 等格式请先转成 WAV。")
    return files


def script_lines(path):
    rows = []
    for ln in open(path, encoding="utf-8").read().replace("\r", "").split("\n"):
        t = ln.strip()
        if t and not t.startswith("#") and not t.startswith("//"):
            rows.append(t)
    return rows


def chars_of(text):
    return len(re.findall(r"[\u4e00-\u9fff0-9]", text)) + len(re.findall(r"[A-Za-z]+", text))


def judge(rows, a):
    """rows: list of measurement dicts; sets rows[i]['flags'] (list of Chinese labels)."""
    target = a.target_rms if a.target_rms is not None else statistics.median([r["rms"] for r in rows if r["rms"] > -100] or [-20.0])
    spc = [r["spc"] for r in rows if r.get("spc")]
    med = statistics.median(spc) if len(spc) >= 3 else None
    for r in rows:
        f = []
        if r["rms"] <= -100 or r["active_ratio"] < 0.05:
            f.append("几乎无声")
        else:
            if r["rms"] < target - a.tolerance:
                f.append("偏小声")
            if r["rms"] > target + a.tolerance:
                f.append("偏大声")
        if r["clip"] >= a.clip_limit:
            f.append("削波")
        if r["lead"] > a.max_lead and r["rms"] > -100:
            f.append("开头静音长")
        if r["tail"] > a.max_tail and r["rms"] > -100:
            f.append("结尾静音长")
        if r["gap"] > a.max_gap:
            f.append("句中停顿长")
        if med and r.get("spc") and abs(r["spc"] - med) / med > a.dur_tol:
            f.append("时长异常")
        r["flags"] = f
    return target


def measure(files, script=None):
    rows = []
    for i, p in enumerate(files):
        s = K.read_wav_file(p)
        r = analyse(s)
        r["file"] = os.path.basename(p)
        r["path"] = p
        r["text"] = script[i] if script and i < len(script) else None
        if r["text"] and chars_of(r["text"]) >= 4:
            speech = max(0.1, r["dur"] - r["lead"] - r["tail"])
            r["spc"] = speech / chars_of(r["text"])
        rows.append(r)
    return rows


def cmd_check(a):
    files = list_wavs(a.path)
    script = script_lines(a.script) if a.script else None
    if script is not None and len(script) != len(files):
        raise K.KitError("脚本有 %d 行，WAV 有 %d 个：--script 要求一行对应一个文件（按文件名排序）。" % (len(script), len(files)))
    rows = measure(files, script)
    target = judge(rows, a)
    out = a.output or "qc_out"
    os.makedirs(out, exist_ok=True)
    with open(out + "/qc_report.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEAD)
        for r in rows:
            w.writerow([r["file"], "%.2f" % r["dur"], "%.1f" % r["peak"], "%.1f" % r["rms"], r["clip"], "%.2f" % r["lead"],
                        "%.2f" % r["tail"], "%.2f" % r["gap"], "%.3f" % r["spc"] if r.get("spc") else "", " / ".join(r["flags"])])
    bad = [r for r in rows if r["flags"]]
    md = ["# 配音质检报告", "", "目标语音电平 %.1f dBFS（%s），允许偏差 %.1f dB。" % (
        target, "自定" if a.target_rms is not None else "本批中位数", a.tolerance), "", "| " + " | ".join(HEAD) + " |", "|" + "---|" * len(HEAD)]
    for r in rows:
        md.append("| %s | %.2f | %.1f | %.1f | %d | %.2f | %.2f | %.2f | %s | %s |" % (
            r["file"], r["dur"], r["peak"], r["rms"], r["clip"], r["lead"], r["tail"], r["gap"],
            "%.3f" % r["spc"] if r.get("spc") else "-", "、".join(r["flags"]) or "通过"))
    open(out + "/qc_report.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    if script is not None:
        with open(out + "/redo.txt", "w", encoding="utf-8") as f:
            for r in bad:
                f.write("# %s：%s\n%s\n" % (r["file"], "、".join(r["flags"]), r["text"]))
    print("checked %d files, target level %.1f dBFS (%s)" % (len(rows), target, "given" if a.target_rms is not None else "batch median"))
    for r in rows:
        print("%-16s %6.2fs peak %6.1f level %6.1f  %s" % (r["file"], r["dur"], r["peak"], r["rms"], "、".join(r["flags"]) or "ok"))
    print("flagged %d of %d; wrote %s/qc_report.csv, qc_report.md%s" % (len(bad), len(rows), out, ", redo.txt" if script is not None else ""))
    return 1 if (a.strict and bad) else 0


def cmd_fix(a):
    files = list_wavs(a.path)
    os.makedirs(a.output, exist_ok=True)
    log = []
    for p in files:
        s = K.read_wav_file(p)
        r = analyse(s)
        if r["rms"] <= -100:
            log.append([os.path.basename(p), "skipped", "几乎无声，未处理"])
            continue
        keep = int(a.keep * K.RATE)
        start = max(0, r["first"] - keep)
        end = min(len(s), r["last"] + keep)
        t = s[start:end]
        want = a.target_rms - r["rms"]
        ceiling = a.peak - db(K.peak(t))
        g = min(want, ceiling)
        t = K.gain(t, g) if abs(g) > 0.05 else t
        K.write_wav(os.path.join(a.output, os.path.basename(p)), t)
        note = "" if g >= want - 0.05 else "受峰值上限限制，未达目标电平"
        log.append([os.path.basename(p), "ok", "增益%+.1fdB 开头裁%.2fs 结尾裁%.2fs %s" % (
            g, start / float(K.RATE), (len(s) - end) / float(K.RATE), note)])
    with open(os.path.join(a.output, "fix_log.csv"), "w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows([["文件", "状态", "处理"]] + log)
    for l in log:
        print("%-16s %-8s %s" % tuple(l))
    print("wrote %d files to %s (fix_log.csv has the changes)" % (sum(1 for l in log if l[1] == "ok"), a.output))
    return 0


def speechlike(seconds, level, seed=1.0, syll=4.0):
    n = int(seconds * K.RATE)
    out = array.array("h", bytes(2 * n))
    for i in range(n):
        t = i / float(K.RATE)
        env = 0.5 + 0.5 * math.sin(2 * math.pi * syll * t + seed)
        env = env ** 0.6
        v = (math.sin(2 * math.pi * 180 * t) + 0.5 * math.sin(2 * math.pi * 360 * t + seed) + 0.3 * math.sin(2 * math.pi * 900 * t))
        out[i] = int(32767 * level * env * v / 1.8)
    return out


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    sil = K.silence
    parts = [
        ("line_01.wav", sil(0.2) + speechlike(3.0, 0.5, 1) + sil(0.3)),
        ("line_02.wav", sil(0.2) + speechlike(3.2, 0.5, 2) + sil(0.3)),
        ("line_03.wav", sil(0.2) + speechlike(3.0, 0.03, 3) + sil(0.3)),                          # too quiet
        ("line_04.wav", K.array.array("h", (max(-32768, min(32767, v * 5)) for v in speechlike(3.0, 0.5, 4))) + sil(0.3)),  # clipped
        ("line_05.wav", sil(0.2) + speechlike(3.0, 0.5, 5) + sil(2.8)),                            # long tail
        ("line_06.wav", sil(0.2) + speechlike(1.4, 0.5, 6) + sil(2.2) + speechlike(1.4, 0.5, 7) + sil(0.3)),  # pause inside
        ("line_07.wav", sil(0.2) + speechlike(0.5, 0.5, 8) + sil(0.3)),                            # cut short
    ]
    for name, s in parts:
        K.write_wav(os.path.join(a.output, name), s)
    print("wrote %d demo WAV files to %s (stand-in tones, not speech)" % (len(parts), a.output))
    return 0


def cmd_selftest(a):
    s = speechlike(1.0, 0.5, 1)
    r = analyse(K.silence(0.5) + s + K.silence(1.0))
    assert abs(r["lead"] - 0.5) < 0.05 and abs(r["tail"] - 1.0) < 0.05 and r["clip"] == 0
    loud = array.array("h", (max(-32768, min(32767, v * 8)) for v in s))
    assert analyse(loud)["clip"] > 10
    assert chars_of("今天12点 abc") == 6
    d = tempfile.mkdtemp()
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_demo(argparse.Namespace(output=d + "/demo"))
        ns = argparse.Namespace(path=[d + "/demo"], output=d + "/qc", script=None, target_rms=None, tolerance=4.0, max_lead=0.6,
                                max_tail=1.2, max_gap=1.6, dur_tol=0.4, clip_limit=3, strict=False)
        cmd_check(ns)
        cmd_fix(argparse.Namespace(path=[d + "/demo"], output=d + "/fixed", target_rms=-20.0, peak=-1.0, keep=0.15))
    assert os.path.exists(d + "/qc/qc_report.csv") and os.path.exists(d + "/fixed/line_05.wav")
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_qc.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", required=True); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("check"); c.add_argument("path", nargs="+"); c.add_argument("-o", "--output")
    c.add_argument("--script"); c.add_argument("--target-rms", type=float, dest="target_rms"); c.add_argument("--tolerance", type=float, default=4.0)
    c.add_argument("--max-lead", type=float, default=0.6, dest="max_lead"); c.add_argument("--max-tail", type=float, default=1.2, dest="max_tail")
    c.add_argument("--max-gap", type=float, default=1.6, dest="max_gap"); c.add_argument("--dur-tol", type=float, default=0.4, dest="dur_tol")
    c.add_argument("--clip-limit", type=int, default=3, dest="clip_limit"); c.add_argument("--strict", action="store_true")
    c.set_defaults(fn=cmd_check)
    f = s.add_parser("fix"); f.add_argument("path", nargs="+"); f.add_argument("-o", "--output", required=True)
    f.add_argument("--target-rms", type=float, default=-20.0, dest="target_rms"); f.add_argument("--peak", type=float, default=-1.0)
    f.add_argument("--keep", type=float, default=0.15); f.set_defaults(fn=cmd_fix)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
