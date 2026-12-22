#!/usr/bin/env python3
"""Voiceover spot-listen list (配音抽听清单): before you listen to a finished dub, pick the lines a human ear should check first
(numbers and prices, names and brands, mixed letters, the first and last line, the longest lines, easy-to-misread words).
The script reads your script file only; it never calls the service, never plays audio and never changes your lines.

  python3 scripts/voice_spot.py selftest
  python3 scripts/voice_spot.py demo -o DIR                       # DIR/script.txt + DIR/names.txt, no key, no network
  python3 scripts/voice_spot.py pick SCRIPT.txt -o OUT [--names NAMES.txt] [--long 15]
        # OUT/spot_list.csv (to fill in while listening), report.md, redo_lines.txt (empty until you run redo)
  python3 scripts/voice_spot.py verify SCRIPT.txt OUT             # every picked row matches the script, no row duplicated
  python3 scripts/voice_spot.py redo OUT [DONE.csv]               # lines you marked 重配 -> redo_lines.txt

SCRIPT.txt: UTF-8, one line per row (blank rows and rows starting with # skipped). NAMES.txt: one name or brand per line (optional).
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"
HEAD = ["行号", "原因", "文本", "听后结果", "备注"]
RESULTS = ("通过", "重配")
# a small list of words that are often read wrongly; add your own names with --names
HARD = ["重庆", "银行", "长大", "还款", "曾国藩", "单于", "朝阳", "阿房宫", "会计", "差不多"]
NUM = re.compile(r"[0-9０-９]+|[零一二三四五六七八九十百千万亿两]{2,}|[零一二三四五六七八九十百千万亿两]+[元块折号月日点分秒%％倍]")
LAT = re.compile(r"[A-Za-z][A-Za-z0-9._-]*")


class Err(Exception):
    pass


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
    return rows


def read_names(path):
    if not path:
        return []
    return [l.strip() for l in read_text(path).split("\n") if l.strip() and not l.strip().startswith("#")]


def reasons(rows, names, long_n):
    out = {}
    lens = sorted((len(t) for _, t in rows), reverse=True)
    cut = lens[max(0, len(lens) // 10 - 1)] if lens else long_n
    for k, (no, t) in enumerate(rows):
        r = []
        if k == 0:
            r.append("首句")
        if k == len(rows) - 1 and len(rows) > 1:
            r.append("尾句")
        m = NUM.findall(t)
        if m:
            r.append("数字：" + "、".join(dict.fromkeys(m))[:30])
        hit = [n for n in names if n in t]
        if hit:
            r.append("专名：" + "、".join(hit)[:30])
        lat = LAT.findall(t)
        if lat:
            r.append("字母：" + "、".join(dict.fromkeys(lat))[:30])
        hd = [w for w in HARD if w in t]
        if hd:
            r.append("易读错：" + "、".join(hd))
        if len(t) > long_n and len(t) >= cut:
            r.append("长句：%d字" % len(t))
        if r:
            out[no] = r
    return out


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def read_csv(path):
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    except OSError:
        raise Err("找不到文件：%s，请先运行 pick。" % path)


def cmd_pick(a):
    rows = read_lines(a.script)
    names = read_names(a.names)
    rs = reasons(rows, names, a.long)
    os.makedirs(a.output, exist_ok=True)
    text = dict(rows)
    table = [[no, "；".join(rs[no]), text[no], "", ""] for no, _ in rows if no in rs]
    write_csv(os.path.join(a.output, "spot_list.csv"), HEAD, [[safe(c) for c in r] for r in table])
    open(os.path.join(a.output, "redo_lines.txt"), "w", encoding="utf-8", newline="\n").write("")
    rep = ["# 配音抽听清单", "", "- 台词：%d 行，挑出 %d 行优先抽听，其余 %d 行没有命中规则" % (len(rows), len(table), len(rows) - len(table)),
           "- 规则：首尾句、数字和价格、你给的专名、英文字母、易读错的词、较长的句子", "", "## 优先听这些", ""]
    for no, why, t, _, _ in table:
        rep.append("- 第%d行（%s）：%s" % (no, esc(why), esc(t)))
    rep += ["", "## 怎么用", "",
            "1. 打开 spot_list.csv，按行号找到对应音频，只听这几行。",
            "2. 在“听后结果”里填 通过 或 重配，备注写听到的问题。",
            "3. 运行 redo 把标成重配的行整理到 redo_lines.txt，再去重配这几行。",
            "", "清单只按文字规则挑，不听音频，也不保证没挑出来的行一定没问题；重要内容请全篇听一遍。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(rep) + "\n")
    print("台词 %d 行，挑出 %d 行优先抽听；wrote %s/spot_list.csv, report.md, redo_lines.txt" % (len(rows), len(table), a.output))
    return 0


def cmd_verify(a):
    rows = read_lines(a.script)
    text = dict(rows)
    table = read_csv(os.path.join(a.output, "spot_list.csv"))
    problems, seen = [], set()
    for r in table:
        no = int(r["行号"])
        if no in seen:
            problems.append("第 %d 行重复" % no)
        seen.add(no)
        if text.get(no) != r["文本"].lstrip("'") and text.get(no) != r["文本"]:
            problems.append("第 %d 行与台词本不一致" % no)
    miss = sorted({n for n, t in rows if NUM.search(t)} - seen)
    if miss:
        problems.append("含数字的行没有进清单：" + "、".join(map(str, miss[:5])))
    print("台词 %d 行，清单 %d 行" % (len(rows), len(table)))
    if problems:
        print("不通过：" + "；".join(problems))
        return 1
    print("verify ok：清单里每一行都与台词本一字不差，没有重复，含数字的行都在清单里")
    return 0


def cmd_redo(a):
    rows = read_csv(a.done or os.path.join(a.output, "spot_list.csv"))
    for r in rows:
        v = (r.get("听后结果") or "").strip()
        if v and v not in RESULTS:
            raise Err("听后结果只能填 通过 或 重配，第 %s 行填的是：%s" % (r["行号"], v))
    todo = [r for r in rows if (r.get("听后结果") or "").strip() == "重配"]
    left = [r for r in rows if not (r.get("听后结果") or "").strip()]
    with open(os.path.join(a.output, "redo_lines.txt"), "w", encoding="utf-8", newline="\n") as f:
        for r in todo:
            f.write(r["文本"].lstrip("'") + "\n")
    print("标成重配 %d 行，还没听 %d 行；wrote %s/redo_lines.txt" % (len(todo), len(left), a.output))
    for r in todo:
        print("  第%s行：%s" % (r["行号"], r["备注"] or "无备注"))
    return 0


DEMO_LINES = ["# 虚构的门店活动口播：只用来试跑",
              "大家好，这里是星河小店的周末活动。",
              "全场满两百减五十，会员再打九折。",
              "活动从12月26日到12月28日，每天上午十点开门。",
              "地址在重庆路18号，扫码可以关注 StarRiver 小程序。",
              "名额有限，先到先得，欢迎带上家人朋友一起来逛。",
              "我们周末见。"]
DEMO_NAMES = ["# 一行一个人名或品牌", "星河小店", "StarRiver"]


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(DEMO_LINES) + "\n")
    open(os.path.join(a.output, "names.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(DEMO_NAMES) + "\n")
    print("wrote %s/script.txt（%d 行，虚构）和 names.txt" % (a.output, len(DEMO_LINES) - 1))
    return 0


def cmd_selftest(a):
    import tempfile
    rows = [(1, "你好。"), (2, "价格是199元。"), (3, "欢迎来到星河小店。"), (4, "结束。")]
    r = reasons(rows, ["星河小店"], 15)
    assert "首句" in r[1] and r[2][0].startswith("数字") and r[3][0].startswith("专名") and "尾句" in r[4]
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(script=d + "/script.txt", names=d + "/names.txt", output=d + "/o", long=15)
    assert cmd_pick(ns) == 0 and cmd_verify(argparse.Namespace(script=ns.script, output=ns.output)) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_spot.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="spot_demo"); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("pick"); c.add_argument("script"); c.add_argument("-o", "--output", default="spot_out")
    c.add_argument("--names"); c.add_argument("--long", type=int, default=15); c.set_defaults(fn=cmd_pick)
    c = s.add_parser("verify"); c.add_argument("script"); c.add_argument("output"); c.set_defaults(fn=cmd_verify)
    c = s.add_parser("redo"); c.add_argument("output"); c.add_argument("done", nargs="?"); c.set_defaults(fn=cmd_redo)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
