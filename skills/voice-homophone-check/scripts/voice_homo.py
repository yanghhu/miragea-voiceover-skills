#!/usr/bin/env python3
"""Homophone checker (口播同音词检查): before generating voiceover, find words in a script that sound the same or almost the same
as another common word (公式/公示, 权利/权力, 反映/反应 ...). Listeners hear audio once and cannot see the characters, so these
words are easy to mishear. Local and rule based, with a small built-in word list; nothing is rewritten, nothing is generated,
no network, no audio. The script text is never changed.

  python3 scripts/voice_homo.py selftest
  python3 scripts/voice_homo.py demo -o DIR                  # sample scripts; no key, no network
  python3 scripts/voice_homo.py list                         # print the built-in word groups
  python3 scripts/voice_homo.py check SCRIPT.txt -o OUT [--extra MORE.txt]
  python3 scripts/voice_homo.py verify SCRIPT.txt -o OUT [--extra MORE.txt]

--extra: your own groups, one group per line, words separated by a slash: 公示/公式
Outputs: homo.csv (one row per hit), report.md, ideas.txt (ways to make a word clear when heard, for you to apply by hand).
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"
GROUPS = [
    ("公示", "公式", "gongshi"), ("权利", "权力", "quanli"), ("反映", "反应", "fanying"),
    ("必须", "必需", "bixu"), ("以至", "以致", "yizhi"), ("再现", "在现", "zaixian"),
    ("登录", "登陆", "denglu"), ("经历", "精力", "jingli"), ("评价", "平价", "pingjia"),
    ("技术", "计数", "jishu"), ("转化", "转换", "zhuanhua"), ("复利", "福利", "fuli"),
    ("公里", "公理", "gongli"), ("化妆", "化装", "huazhuang"), ("期中", "期终", "qizhong"),
    ("制定", "指定", "zhiding"), ("即时", "及时", "jishi"), ("主义", "主意", "zhuyi"),
]
SKIPLINE = re.compile(r"^\s*(#|$)")
SPLIT = re.compile(r"^\s*([^：:\s]{1,12})[：:]\s*(.+)$")
IDEAS = {
    "qualifier": "加限定词：公示改成公开张贴的公示，公式改成数学公式，让上下文把词定住",
    "synonym": "换同义词：权力可以换成职权，权利可以换成应有的资格，换成不易混的说法",
    "gloss": "口头拆字：第一次出现时补一句“公示的示，是出示的示”",
    "screen": "屏幕字幕辅助：视频里在该词出现时打出字幕，听不清时可以看",
}


class Err(Exception):
    pass


def safe(v):
    v = str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


def md_safe(v):
    return re.sub(r"([\\`*_{}\[\]()#+!|<>~&])", r"\\\1", v)


def parse(text):
    rows = []
    for raw in text.replace("\r\n", "\n").split("\n"):
        if SKIPLINE.match(raw):
            continue
        line = raw.strip()
        m = SPLIT.match(line)
        rows.append((m.group(1), m.group(2).strip()) if m else ("", line))
    return rows


def groups(extra):
    gs = [(a, b) for a, b, _ in GROUPS]
    if extra:
        if not os.path.isfile(extra):
            raise Err("找不到文件：%s" % extra)
        for raw in open(extra, encoding="utf-8-sig").read().split("\n"):
            raw = raw.strip()
            if raw and not raw.startswith("#"):
                ws = [w.strip() for w in raw.split("/") if w.strip()]
                if len(ws) >= 2:
                    gs.append(tuple(ws))
    return gs


def analyse(rows, gs):
    full = "\n".join(b for _, b in rows)
    out = []
    for idx, (who, body) in enumerate(rows):
        for g in gs:
            for w in g:
                for m in re.finditer(re.escape(w), body):
                    others = [x for x in g if x != w]
                    both = [x for x in others if x in full]
                    flags = "both_in_script" if both else "homophone_risk"
                    ctx = body[max(0, m.start() - 6): m.end() + 6]
                    out.append([idx + 1, w, "/".join(others), flags, ctx])
    return out


def write_all(a, rows, res):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "homo.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["line", "word", "sounds_like", "flags", "context"])
        for r in res:
            w.writerow([r[0], safe(r[1]), safe(r[2]), r[3], safe(r[4])])
    with open(os.path.join(a.output, "ideas.txt"), "w", encoding="utf-8", newline="\n") as f:
        for k, v in IDEAS.items():
            f.write("可试 " + v + "\n")
    md = ["# 口播同音词检查报告", "", "共 %d 行台词，找到 %d 处听感易混的词（其中同稿里两个词都出现的 %d 处）：" % (len(rows), len(res), sum(1 for r in res if r[3] == "both_in_script")), ""]
    for r in res:
        md.append("- 第 %d 行：%s（听起来像 %s），提示 %s：%s" % (r[0], md_safe(r[1]), md_safe(r[2]), r[3], md_safe(r[4])))
    md += ["", "这是按内置词表匹配的提示，不理解语义，也没有改动你的台词。是否会听混取决于上下文，请自己判断。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def load(a):
    if not os.path.isfile(a.script):
        raise Err("找不到文件：%s" % a.script)
    rows = parse(open(a.script, encoding="utf-8-sig").read())
    if not rows:
        raise Err("台词本里没有可用的行（空行和 # 开头的行会被跳过）")
    return rows


def cmd_list(a):
    for x, y, _ in GROUPS:
        print("%s / %s" % (x, y))
    return 0


def cmd_check(a):
    rows = load(a)
    res = analyse(rows, groups(a.extra))
    write_all(a, rows, res)
    print("检查 %d 行，找到 %d 处听感易混的词" % (len(rows), len(res)))
    print("明细见 %s/homo.csv；可试的处理办法见 %s/ideas.txt" % (a.output, a.output))
    return 0


def cmd_verify(a):
    rows = load(a)
    p = os.path.join(a.output, "homo.csv")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 check" % p)
    got = list(csv.DictReader(open(p, encoding="utf-8", newline="")))
    fresh = analyse(rows, groups(a.extra))
    if len(got) != len(fresh):
        print("不一致：homo.csv 有 %d 行，重新检查是 %d 行（台词本改过或词表不同）" % (len(got), len(fresh)))
        return 1
    for g, r in zip(got, fresh):
        if g["line"] != str(r[0]) or g["word"].lstrip("'") != r[1] or g["context"].lstrip("'") != r[4]:
            print("不一致：homo.csv 第 %s 行与台词本不同（请重新 check）" % g["line"])
            return 1
    print("核对通过：%d 处结果与台词本原文一致" % len(got))
    return 0


DEMO_A = """# 虚构的口播稿 A：容易听混的词
主播：今天讲一个小技巧，先看公示怎么贴出来。
主播：下面这个公式很简单，把总数除以人数就行。
主播：每个人都有自己的权利，但不能滥用权力。
主播：这个数据反映了真实情况，大家的反应也很热烈。
"""
DEMO_B = """# 虚构的口播稿 B：已经换过说法
主播：今天讲一个小技巧，先看公开张贴的公告怎么写。
主播：下面这个数学算式很简单，把总数除以人数就行。
主播：每个人都有自己的合法资格，但不能滥用职权。
"""


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "script_a.txt"), "w", encoding="utf-8", newline="\n").write(DEMO_A)
    open(os.path.join(a.output, "script_b.txt"), "w", encoding="utf-8", newline="\n").write(DEMO_B)
    print("已写出示例：%s/script_a.txt、%s/script_b.txt（虚构的口播稿）" % (a.output, a.output))
    return 0


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(script=d + "/script_a.txt", output=d + "/o", extra=None)
    rows = load(ns)
    res = analyse(rows, groups(None))
    assert len(res) == 6 and res[0][3] == "both_in_script", res
    write_all(ns, rows, res)
    assert cmd_verify(ns) == 0
    nb = argparse.Namespace(script=d + "/script_b.txt", output=d + "/ob", extra=None)
    assert analyse(load(nb), groups(None)) == []
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_homo.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    s.add_parser("list").set_defaults(fn=cmd_list)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="homo_demo"); x.set_defaults(fn=cmd_demo)
    for nm, fn in (("check", cmd_check), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("script"); x.add_argument("-o", "--output", default="homo_out")
        x.add_argument("--extra", default=None, help="自己的词组文件，每行一组，用斜杠分隔"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
