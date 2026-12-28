#!/usr/bin/env python3
"""Subtitle punctuation cleaner (字幕标点清理): in an SRT/WebVTT file drop the trailing 。，、； of each cue, turn half-width
, . ? ! after Chinese text into full-width, collapse repeated marks (！！！ 。。) and unify ...... to …. ？ and ！ at line end are kept.
Writes a fixed copy; timestamps are kept and the input file is never modified. Colons and long unpunctuated lines are only FLAGGED.

  python3 scripts/subtitle_punct.py selftest
  python3 scripts/subtitle_punct.py transcribe MEDIA -o OUT [--dry-run]   # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_punct.py demo -o DIR                            # DIR/raw.srt (fictional), no key, no network
  python3 scripts/subtitle_punct.py scan SRT -o OUT                        # report only: styles.csv, changes.csv, flags.csv, report.md
  python3 scripts/subtitle_punct.py fix SRT -o OUT                         # also writes OUT/fixed.srt
  python3 scripts/subtitle_punct.py verify SRT -o OUT                      # fixed.srt matches a fresh fix, timestamps equal

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.0, 3.0, "大家好，今天讲一下字幕标点。"),
    (3.1, 6.0, "先看第一步,打开文件.然后保存"),
    (6.1, 9.0, "太好了！！！真的吗？？"),
    (9.1, 12.0, "等一下......我再想想。。"),
    (12.1, 15.0, "第二步，检查时间轴；"),
    (15.1, 18.0, "最后导出，谢谢大家！"),
    (18.1, 22.0, "注意：下面这句话特别长而且完全没有任何标点读起来很吃力"),
]
END_DROP = "。，、；,.;"
HAN = r"\u4e00-\u9fff"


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



def fix_text(t):
    done = []
    o = t
    def ell(m):
        done.append("省略号统一→…")
        return "…"
    t = re.sub(r"\.{3,}|。{3,}|…{2,}", ell, t)
    mp = {",": "，", ".": "。", "?": "？", "!": "！", ";": "；", ":": "："}

    def half(m):
        done.append("半角%s→全角%s" % (m.group(1), mp[m.group(1)]))
        return mp[m.group(1)]
    t = re.sub(r"(?<=[%s])([,.?!;:])(?![\dA-Za-z])" % HAN, half, t)
    # repeated marks
    def rep(m):
        ch = m.group(1)
        done.append("重复%s→单个" % ch)
        return ch
    t = re.sub(r"([！？。，、；])\1+", rep, t)
    t = re.sub(r"([！？])\1+", rep, t)
    t = re.sub(r"[%s]+$" % re.escape(END_DROP), lambda m: done.append("行末去掉%s" % m.group(0)) or "", t)
    return t.strip(), done


def styles(t):
    s = {}
    s["行末句号逗号"] = 1 if re.search(r"[。，、；,.;]$", t) else 0
    s["半角标点"] = len(re.findall(r"(?<=[%s])[,.?!;:]" % HAN, t))
    s["重复标点"] = len(re.findall(r"([！？。，、；])\1+", t))
    s["省略号"] = len(re.findall(r"\.{3,}|。{3,}|…", t))
    s["行末问号叹号"] = 1 if re.search(r"[？！]$", t) else 0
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
        if re.search(r"[？！]$", new):
            pass
        for m in re.finditer(r"[：:]", new):
            flags.append((i, m.group(0), "句中冒号不自动改，请自己决定是否保留"))
        if len(new) > 20 and not re.search(r"[，？！…]", new):
            flags.append((i, new[:12] + "…", "超过20字且没有任何标点，只标记，不替你加标点"))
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
    md = ["# 字幕标点清理报告", "", "字幕 %d 条；行末带句号逗号 %d 条，半角标点 %d 处，重复标点 %d 处，省略号 %d 处，行末问号叹号 %d 条。" % (len(cues), tot.get("行末句号逗号", 0), tot.get("半角标点", 0), tot.get("重复标点", 0), tot.get("省略号", 0), tot.get("行末问号叹号", 0)),
          "会清理 %d 条，另有 %d 处只标记。" % (len(changes), len(flags)), ""]
    for c, act, b, n in changes[:15]:
        md.append("- 第 %d 条 %s：%s → %s" % (c, act, md_safe(b), md_safe(n)))
    for c, w, note in flags[:10]:
        md.append("- 第 %d 条 标记“%s”：%s" % (c, w, note))
    md += ["", "只清理标点写法，不改文字，也不替你加标点或断句。行末的问号、叹号保留；句中的逗号保留。原字幕没有被修改，时间轴原样保留。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_scan(a):
    cues = read_subs(a.srt)
    out, changes, flags, tot = analyse(cues)
    write_report(a, cues, out, changes, flags, tot)
    print("字幕 %d 条，会清理 %d 条，另有 %d 处只标记" % (len(cues), len(changes), len(flags)))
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
    print("已写出示例：%s/raw.srt（虚构字幕，标点写法混乱）" % a.output)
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
    assert fix_text("大家好，今天讲。")[0] == "大家好，今天讲"
    assert fix_text("先看,打开文件.然后保存")[0] == "先看，打开文件。然后保存"
    assert fix_text("太好了！！！")[0] == "太好了！"
    assert fix_text("等一下......我再想想。。")[0] == "等一下…我再想想"
    assert fix_text("真的吗？")[0] == "真的吗？"
    assert fix_text("版本 3.5 发布")[0] == "版本 3.5 发布"
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/raw.srt", output=d + "/o")
    assert cmd_fix(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_punct.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="pu_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="pu_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("scan", cmd_scan), ("fix", cmd_fix), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="pu_out"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
