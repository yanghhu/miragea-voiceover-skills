#!/usr/bin/env python3
"""Multi-language dub matrix check (多语言配音版本核对): one video, several language versions. Each language has a folder of line files
(one WAV per subtitle line, numbered like the source SRT). This script lines every language up against the same source SRT and prints a
matrix: which lines are missing, empty or longer than the time slot of the source line, in each language, plus sample rate mismatches
between language folders. Nothing is changed; the result is a matrix.csv, a per-language summary and a report.

  python3 scripts/voice_langs.py selftest
  python3 scripts/voice_langs.py demo -o DIR                  # 6-line source SRT and 3 language folders (en, ja, es) of synthetic files
  python3 scripts/voice_langs.py check FILE.srt LANGS_DIR -o OUT [--tolerance 0.15] [--threshold -45]
  python3 scripts/voice_langs.py verify FILE.srt LANGS_DIR OUT [--tolerance 0.15] [--threshold -45]

LANGS_DIR has one sub-folder per language (the folder name is the language label, for example en, ja, 西班牙语). Line files are matched to
subtitle lines by the first number in the file name. ratio = voiced length / slot length of the source line. Status per cell: OK when the
ratio is within 1 plus or minus the tolerance and not above it, 超长 when it is above 1 plus the tolerance, 偏短 when below 1 minus the
tolerance, 缺 when no file has the number, 空 when the file has no sound above the threshold. check writes OUT/matrix.csv (one row per
line, one column per language), OUT/lang_summary.csv, OUT/redo_by_lang.txt and OUT/report.md. The script only measures: it does not
translate, rewrite lines, cut audio or edit the SRT. Any PCM WAV (8/16/24/32-bit). Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, math, os, re, sys, wave, array

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
FRAME = 0.01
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

def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)

def speechlike(seconds, rate=24000, seed=1):
    out = []
    for i in range(int(seconds * rate)):
        t = i / float(rate)
        syl = max(0.0, math.sin(2 * math.pi * 3.2 * t + seed)) ** 0.5
        s = sum(math.sin(2 * math.pi * 140 * k * t + k) / k for k in (1, 2, 3, 4, 5)) / 2.3
        out.append(0.3 * syl * s)
    return out

def wav_rate(path):
    try:
        with wave.open(path, "rb") as w:
            return w.getframerate()
    except (wave.Error, EOFError, OSError):
        raise K.KitError("%s 不是标准库能读取的 PCM WAV 文件（支持 8/16/24/32 位整数 PCM）。" % path)


def lang_dirs(root):
    if not os.path.isdir(root):
        raise K.KitError("找不到文件夹：%s" % root)
    out = [d for d in sorted(os.listdir(root)) if os.path.isdir(os.path.join(root, d))]
    if not out:
        raise K.KitError("%s 下没有语言子文件夹（每种语言一个文件夹，如 en、ja）。" % root)
    return out


def analyse(cues, root, threshold, tol):
    langs = lang_dirs(root)
    table = {}
    rates = {}
    for lg in langs:
        folder = os.path.join(root, lg)
        clips = find_clips(folder)
        col = []
        for i, (s, e, text) in enumerate(cues):
            slot = max(1e-6, e - s)
            f = clips.get(i + 1)
            if f is None:
                col.append(("缺", "", "")); continue
            p = os.path.join(folder, f)
            x, rate = read_float(p)
            rates.setdefault(lg, set()).add(rate)
            dur = voiced_length(x, rate, threshold)
            ratio = dur / slot
            if dur == 0:
                st = "空"
            elif ratio > 1 + tol:
                st = "超长"
            elif ratio < 1 - tol:
                st = "偏短"
            else:
                st = "OK"
            col.append((st, "%.2f" % dur, "%.2f" % ratio))
        table[lg] = col
    return langs, table, rates


def build_rows(cues, langs, table):
    head = ["序号", "字幕开始秒", "槽位秒", "字幕文字"]
    for lg in langs:
        head += [lg + "状态", lg + "有声秒", lg + "比值"]
    rows = []
    for i, (s, e, text) in enumerate(cues):
        r = [i + 1, "%.2f" % s, "%.2f" % (e - s), text]
        for lg in langs:
            r += list(table[lg][i])
        rows.append(r)
    return head, rows


def summary(langs, table, rates):
    out = []
    for lg in langs:
        cnt = {}
        for st, _, _ in table[lg]:
            cnt[st] = cnt.get(st, 0) + 1
        rs = sorted(rates.get(lg, []))
        out.append([lg, len(table[lg]), cnt.get("OK", 0), cnt.get("超长", 0), cnt.get("偏短", 0), cnt.get("缺", 0), cnt.get("空", 0), "/".join(str(v) for v in rs)])
    return out


SUM_HEAD = ["语言", "字幕条数", "OK", "超长", "偏短", "缺", "空", "采样率Hz"]


def cmd_check(a):
    cues = parse_srt(a.srt)
    langs, table, rates = analyse(cues, a.langs, a.threshold, a.tolerance)
    head, rows = build_rows(cues, langs, table)
    sm = summary(langs, table, rates)
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "matrix.csv"), head, rows)
    write_csv(os.path.join(a.output, "lang_summary.csv"), SUM_HEAD, sm)
    redo = []
    for lg in langs:
        for i, (st, dur, ratio) in enumerate(table[lg]):
            if st != "OK":
                redo.append("%s 第%d条 %s（槽位%.2f秒，有声%s秒）：%s" % (lg, i + 1, st, cues[i][1] - cues[i][0], dur or "-", cues[i][2]))
    open(os.path.join(a.output, "redo_by_lang.txt"), "w", encoding="utf-8").write("\n".join(redo) + ("\n" if redo else ""))
    allrates = sorted({r for v in rates.values() for r in v})
    md = ["# 多语言配音版本核对报告", "", "源字幕 %d 条，语言 %d 种：%s；容差 %d%%，阈值 %g dBFS。" % (len(cues), len(langs), "、".join(langs), int(a.tolerance * 100), a.threshold), "",
          "| " + " | ".join(SUM_HEAD) + " |", "|" + "---|" * len(SUM_HEAD)]
    for r in sm:
        md.append("| " + " | ".join(str(v) for v in r) + " |")
    md += ["", "## 需要处理", ""] + (["- " + x for x in redo] or ["- 没有。"])
    if len(allrates) > 1:
        md += ["", "## 采样率不一致", "", "- 各语言文件夹的采样率不同（%s Hz），拼轨前请统一。" % "、".join(str(v) for v in allrates)]
    md += ["", "说明：只测量，不翻译、不改稿、不改音频；超长的行请缩短译文或调高 speed 后重配，再核对一遍。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    for r in sm:
        print("%s：共%d条 OK %d 超长 %d 偏短 %d 缺 %d 空 %d 采样率 %s" % tuple(r))
    print("需要处理 %d 处；输出：%s/matrix.csv、lang_summary.csv、redo_by_lang.txt、report.md" % (len(redo), a.output))
    return 0


def read_csv(path):
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            return list(csv.reader(f))[1:]
    except OSError:
        raise K.KitError("找不到：%s" % path)


def cmd_verify(a):
    cues = parse_srt(a.srt)
    langs, table, rates = analyse(cues, a.langs, a.threshold, a.tolerance)
    head, rows = build_rows(cues, langs, table)
    old = read_csv(os.path.join(a.output, "matrix.csv"))
    ok = [list(map(str, r)) for r in rows] == old
    print("字幕 %d 条，语言 %d 种，报告 %d 行" % (len(rows), len(langs), len(old)))
    print("核对通过：重新测量的结果与报告一致" if ok else "核对失败：重新测量的结果与报告不一致（阈值、容差或文件不同？）")
    return 0 if ok else 1


DEMO_CUES = [(0.5, 3.0, "大家好，欢迎收看今天的节目。"), (3.4, 6.4, "先看第一个问题。"), (6.8, 9.0, "这一句要换成别的语言。"),
             (9.4, 12.4, "第四句的长度刚好合适。"), (12.8, 16.0, "第五句比较长，需要留意。"), (16.4, 18.4, "好，今天就到这里，再见。")]
# voiced seconds per language folder; None = no file; 0 = silent file
DEMO_LEN = {"en": [2.4, 2.9, 2.2, 3.0, 3.1, 2.0], "ja": [2.6, 3.0, 2.3, 3.1, 4.2, None], "es": [2.5, 3.0, 2.1, 0, 3.2, 2.0]}


def cmd_demo(a):
    rate = 24000
    for lg, lens in DEMO_LEN.items():
        d = os.path.join(a.output, "langs", lg)
        os.makedirs(d, exist_ok=True)
        r = 16000 if lg == "es" else rate
        for k, sec in enumerate(lens):
            if sec is None:
                continue
            x = [0.0] * int(0.15 * r) + (speechlike(sec, r, seed=k + 1) if sec else [0.0] * int(0.3 * r)) + [0.0] * int(0.2 * r)
            K.write_wav(os.path.join(d, "%03d.wav" % (k + 1)), array.array("h", [int(round(max(-1, min(1, v)) * 32767)) for v in x]), r)
    with open(os.path.join(a.output, "cues.srt"), "w", encoding="utf-8", newline="\n") as f:
        for i, (s, e, t) in enumerate(DEMO_CUES):
            f.write("%d\n%s --> %s\n%s\n\n" % (i + 1, K.ts(s), K.ts(e), t))
    print("wrote %s（cues.srt 6 条字幕；langs/en、ja、es 三个语言文件夹的合成示例：ja 第5条超长且缺第6条，es 第4条是静音文件且采样率为 16000）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile, io, contextlib
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/cues.srt", langs=d + "/langs", output=d + "/o", threshold=-45.0, tolerance=0.15)
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_check(ns)
    sm = {r[0]: r for r in read_csv(d + "/o/lang_summary.csv")}
    assert sm["en"][2] == "6", sm
    assert sm["ja"][3] == "1" and sm["ja"][5] == "1", sm
    assert sm["es"][6] == "1", sm
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_langs.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="langs_demo"); d.set_defaults(fn=cmd_demo)
    for name, fn in (("check", cmd_check), ("verify", cmd_verify)):
        c = s.add_parser(name); c.add_argument("srt"); c.add_argument("langs")
        if name == "check":
            c.add_argument("-o", "--output", default="langs_out")
        else:
            c.add_argument("output")
        c.add_argument("--threshold", type=float, default=-45.0); c.add_argument("--tolerance", type=float, default=0.15)
        c.set_defaults(fn=fn)
    a = p.parse_args()
    if hasattr(a, "threshold") and not -80 <= a.threshold <= -10:
        raise K.KitError("--threshold 请写在 -80 到 -10 之间（单位 dBFS），例如 -45。")
    if hasattr(a, "tolerance") and not 0 <= a.tolerance <= 1:
        raise K.KitError("--tolerance 请写在 0 到 1 之间，例如 0.15。")
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
