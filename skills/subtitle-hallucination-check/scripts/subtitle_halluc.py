#!/usr/bin/env python3
"""Subtitle hallucination check (字幕幻觉检查): flag cues that may have been invented by speech recognition: text shown over a silent stretch
(silence list or ffmpeg silencedetect log you supply), stock closing phrases (like thanks-for-watching or subscribe lines), and the same line
looping three times or more. Offline, rule based, read only: the SRT is never modified. Output is a listen-back list, not a verdict.

  python3 scripts/subtitle_halluc.py selftest
  python3 scripts/subtitle_halluc.py transcribe MEDIA -o OUT [--dry-run]        # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_halluc.py demo -o DIR                                 # DIR/sample.srt + DIR/silence.txt (fictional)
  python3 scripts/subtitle_halluc.py scan SRT --silence FILE -o OUT [--ratio 0.6] [--loop 3]   # flags.csv, review.txt, report.md
  python3 scripts/subtitle_halluc.py verify SRT --silence FILE -o OUT [--ratio 0.6] [--loop 3]

Silence file: one "start end" pair of seconds per line, or the text log printed by ffmpeg -af silencedetect.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, hashlib, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.0, 3.0, "大家好，欢迎来到今天的手作课"),
    (3.1, 6.0, "先把陶泥放到转盘中间"),
    (6.1, 9.0, "感谢观看，请不吝点赞订阅"),
    (12.0, 15.0, "字幕由 Amara.org 社群提供"),
    (20.0, 22.0, "好的"),
    (22.1, 24.0, "好的"),
    (24.1, 26.0, "好的"),
    (26.1, 28.0, "好的"),
    (30.0, 33.0, "最后把作品放到架子上晾干"),
]
SILENCE = [(9.5, 19.5), (28.5, 29.9)]
STOCK = ["感谢观看", "谢谢观看", "谢谢大家观看", "请不吝点赞", "点赞订阅", "订阅我的频道", "订阅频道", "字幕由", "字幕组", "Amara.org", "明镜与点点栏目",
         "thanks for watching", "thank you for watching", "please subscribe", "like and subscribe", "subtitles by", "subtitled by", "captions by"]


class Err(Exception):
    pass


def ts_parse(s):
    m = re.match(r"\s*(?:(\d+):)?(\d+):(\d+)(?:[,.](\d+))?", s)
    if not m:
        raise Err("时间轴格式不对：%s" % s.strip()[:40])
    frac = m.group(4) or "0"
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(frac) / (10 ** len(frac))


def raw_cues(path):
    if not os.path.isfile(path):
        raise Err("找不到字幕文件：%s" % path)
    try:
        raw = open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    except UnicodeDecodeError:
        raise Err("字幕不是 UTF-8 编码，请另存为 UTF-8：%s" % path)
    cues = []
    for block in re.split(r"\n\s*\n", raw.strip()):
        lines = block.split("\n")
        idx = next((i for i, x in enumerate(lines) if "-->" in x), None)
        if idx is None:
            continue
        x, y = lines[idx].split("-->")[:2]
        cues.append((ts_parse(x), ts_parse(y.split()[0] if y.split() else y), " ".join(z.strip() for z in lines[idx + 1:] if z.strip())))
    if not cues:
        raise Err("没有读到字幕：%s" % path)
    return cues


def read_silence(path):
    if not os.path.isfile(path):
        raise Err("找不到静音区间文件：%s" % path)
    txt = open(path, "rb").read().decode("utf-8-sig", "replace")
    out = []
    starts = re.findall(r"silence_start:\s*(-?[\d.]+)", txt)
    ends = re.findall(r"silence_end:\s*(-?[\d.]+)", txt)
    if starts:
        for i, s in enumerate(starts):
            e = float(ends[i]) if i < len(ends) else None
            if e is not None and e > float(s):
                out.append((max(float(s), 0.0), e))
        if not out:
            raise Err("日志里没有成对的 silence_start / silence_end")
        return out
    for line in txt.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        p = re.split(r"[\s,\t]+", line)
        try:
            a, b = float(p[0]), float(p[1])
        except (ValueError, IndexError):
            raise Err("静音区间每行要写“开始秒 结束秒”：%s" % line[:40])
        if b > a:
            out.append((a, b))
    if not out:
        raise Err("静音区间文件是空的")
    return out


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def csv_safe(x):
    x = re.sub(r"[\x00-\x1f\x7f]", " ", str(x)).lstrip()
    return "'" + x if x[:1] in "=+-@" else x


def md_safe(s):
    s = re.sub(r"[\x00-\x1f\x7f]", " ", str(s))
    for ch, rep in (("&", "＆"), ("<", "＜"), (">", "＞"), ("|", "/"), ("`", "'"), ("*", "＊"), ("_", "＿"), ("[", "（"), ("]", "）")):
        s = s.replace(ch, rep)
    return s


def clock(t):
    t = max(t, 0)
    return "%d:%02d:%02d" % (int(t // 3600), int(t % 3600 // 60), int(t % 60))


def norm(t):
    return re.sub(r"[\s，。、！？；：,.!?;:“”\"'（）()]", "", t).lower()


def overlap(a, b):
    return max(0.0, min(a[1], b[1]) - max(a[0], b[0]))


def analyse(cues, silence, ratio, loop):
    flags = {}

    def add(i, kind, detail):
        flags.setdefault(i, []).append((kind, detail))

    for i, c in enumerate(cues):
        dur = max(c[1] - c[0], 1e-6)
        cov = sum(overlap(c, s) for s in silence)
        if cov / dur >= ratio:
            add(i, "静音里有字", "字幕时长 %.1f 秒，其中 %.1f 秒落在静音区间（%d%%）" % (dur, min(cov, dur), min(100, round(cov / dur * 100))))
        low = c[2].lower()
        hit = [w for w in STOCK if w.lower() in low]
        if hit:
            add(i, "套话", "含常见结尾套话：" + "、".join(hit[:3]))
    i = 0
    while i < len(cues):
        j = i
        while j + 1 < len(cues) and norm(cues[j + 1][2]) == norm(cues[i][2]) and norm(cues[i][2]):
            j += 1
        if j - i + 1 >= loop:
            for k in range(i, j + 1):
                add(k, "循环重复", "同一句连续出现 %d 次（第 %d 至 %d 条）" % (j - i + 1, i + 1, j + 1))
        i = j + 1
    rows = []
    for i in sorted(flags):
        c = cues[i]
        rows.append((i + 1, clock(c[0]), "%.2f" % c[0], "%.2f" % c[1], "；".join(k for k, _ in flags[i]), c[2], "；".join(d for _, d in flags[i])))
    return rows


HEAD = ["cue", "time", "start", "end", "flags", "text", "detail"]


def write_outputs(a, cues, silence):
    os.makedirs(a.output, exist_ok=True)
    rows = analyse(cues, silence, a.ratio, a.loop)
    with open(os.path.join(a.output, "flags.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEAD)
        w.writerows([[csv_safe(x) for x in r] for r in rows])
    with open(os.path.join(a.output, "review.txt"), "w", encoding="utf-8") as f:
        for r in rows:
            s = float(r[2])
            f.write("第 %s 条  回听 %s 到 %s  %s\n" % (r[0], clock(max(s - 3, 0)), clock(float(r[3]) + 3), r[4]))
    cnt = {}
    for r in rows:
        for k in r[4].split("；"):
            cnt[k] = cnt.get(k, 0) + 1
    md = ["# 字幕幻觉检查报告", "",
          "字幕 %d 条（指纹 %s），静音区间 %d 段；需要回听 %d 条。" % (len(cues), sha(a.srt), len(silence), len(rows)),
          "判定线：字幕有 %d%% 以上落在静音里算“静音里有字”（工作参考值，可用 --ratio 调整）；同一句连续 %d 次以上算“循环重复”。" % (round(a.ratio * 100), a.loop), "",
          "统计：" + ("、".join("%s %d" % (k, v) for k, v in sorted(cnt.items())) or "无"), ""]
    for r in rows:
        md.append("- 第 %s 条（%s）%s：%s" % (r[0], r[1], md_safe(r[4]), md_safe(r[5])))
    md += ["", "这只是回听清单：静音检测可能把小声说话当成静音，套话有时确实是原话。请回听原音再决定删不删，脚本不改任何字幕。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    return rows, cnt


def cmd_scan(a):
    cues, silence = raw_cues(a.srt), read_silence(a.silence)
    rows, cnt = write_outputs(a, cues, silence)
    print("字幕 %d 条，静音 %d 段；需要回听 %d 条" % (len(cues), len(silence), len(rows)))
    for k, v in sorted(cnt.items()):
        print("  %s：%d" % (k, v))
    for r in rows:
        print("  第 %s 条 %s [%s] %s" % (r[0], r[1], r[4], r[5]))
    print("明细见 %s/flags.csv、review.txt、report.md" % a.output)
    return 0


def cmd_verify(a):
    cues, silence = raw_cues(a.srt), read_silence(a.silence)
    for name in ("flags.csv", "review.txt", "report.md"):
        if not os.path.isfile(os.path.join(a.output, name)):
            raise Err("找不到 %s/%s，先运行 scan" % (a.output, name))
    rep = open(os.path.join(a.output, "report.md"), encoding="utf-8").read()
    if "指纹 %s" % sha(a.srt) not in rep:
        print("不一致：字幕文件与生成报告时不同，请重新运行 scan")
        return 1
    rows = analyse(cues, silence, a.ratio, a.loop)
    got = list(csv.reader(open(os.path.join(a.output, "flags.csv"), encoding="utf-8", newline="")))[1:]
    if [(r[0], r[4]) for r in got] != [(str(r[0]), r[4]) for r in rows]:
        print("不一致：flags.csv 与重新计算不同（参数是否与 scan 时一致？）")
        return 1
    print("核对通过：回听 %d 条，字幕文件未被修改（指纹 %s）" % (len(got), sha(a.srt)))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "sample.srt"), SAMPLE)
    with open(os.path.join(a.output, "silence.txt"), "w", encoding="utf-8") as f:
        f.write("# 开始秒 结束秒（虚构示例）\n")
        for s, e in SILENCE:
            f.write("%.1f %.1f\n" % (s, e))
    print("已写出示例：%s/sample.srt（%d 条）和 %s/silence.txt（%d 段静音），内容虚构" % (a.output, len(SAMPLE), a.output, len(SILENCE)))
    return 0


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "recognized.srt")
    if a.dry_run:
        K.write_srt(p, SAMPLE)
        print("wrote %s（%d 条，示例字幕）  [dry-run：未调用接口]" % (p, len(SAMPLE)))
        return 0
    K.require_key(False)
    if not a.media or not os.path.isfile(a.media):
        raise K.KitError("找不到音视频文件：%s" % a.media)
    if os.path.exists(p):
        os.remove(p)
    r = subprocess.run([sys.executable, K.CLIENT, "recognize", "--file", a.media, "--wait", "--subtitle-format", "srt", "--output", p],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write((r.stdout + r.stderr)[-600:] + "\n")
        raise SystemExit(r.returncode or 1)
    print("wrote %s" % p)
    return 0


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    cues, sil = raw_cues(d + "/sample.srt"), read_silence(d + "/silence.txt")
    rows = analyse(cues, sil, 0.6, 3)
    got = {r[0]: r[4] for r in rows}
    assert got[3] == "套话" and got[4] == "静音里有字；套话", got
    assert [got[i] for i in (5, 6, 7, 8)] == ["循环重复"] * 4, got
    assert 9 not in got and 1 not in got, got
    log = "[silencedetect] silence_start: 1.5\n[silencedetect] silence_end: 4.0 | silence_duration: 2.5\n"
    open(d + "/log.txt", "w").write(log)
    assert read_silence(d + "/log.txt") == [(1.5, 4.0)]
    assert csv_safe("  =1+1") == "'=1+1" and "<" not in md_safe("<b>") and clock(3725) == "1:02:05"
    ns = argparse.Namespace(srt=d + "/sample.srt", silence=d + "/silence.txt", output=d + "/o", ratio=0.6, loop=3)
    assert cmd_scan(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_halluc.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="hc_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="hc_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("scan", cmd_scan), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("--silence", required=True); x.add_argument("-o", "--output", default="hc_out")
        x.add_argument("--ratio", type=float, default=0.6); x.add_argument("--loop", type=int, default=3); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
