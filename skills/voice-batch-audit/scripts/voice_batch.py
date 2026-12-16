#!/usr/bin/env python3
"""Per-line dub batch audit (配音批量产物检查): after a script has been voiced line by line into a folder of WAV files, check that every
line has a usable file before the files are joined into one track. Lists missing files, empty or unreadable files, files that are all
silence, files that are much shorter (possibly cut off) or longer than the rest for the same amount of text, files whose sample rate,
channels or bit depth differ from the majority, and files in the folder that match no line. Nothing is changed; the result is a report
and a list of line numbers to regenerate.

  python3 scripts/voice_batch.py selftest
  python3 scripts/voice_batch.py demo -o DIR                       # an 8-line script and a folder of synthetic WAVs with planted problems, no key, no network
  python3 scripts/voice_batch.py check LINES.txt WAVDIR -o OUT [--pattern "{n:03d}.wav"] [--short 0.5] [--long 2.0] [--strict]
  python3 scripts/voice_batch.py verify LINES.txt WAVDIR OUT [--pattern "{n:03d}.wav"] [--short 0.5] [--long 2.0]

LINES.txt: one line of script per row, UTF-8, numbered from 1 in the order of the rows (blank rows and rows starting with # are skipped).
--pattern: how line number n maps to a file name inside WAVDIR (Python format, default {n:03d}.wav, so line 1 is 001.wav). Units of a line =
Chinese characters + English words + digit groups. Seconds per unit is compared with the median of all readable files: ratio below --short
is 偏短, above --long is 偏长 (a hint, not a verdict: a very short line can legitimately be fast). Files shorter than --min-units units
are not compared. Silence = every 10 ms frame below --threshold dBFS. check writes OUT/batch.csv, OUT/report.md and OUT/redo.txt; verify
recomputes and compares. It only inspects files: it does not judge the voice, wording or acting and does not touch the audio.
PCM WAV only. Exit 0 unless --strict is given and something is wrong. Python 3.9+ standard library only. MIT licence.
"""
import argparse, array, csv, math, os, re, sys, wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
HEAD = ["序号", "文件", "字数", "秒数", "每字秒", "相对中位数", "格式", "状态", "文字"]
UNIT = re.compile(r"[\u3400-\u9fff]|[A-Za-z]+(?:'[A-Za-z]+)?|\d+(?:[.,]\d+)*")


def units(text):
    return len(UNIT.findall(text))


def read_lines(path):
    try:
        raw = open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n")
    except OSError:
        raise K.KitError("找不到文件：%s" % path)
    except UnicodeDecodeError:
        raise K.KitError("%s 不是 UTF-8 文本，请先另存为 UTF-8。" % path)
    out = [l.strip() for l in raw.split("\n") if l.strip() and not l.strip().startswith("#")]
    if not out:
        raise K.KitError("%s 里没有可用的句子。" % path)
    return out


def inspect(path, threshold_db):
    """-> (state, seconds, fmt) with state in ok / empty / unreadable / silent."""
    if os.path.getsize(path) == 0:
        return "empty", 0.0, ""
    try:
        w = wave.open(path, "rb")
    except (wave.Error, EOFError, OSError):
        return "unreadable", 0.0, ""
    with w:
        ch, sw, rate, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    fmt = "%dHz/%d声道/%d位" % (rate, ch, sw * 8)
    secs = n / float(rate) if rate else 0.0
    if n == 0 or sw not in (1, 2, 3, 4):
        return ("empty" if n == 0 else "unreadable"), secs, fmt
    if sw == 2:
        vals = array.array("h", raw)
        scale = 32768.0
    elif sw == 1:
        vals = [b - 128 for b in raw]
        scale = 128.0
    elif sw == 3:
        vals = [int.from_bytes(raw[i:i + 3], "little", signed=True) for i in range(0, len(raw) - 2, 3)]
        scale = 8388608.0
    else:
        vals = array.array("i", raw)
        scale = 2147483648.0
    step = max(1, int(rate * 0.01) * ch)
    lim = 10 ** (threshold_db / 20.0)
    loud = False
    for i in range(0, len(vals), step):
        seg = vals[i:i + step]
        if math.sqrt(sum(v * v for v in seg) / len(seg)) / scale >= lim:
            loud = True
            break
    return ("ok" if loud else "silent"), secs, fmt


def analyse(lines, wavdir, pattern, short, long_, min_units, threshold):
    if not os.path.isdir(wavdir):
        raise K.KitError("找不到文件夹：%s" % wavdir)
    recs = []
    for i, text in enumerate(lines, 1):
        try:
            name = pattern.format(n=i)
        except (KeyError, IndexError, ValueError):
            raise K.KitError("--pattern 写法不对，请用 {n} 代表序号，例如 {n:03d}.wav。")
        p = os.path.join(wavdir, name)
        if not os.path.isfile(p):
            recs.append([i, name, text, "missing", 0.0, ""])
        else:
            st, secs, fmt = inspect(p, threshold)
            recs.append([i, name, text, st, secs, fmt])
    ok = [r for r in recs if r[3] == "ok" and units(r[2]) >= min_units and r[4] > 0]
    per = sorted(r[4] / units(r[2]) for r in ok)
    median = None
    if per:
        mid = len(per) // 2
        median = per[mid] if len(per) % 2 else (per[mid - 1] + per[mid]) / 2.0
    fmts = {}
    for r in recs:
        if r[5] and r[3] in ("ok", "silent"):
            fmts[r[5]] = fmts.get(r[5], 0) + 1
    major = max(fmts, key=lambda k: (fmts[k], k)) if fmts else ""
    label = {"missing": "缺文件", "empty": "空文件", "unreadable": "读不开", "silent": "全静音"}
    rows = []
    for i, name, text, st, secs, fmt in recs:
        n = units(text)
        sec_s = "%.2f" % secs if secs else ""
        per_s = ratio_s = ""
        status = label.get(st, "")
        if st == "ok":
            if n >= 1 and secs > 0:
                per_s = "%.3f" % (secs / n)
            if median and n >= min_units:
                ratio = (secs / n) / median
                ratio_s = "%.2f" % ratio
                if ratio < short:
                    status = "偏短"
                elif ratio > long_:
                    status = "偏长"
        if not status and fmt and major and fmt != major:
            status = "格式不同"
        if not status:
            status = "正常"
        rows.append([i, name, n, sec_s, per_s, ratio_s, fmt, status, text])
    known = set()
    for i in range(1, len(lines) + 1):
        known.add(pattern.format(n=i))
    extras = sorted(f for f in os.listdir(wavdir) if f.lower().endswith(".wav") and f not in known)
    return rows, extras, median, major


def cmd_check(a):
    lines = read_lines(a.lines)
    rows, extras, median, major = analyse(lines, a.wavdir, a.pattern, a.short, a.long, a.min_units, a.threshold)
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "batch.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEAD)
        w.writerows(rows)
    cnt = {}
    for r in rows:
        cnt[r[7]] = cnt.get(r[7], 0) + 1
    redo = [r[0] for r in rows if r[7] != "正常"]
    with open(os.path.join(a.output, "redo.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("".join("%d\n" % n for n in redo))
    md = ["# 配音批量产物检查报告", "",
          "句子 %d 条，文件夹里多出 %d 个未对应的 WAV；多数文件格式 %s；每字秒数中位数 %s；偏短线 %.2f 倍，偏长线 %.2f 倍。" % (
              len(rows), len(extras), major or "无", ("%.3f" % median) if median else "无", a.short, a.long), "",
          "| 状态 | 条数 |", "|---|---|"]
    for k in ("正常", "缺文件", "空文件", "读不开", "全静音", "偏短", "偏长", "格式不同"):
        md.append("| %s | %d |" % (k, cnt.get(k, 0)))
    md += ["", "## 需要处理的句子", ""]
    for r in rows:
        if r[7] != "正常":
            extra = "" if not r[5] else "，每字秒是中位数的 %s 倍" % r[5]
            md.append("- 第 %s 句（%s）%s%s：%s" % (r[0], r[1], r[7], extra, r[8]))
    if not redo:
        md.append("- 没有。")
    md += ["", "## 多出来的文件", ""]
    md += ["- %s" % e for e in extras] or ["- 没有。"]
    md += ["", "说明：偏短、偏长只是提示，很短的句子本来就可能说得快；只检查文件，不判断音色、文字和表演，不改音频。redo.txt 是建议重配的序号，每行一个。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    for r in rows:
        print("第%s句 %s %s字 %s秒 %s %s" % (r[0], r[1], r[2], r[3] or "-", r[6] or "-", r[7]))
    for e in extras:
        print("多余文件 %s" % e)
    print("共 %d 句：%s；多余文件 %d 个" % (len(rows), "、".join("%s %d" % (k, v) for k, v in cnt.items()), len(extras)))
    print("输出：%s/batch.csv、report.md、redo.txt" % a.output)
    return 1 if (a.strict and (redo or extras)) else 0


def cmd_verify(a):
    lines = read_lines(a.lines)
    rows, extras, median, major = analyse(lines, a.wavdir, a.pattern, a.short, a.long, a.min_units, a.threshold)
    p = os.path.join(a.output, "batch.csv")
    try:
        with open(p, encoding="utf-8-sig", newline="") as f:
            old = list(csv.reader(f))[1:]
    except OSError:
        raise K.KitError("找不到：%s" % p)
    ok = [[str(x) for x in r] for r in rows] == old
    print("句子 %d 条，报告 %d 行；多余文件 %d 个" % (len(rows), len(old), len(extras)))
    print("核对通过：重新检查的结果与报告一致" if ok else "核对失败：重新检查的结果与报告不一致（文件有变动或参数不同？）")
    return 0 if ok else 1


DEMO_LINES = ["大家好，欢迎收看今天的节目。", "先看第一个问题，配音为什么会漏句。", "这一句的文件没有生成出来。", "第四句的文件采样率和别的不一样。",
              "第五句的文件是空的，大小为零。", "这一句字数很多，但是声音只有一小截，像是中途被截断了。", "第七句文件有，可是整段都是静音。", "好，今天就到这里，再见。"]


def speechlike(seconds, rate=24000, seed=1):
    out = []
    for i in range(int(seconds * rate)):
        t = i / float(rate)
        syl = max(0.0, math.sin(2 * math.pi * 3.2 * t + seed)) ** 0.5
        s = sum(math.sin(2 * math.pi * 140 * k * t + k) / k for k in (1, 2, 3, 4, 5)) / 2.3
        out.append(0.3 * syl * s)
    return out


def cmd_demo(a):
    d = os.path.join(a.output, "wavs")
    os.makedirs(d, exist_ok=True)

    def put(n, secs, rate=24000, silent=False):
        x = [0.0] * int(secs * rate) if silent else speechlike(secs, rate, seed=n)
        K.write_wav(os.path.join(d, "%03d.wav" % n), array.array("h", [int(round(max(-1, min(1, v)) * 32767)) for v in x]), rate)
    for n, u in ((1, 2.6), (2, 3.3), (4, 3.4), (6, 0.8), (7, 3.0), (8, 2.0)):
        if n == 4:
            put(n, u, rate=16000)
        elif n == 6:
            put(n, u)
        elif n == 7:
            put(n, u, silent=True)
        else:
            put(n, u)
    open(os.path.join(d, "005.wav"), "wb").close()
    put(99, 1.0)
    with open(os.path.join(a.output, "lines.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(DEMO_LINES) + "\n")
    print("wrote %s（lines.txt 8 句，wavs/ 里：第3句缺文件、第4句采样率不同、第5句空文件、第6句偏短、第7句全静音，另有一个多余的 099.wav）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile, io, contextlib
    d = tempfile.mkdtemp()
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(lines=d + "/lines.txt", wavdir=d + "/wavs", output=d + "/o", pattern="{n:03d}.wav", short=0.5, long=2.0, min_units=4, threshold=-60.0, strict=False)
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_check(ns)
    with open(d + "/o/batch.csv", encoding="utf-8-sig", newline="") as f:
        st = [r[7] for r in list(csv.reader(f))[1:]]
    assert st == ["正常", "正常", "缺文件", "格式不同", "空文件", "偏短", "全静音", "正常"], st
    assert units("Hello world 2026年12月") == 6
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_batch.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="batch_demo"); d.set_defaults(fn=cmd_demo)
    for name, fn in (("check", cmd_check), ("verify", cmd_verify)):
        c = s.add_parser(name); c.add_argument("lines"); c.add_argument("wavdir")
        if name == "check":
            c.add_argument("-o", "--output", default="batch_out"); c.add_argument("--strict", action="store_true")
        else:
            c.add_argument("output")
        c.add_argument("--pattern", default="{n:03d}.wav"); c.add_argument("--short", type=float, default=0.5)
        c.add_argument("--long", type=float, default=2.0); c.add_argument("--min-units", type=int, default=4)
        c.add_argument("--threshold", type=float, default=-60.0); c.set_defaults(fn=fn)
    a = p.parse_args()
    if hasattr(a, "short") and not (0 < a.short < 1.0 < a.long):
        raise K.KitError("--short 要在 0 到 1 之间，--long 要大于 1。")
    if hasattr(a, "threshold") and not -90 <= a.threshold <= -20:
        raise K.KitError("--threshold 请写在 -90 到 -20 之间（单位 dBFS），例如 -60。")
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
