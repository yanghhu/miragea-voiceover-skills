#!/usr/bin/env python3
"""Voiceover negation check (口播否定词检查): before dubbing, list the lines where a negative word is easy to hear wrongly
(double negatives, three or more negatives in one line, "不少于/不超过/不低于/不高于" next to a number, "没/未/无/非" next to a figure).
The script reads your script file only; it never calls the service, never plays audio and never changes your lines.

  python3 scripts/voice_neg.py selftest
  python3 scripts/voice_neg.py demo -o DIR                  # DIR/script.txt, no key, no network
  python3 scripts/voice_neg.py check SCRIPT.txt -o OUT      # OUT/report.md, neg_list.csv, ideas.txt (suggestions only)
  python3 scripts/voice_neg.py verify SCRIPT.txt OUT        # every listed row matches the script, none duplicated

SCRIPT.txt: UTF-8, one line per row (blank rows and rows starting with # skipped).
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"
HEAD = ["行号", "类型", "命中", "文本", "听后确认", "备注"]
NEGW = ["不是", "没有", "不能", "不会", "不要", "不用", "不必", "无需", "未必", "并非", "绝非", "决不", "从不", "没", "未", "无", "非", "别", "勿", "不"]
NEG_RE = re.compile("|".join(map(re.escape, NEGW)))
DOUBLE = ["不得不", "不能不", "不会不", "不可能不", "不是不", "没有不", "无不", "非不可", "未尝不", "不无", "难免不", "不能没有", "不可不", "莫不"]
LIMIT = ["不少于", "不超过", "不低于", "不高于", "不多于", "不晚于", "不早于", "不大于", "不小于"]
NUMPAT = r"(?:[0-9０-９]+(?:\.[0-9]+)?|[零一二三四五六七八九十百千万亿两]+)"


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


def find(t):
    """return list of (类型, 命中)"""
    out = []
    dbl = [w for w in DOUBLE if w in t]
    if dbl:
        out.append(("双重否定", "、".join(dbl)))
    masked = t
    for w in DOUBLE + LIMIT:
        masked = masked.replace(w, "")
    n = len(NEG_RE.findall(t))
    if n >= 3:
        out.append(("否定词偏多", "%d个" % n))
    lim = [w for w in LIMIT if re.search(re.escape(w) + r"\s*" + NUMPAT, t)]
    if lim:
        out.append(("界限+数字", "、".join(lim)))
    m = re.findall(r"(?:没有|没|未|无|非)[^，。！？；,.!?;]{0,2}?(?:" + NUMPAT + ")", masked)
    if m:
        out.append(("否定+数字", "、".join(dict.fromkeys(m))[:30]))
    return out


IDEAS = {"双重否定": "说成肯定句更好听：不得不→只能；无不→都",
         "否定词偏多": "拆成两句，每句最多一个否定词",
         "界限+数字": "把“不少于10”改写成“至少10”，“不超过5”改写成“最多5”",
         "否定+数字": "确认“没/未/无/非”没有被听成别的意思，必要时换成“只有”“少于”"}


def write_csv(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEAD)
        w.writerows(rows)


def read_csv(path):
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    except OSError:
        raise Err("找不到文件：%s，请先运行 check。" % path)


def cmd_check(a):
    rows = read_lines(a.script)
    table = []
    for no, t in rows:
        for kind, hit in find(t):
            table.append([no, kind, hit, t, "", ""])
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "neg_list.csv"), [[safe(c) for c in r] for r in table])
    rep = ["# 口播否定词检查", "", "- 台词：%d 行，%d 处需要留意（同一行可能命中多种）" % (len(rows), len(table)),
           "- 规则：双重否定、一行三个以上否定词、不少于/不超过等界限词加数字、没未无非加数字", "", "## 需要留意的行", ""]
    if not table:
        rep.append("- 没有命中规则的行。")
    for no, kind, hit, t, _, _ in table:
        rep.append("- 第%d行（%s：%s）：%s" % (no, kind, esc(hit), esc(t)))
    rep += ["", "## 怎么用", "",
            "1. 逐行看上面的句子，决定要不要改写；脚本不会替你改。",
            "2. 改写建议见 ideas.txt，只是写法参考。",
            "3. 改完台词再配音；配完后重点听这几行。",
            "", "脚本只按文字规则找，不理解语义，也不保证没命中的行不会被听错。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(rep) + "\n")
    kinds = list(dict.fromkeys(r[1] for r in table))
    with open(os.path.join(a.output, "ideas.txt"), "w", encoding="utf-8", newline="\n") as f:
        for k in kinds:
            f.write("%s：%s\n" % (k, IDEAS[k]))
    print("台词 %d 行，%d 处需要留意；wrote %s/neg_list.csv, report.md, ideas.txt" % (len(rows), len(table), a.output))
    return 0


def cmd_verify(a):
    rows = read_lines(a.script)
    text = dict(rows)
    table = read_csv(os.path.join(a.output, "neg_list.csv"))
    problems, seen = [], set()
    for r in table:
        no = int(r["行号"])
        key = (no, r["类型"])
        if key in seen:
            problems.append("第 %d 行重复" % no)
        seen.add(key)
        if text.get(no) != r["文本"].lstrip("'") and text.get(no) != r["文本"]:
            problems.append("第 %d 行与台词本不一致" % no)
    need = {(n, k) for n, t in rows for k, _ in find(t)}
    miss = sorted(need - seen)
    if miss:
        problems.append("命中规则的行没有进清单：" + "、".join(str(n) for n, _ in miss[:5]))
    print("台词 %d 行，清单 %d 条" % (len(rows), len(table)))
    if problems:
        print("不通过：" + "；".join(problems))
        return 1
    print("verify ok：清单里每一行都与台词本一字不差，没有重复，命中规则的行都在清单里")
    return 0


DEMO_LINES = ["# 虚构的社区活动口播：只用来试跑",
              "大家好，这里是青禾社区的周末通知。",
              "本次报名不得不提前，名额不少于30人才会开课。",
              "每户不超过2个名额，没有预约的居民不能入场。",
              "活动并非免费，但也不是不能退，开课前一天都可以取消。",
              "没有带证件、没有预约、没有登记的，请先到服务台。",
              "地址在青禾路8号，周六上午九点开始。"]


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(DEMO_LINES) + "\n")
    print("wrote %s/script.txt（%d 行，虚构）" % (a.output, len(DEMO_LINES) - 1))
    return 0


def cmd_selftest(a):
    import tempfile
    assert find("你不得不来。")[0][0] == "双重否定"
    assert any(k == "界限+数字" for k, _ in find("不少于30人"))
    assert any(k == "否定词偏多" for k, _ in find("没有带、没有约、没有登记"))
    assert find("今天天气很好。") == []
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(script=d + "/script.txt", output=d + "/o")
    assert cmd_check(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_neg.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="neg_demo"); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("check"); c.add_argument("script"); c.add_argument("-o", "--output", default="neg_out"); c.set_defaults(fn=cmd_check)
    c = s.add_parser("verify"); c.add_argument("script"); c.add_argument("output"); c.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
