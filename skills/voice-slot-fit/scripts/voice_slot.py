#!/usr/bin/env python3
"""Dub slot fit check (配音时长对齐检查): the finished lines of a dub are one WAV file per subtitle line; compare each file's voiced length
with the time slot of its line in the original SRT, so a line that is longer than the original (it will run into the next line, or cannot be
lip-synced to the picture) is found before the track is assembled. Nothing is changed; the result is a report and a redo list.

  python3 scripts/voice_slot.py selftest
  python3 scripts/voice_slot.py demo -o DIR                       # a 6-line sample SRT and 6 synthetic line files, no key, no network
  python3 scripts/voice_slot.py check FILE.srt CLIPS_DIR -o OUT [--tolerance 0.10] [--base-speed 1.0] [--strict]
  python3 scripts/voice_slot.py verify FILE.srt CLIPS_DIR OUT [--tolerance 0.10] [--base-speed 1.0]

Line files are matched to subtitle lines by the first number in the file name (001.wav, line_2.wav, 3-hello.wav). The voiced length of a
file is measured from the first to the last 10 ms frame above --threshold dBFS (default -45), so silence at the head or tail of a file does
not count. ratio = voiced length / slot length of the line. A line is 偏长 when ratio is above 1 plus --tolerance, 偏短 when it is below 1
minus --tolerance, 缺文件 when no file has its number, and 合适 otherwise. A 偏长 line whose extra length still fits into the silent gap
before the next subtitle line is marked 偏长但可借空隙 (it fits only if you accept shifting into the gap). For 偏长 and 偏短 lines the
suggested speed is base-speed times ratio, kept inside 0.25 to 4; it is an estimate for a first retry, so listen again after redoing the line.
check writes OUT/slot_report.csv, OUT/redo.txt and OUT/report.md; verify recomputes everything and compares with the files. The script only
measures: it does not translate, rewrite lines, move or cut audio, or edit the SRT. Any PCM WAV (8/16/24/32-bit). Exit code 0 unless --strict
is given and a problem was found. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, math, os, re, sys, wave, array

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
FRAME = 0.01
HEAD = ["序号", "字幕开始秒", "字幕结束秒", "槽位秒", "文件", "配音有声秒", "比值", "状态", "建议speed", "字幕文字"]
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



def voiced_length(x, rate, threshold_db):
    n = max(1, int(round(FRAME * rate)))
    lim = 10 ** (threshold_db / 20.0)
    idx = []
    for k in range(0, len(x) - n + 1, n):
        seg = x[k:k + n]
        if math.sqrt(sum(v * v for v in seg) / n) > lim:
            idx.append(k // n)
    if not idx:
        return 0.0
    return (idx[-1] - idx[0] + 1) * FRAME


def find_clips(folder):
    if not os.path.isdir(folder):
        raise K.KitError("找不到文件夹：%s" % folder)
    found = {}
    for f in sorted(os.listdir(folder)):
        if not f.lower().endswith(".wav"):
            continue
        m = re.search(r"\d+", f)
        if m:
            found.setdefault(int(m.group()), f)
    return found


def analyse(cues, folder, threshold, tol, base):
    clips = find_clips(folder)
    rows = []
    for i, (s, e, text) in enumerate(cues):
        slot = max(1e-6, e - s)
        gap = max(0.0, cues[i + 1][0] - e) if i + 1 < len(cues) else 0.0
        f = clips.get(i + 1)
        if f is None:
            rows.append([i + 1, "%.2f" % s, "%.2f" % e, "%.2f" % slot, "", "", "", "缺文件", "", text])
            continue
        x, rate = read_float(os.path.join(folder, f))
        dur = voiced_length(x, rate, threshold)
        ratio = dur / slot
        if ratio > 1 + tol:
            st = "偏长但可借空隙" if dur <= slot + gap else "偏长"
        elif ratio < 1 - tol:
            st = "偏短"
        else:
            st = "合适"
        sp = ""
        if st != "合适":
            sp = "%.2f" % max(0.25, min(4.0, base * ratio))
        rows.append([i + 1, "%.2f" % s, "%.2f" % e, "%.2f" % slot, f, "%.2f" % dur, "%.2f" % ratio, st, sp, text])
    extra = sorted(set(clips) - set(range(1, len(cues) + 1)))
    return rows, extra


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def cmd_check(a):
    cues = parse_srt(a.srt)
    rows, extra = analyse(cues, a.clips, a.threshold, a.tolerance, a.base_speed)
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "slot_report.csv"), HEAD, rows)
    redo = ["第%s条 建议speed=%s 槽位%s秒 实际%s秒：%s" % (r[0], r[8], r[3], r[5], r[9]) for r in rows if r[7] in ("偏长", "偏长但可借空隙", "偏短")]
    open(os.path.join(a.output, "redo.txt"), "w", encoding="utf-8").write("\n".join(redo) + ("\n" if redo else ""))
    cnt = {}
    for r in rows:
        cnt[r[7]] = cnt.get(r[7], 0) + 1
    md = ["# 配音时长对齐报告", "",
          "字幕 %d 条，配音文件夹 %s；容差 %d%%，阈值 %g dBFS，基准 speed %g。" % (len(cues), a.clips, int(a.tolerance * 100), a.threshold, a.base_speed), "",
          "| 状态 | 条数 |", "|---|---|"]
    for k in ("合适", "偏长", "偏长但可借空隙", "偏短", "缺文件"):
        md.append("| %s | %d |" % (k, cnt.get(k, 0)))
    md += ["", "## 需要处理的字幕条", ""]
    todo = [r for r in rows if r[7] != "合适"]
    for r in todo:
        md.append("- 第 %s 条 %s：槽位 %s 秒，配音 %s 秒，建议 speed %s：%s" % (r[0], r[7], r[3], r[5] or "-", r[8] or "-", r[9]))
    if not todo:
        md.append("- 没有。")
    md += ["", "## 多余的文件编号", ""]
    md += ["- 编号 %d 在字幕里没有对应条目" % n for n in extra] or ["- 没有。"]
    md += ["", "说明：只测量每个文件的有声长度，不翻译、不改稿、不改音频、不改字幕；建议 speed 是估算，重配后请再检查一遍。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    for r in rows:
        print("第%s条 槽位%s秒 配音%s秒 比值%s %s%s" % (r[0], r[3], r[5] or "-", r[6] or "-", r[7], (" 建议speed=" + r[8]) if r[8] else ""))
    for n in extra:
        print("多余文件编号：%d" % n)
    print("共 %d 条字幕：%s" % (len(rows), "、".join("%s %d" % (k, v) for k, v in cnt.items())))
    print("输出：%s/slot_report.csv、redo.txt、report.md" % a.output)
    bad = len(todo) + len(extra)
    return 1 if (a.strict and bad) else 0


def read_csv(path):
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            return list(csv.reader(f))[1:]
    except OSError:
        raise K.KitError("找不到：%s" % path)


def cmd_verify(a):
    cues = parse_srt(a.srt)
    rows, extra = analyse(cues, a.clips, a.threshold, a.tolerance, a.base_speed)
    old = read_csv(os.path.join(a.output, "slot_report.csv"))
    ok = [list(map(str, r)) for r in rows] == old
    print("字幕 %d 条，报告 %d 行" % (len(rows), len(old)))
    print("核对通过：重新测量的结果与报告一致" if ok else "核对失败：重新测量的结果与报告不一致（阈值、容差或文件不同？）")
    return 0 if ok else 1


def speechlike(seconds, rate=24000, seed=1):
    out = []
    for i in range(int(seconds * rate)):
        t = i / float(rate)
        syl = max(0.0, math.sin(2 * math.pi * 3.2 * t + seed)) ** 0.5
        s = sum(math.sin(2 * math.pi * 140 * k * t + k) / k for k in (1, 2, 3, 4, 5)) / 2.3
        out.append(0.3 * syl * s)
    return out


DEMO_CUES = [(0.5, 3.0, "大家好，欢迎收看今天的节目。"), (3.4, 6.4, "先看第一个问题，配音为什么比原片长。"), (6.8, 9.0, "这一句配得稍微长了一点。"),
             (9.4, 12.4, "第四句的长度刚好合适。"), (12.8, 16.0, "第五句配得太短，后面空了一大截。"), (16.4, 18.4, "好，今天就到这里，再见。")]
# voiced seconds of each synthetic line file; line 6 has no file; line 7 is an extra file
DEMO_LEN = [2.4, 4.4, 2.5, 3.2, 1.6, None]


def cmd_demo(a):
    d = os.path.join(a.output, "clips")
    os.makedirs(d, exist_ok=True)
    rate = 24000
    for k, sec in enumerate(DEMO_LEN):
        if sec is None:
            continue
        x = [0.0] * int(0.15 * rate) + speechlike(sec, rate, seed=k + 1) + [0.0] * int(0.2 * rate)
        K.write_wav(os.path.join(d, "%03d.wav" % (k + 1)), array.array("h", [int(round(max(-1, min(1, v)) * 32767)) for v in x]), rate)
    with open(os.path.join(a.output, "cues.srt"), "w", encoding="utf-8", newline="\n") as f:
        for i, (s, e, t) in enumerate(DEMO_CUES):
            f.write("%d\n%s --> %s\n%s\n\n" % (i + 1, K.ts(s), K.ts(e), t))
    print("wrote %s（cues.srt 6 条字幕，clips/ 5 个合成示例配音文件：第2条偏长，第3条偏长但能借空隙，第5条偏短，第6条没有文件）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile, io, contextlib
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/cues.srt", clips=d + "/clips", output=d + "/o", threshold=-45.0, tolerance=0.10, base_speed=1.0, strict=False)
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_check(ns)
    st = [r[7] for r in read_csv(d + "/o/slot_report.csv")]
    assert st == ["合适", "偏长", "偏长但可借空隙", "合适", "偏短", "缺文件"], st
    assert [t for _, _, t in parse_srt(d + "/cues.srt")][0].startswith("大家好")
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_slot.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="slot_demo"); d.set_defaults(fn=cmd_demo)
    for name, fn in (("check", cmd_check), ("verify", cmd_verify)):
        c = s.add_parser(name); c.add_argument("srt"); c.add_argument("clips")
        if name == "check":
            c.add_argument("-o", "--output", default="slot_out"); c.add_argument("--strict", action="store_true")
        else:
            c.add_argument("output")
        c.add_argument("--threshold", type=float, default=-45.0); c.add_argument("--tolerance", type=float, default=0.10)
        c.add_argument("--base-speed", type=float, default=1.0); c.set_defaults(fn=fn)
    a = p.parse_args()
    if hasattr(a, "threshold") and not -80 <= a.threshold <= -10:
        raise K.KitError("--threshold 请写在 -80 到 -10 之间（单位 dBFS），例如 -45。")
    if hasattr(a, "tolerance") and not 0 <= a.tolerance <= 1:
        raise K.KitError("--tolerance 请写在 0 到 1 之间，例如 0.10。")
    if hasattr(a, "base_speed") and not 0.25 <= a.base_speed <= 4:
        raise K.KitError("--base-speed 请写在 0.25 到 4 之间。")
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
