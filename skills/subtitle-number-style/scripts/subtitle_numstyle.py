#!/usr/bin/env python3
"""Subtitle number-style checker (字幕数字写法统一): scan an SRT/WebVTT file for mixed number styles
(arabic 3% vs 百分之三, full-width ３５ vs 35, 三十五个 vs 35个) and write a fixed copy that uses one style (arabic).
Only unambiguous cases are converted; a lone 一, 两, and ranges like 三五个 or 十几个 are FLAGGED, never edited.
Timestamps are kept; the input file is never modified. Reads files only (except `transcribe`).

  python3 scripts/subtitle_numstyle.py selftest
  python3 scripts/subtitle_numstyle.py transcribe MEDIA -o OUT [--dry-run]   # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_numstyle.py demo -o DIR                            # DIR/raw.srt (fictional), no key, no network
  python3 scripts/subtitle_numstyle.py scan SRT -o OUT                        # report only: styles.csv, changes.csv, flags.csv, report.md
  python3 scripts/subtitle_numstyle.py fix SRT -o OUT                         # also writes OUT/fixed.srt
  python3 scripts/subtitle_numstyle.py verify SRT -o OUT                      # fixed.srt matches a fresh fix, timestamps equal

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.0, 3.0, "这次活动报名人数增长了百分之三十五。"),
    (3.1, 6.0, "预算一共两百万，分成三期，每期六十五万。"),
    (6.1, 9.0, "第１期在３月，第二期在6月。"),
    (9.1, 12.0, "转化率从12%提到了百分之十五。"),
    (12.1, 15.0, "大概十几个人参加，三五个人负责接待。"),
    (15.1, 18.0, "一共有120个名额，已经报了一百二十个。"),
]
DIG = "零〇一二三四五六七八九"
UNITS = "个人次年月日天周元块倍件条场页期分秒岁层台只张位名套款万亿"
CN = re.compile(r"[零〇一二三四五六七八九十百千万]+")
CNNUM = r"(?:[二三四五六七八九十]|一(?=[十百千万]))[零〇一二三四五六七八九十百千]*(?:万[零〇一二三四五六七八九十百千]*)?"
PCT_CN = re.compile(r"百分之(%s)" % CNNUM)
CN_UNIT = re.compile(r"(?<![一二三四五六七八九十百千零〇万两])(%s)(?=[%s])" % (CNNUM, UNITS))
FULL = re.compile(r"[０-９]+")
PCT_AR = re.compile(r"\d+(?:\.\d+)?%")
AR_UNIT = re.compile(r"\d+(?=[%s])" % UNITS)
VAGUE = re.compile(r"[一二三四五六七八九十]{2}(?=[%s])|十几|几十|[一二三四五六七八九]{2,}多|两(?=[%s])|一(?=[%s])" % (UNITS, UNITS, UNITS))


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


def cn2int(s):
    d = {c: i for i, c in enumerate("零一二三四五六七八九")}
    d["〇"] = 0
    if "万" in s:
        a, b = s.split("万", 1)
        return cn2int(a or "一") * 10000 + (cn2int(b) if b else 0)
    total, cur = 0, 0
    mult = {"十": 10, "百": 100, "千": 1000}
    for ch in s:
        if ch in d:
            cur = d[ch]
        elif ch in mult:
            total += (cur or 1) * mult[ch]
            cur = 0
        else:
            raise ValueError(s)
    return total + cur


def safe_int(s):
    try:
        if re.fullmatch(r"[零〇一二三四五六七八九]+", s) and len(s) > 1:
            return None  # digit-by-digit like 二零二六 is a year, left alone
        v = cn2int(s)
        return v if v >= 2 else None
    except ValueError:
        return None


def fix_text(t):
    done = []

    def pct(m):
        v = safe_int(m.group(1))
        if v is None:
            return m.group(0)
        done.append("百分之%s→%d%%" % (m.group(1), v))
        return "%d%%" % v
    t = PCT_CN.sub(pct, t)

    def full(m):
        s = m.group(0).translate({0xFF10 + i: 0x30 + i for i in range(10)})
        done.append("全角%s→%s" % (m.group(0), s))
        return s
    t = FULL.sub(full, t)

    def unit(m):
        v = safe_int(m.group(1))
        if v is None:
            return m.group(0)
        done.append("%s→%d" % (m.group(1), v))
        return str(v)
    t = CN_UNIT.sub(unit, t)
    return t, done


def styles(t):
    s = {}
    s["阿拉伯数字"] = len(re.findall(r"\d+", t))
    s["汉字数字+单位"] = len(CN_UNIT.findall(t))
    s["百分之+汉字"] = len(PCT_CN.findall(t))
    s["阿拉伯%"] = len(PCT_AR.findall(t))
    s["全角数字"] = len(FULL.findall(t))
    return s


def analyse(cues):
    out, changes, flags = [], [], []
    tot = {}
    for i, (a, b, t) in enumerate(cues, 1):
        for k, v in styles(t).items():
            tot[k] = tot.get(k, 0) + v
        new, done = fix_text(t)
        if done:
            changes.append((i, "；".join(done), t, new))
        for m in VAGUE.finditer(new):
            flags.append((i, m.group(0), "模糊或口语数量，不自动改，请自己决定写法"))
        out.append((a, b, new))
    return out, changes, flags, tot


def md_safe(s):
    return s.replace("|", "/").replace("`", "'")


def write_report(a, cues, out, changes, flags, tot):
    os.makedirs(a.output, exist_ok=True)
    for name, head, rows in (("styles.csv", ["style", "count"], sorted(tot.items())),
                             ("changes.csv", ["cue", "action", "before", "after"], changes),
                             ("flags.csv", ["cue", "text", "note"], flags)):
        with open(os.path.join(a.output, name), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(head)
            w.writerows(rows)
    mixed = tot.get("汉字数字+单位", 0) + tot.get("百分之+汉字", 0) + tot.get("全角数字", 0)
    md = ["# 字幕数字写法报告", "", "字幕 %d 条；阿拉伯数字 %d 处，汉字数字加单位 %d 处，百分之加汉字 %d 处，全角数字 %d 处。" % (len(cues), tot.get("阿拉伯数字", 0), tot.get("汉字数字+单位", 0), tot.get("百分之+汉字", 0), tot.get("全角数字", 0)),
          "会统一改动 %d 条，另有 %d 处只标记；%s。" % (len(changes), len(flags), "存在混用，统一后全部写成阿拉伯数字" if mixed else "没有发现混用"), ""]
    for c, act, b, n in changes[:15]:
        md.append("- 第 %d 条 %s：%s → %s" % (c, act, md_safe(b), md_safe(n)))
    for c, w, note in flags[:10]:
        md.append("- 第 %d 条 标记“%s”：%s" % (c, w, note))
    md += ["", "只统一写法，不改数值，也不判断数字对不对：请对着 changes.csv 和原声再核对一遍金额、日期、百分比。一、两、十几、三五个这类口语数量只标记。原字幕没有被修改，时间轴原样保留。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_scan(a):
    cues = read_subs(a.srt)
    out, changes, flags, tot = analyse(cues)
    write_report(a, cues, out, changes, flags, tot)
    print("字幕 %d 条，会统一 %d 条，另有 %d 处只标记" % (len(cues), len(changes), len(flags)))
    for c, act, b, n in changes[:8]:
        print("  第 %d 条 %s：%s → %s" % (c, act, b, n))
    print("明细见 %s/styles.csv、changes.csv、flags.csv" % a.output)
    return 0


def cmd_fix(a):
    cmd_scan(a)
    out = analyse(read_subs(a.srt))[0]
    K.write_srt(os.path.join(a.output, "fixed.srt"), out)
    print("已写出 %s/fixed.srt（%d 条）；原文件未改动" % (a.output, len(out)))
    return 0


def cmd_verify(a):
    cues = read_subs(a.srt)
    out = analyse(cues)[0]
    p = os.path.join(a.output, "fixed.srt")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 fix" % p)
    got = read_subs(p)
    if [(round(x, 2), round(y, 2), t) for x, y, t in out] != [(round(x, 2), round(y, 2), t) for x, y, t in got]:
        print("不一致：fixed.srt 与重新统一的结果不同（原字幕可能改过，请重新 fix）")
        return 1
    if [(round(c[0], 2), round(c[1], 2)) for c in cues] != [(round(c[0], 2), round(c[1], 2)) for c in got]:
        print("时间轴被改动")
        return 1
    print("核对通过：fixed.srt 共 %d 条，与重新统一一致，每条起止时间与原字幕相同" % len(got))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "raw.srt"), SAMPLE)
    print("已写出示例：%s/raw.srt（虚构字幕，数字写法混用）" % a.output)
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
    assert fix_text("增长了百分之三十五")[0] == "增长了35%"
    assert fix_text("第１期在３月")[0] == "第1期在3月"
    assert fix_text("每期六十五万")[0] == "每期65万"
    assert fix_text("两百万")[0] == "两百万"
    assert fix_text("二零二六年")[0] == "二零二六年"
    assert fix_text("一个人")[0] == "一个人"
    assert fix_text("一百二十个")[0] == "120个"
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/raw.srt", output=d + "/o")
    assert cmd_fix(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_numstyle.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="num_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="num_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("scan", cmd_scan), ("fix", cmd_fix), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="num_out"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
