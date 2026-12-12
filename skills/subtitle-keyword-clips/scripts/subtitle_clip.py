#!/usr/bin/env python3
"""Subtitle keyword clips (字幕关键词切片): search an SRT for words and cut the matching moments out of the video with ffmpeg.

  python3 scripts/subtitle_clip.py selftest
  python3 scripts/subtitle_clip.py demo -o OUT                   # writes demo.srt and keywords.txt, no key, no network
  python3 scripts/subtitle_clip.py transcribe MEDIA -o OUT [--dry-run]
  python3 scripts/subtitle_clip.py find SRT KEYWORDS -o OUT [--video MEDIA] [--before 1.0] [--after 1.5] [--gap 2.0] [--max-len 90] [--regex]
  python3 scripts/subtitle_clip.py cut MEDIA OUT/clips.csv -o OUT/clips [--copy]

KEYWORDS is a comma-separated string or a text file with one word per line (a path that exists is read as a file).
find matches each keyword in every cue (case, full-width and half-width forms are ignored; --regex treats a keyword as a
regular expression), pads each hit with --before and --after seconds, merges hits closer than --gap seconds into one clip,
splits clips longer than --max-len seconds, and writes clips.csv, clips.md and cut.sh (cut.sh is only written, never run).
cut runs ffmpeg once per row of clips.csv (re-encoding by default so every clip starts exactly where listed; --copy cuts
at keyframes and is faster but may start earlier) and then checks that each output file exists. It needs ffmpeg on PATH.
transcribe calls the official client's recognize (srt) and needs a key; with --dry-run it writes a demo file and needs
neither a key nor a network. It does not judge whether a moment is interesting, add captions, or change the picture.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, shlex, shutil, subprocess, sys, unicodedata
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
ARROW = re.compile(r"(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)")
DEMO_SRT = [
    (0.0, 4.0, "大家好，今天聊聊剪辑里最费时间的事：找素材。"),
    (4.2, 8.0, "第一步，先把整期视频的字幕导出来。"),
    (8.2, 12.0, "有了字幕，想找哪一句话，直接搜关键词就行。"),
    (12.2, 16.0, "比如搜“转场”，所有讲到转场的地方都会列出来。"),
    (16.2, 21.0, "挨得很近的几处，会合成一个片段，不会切成碎片。"),
    (40.0, 44.0, "中间这一大段是别的话题，和关键词没有关系。"),
    (60.0, 64.0, "再说回转场：转场不要太花，三种以内就够。"),
    (64.2, 68.0, "字幕里的转场两个字，就是切片的依据。"),
    (90.0, 94.0, "最后总结一下，今天的内容就到这里。"),
]
DEMO_KEYWORDS = "转场\n关键词\n"
SAMPLE = DEMO_SRT


def sec(s):
    h, m, r = s.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(r)


def read_srt(path):
    try:
        raw = open(path, "rb").read()
    except OSError:
        raise K.KitError("找不到字幕文件：%s" % path)
    try:
        txt = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            txt = raw.decode("gb18030")
        except UnicodeDecodeError:
            raise K.KitError("文件不是 UTF-8 也不是 GB18030，请另存为 UTF-8。")
    lines = txt.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    heads = [i for i, l in enumerate(lines) if ARROW.search(l)]
    if not heads:
        raise K.KitError("没有读到时间轴行（形如 00:00:01,000 --> 00:00:02,000）：%s 不是 SRT 文件。" % path)
    cues = []
    for n, h in enumerate(heads):
        end = heads[n + 1] if n + 1 < len(heads) else len(lines)
        if n + 1 < len(heads) and end - 1 > h and re.fullmatch(r"\s*\d+\s*", lines[end - 1]):
            end -= 1
        m = ARROW.search(lines[h])
        text = " ".join(l.strip() for l in lines[h + 1:end] if l.strip())
        cues.append((sec(m.group(1)), sec(m.group(2)), text))
    return cues


def read_keywords(arg):
    if os.path.isfile(arg):
        raw = open(arg, "rb").read().decode("utf-8-sig", "replace")
        words = [w.strip() for w in raw.splitlines()]
    else:
        words = [w.strip() for w in re.split(r"[,，]", arg)]
    words = [w for w in words if w]
    if not words:
        raise K.KitError("关键词为空：请写成 转场,关键词 这样的逗号分隔，或给一个每行一个词的文本文件。")
    return words


def fold(s):
    return unicodedata.normalize("NFKC", s).lower()


def find_hits(cues, words, regex):
    pats = []
    for w in words:
        try:
            pats.append((w, re.compile(w if regex else re.escape(fold(w)), re.I)))
        except re.error:
            raise K.KitError("关键词不是有效的正则表达式：%s" % w)
    hits, count = [], {w: 0 for w in words}
    for n, (a, b, text) in enumerate(cues, 1):
        t = text if regex else fold(text)
        got = [w for w, p in pats if p.search(t)]
        for w in got:
            count[w] += 1
        if got:
            hits.append((n, a, b, got, text))
    return hits, count


def build_clips(hits, before, after, gap, max_len, total_end):
    spans = []
    for n, a, b, got, text in hits:
        s, e = max(0.0, a - before), min(total_end, b + after)
        if spans and s - spans[-1]["end"] <= gap:
            c = spans[-1]
            c["end"] = max(c["end"], e)
            c["cues"].append(n)
            c["words"] |= set(got)
            c["text"].append(text)
        else:
            spans.append(dict(start=s, end=e, cues=[n], words=set(got), text=[text]))
    out = []
    for c in spans:
        s = c["start"]
        parts = []
        while c["end"] - s > max_len:
            parts.append((s, s + max_len))
            s += max_len
        parts.append((s, c["end"]))
        for i, (ps, pe) in enumerate(parts):
            out.append(dict(start=ps, end=pe, cues=c["cues"], words=sorted(c["words"]), text=" / ".join(c["text"]), part=i + 1, parts=len(parts)))
    return out


def fmt(x):
    return "%.3f" % x


def cut_cmd(media, c, outfile, copy):
    base = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error"]
    if copy:
        return base + ["-ss", fmt(c["start"]), "-to", fmt(c["end"]), "-i", media, "-c", "copy", "-avoid_negative_ts", "make_zero", outfile]
    return base + ["-i", media, "-ss", fmt(c["start"]), "-to", fmt(c["end"]), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-c:a", "aac", "-movflags", "+faststart", outfile]


def cmd_find(a):
    cues = read_srt(a.srt)
    words = read_keywords(a.keywords)
    hits, count = find_hits(cues, words, a.regex)
    os.makedirs(a.output, exist_ok=True)
    total_end = max(b for _, b, _ in cues) + a.after
    clips = build_clips(hits, a.before, a.after, a.gap, a.max_len, total_end)
    print("读到 %d 条字幕、%d 个关键词，命中 %d 条字幕，合成 %d 个片段" % (len(cues), len(words), len(hits), len(clips)))
    for w in words:
        print("  %s：%d 条字幕%s" % (w, count[w], "" if count[w] else "（没有命中）"))
    rows = []
    for i, c in enumerate(clips, 1):
        c["name"] = "clip_%02d.mp4" % i
        rows.append(c)
        print("  片段 %d：%s → %s（%.1f 秒）关键词 %s，字幕第 %s 条" % (i, K.ts(c["start"], "."), K.ts(c["end"], "."), c["end"] - c["start"], "、".join(c["words"]), ",".join(map(str, c["cues"]))))
    with open(os.path.join(a.output, "clips.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["name", "start", "end", "duration", "keywords", "cues", "text"])
        for c in rows:
            w.writerow([c["name"], fmt(c["start"]), fmt(c["end"]), fmt(c["end"] - c["start"]), "|".join(c["words"]), " ".join(map(str, c["cues"])), c["text"]])
    with open(os.path.join(a.output, "clips.md"), "w", encoding="utf-8") as f:
        f.write("# 关键词片段清单\n\n字幕：%s；关键词：%s；前留 %.1f 秒、后留 %.1f 秒、合并间隔 %.1f 秒\n\n" % (os.path.basename(a.srt), "、".join(words), a.before, a.after, a.gap))
        f.write("| 片段 | 开始 | 结束 | 时长（秒） | 关键词 | 字幕条号 |\n|---|---|---|---|---|---|\n")
        for c in rows:
            f.write("| %s | %s | %s | %.1f | %s | %s |\n" % (c["name"], K.ts(c["start"], "."), K.ts(c["end"], "."), c["end"] - c["start"], "、".join(c["words"]), " ".join(map(str, c["cues"]))))
        f.write("\n没有命中的关键词：%s\n" % ("、".join(w for w in words if not count[w]) or "无"))
    media = a.video or "你的视频.mp4"
    with open(os.path.join(a.output, "cut.sh"), "w", encoding="utf-8") as f:
        f.write("#!/bin/sh\n# 只生成、不自动运行；确认 clips.md 后再执行\nmkdir -p clips\n")
        for c in rows:
            f.write(" ".join(shlex.quote(x) for x in cut_cmd(media, c, "clips/" + c["name"], False)) + "\n")
    print("wrote %s、%s、%s" % (os.path.join(a.output, "clips.csv"), os.path.join(a.output, "clips.md"), os.path.join(a.output, "cut.sh")))
    if not clips:
        print("没有命中任何关键词：检查关键词写法，或加 --regex 用正则。")
    return 0


def cmd_cut(a):
    if not os.path.isfile(a.media):
        raise K.KitError("找不到视频文件：%s" % a.media)
    if not shutil.which("ffmpeg"):
        raise K.KitError("没有找到 ffmpeg，请先安装并加入 PATH；也可以用 find 生成的 cut.sh 到装有 ffmpeg 的机器上运行。")
    try:
        rows = list(csv.DictReader(open(a.clips, encoding="utf-8-sig", newline="")))
    except OSError:
        raise K.KitError("找不到片段清单：%s（先运行 find）" % a.clips)
    if not rows or "start" not in rows[0]:
        raise K.KitError("片段清单不是 find 生成的 clips.csv。")
    os.makedirs(a.output, exist_ok=True)
    bad = 0
    for r in rows:
        c = dict(start=float(r["start"]), end=float(r["end"]))
        out = os.path.join(a.output, r["name"])
        p = subprocess.run(cut_cmd(a.media, c, out, a.copy), capture_output=True, text=True)
        ok = p.returncode == 0 and os.path.isfile(out) and os.path.getsize(out) > 0
        bad += not ok
        print("  %s %s（%s → %s）%s" % (r["name"], "完成" if ok else "失败", K.ts(c["start"], "."), K.ts(c["end"], "."), "" if ok else (p.stderr.strip().splitlines() or [""])[-1][:120]))
    print("共 %d 个片段，成功 %d 个，失败 %d 个" % (len(rows), len(rows) - bad, bad))
    return 1 if bad else 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "demo.srt"), DEMO_SRT)
    open(os.path.join(a.output, "keywords.txt"), "w", encoding="utf-8").write(DEMO_KEYWORDS)
    print("wrote %s、%s（示例字幕和关键词）" % (os.path.join(a.output, "demo.srt"), os.path.join(a.output, "keywords.txt")))
    return 0


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "transcript.srt")
    if a.dry_run:
        K.write_srt(p, SAMPLE)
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


def cmd_selftest(a):
    hits, count = find_hits(list(DEMO_SRT), ["转场", "ＡＢＣ", "没有这个词"], False)
    assert count["转场"] == 3 and count["没有这个词"] == 0, count
    clips = build_clips(hits, 1.0, 1.5, 2.0, 90, 100)
    assert len(clips) == 2 and abs(clips[0]["start"] - 11.2) < 1e-6, clips
    c = build_clips([(1, 0.0, 1.0, ["x"], "x")], 0, 0, 2, 10, 100)
    assert len(c) == 1
    c = build_clips([(1, 0.0, 1.0, ["x"], "x"), (2, 2.0, 50.0, ["x"], "x")], 0, 0, 5, 20, 100)
    assert len(c) == 3 and c[0]["end"] - c[0]["start"] == 20, c
    assert fold("ＡＢＣ") == "abc"
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_clip.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo")
    d.add_argument("-o", "--output", default="clip_demo")
    d.set_defaults(fn=cmd_demo)
    t = s.add_parser("transcribe")
    t.add_argument("media", nargs="?")
    t.add_argument("-o", "--output", default="clip_in")
    t.add_argument("--dry-run", action="store_true")
    t.set_defaults(fn=cmd_transcribe)
    f = s.add_parser("find")
    f.add_argument("srt")
    f.add_argument("keywords")
    f.add_argument("-o", "--output", default="clip_out")
    f.add_argument("--video")
    f.add_argument("--before", type=float, default=1.0)
    f.add_argument("--after", type=float, default=1.5)
    f.add_argument("--gap", type=float, default=2.0)
    f.add_argument("--max-len", type=float, default=90.0)
    f.add_argument("--regex", action="store_true")
    f.set_defaults(fn=cmd_find)
    c = s.add_parser("cut")
    c.add_argument("media")
    c.add_argument("clips")
    c.add_argument("-o", "--output", default="clips")
    c.add_argument("--copy", action="store_true")
    c.set_defaults(fn=cmd_cut)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
