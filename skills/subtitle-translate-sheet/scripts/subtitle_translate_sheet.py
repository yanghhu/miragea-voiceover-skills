#!/usr/bin/env python3
"""Subtitle translation sheet (字幕翻译对照表): export an SRT to a numbered sheet, fill the translation column, import it back with the original timing.

  python3 scripts/subtitle_translate_sheet.py selftest
  python3 scripts/subtitle_translate_sheet.py demo -o OUT                  # writes demo_talk.srt and demo_filled.csv; no key, no network
  python3 scripts/subtitle_translate_sheet.py transcribe MEDIA -o OUT [--dry-run]
  python3 scripts/subtitle_translate_sheet.py export FILE.srt -o OUT [--cps 17] [--ratio 1.0]
  python3 scripts/subtitle_translate_sheet.py import FILE.srt SHEET.csv -o OUT [--cps 17] [--wrap 0] [--fill-empty]

export writes OUT/sheet.csv (UTF-8 with BOM, columns: 序号, 开始, 结束, 秒数, 原文, 译文, 字数上限; 译文 is empty) and OUT/sheet.md (the same rows as
a numbered list for pasting into a chat). 字数上限 = seconds x --cps x --ratio, rounded down, the length a translation can have before it is read
faster than --cps characters per second. import reads the filled sheet by the 序号 column (never by row order), puts every translation back on the
original start and end time, writes OUT/translated.srt, OUT/import_report.txt and OUT/flagged.csv, and re-reads translated.srt to compare cue count
and timing with the original. Empty translations stop the run unless --fill-empty (the source text is kept and reported). Too-long lines and numbers that
appear in the source but not in the translation are reported as warnings only. It never translates, never changes timing and never judges translation quality.
transcribe calls the official client's recognize (srt) and needs a key; --dry-run needs neither a key nor a network.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, math, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
ARROW = re.compile(r"(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)")
NUM = re.compile(r"\d+(?:[.,]\d+)?")
CJK = re.compile(r"[\u3400-\u9fff\u3000-\u303f\uff00-\uffef]")
COLS = ["序号", "开始", "结束", "秒数", "原文", "译文", "字数上限"]


def sec(s):
    h, m, r = s.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(r)


def read_cues(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到字幕文件：%s" % path)
    raw = open(path, "rb").read()
    txt = None
    for enc in ("utf-8-sig", "gb18030"):
        try:
            txt = raw.decode(enc)
            break
        except UnicodeDecodeError:
            pass
    if txt is None:
        raise K.KitError("%s 不是 UTF-8 也不是 GB18030，请另存为 UTF-8。" % path)
    lines = txt.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    heads = [i for i, l in enumerate(lines) if ARROW.search(l)]
    if not heads:
        raise K.KitError("%s 里没有读到时间轴行（形如 00:00:01,000 --> 00:00:02,000），不是 SRT 文件。" % path)
    cues = []
    for n, h in enumerate(heads):
        end = heads[n + 1] if n + 1 < len(heads) else len(lines)
        if n + 1 < len(heads) and end - 1 > h and re.fullmatch(r"\s*\d+\s*", lines[end - 1]):
            end -= 1
        m = ARROW.search(lines[h])
        text = " ".join(l.strip() for l in lines[h + 1:end] if l.strip())
        cues.append((sec(m.group(1)), sec(m.group(2)), text))
    return cues


def limit(a, b, cps, ratio):
    return max(1, int(math.floor((b - a) * cps * ratio)))


def mmss(t):
    return K.ts(t)[:8] + K.ts(t)[8:11].replace(",", ".")


def wrap_text(text, width):
    if width <= 0 or len(text) <= width:
        return text
    if CJK.search(text):
        return "\n".join(text[i:i + width] for i in range(0, len(text), width))
    words, lines, cur = text.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    lines.append(cur)
    return "\n".join(lines)


def write_sheet(cues, out, cps, ratio, filled=None):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "sheet.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(COLS)
        for i, (a, b, t) in enumerate(cues, 1):
            w.writerow([i, K.ts(a), K.ts(b), "%.2f" % (b - a), t, (filled or {}).get(i, ""), limit(a, b, cps, ratio)])
    with open(os.path.join(out, "sheet.md"), "w", encoding="utf-8") as f:
        for i, (a, b, t) in enumerate(cues, 1):
            f.write("%d. [%s, 上限 %d 字] %s\n" % (i, K.ts(a)[:8], limit(a, b, cps, ratio), t))


def cmd_export(a):
    cues = read_cues(a.srt)
    write_sheet(cues, a.output, a.cps, a.ratio)
    print("字幕 %d 条 → %s/sheet.csv（译文列为空，字数上限按 %.1f 字/秒 x %.2f 计算）和 sheet.md" % (len(cues), a.output, a.cps, a.ratio))
    return 0


def read_sheet(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到对照表：%s" % path)
    raw = open(path, "rb").read()
    txt = None
    for enc in ("utf-8-sig", "gb18030"):
        try:
            txt = raw.decode(enc)
            break
        except UnicodeDecodeError:
            pass
    if txt is None:
        raise K.KitError("%s 不是 UTF-8 也不是 GB18030，请另存为 UTF-8 的 CSV。" % path)
    rows = list(csv.DictReader(txt.splitlines()))
    if not rows or "序号" not in rows[0] or "译文" not in rows[0]:
        raise K.KitError("对照表缺少“序号”或“译文”列，请用 export 生成的 sheet.csv 填写。")
    got = {}
    for r in rows:
        try:
            n = int(str(r["序号"]).strip())
        except ValueError:
            raise K.KitError("序号不是整数：%r" % r["序号"])
        if n in got:
            raise K.KitError("序号 %d 重复出现。" % n)
        got[n] = (r["译文"] or "").strip()
    return got


def cmd_import(a):
    cues = read_cues(a.srt)
    got = read_sheet(a.sheet)
    n = len(cues)
    extra = sorted(k for k in got if k < 1 or k > n)
    if extra:
        raise K.KitError("对照表里有原字幕没有的序号：%s（原字幕共 %d 条）。" % (extra[:8], n))
    missing = [i for i in range(1, n + 1) if i not in got]
    empty = [i for i in range(1, n + 1) if i in got and not got[i]]
    if missing:
        raise K.KitError("对照表缺少序号：%s。每条字幕都要有一行。" % missing[:12])
    if empty and not a.fill_empty:
        raise K.KitError("还有 %d 条译文是空的（序号 %s）。补全后再导入，或加 --fill-empty 保留原文。" % (len(empty), empty[:12]))
    out_cues, flagged, warns = [], [], []
    for i, (s, e, src) in enumerate(cues, 1):
        t = got[i]
        if not t:
            t = src
            warns.append("第 %d 条译文为空，已保留原文" % i)
            flagged.append((i, "译文为空", src, t))
        lim = limit(s, e, a.cps, 1.0)
        nlen = len(re.sub(r"\s+", "", t))
        if nlen > lim and t != src:
            warns.append("第 %d 条（%s）%d 字，超过 %.0f 字/秒的上限 %d 字" % (i, K.ts(s)[:8], nlen, a.cps, lim))
            flagged.append((i, "过长 %d/%d" % (nlen, lim), src, t))
        lost = [x for x in NUM.findall(src) if x not in NUM.findall(t)]
        if lost and t != src:
            warns.append("第 %d 条原文的数字 %s 在译文里没有出现" % (i, "、".join(lost)))
            flagged.append((i, "数字缺失 " + "、".join(lost), src, t))
        out_cues.append((s, e, wrap_text(t, a.wrap)))
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "translated.srt")
    K.write_srt(p, out_cues)
    back = read_cues(p)
    if len(back) != n or any(abs(x[0] - y[0]) > 0.002 or abs(x[1] - y[1]) > 0.002 for x, y in zip(back, cues)):
        raise K.KitError("核对失败：translated.srt 的条数或时间与原字幕不一致，已停止。")
    with open(os.path.join(a.output, "flagged.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "问题", "原文", "译文"])
        w.writerows(flagged)
    rep = ["导入 %d 条译文 → %s/translated.srt（条数与每条开始、结束时间与原字幕一致，已回读核对）" % (n, a.output)]
    rep += warns or ["没有需要提醒的条目"]
    rep.append("提醒共 %d 条，已列入 flagged.csv；译文质量脚本不评判，请人工通读" % len(flagged))
    open(os.path.join(a.output, "import_report.txt"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
    print("\n".join(rep))
    return 0


DEMO = [(0.0, 3.0, "大家好，欢迎来到这期分享。"), (3.2, 6.5, "今天我们用 3 步整理字幕。"), (6.7, 10.0, "第一步，先导出对照表。"),
        (10.2, 13.5, "第二步，把译文填在右边一列。"), (13.7, 17.0, "第三步，导入后生成新的字幕文件。"),
        (17.2, 20.5, "整个过程不会改动任何时间轴。"), (20.7, 24.0, "最后别忘了通读一遍再发布，谢谢。")]
DEMO_EN = {1: "Hello everyone, welcome to this episode.",
           2: "Today we tidy up subtitles in three steps.",
           3: "Step one: export the sheet.",
           4: "Step two: type each translation in the column on the right, and keep it short enough to read in time.",
           5: "Step three: import it and get a new subtitle file.",
           6: "Nothing in the timeline is changed.",
           7: "Last, read it through once before you publish. Thanks."}


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "demo_talk.srt"), DEMO)
    write_sheet(DEMO, a.output, 17.0, 1.0, DEMO_EN)
    os.replace(os.path.join(a.output, "sheet.csv"), os.path.join(a.output, "demo_filled.csv"))
    os.remove(os.path.join(a.output, "sheet.md"))
    print("wrote %s/demo_talk.srt（%d 条）和 demo_filled.csv（已填好示例译文，第 2 条把数字 3 写成了英文单词、第 4 条偏长，仅作演示）" % (a.output, len(DEMO)))
    return 0


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "transcript.srt")
    if a.dry_run:
        K.write_srt(p, DEMO)
        print("wrote %s（%d 条，示例字幕）  [dry-run：未调用接口]" % (p, len(DEMO)))
        return 0
    K.require_key(False)
    if not a.media or not os.path.isfile(a.media):
        raise K.KitError("找不到音视频文件：%s" % a.media)
    r = subprocess.run([sys.executable, K.CLIENT, "recognize", "--file", a.media, "--wait", "--subtitle-format", "srt", "--output", p], capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write((r.stdout + r.stderr)[-600:] + "\n")
        return r.returncode or 1
    print("wrote %s" % p)
    return 0


def cmd_selftest(a):
    assert limit(0, 3, 17, 1.0) == 51 and limit(0, 0.01, 17, 1.0) == 1
    assert wrap_text("你好世界你好世界", 4) == "你好世界\n你好世界"
    assert NUM.findall("共 3 步，2.5 倍") == ["3", "2.5"]
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_translate_sheet.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="sheet_demo"); d.set_defaults(fn=cmd_demo)
    t = s.add_parser("transcribe"); t.add_argument("media", nargs="?"); t.add_argument("-o", "--output", default="sheet_in")
    t.add_argument("--dry-run", action="store_true"); t.set_defaults(fn=cmd_transcribe)
    e = s.add_parser("export"); e.add_argument("srt"); e.add_argument("-o", "--output", default="sheet_out")
    e.add_argument("--cps", type=float, default=17.0); e.add_argument("--ratio", type=float, default=1.0); e.set_defaults(fn=cmd_export)
    i = s.add_parser("import"); i.add_argument("srt"); i.add_argument("sheet"); i.add_argument("-o", "--output", default="sheet_done")
    i.add_argument("--cps", type=float, default=17.0); i.add_argument("--wrap", type=int, default=0)
    i.add_argument("--fill-empty", action="store_true"); i.set_defaults(fn=cmd_import)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
