#!/usr/bin/env python3
"""Subtitle line breaking (字幕断句): check an SRT for lines that are too long, too many lines, too fast or too short,
then rebuild the cues so every line fits.

  python3 scripts/subtitle_reflow.py selftest
  python3 scripts/subtitle_reflow.py transcribe MEDIA -o OUT [--dry-run]
  python3 scripts/subtitle_reflow.py check SRT [--max-chars 16] [--max-lines 2] [--max-cps 9] [--min-dur 1.0] [--max-dur 7]
  python3 scripts/subtitle_reflow.py reflow SRT -o OUT [--max-chars 16] [--max-lines 2] [--strip-punct] [--min-gap 0.04]

SRT is any UTF-8 file in SubRip format (a file you already have, or the one `transcribe` writes). transcribe calls the
official client's `recognize` (srt); with --dry-run it writes a demo file with long lines and needs no key or network.
Widths: a Chinese character or full-width mark counts 1, a letter, digit or half-width mark counts 0.5, so --max-chars 16
means 16 Chinese characters or about 32 English letters per line. The limits are your own settings, not a platform rule:
set them to what the video site or the editor you publish to asks for.
check reports, per cue: a line wider than --max-chars (error), more lines than --max-lines (error), reading speed above
--max-cps width units per second (warning), shown shorter than --min-dur or longer than --max-dur seconds (warning), and
overlap with the next cue (error). reflow keeps the text and the overall timing, breaks lines after punctuation where it can
(never inside an English word or a number), groups lines into cues of at most --max-lines lines, and shares each original
cue's time among its new cues in proportion to their width. It does not change a word, translate, or fix a speed that is too
fast: that needs shorter text or more time, and the report lists those cues. Writes OUT/subtitles_reflow.srt and
OUT/reflow_report.md. Python 3.9+ standard library only. MIT licence.
"""
import argparse, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
STRONG = "。！？!?；;…"
WEAK = "，,、：:）)」』”"
OPEN_P = "（(「『“"
SAMPLE = [
    (0.0, 6.5, "大家好，欢迎来到今天的视频，这一期我们来聊一聊新手第一次做短视频字幕最容易踩的几个坑。"),
    (7.0, 9.5, "先看第一个问题。"),
    (9.8, 15.6, "很多人把整段话放进一条字幕里，一行塞二三十个字，观众还没读完画面就切走了。"),
    (16.0, 19.0, "Today we use the Subtitle Editor v2.0 to fix long lines."),
    (19.4, 21.0, "第二个问题是语速太快，一秒钟要读十几个字，根本跟不上。"),
    (21.5, 29.0, "第三个问题是断句位置不对：把“一二三四五”拆成两行，或者把一个英文单词劈成两半，读起来非常别扭。"),
    (29.4, 34.0, "好了，今天先到这里，记得把字幕检查一遍再导出，我们下期再见。"),
]


def width(s):
    w = 0.0
    for ch in s:
        w += 0.5 if ord(ch) < 0x2E80 and not ("\uFF00" <= ch <= "\uFFEF") else 1.0
    return w


def parse_ts(s):
    m = re.match(r"\s*(\d+):(\d+):(\d+)[,.](\d+)", s)
    if not m:
        raise K.KitError("时间轴格式不对：%s" % s.strip()[:40])
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4).ljust(3, "0")[:3]) / 1000.0


def read_srt(path):
    txt = open(path, encoding="utf-8-sig").read().replace("\r", "")
    cues = []
    for blk in re.split(r"\n\s*\n", txt.strip()):
        ls = [l for l in blk.split("\n") if l.strip()]
        for i, l in enumerate(ls):
            if "-->" in l:
                a, b = l.split("-->")
                cues.append((parse_ts(a), parse_ts(b), [x.strip() for x in ls[i + 1:]]))
                break
    if not cues:
        raise K.KitError("没有读到带时间轴的字幕：文件需要是 SRT 格式（序号、时间轴、文字）。可先运行 transcribe --dry-run 看示例。")
    return cues


def atoms(text):
    """break-safe units: one CJK char, or a whole latin/number run; closing marks stick to the unit before them."""
    out = []
    for m in re.finditer(r"[A-Za-z0-9][A-Za-z0-9.\-_'’%/:+]*|\s+|.", text):
        t = m.group(0)
        if t.isspace():
            if out:
                out[-1] += " "
            continue
        if out and t in STRONG + WEAK + "。，、.,!?%" and not t[0].isalnum():
            out[-1] += t
        else:
            out.append(t)
    return out


def split_lines(text, max_chars):
    """greedy line fill; prefers to break right after punctuation when the line is already at least 45% full."""
    lines, cur, cw = [], [], 0.0
    for a in atoms(text):
        aw = width(a)
        if cur and cw + aw > max_chars + 1e-9:
            cut = None
            for i in range(len(cur) - 1, -1, -1):
                if cur[i].rstrip()[-1:] in STRONG + WEAK and sum(width(x) for x in cur[:i + 1]) >= max_chars * 0.45:
                    cut = i + 1
                    break
            if cut and cut < len(cur):
                lines.append("".join(cur[:cut]).strip())
                cur = cur[cut:]
            else:
                lines.append("".join(cur).strip())
                cur = []
            cw = sum(width(x) for x in cur)
            if cur and cw + aw > max_chars + 1e-9:
                lines.append("".join(cur).strip())
                cur, cw = [], 0.0
        cur.append(a)
        cw += aw
    if cur:
        lines.append("".join(cur).strip())
    return [l for l in lines if l]


def strip_end(line):
    return re.sub(r"[，,、。；;]+$", "", line)


def reflow_cue(a, b, text_lines, max_chars, max_lines, strip_punct):
    text = " ".join(text_lines) if re.search(r"[A-Za-z]", "".join(text_lines)) and len(text_lines) > 1 else "".join(text_lines)
    lines = split_lines(text, max_chars)
    if strip_punct:
        lines = [strip_end(l) for l in lines]
    groups = [lines[i:i + max_lines] for i in range(0, len(lines), max_lines)]
    # avoid a last cue that holds a single very short line: pull it back into the previous group by balancing is out of
    # scope; report it instead
    weights = [sum(width(l) for l in g) or 1.0 for g in groups]
    total, span, t, out = sum(weights), b - a, a, []
    for g, w in zip(groups, weights):
        d = span * w / total
        out.append((t, t + d, g))
        t += d
    return out


def judge(cues, max_chars, max_lines, max_cps, min_dur, max_dur):
    errs, warns = [], []
    for i, (a, b, ls) in enumerate(cues, 1):
        tag = "第 %d 条（%s）" % (i, K.ts(a)[:8])
        for n, l in enumerate(ls, 1):
            if width(l) > max_chars + 1e-9:
                errs.append("%s 第 %d 行宽度 %.1f，超过每行上限 %g：%s" % (tag, n, width(l), max_chars, l[:24]))
        if len(ls) > max_lines:
            errs.append("%s 有 %d 行，超过 %d 行" % (tag, len(ls), max_lines))
        d = b - a
        w = sum(width(l) for l in ls)
        if d <= 0:
            errs.append("%s 结束时间不晚于开始时间" % tag)
            continue
        if w / d > max_cps + 1e-9:
            warns.append("%s 语速 %.1f/秒，高于 %g（宽度 %.1f，显示 %.1f 秒）：需要删字或延长显示时间" % (tag, w / d, max_cps, w, d))
        if d < min_dur:
            warns.append("%s 只显示 %.2f 秒，短于 %g 秒" % (tag, d, min_dur))
        elif d > max_dur:
            warns.append("%s 显示 %.1f 秒，长于 %g 秒，可以拆开" % (tag, d, max_dur))
        if i < len(cues) and b > cues[i][0] + 1e-9:
            errs.append("%s 与下一条重叠 %.2f 秒" % (tag, b - cues[i][0]))
        if len(ls) > 1 and width(ls[-1]) <= 2 and width(ls[0]) > 4:
            warns.append("%s 最后一行只剩 %g 个字宽：%s" % (tag, width(ls[-1]), ls[-1]))
    return errs, warns


def run_recognize(media, out):
    p = os.path.join(out, "transcript.srt")
    if os.path.exists(p):
        os.remove(p)
    r = subprocess.run([sys.executable, K.CLIENT, "recognize", "--file", media, "--wait", "--subtitle-format", "srt", "--output", p],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write((r.stdout + r.stderr)[-600:] + "\n")
        raise SystemExit(r.returncode or 1)
    return p


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    if a.dry_run:
        K.write_srt(os.path.join(a.output, "transcript.srt"), [(s, e, t) for s, e, t in SAMPLE])
        print("wrote %s/transcript.srt（%d 条，示例长句字幕）  [dry-run：未调用接口]" % (a.output, len(SAMPLE)))
        return 0
    K.require_key(False)
    if not a.media or not os.path.isfile(a.media):
        raise K.KitError("找不到音视频文件：%s" % a.media)
    run_recognize(a.media, a.output)
    print("wrote %s/transcript.srt" % a.output)
    return 0


def cmd_check(a):
    cues = read_srt(a.srt)
    errs, warns = judge(cues, a.max_chars, a.max_lines, a.max_cps, a.min_dur, a.max_dur)
    print("共 %d 条字幕（每行上限 %g，最多 %d 行，语速上限 %g/秒）" % (len(cues), a.max_chars, a.max_lines, a.max_cps))
    for e in errs:
        print("错误：" + e)
    for w in warns:
        print("提醒：" + w)
    if not errs and not warns:
        print("全部通过")
    elif errs:
        print("共 %d 个错误、%d 条提醒；可用 reflow 重新断句" % (len(errs), len(warns)))
    else:
        print("没有错误，另有 %d 条提醒" % len(warns))
    return 1 if errs or (a.strict and warns) else 0


def cmd_reflow(a):
    cues = read_srt(a.srt)
    before_e, before_w = judge(cues, a.max_chars, a.max_lines, a.max_cps, a.min_dur, a.max_dur)
    new = []
    for s, e, ls in cues:
        new += reflow_cue(s, e, ls, a.max_chars, a.max_lines, a.strip_punct)
    # keep a tiny gap between cues made from one original cue so players do not flicker
    fixed = []
    for i, (s, e, g) in enumerate(new):
        if fixed and s < fixed[-1][1] + a.min_gap and abs(s - new[i - 1][1]) < 1e-6:
            fixed[-1] = (fixed[-1][0], s - a.min_gap, fixed[-1][2]) if s - a.min_gap > fixed[-1][0] else fixed[-1]
        fixed.append((s, e, g))
    after_e, after_w = judge(fixed, a.max_chars, a.max_lines, a.max_cps, a.min_dur, a.max_dur)
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "subtitles_reflow.srt"), [(s, e, "\n".join(g)) for s, e, g in fixed])
    L = ["# 字幕断句报告", "", "- 设置：每行上限 %g，最多 %d 行，语速上限 %g/秒，最短 %g 秒，最长 %g 秒" % (a.max_chars, a.max_lines, a.max_cps, a.min_dur, a.max_dur),
         "- 原字幕 %d 条 → 断句后 %d 条" % (len(cues), len(fixed)),
         "- 错误：%d → %d；提醒：%d → %d" % (len(before_e), len(after_e), len(before_w), len(after_w)), ""]
    if after_e:
        L += ["## 仍有错误"] + ["- " + x for x in after_e] + [""]
    if after_w:
        L += ["## 需要你处理的提醒（断句改不了）"] + ["- " + x for x in after_w] + [""]
    L += ["## 断句前后对照（前 8 条）", ""]
    for s, e, ls in cues[:8]:
        L.append("- 原：%s（%s）" % (" / ".join(ls), K.ts(s)[:8]))
    L += ["", "说明：只改行和条目的划分，文字一字未改；时间按每条宽度比例分配。"]
    open(os.path.join(a.output, "reflow_report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("原 %d 条 → %d 条；错误 %d → %d；提醒 %d → %d" % (len(cues), len(fixed), len(before_e), len(after_e), len(before_w), len(after_w)))
    print("wrote %s/subtitles_reflow.srt 和 %s/reflow_report.md" % (a.output, a.output))
    return 0


def cmd_selftest(a):
    assert width("字幕ab") == 3.0
    assert atoms("看 v2.0 版，好") == ["看 ", "v2.0 ", "版，", "好"] or "".join(atoms("看 v2.0 版，好")).replace(" ", "") == "看v2.0版，好"
    ls = split_lines("这是一个很长的句子，需要在逗号后面断开，并且不能把数字12345拆开。", 12)
    assert all(width(l) <= 12 for l in ls) and "12345" in "".join(ls), ls
    ls = split_lines("Use the Subtitle Editor to fix long lines now", 20)
    assert all(width(l) <= 20 for l in ls) and " ".join(ls).replace("  ", " ") == "Use the Subtitle Editor to fix long lines now", ls
    out = reflow_cue(0, 10, ["一二三四五六七八九十，一二三四五六七八九十，一二三四五六七八九十。"], 10, 2, False)
    assert abs(out[-1][1] - 10) < 1e-6 and all(len(g) <= 2 for _, _, g in out)
    e, _ = judge([(0, 3, ["一二三四五六七八九十一二"])], 10, 2, 9, 1, 7)
    assert e
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_reflow.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("transcribe")
    t.add_argument("media", nargs="?")
    t.add_argument("-o", "--output", default="sub_out")
    t.add_argument("--dry-run", action="store_true")
    t.set_defaults(fn=cmd_transcribe)

    def limits(x):
        x.add_argument("--max-chars", type=float, default=16, help="每行宽度上限（汉字=1，字母数字=0.5）")
        x.add_argument("--max-lines", type=int, default=2)
        x.add_argument("--max-cps", type=float, default=9, help="每秒宽度上限")
        x.add_argument("--min-dur", type=float, default=1.0)
        x.add_argument("--max-dur", type=float, default=7.0)
    c = s.add_parser("check")
    c.add_argument("srt")
    limits(c)
    c.add_argument("--strict", action="store_true", help="有提醒时也返回非零退出码")
    c.set_defaults(fn=cmd_check)
    r = s.add_parser("reflow")
    r.add_argument("srt")
    r.add_argument("-o", "--output", default="sub_out")
    limits(r)
    r.add_argument("--strip-punct", action="store_true", help="去掉每行末尾的逗号句号")
    r.add_argument("--min-gap", type=float, default=0.04)
    r.set_defaults(fn=cmd_reflow)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
