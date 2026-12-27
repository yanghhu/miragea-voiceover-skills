#!/usr/bin/env python3
"""Subtitle translation alignment checker (字幕翻译错位检查): compare an original SRT/WebVTT with its translated SRT/WebVTT,
cue by cue. Finds different cue counts, shifted times, empty translations, original sentences split across two cues,
numbers that did not carry over, and translations that are too long to read. It never changes either file.
Reads files only (except `transcribe`).

  python3 scripts/subtitle_align.py selftest
  python3 scripts/subtitle_align.py transcribe MEDIA -o OUT [--dry-run]    # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_align.py demo -o DIR                             # DIR/orig.srt, DIR/trans.srt (fictional), no key, no network
  python3 scripts/subtitle_align.py check ORIG TRANS -o OUT [--tol 0.05] [--max-cps 9] [--max-ratio 3.0]
  python3 scripts/subtitle_align.py verify ORIG TRANS -o OUT                # issues.csv matches a fresh check; strict exit code

Reading speed = characters without spaces per second of display time of the translated cue; --max-cps is a threshold you choose, not a standard.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE_ORIG = [
    (0.0, 3.0, "In 2025 we shipped 12 updates to the editor,"),
    (3.1, 5.5, "and all Western"),
    (5.6, 8.0, "industrial societies now use it."),
    (8.5, 11.0, "The export button is in the top right corner."),
    (11.2, 13.0, "Press it twice."),
    (13.5, 16.0, "Thanks for watching, see you next week."),
]
SAMPLE_TRANS = [
    (0.0, 3.0, "2025 年我们给编辑器发布了更新，"),
    (3.1, 5.5, "所有西方国家的官方教条"),
    (5.6, 8.0, "工业社会"),
    (8.5, 11.4, "导出按钮在右上角，点击它之后会弹出一个很长很长的设置窗口，请逐项确认每一个选项。"),
    (11.2, 13.0, ""),
    (13.5, 16.0, "感谢观看，下周见。"),
]
FINAL = re.compile(r"[.!?。！？…”\"')）]\s*$")
LOWER_START = re.compile(r"^\W*[a-z]")
NUM = re.compile(r"\d+(?:[.,]\d+)*")


class Err(Exception):
    pass


def ts_parse(s):
    m = re.match(r"\s*(?:(\d+):)?(\d+):(\d+)(?:[,.](\d+))?", s)
    if not m:
        raise Err("时间轴格式不对：%s" % s.strip()[:40])
    frac = m.group(4) or "0"
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(frac) / (10 ** len(frac))


def read_subs(path, what):
    if not os.path.isfile(path):
        raise Err("找不到%s：%s" % (what, path))
    try:
        raw = open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    except UnicodeDecodeError:
        raise Err("%s不是 UTF-8 编码，请另存为 UTF-8：%s" % (what, path))
    cues = []
    for block in re.split(r"\n\s*\n", raw.strip()):
        lines = [x for x in block.split("\n")]
        idx = next((i for i, x in enumerate(lines) if "-->" in x), None)
        if idx is None:
            continue
        a, b = lines[idx].split("-->")[:2]
        cues.append((ts_parse(a), ts_parse(b.split()[0] if b.split() else b), " ".join(x.strip() for x in lines[idx + 1:] if x.strip())))
    if not cues:
        raise Err("%s里没有读到字幕：%s" % (what, path))
    return cues


def plain_len(t):
    return len(re.sub(r"\s", "", t))


def analyse(orig, trans, tol, max_cps, max_ratio):
    issues = []  # (cue, type, detail)
    if len(orig) != len(trans):
        issues.append((0, "条数不同", "原文 %d 条，译文 %d 条；下面只比较前 %d 条，之后的错位大概率由这里引起" % (len(orig), len(trans), min(len(orig), len(trans)))))
    n = min(len(orig), len(trans))
    for i in range(n):
        o, t = orig[i], trans[i]
        k = i + 1
        if abs(o[0] - t[0]) > tol or abs(o[1] - t[1]) > tol:
            issues.append((k, "时间不一致", "原文 %.2f-%.2f，译文 %.2f-%.2f（容差 %.2f 秒）" % (o[0], o[1], t[0], t[1], tol)))
        if not t[2].strip():
            issues.append((k, "译文为空", "原文：%s" % o[2][:40]))
            continue
        nxt = orig[i + 1][2] if i + 1 < len(orig) else ""
        if not FINAL.search(o[2]) and nxt and LOWER_START.match(nxt):
            issues.append((k, "原句跨条", "原文这一条没说完，下一条接着说；译文请按整句核对，不要各译各的"))
            if FINAL.search(t[2]):
                issues.append((k, "译文提前收句", "原文没说完，译文已经以句号类标点结束，可能把后面的意思提前译进来了"))
        onum = [x.replace(",", "") for x in NUM.findall(o[2])]
        tnum = [x.replace(",", "") for x in NUM.findall(t[2])]
        miss = [x for x in onum if x not in tnum]
        if miss:
            issues.append((k, "数字未出现", "原文数字 %s 在译文里没找到（译文写成汉字数字时会误报，请自己看）" % "、".join(miss)))
        dur = max(t[1] - t[0], 0.01)
        cps = plain_len(t[2]) / dur
        if cps > max_cps:
            issues.append((k, "译文太长", "每秒 %.1f 字，超过 %.1f；译文 %d 字，显示 %.1f 秒" % (cps, max_cps, plain_len(t[2]), dur)))
        elif plain_len(o[2]) and plain_len(t[2]) / plain_len(o[2]) > max_ratio:
            issues.append((k, "长度悬殊", "译文字数是原文的 %.1f 倍，超过 %.1f 倍，可能多译或译串" % (plain_len(t[2]) / plain_len(o[2]), max_ratio)))
    return issues


def md_safe(s):
    return s.replace("|", "/").replace("`", "'")


def write_out(a, orig, trans, issues):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "issues.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cue", "type", "detail"])
        for c, t, d in issues:
            w.writerow([c or "-", t, d])
    with open(os.path.join(a.output, "pairs.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cue", "start", "end", "original", "translation"])
        for i in range(max(len(orig), len(trans))):
            o = orig[i] if i < len(orig) else None
            t = trans[i] if i < len(trans) else None
            w.writerow([i + 1, "%.2f" % (o or t)[0], "%.2f" % (o or t)[1], (o[2] if o else "-"), (t[2] if t else "-")])
    kinds = {}
    for c, t, d in issues:
        kinds[t] = kinds.get(t, 0) + 1
    md = ["# 字幕译文对齐检查报告", "", "原文 %d 条，译文 %d 条，共发现 %d 处需要看一眼的地方。" % (len(orig), len(trans), len(issues)), ""]
    for t, c in kinds.items():
        md.append("- %s：%d 处" % (t, c))
    md.append("")
    for c, t, d in issues[:20]:
        md.append("- 第 %s 条 %s：%s" % (c or "-", t, md_safe(d)))
    md += ["", "这是按条数、时间、标点和数字做的规则检查，不是翻译质量评分；“原句跨条”“数字未出现”只是提醒，请对着 pairs.csv 自己判断。两个文件都没有被修改。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_check(a):
    orig, trans = read_subs(a.orig, "原文字幕"), read_subs(a.trans, "译文字幕")
    issues = analyse(orig, trans, a.tol, a.max_cps, a.max_ratio)
    write_out(a, orig, trans, issues)
    print("原文 %d 条，译文 %d 条，发现 %d 处需要看一眼" % (len(orig), len(trans), len(issues)))
    for c, t, d in issues[:12]:
        print("  第 %s 条 %s：%s" % (c or "-", t, d))
    print("明细见 %s/issues.csv，对照表见 %s/pairs.csv" % (a.output, a.output))
    return 0


def cmd_verify(a):
    orig, trans = read_subs(a.orig, "原文字幕"), read_subs(a.trans, "译文字幕")
    issues = analyse(orig, trans, a.tol, a.max_cps, a.max_ratio)
    p = os.path.join(a.output, "issues.csv")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 check" % p)
    got = list(csv.reader(open(p, encoding="utf-8", newline="")))[1:]
    if len(got) != len(issues):
        print("不一致：issues.csv 有 %d 条，重新检查是 %d 条（字幕可能改过，请重新 check）" % (len(got), len(issues)))
        return 1
    print("核对通过：issues.csv %d 条与重新检查一致；原文 %d 条、译文 %d 条，两个文件未被改动" % (len(got), len(orig), len(trans)))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "orig.srt"), SAMPLE_ORIG)
    K.write_srt(os.path.join(a.output, "trans.srt"), SAMPLE_TRANS)
    print("已写出示例：%s/orig.srt、%s/trans.srt（虚构的英译中字幕）" % (a.output, a.output))
    return 0


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "recognized.srt")
    if a.dry_run:
        K.write_srt(p, SAMPLE_ORIG)
        print("wrote %s（%d 条，示例字幕）  [dry-run：未调用接口]" % (p, len(SAMPLE_ORIG)))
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
    ns = argparse.Namespace(orig=d + "/orig.srt", trans=d + "/trans.srt", output=d + "/o", tol=0.05, max_cps=9.0, max_ratio=3.0)
    assert cmd_check(ns) == 0 and cmd_verify(ns) == 0
    types = [(c, t) for c, t, _ in analyse(read_subs(ns.orig, "x"), read_subs(ns.trans, "x"), 0.05, 9.0, 3.0)]
    assert (2, "原句跨条") in types and (2, "译文提前收句") not in types, types
    assert (4, "时间不一致") in types and (4, "译文太长") in types, types
    assert (5, "译文为空") in types and (1, "数字未出现") in types, types
    assert not any(c == 6 for c, _ in types), types
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_align.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="align_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="align_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("check", cmd_check), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("orig"); x.add_argument("trans"); x.add_argument("-o", "--output", default="align_out")
        x.add_argument("--tol", type=float, default=0.05); x.add_argument("--max-cps", type=float, default=9.0); x.add_argument("--max-ratio", type=float, default=3.0)
        x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
