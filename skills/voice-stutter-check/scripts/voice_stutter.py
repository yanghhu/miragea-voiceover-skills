#!/usr/bin/env python3
"""Stutter-risk checker (口播连读卡顿检查): before generating voiceover, find spots in a script that text-to-speech tends to read
with a hitch: the same character twice in a row (在库库存), a short word repeated back to back, three or more of one
character, and very long runs with no punctuation. Local and rule based; nothing is rewritten, nothing is generated,
no network, no audio. The script text is never changed.

  python3 scripts/voice_stutter.py selftest
  python3 scripts/voice_stutter.py demo -o DIR               # sample scripts; no key, no network
  python3 scripts/voice_stutter.py check SCRIPT.txt -o OUT [--max-run 28] [--allow 妈妈,谢谢]
  python3 scripts/voice_stutter.py verify SCRIPT.txt -o OUT [--max-run 28] [--allow 妈妈,谢谢]

Outputs: stutter.csv (one row per hit), report.md, ideas.txt (ways to avoid the hitch, for you to apply by hand).
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"
# common reduplicated words that read naturally; --allow adds more
OK_WORDS = ["妈妈", "爸爸", "哥哥", "姐姐", "弟弟", "妹妹", "奶奶", "爷爷", "谢谢", "看看", "试试", "想想", "常常", "往往", "刚刚",
            "渐渐", "天天", "年年", "每每", "仅仅", "纷纷", "慢慢", "好好", "多多", "分分", "人人", "家家", "处处", "个个", "种种", "讲讲", "聊聊", "说说", "谈谈", "瞧瞧", "问问"]
SKIPLINE = re.compile(r"^\s*(#|$)")
SPLIT = re.compile(r"^\s*([^：:\s]{1,12})[：:]\s*(.+)$")
CJK = re.compile(r"[\u4e00-\u9fff]")
PUNCT = "，。！？；：、,.!?;:…\n"
IDEAS = {
    "swap": "换输入不换字幕：朗读文本里把叠在一起的字换成同音常见字（如 在酷库存），画面字幕仍写原字",
    "split": "加一个短停顿或拆成两个词：在叠字之间改写成不连在一起的说法",
    "rewrite": "换说法：把叠字词换成同义词，把 ABAB 重复改成一次加强调语",
    "punct": "长串加标点：在意思转弯处加逗号，或拆成两句，让配音有换气点",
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


def analyse(rows, allow, max_run):
    ok = set(OK_WORDS) | set(allow)
    out = []
    for idx, (who, body) in enumerate(rows):
        n = idx + 1
        for m in re.finditer(r"([\u4e00-\u9fff])\1+", body):
            ch, w = m.group(1), m.group(0)
            if len(w) >= 3:
                out.append([n, w, "triple_char", "swap", body[max(0, m.start() - 5): m.end() + 5]])
            elif w not in ok:
                out.append([n, w, "double_char", "swap", body[max(0, m.start() - 5): m.end() + 5]])
        for m in re.finditer(r"([\u4e00-\u9fff]{2,3})\1", body):
            if re.fullmatch(r"([\u4e00-\u9fff])\1+", m.group(0)):
                continue
            out.append([n, m.group(0), "word_repeat", "rewrite", body[max(0, m.start() - 5): m.end() + 5]])
        for m in re.finditer(r"[^%s]+" % re.escape(PUNCT), body):
            seg = m.group(0)
            if len(seg) > max_run:
                out.append([n, "%d字无标点" % len(seg), "long_run", "punct", seg[:12] + "…"])
    return out


def write_all(a, rows, res):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "stutter.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["line", "text", "kind", "idea", "context"])
        for r in res:
            w.writerow([r[0], safe(r[1]), r[2], r[3], safe(r[4])])
    with open(os.path.join(a.output, "ideas.txt"), "w", encoding="utf-8", newline="\n") as f:
        for v in IDEAS.values():
            f.write("可试 " + v + "\n")
    md = ["# 口播连读卡顿检查报告", "", "共 %d 行台词，找到 %d 处可能读卡的位置：" % (len(rows), len(res)), ""]
    kinds = {"double_char": "相邻叠字", "triple_char": "三连同字", "word_repeat": "词语连续重复", "long_run": "长串无标点"}
    for r in res:
        md.append("- 第 %d 行：%s（%s）：%s" % (r[0], md_safe(r[1]), kinds[r[2]], md_safe(r[4])))
    md += ["", "这是按规则匹配的提示，不听音频，也没有改动你的台词。是否真的读卡取决于所用角色和上下文，请自己试听确认。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def load(a):
    if not os.path.isfile(a.script):
        raise Err("找不到文件：%s" % a.script)
    rows = parse(open(a.script, encoding="utf-8-sig").read())
    if not rows:
        raise Err("台词本里没有可用的行（空行和 # 开头的行会被跳过）")
    return rows


def allow_of(a):
    return [x.strip() for x in (a.allow or "").split(",") if x.strip()]


def cmd_check(a):
    rows = load(a)
    res = analyse(rows, allow_of(a), a.max_run)
    write_all(a, rows, res)
    print("检查 %d 行，找到 %d 处可能读卡的位置" % (len(rows), len(res)))
    print("明细见 %s/stutter.csv；可试的处理办法见 %s/ideas.txt" % (a.output, a.output))
    return 0


def cmd_verify(a):
    rows = load(a)
    p = os.path.join(a.output, "stutter.csv")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 check" % p)
    got = list(csv.DictReader(open(p, encoding="utf-8", newline="")))
    fresh = analyse(rows, allow_of(a), a.max_run)
    if len(got) != len(fresh):
        print("不一致：stutter.csv 有 %d 行，重新检查是 %d 行（台词本改过或参数不同）" % (len(got), len(fresh)))
        return 1
    for g, r in zip(got, fresh):
        if g["line"] != str(r[0]) or g["text"].lstrip("'") != r[1] or g["kind"] != r[2]:
            print("不一致：stutter.csv 第 %s 行与台词本不同（请重新 check）" % g["line"])
            return 1
    print("核对通过：%d 处结果与台词本原文一致" % len(got))
    return 0


DEMO_A = """# 虚构的口播稿 A：容易读卡的写法
主播：今天讲讲仓库里的在库库存和在途库存怎么对账。
主播：这个数字大大大于预期，大家不要慌。
主播：我们一起看看看这张表，研究研究研究一下。
主播：本期内容主要分三步第一步先整理现有的全部库存清单第二步再把每个仓库的数据逐条核对最后统一汇总成一张总表
"""
DEMO_B = """# 虚构的口播稿 B：已经换过写法
主播：今天讲讲仓库里现有库存和在途库存怎么对账。
主播：这个数字明显高于预期，大家不要慌。
主播：我们一起看看这张表，再仔细研究一下。
主播：本期内容分三步。第一步，整理现有的库存清单。第二步，逐条核对。最后，汇总成一张总表。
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
    ns = argparse.Namespace(script=d + "/script_a.txt", output=d + "/o", allow=None, max_run=28)
    rows = load(ns)
    res = analyse(rows, [], 28)
    kinds = [r[2] for r in res]
    assert "double_char" in kinds and "triple_char" in kinds and "long_run" in kinds, res
    write_all(ns, rows, res)
    assert cmd_verify(ns) == 0
    nb = argparse.Namespace(script=d + "/script_b.txt", output=d + "/ob", allow=None, max_run=28)
    assert analyse(load(nb), [], 28) == [], analyse(load(nb), [], 28)
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_stutter.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="stutter_demo"); x.set_defaults(fn=cmd_demo)
    for nm, fn in (("check", cmd_check), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("script"); x.add_argument("-o", "--output", default="stutter_out")
        x.add_argument("--max-run", type=int, default=28, help="没有标点的最长字数，默认 28")
        x.add_argument("--allow", default=None, help="允许的叠字词，逗号分隔"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
