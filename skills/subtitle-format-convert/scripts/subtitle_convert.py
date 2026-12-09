#!/usr/bin/env python3
"""Subtitle format conversion (字幕格式转换): read SRT, WebVTT, ASS/SSA or LRC and write SRT, WebVTT, ASS, LRC or plain text,
keeping every cue's text and timing, with a round-trip check.

  python3 scripts/subtitle_convert.py selftest
  python3 scripts/subtitle_convert.py transcribe MEDIA -o OUT [--dry-run]
  python3 scripts/subtitle_convert.py inspect FILE
  python3 scripts/subtitle_convert.py convert FILE --to srt|vtt|ass|lrc|txt -o OUT [--offset SECONDS] [--keep-tags]
                                      [--font NAME] [--font-size N] [--play-res WxH] [--last-dur SECONDS]
  python3 scripts/subtitle_convert.py convert FILE --to all -o OUT

Input formats are recognised from the content, not the file name: SubRip (comma milliseconds), WebVTT (a WEBVTT header, dot
milliseconds), ASS/SSA ([Events] with Dialogue lines) and LRC (a [mm:ss.xx] stamp in front of each line). A UTF-8 byte order
mark is accepted. transcribe calls the official client's `recognize` (srt) and needs a key; with --dry-run it writes a demo
file and needs neither a key nor a network.
What is kept: the text of every cue (several lines stay several lines) and its start and end time, to the millisecond for SRT
and WebVTT, to the centisecond for ASS and LRC. What is dropped on purpose: ASS style and position tags, WebVTT cue settings
and tags such as <b>, and styles, unless --keep-tags is given, which leaves the tags in the text as they were. An LRC line has
only a start time, so its end is the next line's start, and the last line lasts --last-dur seconds (default 3). Converting to
LRC keeps only the start time and joins a cue's lines with a space. --offset shifts every time by that many seconds
(negative moves earlier; a cue pushed before zero is clamped to zero and reported). convert re-reads what it wrote and
compares the cue count and text with the source, and prints one line per file; any difference is an error. It does not
translate, retime to audio, split or merge cues, or style an ASS file beyond one default style. Python 3.9+ standard library
only. MIT licence.
"""
import argparse, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
EXT = {"srt": "srt", "vtt": "vtt", "ass": "ass", "lrc": "lrc", "txt": "txt"}
SAMPLE = [
    (0.0, 2.8, ["大家好，欢迎收看今天的视频。"]),
    (3.0, 6.4, ["这一期讲字幕格式怎么转，", "SRT、VTT、ASS 一次说清。"]),
    (6.8, 9.5, ["Import the file into your editor", "and check the first line."]),
    (10.0, 13.2, ["转换前后文字和时间都不变。"]),
    (13.6, 16.0, ["好，我们开始吧。"]),
]


def fmt_ts(sec, kind):
    ms = int(round(sec * 1000))
    if kind == "ass":
        cs = int(round(sec * 100))
        return "%d:%02d:%02d.%02d" % (cs // 360000, cs // 6000 % 60, cs // 100 % 60, cs % 100)
    if kind == "lrc":
        cs = int(round(sec * 100))
        return "%02d:%02d.%02d" % (cs // 6000, cs // 100 % 60, cs % 100)
    h, rem = divmod(ms, 3600000)
    m, rem = divmod(rem, 60000)
    s, ms = divmod(rem, 1000)
    return "%02d:%02d:%02d%s%03d" % (h, m, s, "," if kind == "srt" else ".", ms)


def parse_ts(s):
    m = re.match(r"\s*(?:(\d+):)?(\d+):(\d+)(?:[,.](\d+))?", s)
    if not m:
        raise K.KitError("时间轴格式不对：%s" % s.strip()[:40])
    h = int(m.group(1) or 0)
    frac = m.group(4) or "0"
    return h * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(frac) / (10 ** len(frac))


def read_text(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到字幕文件：%s" % path)
    raw = open(path, "rb").read()
    try:
        return raw.decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    except UnicodeDecodeError:
        raise K.KitError("文件不是 UTF-8 编码。请先用编辑器另存为 UTF-8 再转换（本工具不猜测其他编码）。")


def detect(text):
    head = text.lstrip()[:200]
    if head.startswith("WEBVTT"):
        return "vtt"
    if "[Events]" in text and re.search(r"^Dialogue:", text, re.M):
        return "ass"
    if re.search(r"^\s*\d+:\d+:\d+,\d+\s*-->", text, re.M):
        return "srt"
    if re.search(r"^\s*(?:\d+:)?\d+:\d+\.\d+\s*-->", text, re.M):
        return "vtt"
    if re.search(r"^\s*\[\d+:\d+(?:[.:]\d+)?\]", text, re.M):
        return "lrc"
    raise K.KitError("认不出字幕格式：需要 SRT、WebVTT、ASS/SSA 或 LRC。可先运行 transcribe --dry-run 看示例。")


def clean(line, keep_tags, kind):
    if keep_tags:
        return line.strip()
    if kind == "ass":
        line = re.sub(r"\{[^}]*\}", "", line)
    if kind in ("srt", "vtt"):
        line = re.sub(r"</?[a-zA-Z][^>]*>", "", line)
    return line.strip()


def parse_blocks(text, kind, keep_tags):
    cues = []
    for blk in re.split(r"\n\s*\n", text.strip()):
        ls = [l for l in blk.split("\n") if l.strip()]
        for i, l in enumerate(ls):
            if "-->" in l:
                a, b = l.split("-->", 1)
                b = b.strip().split(" ")[0]
                body = [clean(x, keep_tags, kind) for x in ls[i + 1:]]
                body = [x for x in body if x]
                cues.append([parse_ts(a), parse_ts(b), body])
                break
    return cues


def parse_ass(text, keep_tags):
    cues, fmt = [], None
    in_ev = False
    for l in text.split("\n"):
        s = l.strip()
        if s.startswith("["):
            in_ev = s.lower() == "[events]"
            continue
        if not in_ev:
            continue
        if s.startswith("Format:"):
            fmt = [x.strip() for x in s[7:].split(",")]
        elif s.startswith("Dialogue:"):
            if not fmt:
                raise K.KitError("ASS 的 [Events] 里缺少 Format 行。")
            parts = s[9:].split(",", len(fmt) - 1)
            row = dict(zip(fmt, [p.strip() if k != "Text" else p for k, p in zip(fmt, parts)]))
            body = row["Text"].replace("\\N", "\n").replace("\\n", "\n").replace("\\h", " ")
            lines = [clean(x, keep_tags, "ass") for x in body.split("\n")]
            cues.append([parse_ts(row["Start"]), parse_ts(row["End"]), [x for x in lines if x]])
    return cues


def parse_lrc(text, last_dur):
    items = []
    for l in text.split("\n"):
        m = re.match(r"^((?:\[\d+:\d+(?:[.:]\d+)?\])+)(.*)$", l.strip())
        if not m:
            continue
        body = m.group(2).strip()
        for st in re.findall(r"\[(\d+):(\d+)(?:[.:](\d+))?\]", m.group(1)):
            frac = st[2] or "0"
            items.append((int(st[0]) * 60 + int(st[1]) + int(frac) / (10 ** len(frac)), body))
    items.sort(key=lambda x: x[0])
    cues = []
    for i, (t, body) in enumerate(items):
        end = items[i + 1][0] if i + 1 < len(items) else t + last_dur
        cues.append([t, end, [body] if body else []])
    return cues


def load(path, keep_tags=False, last_dur=3.0):
    text = read_text(path)
    kind = detect(text)
    if kind == "ass":
        cues = parse_ass(text, keep_tags)
    elif kind == "lrc":
        cues = parse_lrc(text, last_dur)
    else:
        cues = parse_blocks(text, kind, keep_tags)
    if not cues:
        raise K.KitError("识别为 %s，但没有读到任何字幕条。" % kind.upper())
    return kind, cues


def shift(cues, offset):
    clamped = 0
    out = []
    for a, b, t in cues:
        na, nb = a + offset, b + offset
        if na < 0 or nb < 0:
            clamped += 1
        out.append([max(0.0, na), max(0.0, nb), t])
    return out, clamped


def render(cues, kind, font="Arial", size=48, res="1920x1080", title=""):
    if kind == "srt":
        return "\n".join("%d\n%s --> %s\n%s\n" % (i, fmt_ts(a, "srt"), fmt_ts(b, "srt"), "\n".join(t)) for i, (a, b, t) in enumerate(cues, 1))
    if kind == "vtt":
        return "WEBVTT\n\n" + "\n".join("%s --> %s\n%s\n" % (fmt_ts(a, "vtt"), fmt_ts(b, "vtt"), "\n".join(t)) for a, b, t in cues)
    if kind == "ass":
        w, h = res.lower().split("x")
        head = ("[Script Info]\nScriptType: v4.00+\nPlayResX: %s\nPlayResY: %s\nWrapStyle: 0\n\n[V4+ Styles]\n"
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, "
                "ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
                "Style: Default,%s,%d,&H00FFFFFF,&H000000FF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,2,1,2,20,20,40,1\n\n"
                "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n") % (w, h, font, size)
        return head + "".join("Dialogue: 0,%s,%s,Default,,0,0,0,,%s\n" % (fmt_ts(a, "ass"), fmt_ts(b, "ass"), "\\N".join(t)) for a, b, t in cues)
    if kind == "lrc":
        return "".join("[%s]%s\n" % (fmt_ts(a, "lrc"), " ".join(t)) for a, b, t in cues)
    if kind == "txt":
        return "".join(" ".join(t) + "\n" for a, b, t in cues)
    raise K.KitError("不支持的目标格式：%s（可选 srt、vtt、ass、lrc、txt、all）" % kind)


def texts(cues, joined):
    return [(" ".join(t) if joined else "\n".join(t)).strip() for a, b, t in cues]


def verify(out_path, kind, src_cues, joined, tol):
    if kind == "txt":
        back = [l for l in open(out_path, encoding="utf-8").read().split("\n") if l.strip() or True][:-1]
        return len(back) == len(src_cues) and back == texts(src_cues, True), "txt 逐行对照"
    k, cues = load(out_path, True)
    if len(cues) != len(src_cues):
        return False, "条数 %d 对 %d" % (len(cues), len(src_cues))
    if texts(cues, joined) != texts(src_cues, joined):
        return False, "文字不一致"
    if k == "lrc":
        return True, "文字一致（只保留起点）"
    for (a, b, _), (c, d, _) in zip(cues, src_cues):
        if abs(a - c) > tol or abs(b - d) > tol:
            return False, "时间偏差超过 %.3f 秒" % tol
    return True, "条数、文字、时间一致"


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
        p = os.path.join(a.output, "transcript.srt")
        open(p, "w", encoding="utf-8").write(render([list(c) for c in SAMPLE], "srt"))
        print("wrote %s（%d 条，示例字幕）  [dry-run：未调用接口]" % (p, len(SAMPLE)))
        return 0
    K.require_key(False)
    if not a.media or not os.path.isfile(a.media):
        raise K.KitError("找不到音视频文件：%s" % a.media)
    run_recognize(a.media, a.output)
    print("wrote %s/transcript.srt" % a.output)
    return 0


def cmd_inspect(a):
    kind, cues = load(a.file, a.keep_tags)
    text = read_text(a.file)
    print("格式：%s  字幕条数：%d  时间范围：%s - %s" % (kind.upper(), len(cues), fmt_ts(cues[0][0], "srt"), fmt_ts(cues[-1][1], "srt")))
    empty = sum(1 for c in cues if not c[2])
    over = sum(1 for i in range(len(cues) - 1) if cues[i][1] > cues[i + 1][0] + 1e-6)
    bad = sum(1 for c in cues if c[1] <= c[0])
    multi = sum(1 for c in cues if len(c[2]) > 1)
    tags = len(re.findall(r"\{\\[^}]*\}|</?[a-zA-Z][^>]*>", text))
    print("空文字条：%d  多行条：%d  与下一条重叠：%d  结束不晚于开始：%d  样式标记：%d 处" % (empty, multi, over, bad, tags))
    return 0


def cmd_convert(a):
    last = a.last_dur
    kind, cues = load(a.file, a.keep_tags, last)
    cues, clamped = shift(cues, a.offset) if a.offset else (cues, 0)
    targets = list(EXT) if a.to == "all" else [a.to]
    for t in targets:
        if t not in EXT:
            raise K.KitError("不支持的目标格式：%s（可选 srt、vtt、ass、lrc、txt、all）" % t)
    os.makedirs(a.output, exist_ok=True)
    base = os.path.splitext(os.path.basename(a.file))[0]
    bad = 0
    print("读入 %s：%d 条%s" % (kind.upper(), len(cues), ("；平移 %+.3f 秒，%d 条被截到 0 秒" % (a.offset, clamped)) if a.offset else ""))
    for t in targets:
        if t == kind and a.to == "all":
            continue
        out = os.path.join(a.output, "%s.%s" % (base, EXT[t]))
        open(out, "w", encoding="utf-8", newline="\n").write(render(cues, t, a.font, a.font_size, a.play_res))
        ok, note = verify(out, t, cues, t in ("lrc", "txt"), 0.0051 if t in ("srt", "vtt") else 0.0101)
        bad += not ok
        print("%s %s -> %s  %s" % ("OK" if ok else "FAIL", t.upper(), out, note))
    if bad:
        raise K.KitError("有 %d 个文件回读核对不一致，请检查源字幕。" % bad)
    return 0


def cmd_selftest(a):
    import tempfile
    assert fmt_ts(3661.5, "srt") == "01:01:01,500" and fmt_ts(3661.5, "vtt") == "01:01:01.500"
    assert fmt_ts(3661.5, "ass") == "1:01:01.50" and fmt_ts(75.25, "lrc") == "01:15.25"
    assert abs(parse_ts("00:01:02,500") - 62.5) < 1e-9 and abs(parse_ts("01:02.500") - 62.5) < 1e-9
    d = tempfile.mkdtemp()
    src = [list(c) for c in SAMPLE]
    for k in ("srt", "vtt", "ass"):
        p = os.path.join(d, "a." + k)
        open(p, "w", encoding="utf-8").write(render(src, k))
        kind, back = load(p)
        assert kind == k and len(back) == len(src) and texts(back, False) == texts(src, False), k
    p = os.path.join(d, "a.lrc")
    open(p, "w", encoding="utf-8").write(render(src, "lrc"))
    kind, back = load(p)
    assert kind == "lrc" and len(back) == len(src) and abs(back[1][0] - 3.0) < 0.011
    ass = "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\nDialogue: 0,0:00:01.00,0:00:02.50,Default,,0,0,0,,{\\an8\\pos(1,2)}你好，世界\\N第二行\n"
    c = parse_ass(ass, False)
    assert c == [[1.0, 2.5, ["你好，世界", "第二行"]]], c
    s, n = shift([[1.0, 2.0, ["x"]]], -1.5)
    assert s == [[0.0, 0.5, ["x"]]] and n == 1
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_convert.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("transcribe")
    t.add_argument("media", nargs="?")
    t.add_argument("-o", "--output", default="sub_out")
    t.add_argument("--dry-run", action="store_true")
    t.set_defaults(fn=cmd_transcribe)
    i = s.add_parser("inspect")
    i.add_argument("file")
    i.add_argument("--keep-tags", action="store_true")
    i.set_defaults(fn=cmd_inspect)
    c = s.add_parser("convert")
    c.add_argument("file")
    c.add_argument("--to", required=True, help="srt、vtt、ass、lrc、txt 或 all")
    c.add_argument("-o", "--output", default="sub_out")
    c.add_argument("--offset", type=float, default=0.0, help="整体平移秒数，负数提前")
    c.add_argument("--keep-tags", action="store_true", help="保留样式标记，不清理")
    c.add_argument("--font", default="Arial", help="ASS 默认样式字体名")
    c.add_argument("--font-size", type=int, default=48)
    c.add_argument("--play-res", default="1920x1080", help="ASS 画布，如 1920x1080")
    c.add_argument("--last-dur", type=float, default=3.0, help="LRC 最后一行显示秒数")
    c.set_defaults(fn=cmd_convert)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
