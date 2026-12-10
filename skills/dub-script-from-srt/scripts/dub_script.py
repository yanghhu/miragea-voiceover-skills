#!/usr/bin/env python3
"""Subtitle to dub script (字幕转配音稿): turn an SRT into clean, sentence-level lines that are ready to be voiced.

  python3 scripts/dub_script.py selftest
  python3 scripts/dub_script.py transcribe MEDIA -o OUT [--dry-run]
  python3 scripts/dub_script.py check SRT
  python3 scripts/dub_script.py build SRT -o OUT [--join-gap 0.8] [--max-sec 12]

SRT is any UTF-8 SubRip file (yours, or the one `transcribe` writes through the official client's `recognize`; with --dry-run
it writes a demo file and needs no key or network). check lists what would get in the way of reading the file aloud: markup
tags, music and sound-effect cues, speaker labels, and cues that stop in the middle of a sentence. build cleans the text
(removes tags, drops cues that are only a bracketed sound note or a music mark, strips a leading [Name] or NAME: label and a
leading dash), then joins consecutive cues when the earlier one does not end a sentence, the gap to the next is at most
--join-gap seconds and the joined slot stays within --max-sec. It writes OUT/script.md (numbered lines with their slot),
OUT/dub_lines.csv (number, start, end, slot seconds, rough reading seconds, text, merged from), OUT/dub_script.srt (one cue
per sentence, same slots) and OUT/script_report.md. The reading time is a rough estimate from character counts, not a
measurement; real length comes from the generated audio. It never rewrites, translates or shortens a sentence, and it does
not call the service except in transcribe. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
END = "。！？!?…；;.”\"」』）)"
SAMPLE = [
    (1.0, 3.2, "各位同学好，今天我们来讲"),
    (3.3, 5.6, "怎样把一份字幕文件变成配音稿。"),
    (6.0, 7.5, "[背景音乐]"),
    (8.0, 10.4, "[旁白] 第一步，先把标记"),
    (10.5, 12.8, "和音效提示清理掉。"),
    (13.2, 15.0, "♪ ♪"),
    (15.5, 17.0, "- 第二步，合并断开的句子。"),
    (17.4, 19.2, "{\\i1}注意不要改动原话。{\\i0}"),
    (19.6, 21.5, "Step three: read the script"),
    (21.6, 23.8, "out loud before you record."),
]
TAG = re.compile(r"<[^>]+>|\{\\[^}]*\}")
NOTE = re.compile(r"^[\[\(（【\uff3b]([^\]\)）】\uff3d]{1,20})[\]\)）】\uff3d]$")
LABEL = re.compile(r"^(?:[\[（【]([^\]）】]{1,12})[\]）】]\s*|([A-Z][A-Z0-9 ]{1,15}):\s+)")
MUSIC = re.compile(r"^[\s♪♫#]+$")
SOUND_WORDS = ("music", "applause", "laughter", "silence", "noise", "sfx", "音乐", "掌声", "笑声", "音效", "静音", "背景", "bgm")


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
                cues.append((parse_ts(a), parse_ts(b), " ".join(x.strip() for x in ls[i + 1:])))
                break
    if not cues:
        raise K.KitError("没有读到带时间轴的字幕：文件需要是 SRT 格式（序号、时间轴、文字）。可先运行 transcribe --dry-run 看示例。")
    return cues


def is_sound_note(t):
    t = t.strip()
    if MUSIC.match(t):
        return True
    m = NOTE.match(t)
    return bool(m and any(w in m.group(1).lower() for w in SOUND_WORDS))


def clean(text):
    """returns (cleaned text, list of what was removed)"""
    removed = []
    t = text
    if TAG.search(t):
        removed.append("标记")
        t = TAG.sub("", t)
    t = t.strip()
    if is_sound_note(t):
        return "", removed + ["声音提示"]
    m = LABEL.match(t)
    if m and not is_sound_note(m.group(0).strip()):
        removed.append("说话人标签")
        t = t[m.end():]
    t = re.sub(r"^[-–—]\s*", "", t.strip())
    t = re.sub(r"\s+", " ", t).strip()
    return t, removed


def ends_sentence(t):
    return bool(t) and t[-1] in END


def join_text(a, b):
    if re.search(r"[A-Za-z0-9,]$", a) and re.match(r"^[A-Za-z0-9]", b):
        return a + " " + b
    return a + b


def build_lines(cues, join_gap=0.8, max_sec=12.0):
    items = []  # (start, end, text, [src idx], removed set)
    for i, (s, e, t) in enumerate(cues, 1):
        c, rem = clean(t)
        if not c:
            continue
        items.append([s, e, c, [i], set(rem)])
    out = []
    for it in items:
        if out and not ends_sentence(out[-1][2]) and it[0] - out[-1][1] <= join_gap and it[1] - out[-1][0] <= max_sec:
            p = out[-1]
            p[1] = it[1]
            p[2] = join_text(p[2], it[2])
            p[3] += it[3]
            p[4] |= it[4]
        else:
            out.append(it)
    return out


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    if a.dry_run:
        K.write_srt(os.path.join(a.output, "transcript.srt"), SAMPLE)
        print("wrote %s/transcript.srt（%d 条，示例字幕）  [dry-run：未调用接口]" % (a.output, len(SAMPLE)))
        return 0
    K.require_key(False)
    if not a.media or not os.path.isfile(a.media):
        raise K.KitError("找不到音视频文件：%s" % a.media)
    p = os.path.join(a.output, "transcript.srt")
    if os.path.exists(p):
        os.remove(p)
    r = subprocess.run([sys.executable, K.CLIENT, "recognize", "--file", a.media, "--wait", "--subtitle-format", "srt", "--output", p],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write((r.stdout + r.stderr)[-600:] + "\n")
        raise SystemExit(r.returncode or 1)
    print("wrote %s" % p)
    return 0


def cmd_check(a):
    cues = read_srt(a.srt)
    notes, broken = [], 0
    for i, (s, e, t) in enumerate(cues, 1):
        c, rem = clean(t)
        if rem:
            notes.append("第 %d 条含%s：%s" % (i, "、".join(rem), t[:24]))
        if c and not ends_sentence(c) and i < len(cues):
            broken += 1
            notes.append("第 %d 条没有在句末停住：%s" % (i, c[-12:]))
    print("共 %d 条字幕" % len(cues))
    for n in notes:
        print("提醒：" + n)
    lines = build_lines(cues)
    print("build 后会得到 %d 个整句；断在句中的字幕条 %d 条" % (len(lines), broken))
    return 0


def cmd_build(a):
    cues = read_srt(a.srt)
    lines = build_lines(cues, a.join_gap, a.max_sec)
    if not lines:
        raise K.KitError("清理后没有可朗读的文字。")
    os.makedirs(a.output, exist_ok=True)
    md = ["# 配音稿", "", "共 %d 句，来自 %d 条字幕。槽位是字幕给出的时间；朗读秒数是按字数的粗估，不是实测。" % (len(lines), len(cues)), ""]
    flags = []
    with open(os.path.join(a.output, "dub_lines.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "开始", "结束", "槽位秒", "粗估朗读秒", "文字", "合并自字幕条"])
        for n, (s, e, t, src, rem) in enumerate(lines, 1):
            slot, est = e - s, K.estimate_seconds(t)
            w.writerow(["%03d" % n, K.ts(s, "."), K.ts(e, "."), "%.2f" % slot, "%.2f" % est, t, "+".join(str(x) for x in src)])
            md.append("%03d | %s - %s | %s" % (n, K.ts(s, "."), K.ts(e, "."), t))
            if est > slot * 1.15:
                flags.append("第 %03d 句粗估 %.1f 秒，槽位 %.1f 秒" % (n, est, slot))
    K.write_srt(os.path.join(a.output, "dub_script.srt"), [(s, e, t) for s, e, t, _, _ in lines])
    open(os.path.join(a.output, "script.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    dropped = len(cues) - sum(len(x[3]) for x in lines)
    merged = sum(1 for x in lines if len(x[3]) > 1)
    rep = ["# 脚本报告", "", "- 字幕 %d 条 → 配音稿 %d 句" % (len(cues), len(lines)),
           "- 合并了断在句中的字幕：%d 句" % merged, "- 丢弃的纯声音提示或音乐标记：%d 条" % dropped, "", "## 槽位偏紧的句子（粗估）", ""]
    rep += ["- " + x for x in flags] or ["- 没有"]
    open(os.path.join(a.output, "script_report.md"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
    print("字幕 %d 条 → 配音稿 %d 句（合并 %d 句，丢弃 %d 条声音提示）；槽位偏紧 %d 句" % (len(cues), len(lines), merged, dropped, len(flags)))
    for x in flags:
        print("  " + x)
    print("已写入 %s/script.md、dub_lines.csv、dub_script.srt、script_report.md" % a.output)
    return 0


def cmd_selftest(a):
    assert clean("<i>你好。</i>") == ("你好。", ["标记"]), clean("<i>你好。</i>")
    assert clean("[Music]")[0] == "" and clean("♪ ♪")[0] == ""
    assert clean("[旁白] 开始")[0] == "开始"
    assert clean("- 好的。")[0] == "好的。"
    assert clean("[小明] 你好")[0] == "你好"
    assert clean("注意：不要改")[0] == "注意：不要改"
    lines = build_lines([(0, 2, "前半句"), (2.1, 4, "后半句。"), (9, 10, "另一句。")])
    assert [x[2] for x in lines] == ["前半句后半句。", "另一句。"], lines
    assert join_text("Step three", "read") == "Step three read"
    lines = build_lines([(0, 2, "前半句"), (5, 7, "太远不合并。")], 0.8)
    assert len(lines) == 2
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="dub_script.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("transcribe")
    t.add_argument("media", nargs="?")
    t.add_argument("-o", "--output", default="script_in")
    t.add_argument("--dry-run", action="store_true")
    t.set_defaults(fn=cmd_transcribe)
    c = s.add_parser("check")
    c.add_argument("srt")
    c.set_defaults(fn=cmd_check)
    b = s.add_parser("build")
    b.add_argument("srt")
    b.add_argument("-o", "--output", default="script_out")
    b.add_argument("--join-gap", type=float, default=0.8, dest="join_gap")
    b.add_argument("--max-sec", type=float, default=12.0, dest="max_sec")
    b.set_defaults(fn=cmd_build)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
