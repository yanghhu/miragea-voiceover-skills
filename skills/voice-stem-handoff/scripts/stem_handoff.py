#!/usr/bin/env python3
"""Voice stem handoff (配音干声交付): place line WAVs on one dry-vocal track by subtitle start times and write the markers a mixer needs.

  python3 scripts/stem_handoff.py selftest
  python3 scripts/stem_handoff.py demo -o DEMO_DIR
  python3 scripts/stem_handoff.py build --source source.srt --lines LINES_DIR [-o OUT] [--fps 25] [--start-tc 01:00:00:00] [--tail 0.5]
  python3 scripts/stem_handoff.py verify --source source.srt --out OUT [--fps 25] [--start-tc 01:00:00:00]

source.srt gives the start time of every line; LINES_DIR holds one WAV per line named 001.wav, 002.wav ... in cue order. build writes
OUT/dry_stem.wav (mono 16-bit, every line placed at its cue start, nothing else on the track), OUT/labels.txt (Audacity label track),
OUT/markers.csv (name, start and end as seconds and timecode), OUT/cues.edl (audio-only CMX3600 style list, record time = start timecode
plus the cue start) and OUT/handoff_report.md (lines that run past their slot or overlap the next line). verify reads the files back
and checks that the labels, the EDL and the stem agree with the subtitle times. Everything is local: no network, no key.
It does not mix music or effects, does not change the voice, and does not judge the wording. The EDL follows the common CMX3600 layout;
try it on one cue in your own software before relying on it. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, io, os, re, sys, wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
RATE = 24000
TIME_RE = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")


def _sec(h, m, s, ms):
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, "0")[:3]) / 1000.0


def read_srt(path):
    with open(path, encoding="utf-8-sig") as f:
        text = f.read().replace("\r", "")
    cues = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [x for x in block.split("\n") if x.strip() != ""]
        for i, ln in enumerate(lines):
            m = TIME_RE.search(ln)
            if m:
                g = m.groups()
                cues.append((_sec(*g[:4]), _sec(*g[4:]), " ".join(lines[i + 1:])))
                break
    if not cues:
        raise K.KitError("%s 里没有读到字幕条（需要 SRT 时间行 00:00:01,000 --> 00:00:03,000）。" % path)
    return cues


def parse_tc(tc, fps):
    m = re.match(r"^(\d+):(\d+):(\d+):(\d+)$", tc.strip())
    if not m:
        raise K.KitError("起始时间码要写成 01:00:00:00（时:分:秒:帧），收到 %r。" % tc)
    h, mi, s, f = (int(x) for x in m.groups())
    return ((h * 60 + mi) * 60 + s) * fps + f


def tc_of(frames, fps):
    f = frames % fps
    s = frames // fps
    return "%02d:%02d:%02d:%02d" % (s // 3600, s // 60 % 60, s % 60, f)


def frames_of(sec, fps):
    return int(round(sec * fps))


def list_lines(folder):
    out = {}
    for fn in sorted(os.listdir(folder)):
        m = re.match(r"^(\d+)\.wav$", fn, re.I)
        if m:
            out[int(m.group(1))] = os.path.join(folder, fn)
    return out


def cmd_build(a):
    cues = read_srt(a.source)
    if not os.path.isdir(a.lines):
        raise K.KitError("找不到配音文件夹 %s。" % a.lines)
    files = list_lines(a.lines)
    missing = [n for n in range(1, len(cues) + 1) if n not in files]
    if missing:
        raise K.KitError("缺少配音文件：%s（字幕有 %d 条，需要 001.wav 起逐条对应）。" % (
            "、".join("%03d.wav" % n for n in missing[:5]), len(cues)))
    base = parse_tc(a.start_tc, a.fps)
    placed, end_all = [], 0.0
    for n, (s, e, _) in enumerate(cues, 1):
        pcm = K.read_wav_file(files[n], RATE)
        d = len(pcm) / float(RATE)
        placed.append((n, s, e, d, pcm))
        end_all = max(end_all, s + d, e)
    total = int((end_all + a.tail) * RATE)
    track = [0] * total
    for n, s, e, d, pcm in placed:
        off = int(round(s * RATE))
        for i, v in enumerate(pcm):
            track[off + i] += v
    clipped = sum(1 for v in track if v > 32767 or v < -32768)
    track = [max(-32768, min(32767, v)) for v in track]
    out = a.output or "stem_out"
    os.makedirs(out, exist_ok=True)
    K.write_wav(os.path.join(out, "dry_stem.wav"), track, RATE)
    with open(os.path.join(out, "labels.txt"), "w", encoding="utf-8") as f:
        for n, s, e, d, _ in placed:
            f.write("%.6f\t%.6f\t%03d\n" % (s, s + d, n))
    with open(os.path.join(out, "markers.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["名称", "开始秒", "结束秒", "开始时间码", "结束时间码", "文字"])
        for n, s, e, d, _ in placed:
            w.writerow(["%03d" % n, "%.3f" % s, "%.3f" % (s + d), tc_of(base + frames_of(s, a.fps), a.fps),
                        tc_of(base + frames_of(s + d, a.fps), a.fps), cues[n - 1][2]])
    with open(os.path.join(out, "cues.edl"), "w", encoding="utf-8") as f:
        f.write("TITLE: dry_stem\nFCM: NON-DROP FRAME\n\n")
        for n, s, e, d, _ in placed:
            ri, ro = base + frames_of(s, a.fps), base + frames_of(s + d, a.fps)
            f.write("%03d  AX       AA       C        %s %s %s %s\n" % (n, tc_of(0, a.fps), tc_of(frames_of(d, a.fps), a.fps),
                                                                   tc_of(ri, a.fps), tc_of(ro, a.fps)))
            f.write("* FROM CLIP NAME: %03d.wav\n\n" % n)
    notes = []
    for i, (n, s, e, d, _) in enumerate(placed):
        if d > (e - s) * 1.10:
            notes.append("第 %d 行比槽位长 %.2f 秒" % (n, d - (e - s)))
        if i + 1 < len(placed) and s + d > placed[i + 1][1]:
            notes.append("第 %d 行和第 %d 行重叠 %.2f 秒" % (n, n + 1, s + d - placed[i + 1][1]))
    md = ["# 干声交付报告", "", "共 %d 行；整轨 %.2f 秒；采样率 %d Hz 单声道 16 位；起始时间码 %s，%d fps。" % (
        len(placed), total / float(RATE), RATE, a.start_tc, a.fps), "", "## 需要留意", ""]
    md += ["- " + x for x in notes] or ["- 没有"]
    if clipped:
        md.append("- 重叠处叠加后有 %d 个采样点被削波" % clipped)
    open(os.path.join(out, "handoff_report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("整轨 %.2f 秒，%d 行；需要留意 %d 处" % (total / float(RATE), len(placed), len(notes) + (1 if clipped else 0)))
    for x in notes:
        print("  " + x)
    print("已写入 %s/dry_stem.wav、labels.txt、markers.csv、cues.edl、handoff_report.md" % out)
    return 0


def cmd_verify(a):
    cues = read_srt(a.source)
    out = a.out
    base = parse_tc(a.start_tc, a.fps)
    with open(os.path.join(out, "dry_stem.wav"), "rb") as f:
        pcm = K.to_mono16(f.read(), RATE)
    labels = [ln.split("\t") for ln in open(os.path.join(out, "labels.txt"), encoding="utf-8").read().splitlines() if ln.strip()]
    edl = open(os.path.join(out, "cues.edl"), encoding="utf-8").read()
    events = re.findall(r"^(\d+)\s+AX\s+AA\s+C\s+(\S+) (\S+) (\S+) (\S+)$", edl, re.M)
    bad = []
    if len(labels) != len(cues):
        bad.append("labels.txt 有 %d 行，字幕有 %d 条" % (len(labels), len(cues)))
    if len(events) != len(cues):
        bad.append("cues.edl 有 %d 个事件，字幕有 %d 条" % (len(events), len(cues)))
    for n, (s, e, _) in enumerate(cues, 1):
        if n <= len(labels) and abs(float(labels[n - 1][0]) - s) > 0.001:
            bad.append("第 %d 行标签起点 %s 和字幕 %.3f 不一致" % (n, labels[n - 1][0], s))
        if n <= len(events):
            want = tc_of(base + frames_of(s, a.fps), a.fps)
            if events[n - 1][3] != want:
                bad.append("第 %d 行 EDL 起点 %s，应为 %s" % (n, events[n - 1][3], want))
        i0 = int(s * RATE)
        win = pcm[i0:i0 + int(0.3 * RATE)]
        if not win or K.peak(win) < 200:
            bad.append("第 %d 行起点后 0.3 秒内整轨是静音" % n)
    last_end = max(float(x[1]) for x in labels) if labels else 0.0
    if len(pcm) / float(RATE) + 0.01 < last_end:
        bad.append("整轨比最后一行的结束时间还短")
    for x in bad:
        print("不一致：" + x)
    print("核对 %d 行：%s" % (len(cues), "全部一致" if not bad else "%d 处不一致" % len(bad)))
    return 1 if bad else 0


def _line(dur, seed):
    return K.tone(170 + 23 * seed, dur, 0.4, RATE)


def make_demo(out):
    os.makedirs(out, exist_ok=True)
    slots = [(0.5, 3.0), (3.5, 6.0), (6.5, 9.5), (10.0, 12.0)]
    K.write_srt(os.path.join(out, "source.srt"), [(a, b, "Line %d" % (i + 1)) for i, (a, b) in enumerate(slots)])
    durs = [2.4, 2.4, 3.8, 1.9]  # line 3 runs 0.8 s past its slot and over line 4
    for i, d in enumerate(durs, 1):
        K.write_wav(os.path.join(out, "lines", "%03d.wav" % i), _line(d, i), RATE)
    return out


def cmd_demo(a):
    make_demo(a.output)
    print("wrote demo source.srt and 4 line WAVs to %s (stand-in tones, not speech)" % a.output)
    return 0


def cmd_selftest(a):
    import contextlib, tempfile
    d = tempfile.mkdtemp()
    make_demo(d + "/demo")
    ns = argparse.Namespace(source=d + "/demo/source.srt", lines=d + "/demo/lines", output=d + "/o", fps=25, start_tc="01:00:00:00", tail=0.5)
    with contextlib.redirect_stdout(io.StringIO()) as buf:
        cmd_build(ns)
    assert "重叠" in buf.getvalue(), buf.getvalue()
    assert open(d + "/o/cues.edl").read().count("AX") == 4
    with contextlib.redirect_stdout(io.StringIO()):
        assert cmd_verify(argparse.Namespace(source=ns.source, out=d + "/o", fps=25, start_tc="01:00:00:00")) == 0
    assert tc_of(parse_tc("01:00:02:12", 25), 25) == "01:00:02:12"
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="stem_handoff.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", required=True); d.set_defaults(fn=cmd_demo)
    b = s.add_parser("build"); b.add_argument("--source", required=True); b.add_argument("--lines", required=True)
    b.add_argument("-o", "--output"); b.add_argument("--fps", type=int, default=25, choices=[24, 25, 30])
    b.add_argument("--start-tc", default="01:00:00:00", dest="start_tc"); b.add_argument("--tail", type=float, default=0.5)
    b.set_defaults(fn=cmd_build)
    v = s.add_parser("verify"); v.add_argument("--source", required=True); v.add_argument("--out", required=True)
    v.add_argument("--fps", type=int, default=25, choices=[24, 25, 30]); v.add_argument("--start-tc", default="01:00:00:00", dest="start_tc")
    v.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
