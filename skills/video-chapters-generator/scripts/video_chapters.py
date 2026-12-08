#!/usr/bin/env python3
"""Video / audio -> timed transcript -> chapter break candidates -> checked chapter list -> platform formats.

  python3 scripts/video_chapters.py selftest
  python3 scripts/video_chapters.py transcribe MEDIA -o OUT [--dry-run]
  python3 scripts/video_chapters.py candidates OUT/transcript.srt -o OUT [--min-gap 2.5] [--min-chapter 20] [--max-chapters 12]
  python3 scripts/video_chapters.py check chapters.txt [--srt OUT/transcript.srt] [--duration 秒]
  python3 scripts/video_chapters.py export chapters.txt -o OUT [--srt OUT/transcript.srt] [--snap]

transcribe calls the official client's `recognize` (srt). candidates lists places where the speaker pauses or a new
topic word shows up, with the first words after each point; it does not name chapters. You (or your Agent) read the
transcript and write chapters.txt, one chapter per line:  mm:ss 标题   (or h:mm:ss 标题).
check tests the list against the rules video sites publish: first chapter at 00:00, at least 3 chapters, ascending,
every chapter at least 10 seconds, titles not empty or too long; with --srt it also warns when a time is not at the
start of a sentence and names the nearest one. export writes youtube.txt (paste into a description), chapters.json
(podcast chapter JSON) and chapters.vtt.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, json, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
MIN_CHAPTER = 10.0
SAMPLE_TOPICS = [
    (0, ["大家好，今天这期视频教你在家用手冲壶做一杯干净的咖啡。", "全程几分钟，先讲器具，再讲粉水比，最后讲冲煮手法。"]),
    (42, ["先说器具，手冲壶、滤杯、滤纸、电子秤和分享壶是最基本的五样。", "细嘴壶更容易控制水流，电子秤用来称粉和称水。", "滤纸建议提前用热水冲一遍，去掉纸味，也能给杯子预热。"]),
    (151, ["接下来是粉水比，新手可以先从一比十五开始。", "也就是十五克粉配二百二十五克水，喜欢浓一点就把水减少一些。", "研磨度偏中细，像细砂糖的粗细，太细会堵，太粗会水。"]),
    (268, ["现在开始冲煮，第一步是闷蒸，先注入粉重两倍的水。", "等三十秒左右，粉层鼓起来，说明咖啡豆比较新鲜。", "闷蒸的作用是让二氧化碳先排出来，后面萃取更均匀。"]),
    (361, ["闷蒸结束后分两到三次注水，水流从中心向外画圈，不要冲到滤纸边缘。", "每次水位降到一半时再注下一次，总时间控制在两分半到三分钟。", "如果水流断断续续，说明研磨偏细，下次调粗一点。"]),
    (493, ["出现偏酸、偏苦、发涩怎么办，这里有三个最常见的调整方向。", "偏酸就把研磨调细一点或水温提高两度，偏苦就反过来。", "发涩多半是萃取过度或注水搅动太大，减少一次注水试试。"]),
    (590, ["好了，今天的内容就到这里，先按这个配方试三杯，记下每次的差别。", "下期讲手冲咖啡的豆子怎么选，我们下期再见。"]),
]


def parse_ts(s):
    m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+)", s.strip())
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4).ljust(3, "0")[:3]) / 1000.0


def read_srt(path):
    txt = open(path, encoding="utf-8").read().replace("\r", "")
    out = []
    for blk in re.split(r"\n\s*\n", txt.strip()):
        ls = [l for l in blk.split("\n") if l.strip()]
        for i, l in enumerate(ls):
            if "-->" in l:
                a, b = l.split("-->")
                out.append((parse_ts(a), parse_ts(b), " ".join(ls[i + 1:]).strip()))
                break
    if not out:
        raise K.KitError("没有读到带时间轴的字幕，请先运行 transcribe，或检查文件是否为 SRT 格式")
    return out


def sample_cues():
    cues, t = [], 0.0
    for _, lines in SAMPLE_TOPICS:
        t = t + 3.0 if cues else 0.0
        for ln in lines:
            d = max(4.0, K.estimate_seconds(ln))
            cues.append((t, t + d, ln))
            t += d + 0.6
    return cues


def mmss(sec):
    h, r = divmod(int(sec), 3600)
    m, s = divmod(r, 60)
    return "%d:%02d:%02d" % (h, m, s) if h else "%02d:%02d" % (m, s)


def parse_time(s):
    p = s.split(":")
    if not 2 <= len(p) <= 3 or not all(x.isdigit() for x in p):
        return None
    v = [int(x) for x in p]
    if v[-1] > 59 or (len(v) == 3 and v[1] > 59):
        return None
    return v[0] * 60 + v[1] if len(v) == 2 else v[0] * 3600 + v[1] * 60 + v[2]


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
        cues = sample_cues()
        K.write_srt(os.path.join(a.output, "transcript.srt"), cues)
        print("wrote %s/transcript.srt（%d 句，约 %s）  [dry-run：示例视频，未调用接口]" % (a.output, len(cues), mmss(cues[-1][1])))
        return 0
    K.require_key(False)
    if not a.media or not os.path.isfile(a.media):
        raise K.KitError("找不到音视频文件：%s" % a.media)
    run_recognize(a.media, a.output)
    print("wrote %s/transcript.srt" % a.output)
    return 0


def find_candidates(cues, min_gap, min_chapter, max_chapters):
    cand = []
    last = 0.0
    for i in range(1, len(cues)):
        gap = cues[i][0] - cues[i - 1][1]
        if gap >= min_gap and cues[i][0] - last >= min_chapter:
            cand.append((cues[i][0], gap, cues[i][2]))
            last = cues[i][0]
    total = cues[-1][1]
    if len(cand) > max_chapters - 1:
        cand = sorted(sorted(cand, key=lambda x: -x[1])[:max_chapters - 1])
    return cand, total


def cmd_candidates(a):
    cues = read_srt(a.srt)
    cand, total = find_candidates(cues, a.min_gap, a.min_chapter, a.max_chapters)
    os.makedirs(a.output, exist_ok=True)
    L = ["# 章节候选（规则找出的停顿点，不是最终章节）", "",
         "总时长约 %s，共 %d 句。下面每个时间点都是一句话的开头，前面有一次明显停顿。" % (mmss(total), len(cues)), "",
         "| 时间 | 前面停顿 | 这一句开头 |", "|---|---|---|", "| 00:00 | 开头 | %s |" % cues[0][2][:30].replace("|", " ")]
    for t, g, tx in cand:
        L.append("| %s | %.1f 秒 | %s |" % (mmss(t), g, tx[:30].replace("|", " ")))
    L += ["", "怎么用：对照 transcript.srt 读一遍，确认哪些停顿真是话题转换，合并或删掉不是的，再给每个时间点起标题，写进 chapters.txt。",
          "", "chapters.txt 格式：每行 `mm:ss 标题`，第一行必须是 00:00。"]
    p = os.path.join(a.output, "chapter_candidates.md")
    open(p, "w", encoding="utf-8").write("\n".join(L) + "\n")
    t0 = os.path.join(a.output, "chapters_template.txt")
    open(t0, "w", encoding="utf-8").write("\n".join(["00:00 开场"] + ["%s 标题待写" % mmss(t) for t, _, _ in cand]) + "\n")
    print("wrote %s（候选 %d 个）和 %s" % (p, len(cand), t0))
    return 0


def parse_chapters(path):
    items, issues = [], []
    for n, raw in enumerate(open(path, encoding="utf-8").read().replace("\r", "").split("\n"), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^(\d+(?::\d+){1,2})\s+(.*)$", line)
        t = parse_time(m.group(1)) if m else None
        if t is None:
            issues.append("第 %d 行不是“mm:ss 标题”格式：%s" % (n, line[:30]))
            continue
        items.append((n, t, m.group(2).strip()))
    return items, issues


def nearest_start(cues, t):
    return min(cues, key=lambda c: abs(c[0] - t))[0]


def check_chapters(items, issues, cues=None, duration=None):
    errs, warns = list(issues), []
    if not items:
        return errs + ["没有读到任何章节"], warns
    if items[0][1] != 0:
        errs.append("第一个章节必须从 00:00 开始（现在是 %s），否则视频网站不识别" % mmss(items[0][1]))
    if len(items) < 3:
        errs.append("至少需要 3 个章节（现在 %d 个）" % len(items))
    for (n1, t1, _), (n2, t2, ti2) in zip(items, items[1:]):
        if t2 <= t1:
            errs.append("第 %d 行 %s 没有按时间从小到大排列" % (n2, mmss(t2)))
        elif t2 - t1 < MIN_CHAPTER:
            errs.append("第 %d 行：上一章只有 %d 秒，每章至少 %d 秒" % (n2, t2 - t1, MIN_CHAPTER))
    if duration is None and cues:
        duration = cues[-1][1]
    if duration is not None and items[-1][1] > duration - MIN_CHAPTER:
        errs.append("最后一章 %s 离结尾不足 %d 秒或超出总时长 %s" % (mmss(items[-1][1]), MIN_CHAPTER, mmss(duration)))
    for n, t, ti in items:
        if not ti or ti in ("标题待写", "标题"):
            errs.append("第 %d 行还没有写标题" % n)
        elif len(ti) > 30:
            warns.append("第 %d 行标题 %d 个字，较长，播放器可能截断" % (n, len(ti)))
        elif re.match(r"^第[一二三四五六七八九十\d]+(部分|章|段)$", ti):
            warns.append("第 %d 行标题“%s”没有信息量，建议写这一章讲了什么" % (n, ti))
        if cues and t > 0:
            ns = nearest_start(cues, t)
            if abs(ns - t) > 2.0:
                warns.append("第 %d 行 %s 不在一句话的开头，最近的句首是 %s（用 export --snap 自动对齐）" % (n, mmss(t), mmss(ns)))
    return errs, warns


def cmd_check(a):
    items, issues = parse_chapters(a.chapters)
    cues = read_srt(a.srt) if a.srt else None
    errs, warns = check_chapters(items, issues, cues, a.duration)
    print("共 %d 个章节" % len(items))
    for e in errs:
        print("错误：" + e)
    for w in warns:
        print("提醒：" + w)
    if not errs and not warns:
        print("全部通过：符合 00:00 开头、至少 3 章、递增、每章不少于 10 秒")
    elif not errs:
        print("规则全部通过，另有 %d 条提醒" % len(warns))
    return 1 if errs or (a.strict and warns) else 0


def cmd_export(a):
    items, issues = parse_chapters(a.chapters)
    cues = read_srt(a.srt) if a.srt else None
    errs, _ = check_chapters(items, issues, cues, a.duration)
    if errs:
        for e in errs:
            print("错误：" + e)
        raise K.KitError("章节还没通过检查，先修正再导出")
    rows = [(nearest_start(cues, t) if (a.snap and cues and t > 0) else t, ti) for _, t, ti in items]
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "youtube.txt"), "w", encoding="utf-8").write("\n".join("%s %s" % (mmss(t), ti) for t, ti in rows) + "\n")
    json.dump({"version": "1.2.0", "chapters": [{"startTime": int(t), "title": ti} for t, ti in rows]},
              open(os.path.join(a.output, "chapters.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    V = ["WEBVTT", ""]
    for i, (t, ti) in enumerate(rows):
        end = rows[i + 1][0] if i + 1 < len(rows) else (cues[-1][1] if cues else (a.duration or t + 60))
        V += ["chapter-%d" % (i + 1), "%s --> %s" % (K.ts(t, "."), K.ts(end, ".")), ti, ""]
    open(os.path.join(a.output, "chapters.vtt"), "w", encoding="utf-8").write("\n".join(V))
    print("wrote %s/youtube.txt, chapters.json, chapters.vtt（%d 章%s）" % (a.output, len(rows), "，已对齐到句首" if a.snap else ""))
    return 0


def cmd_selftest(a):
    assert mmss(65) == "01:05" and mmss(3700) == "1:01:40"
    assert parse_time("1:05") == 65 and parse_time("1:01:40") == 3700 and parse_time("1:75") is None and parse_time("abc") is None
    cues = sample_cues()
    cand, total = find_candidates(cues, 2.5, 10, 12)
    assert len(cand) == 6 and total > 130
    items = [(1, 0, "开场"), (2, 15, "器具"), (3, 36, "粉水比")]
    e, _ = check_chapters(items, [], cues, None)
    assert not e
    e, _ = check_chapters([(1, 5, "开场"), (2, 10, "x")], [], cues, None)
    assert len(e) >= 2
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="video_chapters.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("transcribe")
    t.add_argument("media", nargs="?")
    t.add_argument("-o", "--output", default="chapters_out")
    t.add_argument("--dry-run", action="store_true")
    t.set_defaults(fn=cmd_transcribe)
    c = s.add_parser("candidates")
    c.add_argument("srt")
    c.add_argument("-o", "--output", default="chapters_out")
    c.add_argument("--min-gap", type=float, default=2.5, help="两句之间至少停顿多少秒才算候选点")
    c.add_argument("--min-chapter", type=float, default=20.0, help="候选点之间至少隔多少秒")
    c.add_argument("--max-chapters", type=int, default=12)
    c.set_defaults(fn=cmd_candidates)
    k = s.add_parser("check")
    k.add_argument("chapters")
    k.add_argument("--srt")
    k.add_argument("--duration", type=float)
    k.add_argument("--strict", action="store_true", help="有提醒时也返回非零退出码")
    k.set_defaults(fn=cmd_check)
    e = s.add_parser("export")
    e.add_argument("chapters")
    e.add_argument("-o", "--output", default="chapters_out")
    e.add_argument("--srt")
    e.add_argument("--duration", type=float)
    e.add_argument("--snap", action="store_true", help="把每个时间对齐到最近的句首")
    e.set_defaults(fn=cmd_export)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
