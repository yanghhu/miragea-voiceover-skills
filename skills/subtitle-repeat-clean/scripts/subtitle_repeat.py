#!/usr/bin/env python3
"""Subtitle repeat cleaner (字幕重复条目清理): speech-recognition subtitles sometimes show the same line in two or more consecutive cues
(a recognition loop) or a short phrase stuttered many times inside one cue. This tool merges consecutive identical cues that sit close together
(keeping the first start and the last end), and only FLAGS in-cue phrase loops and identical lines that are far apart. The input file is never modified.

  python3 scripts/subtitle_repeat.py selftest
  python3 scripts/subtitle_repeat.py transcribe MEDIA -o OUT [--dry-run]   # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_repeat.py demo -o DIR                            # DIR/raw.srt (fictional), no key, no network
  python3 scripts/subtitle_repeat.py scan SRT -o OUT [--gap 1.0]            # report only: changes.csv, flags.csv, report.md
  python3 scripts/subtitle_repeat.py clean SRT -o OUT [--gap 1.0]           # also writes OUT/clean.srt
  python3 scripts/subtitle_repeat.py verify SRT -o OUT [--gap 1.0]          # clean.srt matches a fresh clean, every start and end comes from the original

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.0, 2.5, "大家好，欢迎来到今天的教程。"),
    (2.6, 4.5, "先打开设置页面"),
    (4.6, 6.5, "先打开设置页面"),
    (6.6, 8.5, "先打开设置页面"),
    (8.6, 12.0, "然后选择导出格式。"),
    (12.1, 14.0, "好的好的好的好的好的"),
    (14.1, 18.0, "导出之前记得检查字幕。"),
    (30.0, 33.0, "导出之前记得检查字幕"),
    (33.1, 36.0, "最后保存文件，谢谢大家"),
]

class Err(Exception):
    pass


def ts_parse(s):
    m = re.match(r"\s*(?:(\d+):)?(\d+):(\d+)(?:[,.](\d+))?", s)
    if not m:
        raise Err("时间轴格式不对：%s" % s.strip()[:40])
    frac = m.group(4) or "0"
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(frac) / (10 ** len(frac))


def read_subs(path):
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
        a, b = lines[idx].split("-->")[:2]
        cues.append((ts_parse(a), ts_parse(b.split()[0] if b.split() else b), " ".join(x.strip() for x in lines[idx + 1:] if x.strip())))
    if not cues:
        raise Err("没有读到字幕：%s" % path)
    return cues




def norm(t):
    return re.sub(r"[\s，。！？、；：,.!?;:…~～\"'“”‘’（）()\[\]【】]+", "", t).lower()


LOOP = re.compile(r"(.{1,6}?)\1{3,}")


def analyse(cues, gap=1.0):
    """returns (kept cues, changes, flags). Consecutive cues with the same normalized text and gap <= gap seconds are merged."""
    out, changes, flags, groups = [], [], [], []
    for i, (a, b, t) in enumerate(cues, 1):
        n = norm(t)
        if out and n and n == norm(out[-1][2]) and a - out[-1][1] <= gap:
            groups[-1].append(i)
            out[-1] = (out[-1][0], b, out[-1][2])
            continue
        out.append((a, b, t)); groups.append([i])
    for g, (a, b, t) in zip(groups, out):
        if len(g) > 1:
            note = "连续 %d 条相同合并成一条，起点用第 %d 条，终点用第 %d 条" % (len(g), g[0], g[-1])
            if len(g) >= 3:
                note += "；连续三条以上像识别循环，请听原声确认这句到底说了几遍"
            changes.append((g[0], "合并重复", t, "%d 条→1 条" % len(g), note))
    last_seen = {}
    for i, (a, b, t) in enumerate(cues, 1):
        n = norm(t)
        m = LOOP.search(re.sub(r"[\s，。！？、,.!?]+", "", t))
        if m and len(m.group(0)) >= 6:
            flags.append((i, t[:24], "一条内同一短语连续重复 %d 次，疑似识别循环，只标记，请听原声" % (len(m.group(0)) // len(m.group(1)))))
        if len(n) >= 6 and n in last_seen and cues[last_seen[n] - 1][1] < a - gap:
            flags.append((i, t[:24], "与第 %d 条文字相同但相隔较远，可能是真重复，不合并" % last_seen[n]))
        if n:
            last_seen[n] = i
    return out, changes, flags


def md_safe(s):
    return s.replace("|", "/").replace("`", "'")


def csv_safe(x):
    x = str(x)
    return "'" + x if x[:1] in "=+-@" else x


def write_report(a, cues, out, changes, flags):
    os.makedirs(a.output, exist_ok=True)
    for name, head, rows in (("changes.csv", ["cue", "action", "text", "result", "reason"], changes),
                             ("flags.csv", ["cue", "text", "note"], flags)):
        with open(os.path.join(a.output, name), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(head)
            w.writerows([[csv_safe(c) for c in r] for r in rows])
    md = ["# 字幕重复条目清理报告", "", "字幕 %d 条；合并重复后剩 %d 条（合并 %d 处）；另有 %d 处只标记。" % (len(cues), len(out), len(changes), len(flags)), ""]
    for c, act, b, n, why in changes[:15]:
        md.append("- 第 %d 条起 %s：%s（%s）" % (c, act, md_safe(b), why))
    for c, w, note in flags[:10]:
        md.append("- 第 %d 条 标记“%s”：%s" % (c, md_safe(w), note))
    md += ["", "只合并文字完全相同（忽略标点和空格）且间隔不超过 %.1f 秒的相邻条目；合并后的起点和终点都取自原字幕。条内短语循环和相隔较远的相同句子只标记，不替你删除。原字幕没有被修改。" % a.gap]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_scan(a):
    cues = read_subs(a.srt)
    out, changes, flags = analyse(cues, a.gap)
    write_report(a, cues, out, changes, flags)
    print("字幕 %d 条，合并重复 %d 处后剩 %d 条，另有 %d 处只标记" % (len(cues), len(changes), len(out), len(flags)))
    for c, act, b, n, why in changes[:8]:
        print("  第 %d 条起 %s：%s %s" % (c, act, b, n))
    for c, w, note in flags[:8]:
        print("  标记 第 %d 条：%s" % (c, note))
    print("明细见 %s/changes.csv、flags.csv" % a.output)
    return 0


def cmd_clean(a):
    cmd_scan(a)
    out = analyse(read_subs(a.srt), a.gap)[0]
    K.write_srt(os.path.join(a.output, "clean.srt"), out)
    print("已写出 %s/clean.srt（%d 条）；原文件未改动" % (a.output, len(out)))
    return 0


def cmd_verify(a):
    cues = read_subs(a.srt)
    out = analyse(cues, a.gap)[0]
    p = os.path.join(a.output, "clean.srt")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 clean" % p)
    got = read_subs(p)
    r = lambda L: [(round(x, 2), round(y, 2), t) for x, y, t in L]
    if r(out) != r(got):
        print("不一致：clean.srt 与重新清理的结果不同（原字幕可能改过，请重新 clean）")
        return 1
    starts = {round(x, 2) for x, _, _ in cues}
    ends = {round(y, 2) for _, y, _ in cues}
    if any(round(x, 2) not in starts or round(y, 2) not in ends for x, y, _ in got):
        print("时间轴被改动：有起点或终点不在原字幕里")
        return 1
    print("核对通过：clean.srt 共 %d 条（原 %d 条），与重新清理一致，每个起点和终点都取自原字幕" % (len(got), len(cues)))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "raw.srt"), SAMPLE)
    print("已写出示例：%s/raw.srt（虚构字幕，含连续重复条目）" % a.output)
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
    cues = [(0, 1, "你好。"), (1.1, 2, "你好"), (2.1, 3, "你好！"), (5, 6, "再见吧朋友们")]
    out, ch, fl = analyse(cues, 1.0)
    assert len(out) == 2 and out[0][:2] == (0, 3) and len(ch) == 1
    out2 = analyse([(0, 1, "再见吧朋友们"), (9, 10, "再见吧朋友们")], 1.0)
    assert len(out2[0]) == 2 and len(out2[2]) == 1
    assert analyse([(0, 1, "好的好的好的好的好的")], 1.0)[2]
    assert not analyse([(0, 1, "是的"), (1.1, 2, "是的")], 1.0)[2]
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/raw.srt", output=d + "/o", gap=1.0)
    assert cmd_clean(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_repeat.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="rp_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="rp_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("scan", cmd_scan), ("clean", cmd_clean), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="rp_out"); x.add_argument("--gap", type=float, default=1.0); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
