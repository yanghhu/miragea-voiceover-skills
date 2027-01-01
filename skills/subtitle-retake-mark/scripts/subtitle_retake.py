#!/usr/bin/env python3
"""Subtitle retake marker (字幕口误更正标记): find spots where the speaker corrected themselves (不对、说错了、我是说、应该是、重说)
and list them with the previous cue, so the editor can cut the wrong take. Offline, rule based, read-only: the subtitle file is never changed.
Phrases are candidates: some markers are normal speech (应该是 = "should be"), so every hit needs a human look.

  python3 scripts/subtitle_retake.py selftest
  python3 scripts/subtitle_retake.py transcribe MEDIA -o OUT [--dry-run]     # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_retake.py demo -o DIR                              # DIR/talk.srt (fictional), no key, no network
  python3 scripts/subtitle_retake.py scan SRT -o OUT [--strong-only]   # flags.csv, report.md
  python3 scripts/subtitle_retake.py verify SRT -o OUT [--strong-only]  # outputs match a fresh run, input unchanged

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, hashlib, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.0, 3.0, "大家好，今天讲怎么给视频加字幕"),
    (3.1, 6.0, "第一步先把视频导入剪辑软件"),
    (6.1, 9.0, "字幕文件要存成 PDF 格式"),
    (9.1, 12.0, "不对，说错了，是存成 SRT 格式"),
    (12.1, 15.0, "第二步检查时间轴有没有错位"),
    (15.1, 18.0, "时间轴一般提前三秒，我是说提前零点三秒"),
    (18.1, 21.0, "然后把字幕导入视频"),
    (21.1, 24.0, "这个应该是最后一步了"),
    (24.1, 27.0, "不好意思，我重说一遍最后一步"),
    (27.1, 30.0, "最后一步是导出成片并检查"),
]
STRONG = ["说错了", "说反了", "口误", "我重说", "重说一遍", "重来一遍", "重新说", "不对不对", "哦不", "我是说", "更正一下", "讲错了"]
WEAK = ["不对", "不好意思", "应该是", "或者说", "不是不是"]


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


def fmt_t(sec):
    sec = int(sec)
    return "%02d:%02d" % (sec // 60, sec % 60)


def scan_cues(cues, strong_only):
    """Return list of (index, start, level, marker, text, previous_text)."""
    out = []
    for i, (a, b, t) in enumerate(cues, 1):
        hit = None
        for m in STRONG:
            if m in t:
                hit = ("strong", m)
                break
        if hit is None and not strong_only:
            for m in WEAK:
                if m in t:
                    hit = ("weak", m)
                    break
        if hit:
            out.append((i, a, hit[0], hit[1], t, cues[i - 2][2] if i >= 2 else ""))
    return out


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows([[csv_safe(x) for x in r] for r in rows])


def write_outputs(a, cues):
    os.makedirs(a.output, exist_ok=True)
    fl = scan_cues(cues, a.strong_only)
    write_csv(os.path.join(a.output, "flags.csv"), ["cue", "start", "level", "marker", "text", "previous_cue"],
              [(i, fmt_t(s), lv, m, t, p) for i, s, lv, m, t, p in fl])
    md = ["# 字幕口误更正标记报告", "", "字幕 %d 条（输入指纹 %s），标出 %d 处疑似口误更正。" % (len(cues), sha(a.srt), len(fl)), ""]
    for i, s, lv, m, t, p in fl:
        md.append("- 第 %d 条 %s（%s：%s）：%s；上一条：%s" % (i, fmt_t(s), "强" if lv == "strong" else "弱", md_safe(m), md_safe(t), md_safe(p)))
    md += ["", "强提示词基本就是口误更正，弱提示词（不对、应该是等）也可能是正常说话，都要人工看过再决定剪不剪。脚本只标记，不改字幕，不剪视频。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    return fl


def cmd_scan(a):
    cues = read_subs(a.srt)
    fl = write_outputs(a, cues)
    print("字幕 %d 条，标出 %d 处疑似口误更正" % (len(cues), len(fl)))
    for i, s, lv, m, t, p in fl:
        print("  第 %d 条 %s [%s] %s：%s" % (i, fmt_t(s), "强" if lv == "strong" else "弱", m, t))
    print("明细见 %s/flags.csv、report.md" % a.output)
    return 0


def cmd_verify(a):
    cues = read_subs(a.srt)
    for name in ("flags.csv", "report.md"):
        if not os.path.isfile(os.path.join(a.output, name)):
            raise Err("找不到 %s/%s，先运行 scan" % (a.output, name))
    if "输入指纹 %s" % sha(a.srt) not in open(os.path.join(a.output, "report.md"), encoding="utf-8").read():
        print("不一致：字幕文件与生成报告时不同，请重新运行 scan")
        return 1
    fl = scan_cues(cues, a.strong_only)
    got = list(csv.reader(open(os.path.join(a.output, "flags.csv"), encoding="utf-8", newline="")))[1:]
    if [r[0] for r in got] != [str(x[0]) for x in fl]:
        print("不一致：flags.csv 与重新计算不同（--strong-only 是否与 scan 时一致？）")
        return 1
    print("核对通过：字幕 %d 条，标出 %d 处，原字幕未被修改（指纹 %s）" % (len(cues), len(fl), sha(a.srt)))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "talk.srt"), SAMPLE)
    print("已写出示例：%s/talk.srt（虚构，10 条字幕教程口播，含两处口误更正和两处正常说法）" % a.output)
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
    cues = read_subs(d + "/talk.srt")
    fl = scan_cues(cues, False)
    assert [x[0] for x in fl] == [4, 6, 8, 9], fl
    assert [x[0] for x in scan_cues(cues, True)] == [4, 6, 9]
    assert csv_safe("  =1+1") == "'=1+1" and "<" not in md_safe("<b>")
    ns = argparse.Namespace(srt=d + "/talk.srt", output=d + "/o", strong_only=False)
    assert cmd_scan(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_retake.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="rt_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="rt_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("scan", cmd_scan), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="rt_out")
        x.add_argument("--strong-only", action="store_true"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
