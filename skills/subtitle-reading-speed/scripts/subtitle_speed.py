#!/usr/bin/env python3
"""Subtitle reading speed check (字幕阅读速度检查): read an SRT or WebVTT and list cues that are shown too short to read: characters per second (CPS),
longest line, cue duration. `extend` writes extended.srt where fast cues only get a later end time (up to the next cue), text is never changed.
Offline, rule based; limits are your own working values, not a platform rule. The input file is never modified.

  python3 scripts/subtitle_speed.py selftest
  python3 scripts/subtitle_speed.py transcribe MEDIA -o OUT [--dry-run]     # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_speed.py demo -o DIR                              # DIR/talk.srt (fictional), no key, no network
  python3 scripts/subtitle_speed.py scan SRT -o OUT [--max-cps 9] [--max-cpl 16] [--min-dur 0.8] [--max-dur 7]   # cues.csv, flags.csv, report.md
  python3 scripts/subtitle_speed.py extend SRT -o OUT [--max-cps 9] [--gap 0.08]   # extended.srt + remaining.csv
  python3 scripts/subtitle_speed.py verify SRT -o OUT [--max-cps 9] [--max-cpl 16] [--min-dur 0.8] [--max-dur 7]  # outputs match a fresh run, input unchanged

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, hashlib, math, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.0, 3.0, "大家好，欢迎来到今天的课程"),
    (3.1, 4.2, "今天我们要讲三件重要的事情"),
    (5.6, 9.0, "第一件事，先把素材整理好\n文件名不要带空格"),
    (9.1, 10.0, "接下来检查所有字幕有没有错字"),
    (10.1, 13.0, "重点看人名和数字"),
    (13.05, 13.6, "好"),
    (16.0, 19.0, "最后导出成片，上传之前再完整看一遍，确认没有问题"),
    (19.1, 27.0, "谢谢大家"),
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


def cps_of(text, dur):
    n = len(re.sub(r"\s", "", text))
    return n, (n / dur if dur > 0 else 999.0)


def analyse(cues, a):
    rows = []
    for i, (s, e, t) in enumerate(cues, 1):
        dur = e - s
        n, cps = cps_of(t, dur)
        cpl = max(len(x.strip()) for x in t.split("\n")) if t else 0
        why = []
        if cps > a.max_cps + 1e-6:
            why.append("读速 %.1f 字/秒" % cps)
        if cpl > a.max_cpl:
            why.append("单行 %d 字" % cpl)
        if dur < a.min_dur:
            why.append("显示仅 %.2f 秒" % dur)
        if dur > a.max_dur:
            why.append("显示 %.1f 秒过长" % dur)
        rows.append((i, s, e, dur, n, cps, cpl, "；".join(why)))
    return rows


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
        cues.append((ts_parse(x), ts_parse(y.split()[0] if y.split() else y), "\n".join(z.strip() for z in lines[idx + 1:] if z.strip())))
    if not cues:
        raise Err("没有读到字幕：%s" % path)
    return cues


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows([[csv_safe(x) for x in r] for r in rows])


def write_outputs(a, cues):
    os.makedirs(a.output, exist_ok=True)
    rows = analyse(cues, a)
    write_csv(os.path.join(a.output, "cues.csv"), ["cue", "start", "end", "seconds", "chars", "cps", "longest_line", "note"],
              [(i, "%.2f" % s, "%.2f" % e, "%.2f" % d, n, "%.1f" % c, l, w) for i, s, e, d, n, c, l, w in rows])
    fl = [r for r in rows if r[7]]
    write_csv(os.path.join(a.output, "flags.csv"), ["cue", "start", "seconds", "chars", "cps", "longest_line", "reason", "text"],
              [(i, "%.2f" % s, "%.2f" % d, n, "%.1f" % c, l, w, cues[i - 1][2].replace("\n", " / ")) for i, s, e, d, n, c, l, w in fl])
    peak = max(r[5] for r in rows)
    avg = sum(r[4] for r in rows) / max(sum(r[3] for r in rows), 0.001)
    md = ["# 字幕阅读速度检查报告", "",
          "字幕 %d 条（输入指纹 %s），标出 %d 条；最快 %.1f 字/秒，全片平均 %.1f 字/秒。" % (len(cues), sha(a.srt), len(fl), peak, avg),
          "阈值：读速 %g 字/秒、单行 %d 字、显示 %g 到 %g 秒（可用参数调整，均为工作参考值，不是平台硬性规定）。" % (a.max_cps, a.max_cpl, a.min_dur, a.max_dur), ""]
    for i, s, e, d, n, c, l, w in fl:
        md.append("- 第 %d 条（%.1f 秒起，%d 字，%.1f 秒）：%s：%s" % (i, s, n, d, md_safe(w), md_safe(cues[i - 1][2].replace("\n", " / "))))
    md += ["", "字数按去掉空白后的字符数，标点计入；读速过快可延长显示时间、精简文字或拆成两条，脚本只标记不改原字幕。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    return rows, fl


def cmd_scan(a):
    cues = raw_cues(a.srt)
    rows, fl = write_outputs(a, cues)
    print("字幕 %d 条，标出 %d 条；最快 %.1f 字/秒" % (len(cues), len(fl), max(r[5] for r in rows)))
    for i, s, e, d, n, c, l, w in fl:
        print("  第 %d 条：%s" % (i, w))
    print("明细见 %s/cues.csv、flags.csv、report.md" % a.output)
    return 0


def extend_cues(cues, a):
    out, left = [], []
    for i, (s, e, t) in enumerate(cues):
        n = len(re.sub(r"\s", "", t))
        need = n / a.max_cps
        nxt = cues[i + 1][0] - a.gap if i + 1 < len(cues) else s + need
        new_e = e
        if e - s < need:
            new_e = max(e, min(math.ceil((s + need) * 1000) / 1000, nxt))
        if new_e - s + 1e-6 < need:
            left.append((i + 1, s, n, new_e - s, need))
        out.append((s, round(new_e, 3), t))
    return out, left


def cmd_extend(a):
    cues = raw_cues(a.srt)
    out, left = extend_cues(cues, a)
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "extended.srt"), out)
    changed = sum(1 for x, y in zip(cues, out) if abs(x[1] - y[1]) > 1e-6)
    write_csv(os.path.join(a.output, "remaining.csv"), ["cue", "start", "chars", "seconds_now", "seconds_needed", "suggest"],
              [(i, "%.2f" % s, n, "%.2f" % d, "%.2f" % need, "精简文字或拆成两条") for i, s, n, d, need in left])
    print("延长 %d 条的结束时间，仍不够的 %d 条（后一条开始太近）；文字未改动" % (changed, len(left)))
    for i, s, n, d, need in left:
        print("  第 %d 条：现 %.2f 秒，需要 %.2f 秒" % (i, d, need))
    print("已写出 %s/extended.srt、remaining.csv" % a.output)
    return 0


def cmd_verify(a):
    cues = raw_cues(a.srt)
    for name in ("cues.csv", "flags.csv", "report.md"):
        if not os.path.isfile(os.path.join(a.output, name)):
            raise Err("找不到 %s/%s，先运行 scan" % (a.output, name))
    if "输入指纹 %s" % sha(a.srt) not in open(os.path.join(a.output, "report.md"), encoding="utf-8").read():
        print("不一致：字幕文件与生成报告时不同，请重新运行 scan")
        return 1
    rows = analyse(cues, a)
    got = list(csv.reader(open(os.path.join(a.output, "flags.csv"), encoding="utf-8", newline="")))[1:]
    if [r[0] for r in got] != [str(r[0]) for r in rows if r[7]]:
        print("不一致：flags.csv 与重新计算不同（阈值参数是否与 scan 时一致？）")
        return 1
    print("核对通过：字幕 %d 条，标出 %d 条，原字幕未被修改（指纹 %s）" % (len(cues), len(got), sha(a.srt)))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "talk.srt"), SAMPLE)
    print("已写出示例：%s/talk.srt（虚构，8 条字幕课程口播，约 27 秒）" % a.output)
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
    ns = argparse.Namespace(srt=d + "/talk.srt", output=d + "/o", max_cps=9.0, max_cpl=16, min_dur=0.8, max_dur=7.0, gap=0.08)
    rows = analyse(raw_cues(d + "/talk.srt"), ns)
    assert [r[0] for r in rows if r[7]] == [2, 4, 6, 7, 8], [r[0] for r in rows if r[7]]
    assert cps_of("a b", 1)[0] == 2 and csv_safe("  =1+1") == "'=1+1" and "<" not in md_safe("<b>")
    assert cmd_scan(ns) == 0 and cmd_verify(ns) == 0
    out, left = extend_cues(raw_cues(d + "/talk.srt"), ns)
    assert [l[0] for l in left] == [4] and [t for _, _, t in out] == [t for _, _, t in SAMPLE]
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_speed.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="sp_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="sp_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("scan", cmd_scan), ("verify", cmd_verify), ("extend", cmd_extend)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="sp_out")
        x.add_argument("--max-cps", type=float, default=9.0); x.add_argument("--max-cpl", type=int, default=16)
        x.add_argument("--min-dur", type=float, default=0.8); x.add_argument("--max-dur", type=float, default=7.0)
        x.add_argument("--gap", type=float, default=0.08); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
