#!/usr/bin/env python3
"""Repeated-narration check (配音重复旁白检查): read the subtitle file (SRT) of a dub and list lines whose text is identical or nearly
identical to another line, and phrases doubled inside one line. With a finished dubbing track (WAV) it also compares the loudness shape of
the two voiced stretches, so you can see whether the repeated line was really voiced twice. Nothing is changed; the result is a report.

  python3 scripts/voice_repeat.py selftest
  python3 scripts/voice_repeat.py demo -o DIR                     # a 7-line sample SRT and a matching synthetic dub track, no key, no network
  python3 scripts/voice_repeat.py check FILE.srt [DUB.wav] -o OUT [--similar 0.85] [--min-chars 4] [--window 30] [--strict]
  python3 scripts/voice_repeat.py verify FILE.srt [DUB.wav] OUT [--similar 0.85] [--min-chars 4] [--window 30]

Text is compared after dropping spaces and punctuation. Each line is compared with the next --window lines; lines shorter than --min-chars
characters are skipped, because short replies such as 好的 are repeated on purpose. A pair is 完全重复 when the cleaned text is equal and 相近
when difflib similarity is at least --similar (default 0.85). A phrase of at least 3 characters that appears twice in a row inside one line is
listed as 句内重复. With a WAV, the 10 ms RMS envelope of each line's time span is cut into 40 bins and compared by correlation; the value is a
hint that two stretches have the same loudness shape, not proof of identical audio. check writes OUT/repeats.csv, OUT/inline.csv and
OUT/report.md; verify recomputes everything and compares with the files. The script only reads and measures: it does not delete, merge or
re-voice anything. Mono mix of any PCM WAV (8/16/24/32-bit). Exit code 0 unless --strict is given and a repeat was found. Python 3.9+
standard library only. MIT licence.
"""
import argparse, csv, difflib, math, os, re, sys, wave, array

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
FRAME = 0.01
BINS = 40
HEAD = ["序号A", "序号B", "时间A", "时间B", "文字相似度", "类型", "声音相似度", "文字A", "文字B"]
HEAD_IN = ["序号", "字幕开始秒", "重复的片段", "文字"]
TS = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")
PUNCT = re.compile(r"[\s\u3000，。！？、；：“”‘’（）《》【】…—,.!?;:'\"()\[\]<>~·-]+")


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


def clean(t):
    return PUNCT.sub("", t).lower()


def envelope(x, rate, s, e):
    n = max(1, int(round(FRAME * rate)))
    i0, i1 = int(s * rate), min(len(x), int(e * rate))
    env = []
    for i in range(i0, i1 - n + 1, n):
        seg = x[i:i + n]
        env.append(math.sqrt(sum(v * v for v in seg) / n))
    if len(env) < BINS:
        return None
    out = []
    for b in range(BINS):
        a, c = b * len(env) // BINS, (b + 1) * len(env) // BINS
        out.append(sum(env[a:c]) / max(1, c - a))
    return out


def corr(p, q):
    mp, mq = sum(p) / len(p), sum(q) / len(q)
    num = sum((a - mp) * (b - mq) for a, b in zip(p, q))
    den = math.sqrt(sum((a - mp) ** 2 for a in p) * sum((b - mq) ** 2 for b in q))
    return num / den if den > 1e-12 else 0.0


def analyse(cues, audio, similar, min_chars, window):
    pairs, inline = [], []
    cl = [clean(t) for _, _, t in cues]
    for i in range(len(cues)):
        if len(cl[i]) < min_chars:
            continue
        m = re.search(r"(.{3,}?)\1", cl[i])
        if m:
            inline.append([i + 1, "%.2f" % cues[i][0], m.group(1), cues[i][2]])
        for j in range(i + 1, min(len(cues), i + 1 + window)):
            if len(cl[j]) < min_chars:
                continue
            r = 1.0 if cl[i] == cl[j] else difflib.SequenceMatcher(None, cl[i], cl[j]).ratio()
            if r < similar:
                continue
            snd = ""
            if audio is not None:
                ea = envelope(audio[0], audio[1], cues[i][0], cues[i][1])
                eb = envelope(audio[0], audio[1], cues[j][0], cues[j][1])
                snd = "无法比较" if ea is None or eb is None else "%.0f%%" % (max(0.0, corr(ea, eb)) * 100)
            pairs.append([i + 1, j + 1, "%.2f-%.2f" % (cues[i][0], cues[i][1]), "%.2f-%.2f" % (cues[j][0], cues[j][1]),
                          "%.0f%%" % (r * 100), "完全重复" if cl[i] == cl[j] else "相近", snd, cues[i][2], cues[j][2]])
    return pairs, inline


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def read_csv(path):
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            return list(csv.reader(f))[1:]
    except OSError:
        raise K.KitError("找不到：%s" % path)


def load(a):
    cues = parse_srt(a.srt)
    audio = read_float(a.wav) if a.wav else None
    return cues, audio


def cmd_check(a):
    cues, audio = load(a)
    pairs, inline = analyse(cues, audio, a.similar, a.min_chars, a.window)
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "repeats.csv"), HEAD, pairs)
    write_csv(os.path.join(a.output, "inline.csv"), HEAD_IN, inline)
    exact = len([p for p in pairs if p[5] == "完全重复"])
    md = ["# 配音重复旁白检查报告", "",
          "字幕 %d 条%s；相似度下限 %d%%，最短 %d 个字，向后比较 %d 条。" % (len(cues), "，配音轨 %.2f 秒" % (len(audio[0]) / float(audio[1])) if audio else "（未提供配音轨）", int(a.similar * 100), a.min_chars, a.window), "",
          "| 类型 | 数量 |", "|---|---|", "| 完全重复 | %d |" % exact, "| 相近 | %d |" % (len(pairs) - exact), "| 句内重复 | %d |" % len(inline), "",
          "## 重复或相近的字幕条", ""]
    for p in pairs:
        md.append("- 第 %s 条（%s 秒）与第 %s 条（%s 秒）%s，文字相似度 %s%s：%s" % (p[0], p[2], p[1], p[3], p[5], p[4], "，声音相似度 " + p[6] if p[6] else "", p[7]))
    if not pairs:
        md.append("- 没有。")
    md += ["", "## 句内重复", ""]
    for r in inline:
        md.append("- 第 %s 条（%s 秒）里“%s”连续出现两次：%s" % (r[0], r[1], r[2], r[3]))
    if not inline:
        md.append("- 没有。")
    md += ["", "说明：只读字幕和配音轨并给出提示，不删除、不合并、不重配；是否保留由你决定，声音相似度只表示两段声音的响度起伏相近。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    for p in pairs:
        print("第%s条与第%s条 %s 文字%s%s" % (p[0], p[1], p[5], p[4], " 声音" + p[6] if p[6] else ""))
    for r in inline:
        print("第%s条 句内重复：%s" % (r[0], r[2]))
    print("共 %d 条字幕：完全重复 %d 对，相近 %d 对，句内重复 %d 处" % (len(cues), exact, len(pairs) - exact, len(inline)))
    print("输出：%s/repeats.csv、inline.csv、report.md" % a.output)
    return 1 if (a.strict and (pairs or inline)) else 0


def cmd_verify(a):
    cues, audio = load(a)
    pairs, inline = analyse(cues, audio, a.similar, a.min_chars, a.window)
    old = read_csv(os.path.join(a.output, "repeats.csv"))
    old_i = read_csv(os.path.join(a.output, "inline.csv"))
    ok = [list(map(str, r)) for r in pairs] == old and [list(map(str, r)) for r in inline] == old_i
    print("重复对 %d，报告 %d 行；句内重复 %d 处，报告 %d 处" % (len(pairs), len(old), len(inline), len(old_i)))
    print("核对通过：重新比较的结果与报告一致" if ok else "核对失败：重新比较的结果与报告不一致（参数或文件不同？）")
    return 0 if ok else 1


def speechlike(seconds, rate=24000, seed=1):
    out = []
    for i in range(int(seconds * rate)):
        t = i / float(rate)
        syl = max(0.0, math.sin(2 * math.pi * (2.6 + 0.35 * seed) * t + seed * 1.7)) ** 0.5
        s = sum(math.sin(2 * math.pi * 140 * k * t + k) / k for k in (1, 2, 3, 4, 5)) / 2.3
        out.append(0.3 * syl * s)
    return out


DEMO_CUES = [(0.5, 3.4, "大家好，欢迎收看今天的节目。"), (3.8, 6.8, "先看第一个问题，配音为什么会重复。"), (7.2, 10.2, "先看第一个问题，配音为什么会重复。"),
             (10.6, 13.6, "这个问题很常见很常见，检查一下就能发现。"), (14.0, 16.8, "大家好，欢迎收看今天这期节目。"), (17.2, 19.0, "好的。"), (19.4, 22.2, "好，今天就到这里，再见。")]
# seed per cue: cues 2 and 3 share seed 2 (same audio voiced twice), cue 5 uses another seed (same text, new take)
DEMO_SEEDS = [1, 2, 2, 3, 5, 4, 6]


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    rate = 24000
    x = [0.0] * int(23.0 * rate)
    for (s, e, _), sd in zip(DEMO_CUES, DEMO_SEEDS):
        seg = speechlike(e - s - 0.2, rate, seed=sd)
        i0 = int((s + 0.1) * rate)
        for j, v in enumerate(seg):
            x[i0 + j] = v
    K.write_wav(os.path.join(a.output, "dub.wav"), array.array("h", [int(round(max(-1, min(1, v)) * 32767)) for v in x]), rate)
    with open(os.path.join(a.output, "cues.srt"), "w", encoding="utf-8", newline="\n") as f:
        for i, (s, e, t) in enumerate(DEMO_CUES):
            f.write("%d\n%s --> %s\n%s\n\n" % (i + 1, K.ts(s), K.ts(e), t))
    print("wrote %s（cues.srt 7 条字幕：第2、3条文字完全相同，第1、5条只差两个字，第4条句内说了两遍；dub.wav 合成示例配音轨，第2、3条是同一段声音）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile, io, contextlib
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/cues.srt", wav=d + "/dub.wav", output=d + "/o", similar=0.85, min_chars=4, window=30, strict=False)
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_check(ns)
    rows = read_csv(d + "/o/repeats.csv")
    assert [(r[0], r[1], r[5]) for r in rows] == [("1", "5", "相近"), ("2", "3", "完全重复")] and [(r[0], r[1]) for r in rows] == [("1", "5"), ("2", "3")], rows
    assert len(read_csv(d + "/o/inline.csv")) == 1
    assert int(rows[1][6].rstrip("%")) >= 90 and int(rows[0][6].rstrip("%")) < 90, rows
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_repeat.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="repeat_demo"); d.set_defaults(fn=cmd_demo)
    for name, fn in (("check", cmd_check), ("verify", cmd_verify)):
        c = s.add_parser(name); c.add_argument("srt"); c.add_argument("wav", nargs="?", default=None)
        if name == "check":
            c.add_argument("-o", "--output", default="repeat_out"); c.add_argument("--strict", action="store_true")
        else:
            c.add_argument("output")
        c.add_argument("--similar", type=float, default=0.85); c.add_argument("--min-chars", type=int, default=4)
        c.add_argument("--window", type=int, default=30); c.set_defaults(fn=fn)
    a = p.parse_args()
    if hasattr(a, "similar") and not 0.5 <= a.similar <= 1.0:
        raise K.KitError("--similar 请写在 0.5 到 1 之间，例如 0.85。")
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
