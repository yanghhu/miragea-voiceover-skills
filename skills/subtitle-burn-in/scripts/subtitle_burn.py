#!/usr/bin/env python3
"""Burn-in subtitle preparation (字幕烧录): turn an SRT into a styled ASS file sized for the video, wrap long lines, check that
every line fits the frame, and write the ffmpeg command that burns it in.

  python3 scripts/subtitle_burn.py selftest
  python3 scripts/subtitle_burn.py transcribe MEDIA -o OUT [--dry-run]
  python3 scripts/subtitle_burn.py check SRT [--size 1080x1920] [--font-size 56] [--margin-x 60]
  python3 scripts/subtitle_burn.py build SRT --size 1080x1920 -o OUT [--font NAME] [--font-size N] [--margin-v N]
                                      [--margin-x N] [--outline N] [--wrap] [--video INPUT.mp4]

SRT is a SubRip file (UTF-8, a byte order mark is accepted). --size is the pixel size of the video the subtitles will be
burned into, WIDTHxHEIGHT; the ASS canvas is set to exactly that size, so --font-size, --margin-v and --margin-x are real
pixels of that video. Defaults: font Noto Sans CJK SC, font size 5 percent of the shorter side, bottom margin 12 percent of
the height, side margin 5 percent of the width, outline 3 pixels, white text with a black outline. check measures every line
with a width rule (a Chinese character counts 1 em, a letter or digit 0.5 em, a space 0.3 em, so the width is an estimate, not
the font's real metrics) and lists lines wider than the frame minus both side margins, plus cues shorter than 0.3 seconds
and cues whose reading speed is above 9 em per second (for Chinese, 9 characters). build writes subtitles.ass, burn.sh (the ffmpeg command, not
run), and burn_report.md; with --wrap, lines that are too wide are broken after punctuation or between Chinese characters,
never inside an English word or a number, and the report says which cues were wrapped. build re-reads the ASS it wrote and
compares the cue count and text with the SRT. It does not run ffmpeg, choose fonts for you, translate, retime, or place text
by speaker. The font must exist on the machine that burns the video. The margins are your settings, not a guarantee that
text avoids the on-screen buttons of any app. transcribe calls the official client's `recognize` (srt) and needs a key; with
--dry-run it writes a demo file and needs neither a key nor a network. Python 3.9+ standard library only. MIT licence.
"""
import argparse, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.0, 2.6, "大家好，欢迎收看今天的视频。"),
    (2.9, 7.0, "这一期讲怎么把字幕烧录进竖屏短视频，让字幕不被界面按钮挡住，也不会超出画面。"),
    (7.3, 10.2, "Check that every line fits the frame before you export."),
    (10.5, 10.7, "好"),
    (11.0, 13.4, "导出之前再检查一遍。"),
]


def parse_ts(s):
    m = re.match(r"\s*(?:(\d+):)?(\d+):(\d+)[,.](\d+)", s)
    if not m:
        raise K.KitError("时间轴格式不对：%s" % s.strip()[:40])
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4).ljust(3, "0")[:3]) / 1000.0


def read_srt(path):
    txt = open(path, encoding="utf-8-sig").read().replace("\r", "")
    cues = []
    for blk in re.split(r"\n\s*\n", txt.strip()):
        ls = [l for l in blk.split("\n") if l.strip()]
        for i, l in enumerate(ls):
            if "-->" in l:
                a, b = l.split("-->")
                body = [re.sub(r"</?[a-zA-Z][^>]*>|\{\\[^}]*\}", "", x).strip() for x in ls[i + 1:]]
                cues.append([parse_ts(a), parse_ts(b), [x for x in body if x]])
                break
    if not cues:
        raise K.KitError("没有读到字幕条：%s 需要是 SRT 文件。可先运行 transcribe --dry-run 看示例。" % path)
    return cues


def parse_size(s):
    m = re.match(r"^(\d+)x(\d+)$", s.strip().lower())
    if not m or int(m.group(1)) < 100 or int(m.group(2)) < 100:
        raise K.KitError("--size 要写成 宽x高，例如 1080x1920")
    return int(m.group(1)), int(m.group(2))


def cw(ch):
    if ch == " ":
        return 0.3
    return 1.0 if ord(ch) > 0x2E80 or ch in "，。！？、；：“”‘’（）《》…—" else 0.5


def width_em(text):
    return sum(cw(c) for c in text)


def defaults(a, w, h):
    fs = a.font_size or int(round(min(w, h) * 0.05))
    mv = a.margin_v if a.margin_v is not None else int(round(h * 0.12))
    mx = a.margin_x if a.margin_x is not None else int(round(w * 0.05))
    return fs, mv, mx


TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’.,:%/\-]*|\s+|.", re.S)
BREAK_AFTER = "，。！？、；：,.!?;:）)”’」』…—"


def wrap_line(text, limit_em):
    import math
    total = width_em(text)
    n = max(1, int(math.ceil(total / limit_em - 1e-9)))
    limit_em = min(limit_em, total / n + 1.5)
    toks = TOKEN.findall(text)
    lines, cur, curw = [], "", 0.0
    for t in toks:
        tw = width_em(t)
        if cur and curw + tw > limit_em + 1e-9 and not t.isspace():
            lines.append(cur.rstrip())
            cur, curw = "", 0.0
        if not cur and t.isspace():
            continue
        cur += t
        curw += tw
    if cur.strip():
        lines.append(cur.rstrip())
    # a line must not start with closing punctuation: move it to the previous line
    for i in range(1, len(lines)):
        while lines[i] and lines[i][0] in "，。！？、；：,.!?;:）)”’」』…—" and lines[i - 1]:
            lines[i - 1] += lines[i][0]
            lines[i] = lines[i][1:]
    return [l for l in lines if l]


def analyse(cues, w, fs, mx, wrap):
    limit = (w - 2 * mx) / float(fs)
    rows, wrapped = [], []
    out = []
    for i, (a, b, ls) in enumerate(cues, 1):
        new = []
        over_lines = [l for l in ls if width_em(l) > limit + 1e-9]
        if wrap and over_lines:
            for l in ls:
                new.extend(wrap_line(l, limit) if width_em(l) > limit + 1e-9 else [l])
            wrapped.append(i)
        else:
            new = list(ls)
        still = [l for l in new if width_em(l) > limit + 1e-9]
        chars = sum(width_em(l) for l in new)
        dur = b - a
        if still:
            rows.append((i, "行太宽", "；".join("%s（约 %.1f 字宽，上限 %.1f）" % (l[:14] + ("…" if len(l) > 14 else ""), width_em(l), limit) for l in still)))
        if dur < 0.3:
            rows.append((i, "显示太短", "只显示 %.2f 秒" % dur))
        elif chars / dur > 9:
            rows.append((i, "读不过来", "约 %.1f 字宽/秒（超过 9）" % (chars / dur)))
        out.append([a, b, new])
    return out, rows, wrapped, limit


def ass_ts(sec):
    cs = int(round(sec * 100))
    return "%d:%02d:%02d.%02d" % (cs // 360000, cs // 6000 % 60, cs // 100 % 60, cs % 100)


def ass_text(lines):
    return "\\N".join(l.replace("{", "｛").replace("}", "｝") for l in lines)


def render_ass(cues, w, h, font, fs, mv, mx, outline):
    head = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: %d" % w, "PlayResY: %d" % h, "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
            "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
            "Style: Default,%s,%d,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,%d,0,2,%d,%d,%d,1" % (font, fs, outline, mx, mx, mv),
            "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    for a, b, ls in cues:
        head.append("Dialogue: 0,%s,%s,Default,,0,0,0,,%s" % (ass_ts(a), ass_ts(b), ass_text(ls)))
    return "\n".join(head) + "\n"


def read_ass_back(path):
    out = []
    for l in open(path, encoding="utf-8").read().split("\n"):
        if l.startswith("Dialogue:"):
            f = l.split(",", 9)
            out.append(f[9].replace("｛", "{").replace("｝", "}").split("\\N"))
    return out


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "transcript.srt")
    if a.dry_run:
        K.write_srt(p, [(s, e, t) for s, e, t in SAMPLE])
        print("wrote %s（%d 条，示例字幕）  [dry-run：未调用接口]" % (p, len(SAMPLE)))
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


def cmd_check(a):
    w, h = parse_size(a.size)
    fs, mv, mx = defaults(a, w, h)
    cues = read_srt(a.srt)
    _, rows, _, limit = analyse(cues, w, fs, mx, False)
    print("画面 %dx%d，字号 %d，左右边距 %d，每行约 %.1f 字宽；共 %d 条字幕" % (w, h, fs, mx, limit, len(cues)))
    for i, kind, note in rows:
        print("  第 %d 条 %s：%s" % (i, kind, note))
    print("问题 %d 处" % len(rows) if rows else "没有发现问题")
    return 0


def cmd_build(a):
    w, h = parse_size(a.size)
    fs, mv, mx = defaults(a, w, h)
    cues = read_srt(a.srt)
    new, rows, wrapped, limit = analyse(cues, w, fs, mx, a.wrap)
    os.makedirs(a.output, exist_ok=True)
    ap = os.path.join(a.output, "subtitles.ass")
    open(ap, "w", encoding="utf-8", newline="\n").write(render_ass(new, w, h, a.font, fs, mv, mx, a.outline))
    back = read_ass_back(ap)
    flat = lambda ls: "".join("".join(x) for x in ls).replace(" ", "")
    same = len(back) == len(cues) and all("".join(b).replace(" ", "") == "".join(c[2]).replace(" ", "") for b, c in zip(back, cues))
    video = a.video or "input.mp4"
    cmd = 'ffmpeg -i "%s" -vf "ass=subtitles.ass" -c:a copy "%s_subtitled.mp4"' % (video, os.path.splitext(os.path.basename(video))[0])
    open(os.path.join(a.output, "burn.sh"), "w", encoding="utf-8").write("#!/bin/sh\n# 在本目录运行；需要本机 ffmpeg 带 libass，字体 %s 需已安装\n%s\n" % (a.font, cmd))
    md = ["# 烧录报告", "", "画面 %dx%d，字体 %s，字号 %d，底边距 %d，左右边距 %d，描边 %d。每行约 %.1f 字宽（宽度为估算）。" % (w, h, a.font, fs, mv, mx, a.outline, limit), "",
          "字幕 %d 条；自动换行 %d 条%s。" % (len(cues), len(wrapped), ("（第 %s 条）" % "、".join(map(str, wrapped))) if wrapped else ""), ""]
    if rows:
        md += ["| 条 | 问题 | 说明 |", "|---|---|---|"] + ["| %d | %s | %s |" % r for r in rows]
    else:
        md.append("没有发现行太宽、显示太短或读不过来的字幕。")
    md += ["", "烧录命令（未运行）：", "", "    " + cmd, ""]
    open(os.path.join(a.output, "burn_report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("OK ASS 回读核对：%d 条，文字%s" % (len(back), "一致" if same else "不一致"))
    print("自动换行 %d 条，仍有问题 %d 处" % (len(wrapped), len(rows)))
    for i, kind, note in rows:
        print("  第 %d 条 %s：%s" % (i, kind, note))
    print("已写入 %s/subtitles.ass、burn.sh、burn_report.md" % a.output)
    if not same:
        raise K.KitError("ASS 回读核对不一致，请检查源字幕。")
    return 0


def cmd_selftest(a):
    assert width_em("你好ab") == 3.0
    l = wrap_line("这一期讲怎么把字幕烧录进竖屏短视频，让字幕不被界面按钮挡住", 12)
    assert len(l) >= 2 and all(width_em(x) <= 12 for x in l) and "".join(l) == "这一期讲怎么把字幕烧录进竖屏短视频，让字幕不被界面按钮挡住", l
    e = wrap_line("Check that every line fits the frame", 12)
    assert all(width_em(x) <= 12 for x in e) and " ".join(e) == "Check that every line fits the frame", e
    n = wrap_line("共计12345678元整", 4)
    assert any("12345678" in x for x in n), n
    assert ass_ts(3661.5) == "1:01:01.50"
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_burn.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("transcribe")
    t.add_argument("media", nargs="?")
    t.add_argument("-o", "--output", default="burn_in")
    t.add_argument("--dry-run", action="store_true")
    t.set_defaults(fn=cmd_transcribe)
    for name, fn in (("check", cmd_check), ("build", cmd_build)):
        c = s.add_parser(name)
        c.add_argument("srt")
        c.add_argument("--size", default="1920x1080", help="视频像素 宽x高，如 1080x1920")
        c.add_argument("--font", default="Noto Sans CJK SC")
        c.add_argument("--font-size", type=int, default=0)
        c.add_argument("--margin-v", type=int, default=None)
        c.add_argument("--margin-x", type=int, default=None)
        c.add_argument("--outline", type=int, default=3)
        c.add_argument("--wrap", action="store_true", help="超宽的行自动换行")
        c.add_argument("--video", default="")
        c.add_argument("-o", "--output", default="burn_out")
        c.set_defaults(fn=fn)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
