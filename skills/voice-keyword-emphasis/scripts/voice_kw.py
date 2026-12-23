#!/usr/bin/env python3
"""Voiceover keyword emphasis check (口播关键词重点标注): before dubbing, check where your must-say keywords land in the script:
whether each one appears, how often, how early, and which lines to slow down or enlarge in captions.
The script reads files only; it never calls the service, never plays audio and never changes your lines.

  python3 scripts/voice_kw.py selftest
  python3 scripts/voice_kw.py demo -o DIR                     # DIR/script.txt, DIR/keywords.txt, no key, no network
  python3 scripts/voice_kw.py check SCRIPT.txt KEYWORDS.txt -o OUT   # OUT/emphasis.csv, marked.txt, report.md, ideas.txt
  python3 scripts/voice_kw.py verify SCRIPT.txt OUT           # marked.txt minus the brackets equals the script, positions are right

SCRIPT.txt: one line per row (blank and # rows skipped). KEYWORDS.txt: one keyword per row, most important first.
A unit = one Chinese character, one digit, or one Latin word; punctuation is not counted.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"
HEAD = ["行号", "关键词", "第几次", "行内字位置", "稿内位置百分比", "文本"]
CJK = re.compile(r"[\u3400-\u9fff]")
LAT = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")
DIG = re.compile(r"[0-9０-９]")
OPEN, CLOSE = "【", "】"


class Err(Exception):
    pass


def units(t):
    return len(CJK.findall(t)) + len(DIG.findall(t)) + len(LAT.findall(t))


def safe(v):
    v = str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


def esc(t):
    return re.sub(r"([\\`*_{}\[\]()#+!|<>~&])", r"\\\1", t)


def read_text(path):
    try:
        return open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n")
    except OSError:
        raise Err("找不到文件：%s" % path)
    except UnicodeDecodeError:
        raise Err("%s 不是 UTF-8 文本，请先另存为 UTF-8。" % path)


def read_lines(path):
    rows = [(i, l.strip()) for i, l in enumerate(read_text(path).split("\n"), 1) if l.strip() and not l.strip().startswith("#")]
    if not rows:
        raise Err("%s 里没有可用的台词行。" % path)
    for _, l in rows:
        if OPEN in l or CLOSE in l:
            raise Err("台词里已经有 %s 或 %s，请先去掉，标注文件要用它们做记号。" % (OPEN, CLOSE))
    return rows


def read_keywords(path):
    kws = []
    for l in read_text(path).split("\n"):
        l = l.strip()
        if l and not l.startswith("#") and l not in kws:
            kws.append(l)
    if not kws:
        raise Err("%s 里没有关键词。" % path)
    return kws


def find_hits(line, kws):
    """non-overlapping hits, longer keyword first; returns sorted [(start, end, kw)]"""
    taken, hits = [], []
    for kw in sorted(kws, key=lambda k: -len(k)):
        for m in re.finditer(re.escape(kw), line, re.I):
            s, e = m.span()
            if all(e <= a or s >= b for a, b, _ in taken):
                taken.append((s, e, kw))
    return sorted(taken)


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def analyse(rows, kws):
    total = sum(units(t) for _, t in rows) or 1
    before, table, marked, stat = 0, [], [], {k: [] for k in kws}
    seen = {k: 0 for k in kws}
    for no, t in rows:
        hits = find_hits(t, kws)
        out, last = [], 0
        for s, e, kw in hits:
            out.append(t[last:s]); out.append(OPEN + t[s:e] + CLOSE); last = e
            seen[kw] += 1
            pos = before + units(t[:s])
            pct = round(100.0 * pos / total)
            table.append([no, kw, seen[kw], units(t[:s]) + 1, pct, safe(t)])
            stat[kw].append((no, pct))
        out.append(t[last:])
        marked.append("".join(out))
        before += units(t)
    return total, table, marked, stat


def cmd_check(a):
    rows = read_lines(a.script)
    kws = read_keywords(a.keywords)
    total, table, marked, stat = analyse(rows, kws)
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "emphasis.csv"), HEAD, table)
    open(os.path.join(a.output, "marked.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(marked) + "\n")
    rep = ["# 口播关键词重点标注", "",
           "- 台词 %d 行，共 %d 个单位；关键词 %d 个" % (len(rows), total, len(kws)), "", "## 逐个关键词", ""]
    ideas, bad = [], 0
    for k in kws:
        h = stat[k]
        if not h:
            rep.append("- %s：台词里没有出现" % esc(k))
            ideas.append("“%s”没有出现：想让观众记住它，就要在稿子里至少说一次。" % k)
            bad += 1
            continue
        first_no, first_pct = h[0]
        line = "- %s：出现 %d 次，首次在第 %d 行（稿内约 %d%% 处）" % (esc(k), len(h), first_no, first_pct)
        notes = []
        if len(h) == 1:
            notes.append("只说了一次")
            ideas.append("“%s”只说了一次：重要的词可以在结尾再点一次，或放到字幕里强调。" % k)
        if first_pct > 40:
            notes.append("首次出现偏晚")
            ideas.append("“%s”第一次出现在稿内约 %d%% 处：重要的词尽量早点说。" % (k, first_pct))
        if len(h) > 4:
            notes.append("出现较多")
            ideas.append("“%s”出现了 %d 次：太密会让人听腻，可以保留首尾几次。" % (k, len(h)))
        if notes:
            line += "（" + "，".join(notes) + "）"
            bad += 1
        rep.append(line)
    rep += ["", "## 哪些行有重点词", ""]
    for (no, t), m in zip(rows, marked):
        if m != t:
            rep.append("- 第%d行：%s" % (no, esc(m)))
    rep += ["", "## 怎么用", "",
            "1. marked.txt 里用【】标出了每处关键词，配音时这些位置可以放慢一点，字幕里可以放大或加色。",
            "2. ideas.txt 是提示，改不改由你决定；脚本不会改台词。",
            "3. 改完台词再 check，最后用 verify 核对标注文件与台词本一致。",
            "", "关键词按文字匹配，不理解同义词；位置按字数估算，不是音频里的真实时间。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(rep) + "\n")
    open(os.path.join(a.output, "ideas.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(ideas) + "\n" if ideas else "没有需要调整的地方。\n")
    print("台词 %d 行，关键词 %d 个，命中 %d 处，需要关注 %d 个；wrote %s/emphasis.csv, marked.txt, report.md, ideas.txt"
          % (len(rows), len(kws), len(table), bad, a.output))
    return 0


def cmd_verify(a):
    rows = read_lines(a.script)
    try:
        marked = open(os.path.join(a.output, "marked.txt"), encoding="utf-8").read().rstrip("\n").split("\n")
    except OSError:
        raise Err("找不到 %s/marked.txt，请先运行 check。" % a.output)
    problems = []
    if len(marked) != len(rows):
        problems.append("标注文件有 %d 行，台词本有 %d 行" % (len(marked), len(rows)))
    for (no, t), m in zip(rows, marked):
        if m.replace(OPEN, "").replace(CLOSE, "") != t:
            problems.append("第 %d 行去掉标记后与台词本不一致" % no)
    try:
        with open(os.path.join(a.output, "emphasis.csv"), encoding="utf-8-sig", newline="") as f:
            table = list(csv.DictReader(f))
    except OSError:
        raise Err("找不到 %s/emphasis.csv，请先运行 check。" % a.output)
    text = dict(rows)
    for r in table:
        no = int(r["行号"])
        t = text.get(no)
        if t is None:
            problems.append("emphasis.csv 里的第 %d 行不在台词本里" % no)
            continue
        p = int(r["行内字位置"])
        if r["关键词"].lower() not in t.lower():
            problems.append("第 %d 行没有关键词 %s" % (no, r["关键词"]))
    n_mark = sum(m.count(OPEN) for m in marked)
    if n_mark != len(table):
        problems.append("标注 %d 处，清单 %d 行" % (n_mark, len(table)))
    print("台词 %d 行，标注 %d 处，清单 %d 行" % (len(rows), n_mark, len(table)))
    if problems:
        print("不通过：" + "；".join(problems))
        return 1
    print("verify ok：去掉标记后每一行都与台词本一字不差，标注数与清单一致")
    return 0


DEMO_SCRIPT = ["# 虚构的社区活动口播：只用来试跑",
               "大家好，这里是青禾社区的周末通知。",
               "本周六上午九点，社区活动室开设手机使用课，适合第一次用智能手机的居民。",
               "课程分三个部分：打电话和发消息、拍照和分享、识别常见的诈骗短信。",
               "请带上自己的手机和充电器，课程大约一小时，中间有十分钟休息。",
               "报名请到一楼服务台登记姓名和电话，名额有限，先到先得。",
               "再说一遍，手机使用课，本周六上午九点，社区活动室。",
               "谢谢大家，周六见。"]
DEMO_KW = ["# 虚构的关键词，每行一个，重要的放前面", "手机使用课", "周六上午九点", "一楼服务台", "免费", "诈骗短信"]


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(DEMO_SCRIPT) + "\n")
    open(os.path.join(a.output, "keywords.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(DEMO_KW) + "\n")
    print("wrote %s/script.txt（%d 行，虚构）和 keywords.txt（%d 个，虚构）" % (a.output, len(DEMO_SCRIPT) - 1, len(DEMO_KW) - 1))
    return 0


def cmd_selftest(a):
    import tempfile
    assert units("你好，world 2024。") == 7
    assert find_hits("手机使用课和手机", ["手机", "手机使用课"])[0][2] == "手机使用课"
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(script=d + "/script.txt", keywords=d + "/keywords.txt", output=d + "/o")
    assert cmd_check(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_kw.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="kw_demo"); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("check"); c.add_argument("script"); c.add_argument("keywords"); c.add_argument("-o", "--output", default="kw_out"); c.set_defaults(fn=cmd_check)
    c = s.add_parser("verify"); c.add_argument("script"); c.add_argument("output"); c.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
