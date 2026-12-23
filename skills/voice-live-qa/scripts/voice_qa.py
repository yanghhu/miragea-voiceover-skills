#!/usr/bin/env python3
"""Live-stream FAQ voice sheet (直播问答标准语音): turn a question/answer table into numbered sentence rows
(one question row + one answer row per FAQ), check answers that are empty, too long, duplicated or time-sensitive,
and produce a script for dubbing. The script reads files only; it never calls the service and never rewrites your text.

  python3 scripts/voice_qa.py selftest
  python3 scripts/voice_qa.py demo -o DIR                       # DIR/qa.csv (fictional shop), no key, no network
  python3 scripts/voice_qa.py build QA.csv -o OUT [--today YYYY-MM-DD] [--rate 4]
                                                                # OUT/script.txt, lines.csv, report.md, ideas.txt
  python3 scripts/voice_qa.py verify QA.csv OUT                 # script rows == table text, ids contiguous

QA.csv: UTF-8 with a header row. Columns: 问题, 答案, and optionally 复核日期 (YYYY-MM-DD).
A unit = one Chinese character, one digit or one Latin word. Seconds = units / rate (default 4 per second; set your own measured rate).
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, datetime, os, re, sys

VERSION = "1.0.0"
HEAD = ["句条编号", "类型", "文本", "单位数", "估算秒"]
CJK = re.compile(r"[\u3400-\u9fff]")
LAT = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")
DIG = re.compile(r"[0-9０-９]")
TIMEWORDS = ["今天", "明天", "今晚", "本周", "这周", "本月", "月底", "目前", "现在", "最近", "限时", "活动期间", "截止", "双十一", "双11", "年底"]
LONG_UNITS = 60


class Err(Exception):
    pass


def units(t):
    return len(CJK.findall(t)) + len(DIG.findall(t)) + len(LAT.findall(t))


def safe(v):
    v = str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


def esc(t):
    return re.sub(r"([\\`*_{}\[\]()#+!|<>~&])", r"\\\1", t)


def read_qa(path):
    try:
        raw = open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n")
    except OSError:
        raise Err("找不到文件：%s" % path)
    except UnicodeDecodeError:
        raise Err("%s 不是 UTF-8 文本，请先另存为 UTF-8。" % path)
    lines = [l for l in raw.split("\n") if l.strip() and not l.lstrip().startswith("#")]
    rdr = csv.DictReader(lines)
    if not rdr.fieldnames or "问题" not in rdr.fieldnames or "答案" not in rdr.fieldnames:
        raise Err("%s 第一行必须是表头，至少有 问题 和 答案 两列。" % path)
    rows = []
    for i, r in enumerate(rdr, 1):
        q = (r.get("问题") or "").strip()
        a = (r.get("答案") or "").strip()
        d = (r.get("复核日期") or "").strip()
        if not q and not a:
            continue
        rows.append(dict(no=i, q=q, a=a, d=d))
    if not rows:
        raise Err("%s 里没有问答行。" % path)
    return rows


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def parse_day(s):
    try:
        return datetime.date.fromisoformat(s)
    except ValueError:
        raise Err("日期格式要写成 YYYY-MM-DD：%s" % s)


def cmd_build(a):
    rows = read_qa(a.qa)
    today = parse_day(a.today) if a.today else datetime.date.today()
    if a.rate <= 0:
        raise Err("--rate 必须大于 0。")
    os.makedirs(a.output, exist_ok=True)
    table, script, ideas = [], [], []
    seen = {}
    for r in rows:
        n = r["no"]
        tag = "QA-%02d" % n
        if not r["q"]:
            ideas.append("%s 没有问句：先补上问句，再配音。" % tag)
        if not r["a"]:
            ideas.append("%s 没有答案：答案为空不会生成答句行。" % tag)
        if r["q"] in seen and r["q"]:
            ideas.append("%s 的问句和 %s 重复：合并成一条，口径才统一。" % (tag, seen[r["q"]]))
        seen.setdefault(r["q"], tag)
        for kind, key, suffix in (("问", "q", "Q"), ("答", "a", "A")):
            t = r[key]
            if not t:
                continue
            u = units(t)
            table.append(["%s-%s" % (tag, suffix), kind, safe(t), u, "%.1f" % (u / a.rate)])
            script.append(t)
        if r["a"]:
            u = units(r["a"])
            if u > LONG_UNITS:
                ideas.append("%s 的答句有 %d 个单位（约 %.0f 秒）：直播里答句越短越好记，考虑拆成两条或删去铺垫。" % (tag, u, u / a.rate))
            hit = [w for w in TIMEWORDS if w in r["a"]]
            if hit:
                ideas.append("%s 的答句含时间词“%s”：这类口径容易过期，配音后要在复核日期前重做。" % (tag, "、".join(hit)))
            if r["d"]:
                day = parse_day(r["d"])
                if day < today:
                    ideas.append("%s 的复核日期 %s 已过：先确认口径再配音。" % (tag, r["d"]))
            elif hit:
                ideas.append("%s 没有填复核日期：含时间词的答案建议补一个。" % tag)
    qn = sum(1 for t in table if t[1] == "问")
    an = sum(1 for t in table if t[1] == "答")
    secs = sum(float(t[4]) for t in table)
    write_csv(os.path.join(a.output, "lines.csv"), HEAD, table)
    open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(script) + "\n")
    rep = ["# 直播问答标准语音", "",
           "- 问答 %d 条，句条 %d 行（问句 %d、答句 %d）" % (len(rows), len(table), qn, an),
           "- 按每秒 %g 个单位估算，整批约 %.0f 秒；这是估算，不是音频实际时长" % (a.rate, secs), "",
           "## 句条清单", ""]
    for t in table:
        rep.append("- %s（%s，%s 单位，约 %s 秒）：%s" % (t[0], t[1], t[3], t[4], esc(t[2])))
    rep += ["", "## 怎么用", "",
            "1. script.txt 一行一句，问句、答句交替，可直接作为台词本配音；lines.csv 里的句条编号用来给音频文件命名。",
            "2. ideas.txt 是提示：空答案、重复问句、过长答句、含时间词或复核日期已过的答案。改不改由你决定，脚本不改文字。",
            "3. 活动或政策变了，只改对应那几行，再 build 和 verify，只重做变动的句条。",
            "", "只按文字统计，不听音频；估算秒受语速和停顿影响。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(rep) + "\n")
    open(os.path.join(a.output, "ideas.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(ideas) + "\n" if ideas else "没有需要调整的地方。\n")
    print("问答 %d 条，句条 %d 行，约 %.0f 秒，提示 %d 条；wrote %s/script.txt, lines.csv, report.md, ideas.txt"
          % (len(rows), len(table), secs, len(ideas), a.output))
    return 0


def cmd_verify(a):
    rows = read_qa(a.qa)
    try:
        script = open(os.path.join(a.output, "script.txt"), encoding="utf-8").read().rstrip("\n").split("\n")
        with open(os.path.join(a.output, "lines.csv"), encoding="utf-8-sig", newline="") as f:
            table = list(csv.DictReader(f))
    except OSError:
        raise Err("找不到 %s/script.txt 或 lines.csv，请先运行 build。" % a.output)
    want = []
    for r in rows:
        for suffix, key in (("Q", "q"), ("A", "a")):
            if r[key]:
                want.append(("QA-%02d-%s" % (r["no"], suffix), r[key]))
    problems = []
    if len(script) != len(want):
        problems.append("script.txt 有 %d 行，问答表应有 %d 行" % (len(script), len(want)))
    if len(table) != len(want):
        problems.append("lines.csv 有 %d 行，问答表应有 %d 行" % (len(table), len(want)))
    for (cid, t), s, row in zip(want, script, table):
        if s != t:
            problems.append("%s 的台词与问答表不一致" % cid)
        if row["句条编号"] != cid:
            problems.append("lines.csv 的编号 %s 应为 %s" % (row["句条编号"], cid))
        if row["文本"].lstrip("'") != t:
            problems.append("lines.csv 的 %s 文本与问答表不一致" % cid)
    print("问答表 %d 个句条，script.txt %d 行，lines.csv %d 行" % (len(want), len(script), len(table)))
    if problems:
        print("不通过：" + "；".join(problems))
        return 1
    print("verify ok：台词、编号与问答表一字不差")
    return 0


DEMO = [["问题", "答案", "复核日期"],
        ["什么时候发货？", "下单后四十八小时内发出，节假日顺延。", ""],
        ["可以退换货吗？", "收到商品七天内，不影响二次销售可以申请退换。", ""],
        ["这个尺码偏大还是偏小？", "整体偏大半码，平时穿三十八码的拍三十七点五码。", ""],
        ["优惠券怎么用？", "本周直播间下单时，在结算页选择优惠券，满一百减十，月底前有效。", "2026-12-01"],
        ["可以开发票吗？", "可以，下单后在订单页申请电子发票，发到你填写的邮箱。", ""]]


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "qa.csv"), "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(DEMO)
    print("wrote %s/qa.csv（%d 条问答，虚构）" % (a.output, len(DEMO) - 1))
    return 0


def cmd_selftest(a):
    import tempfile
    assert units("你好，world 2024。") == 7
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(qa=d + "/qa.csv", output=d + "/o", today="2026-12-23", rate=4.0)
    assert cmd_build(ns) == 0 and cmd_verify(ns) == 0
    assert "QA-04" in open(d + "/o/ideas.txt", encoding="utf-8").read()
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_qa.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="qa_demo"); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("build"); c.add_argument("qa"); c.add_argument("-o", "--output", default="qa_out")
    c.add_argument("--today", default=None); c.add_argument("--rate", type=float, default=4.0); c.set_defaults(fn=cmd_build)
    c = s.add_parser("verify"); c.add_argument("qa"); c.add_argument("output"); c.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
