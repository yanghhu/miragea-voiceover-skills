#!/usr/bin/env python3
"""Novel cast draft (小说角色表草稿): before you tag dialogue speakers or voice a novel with several characters, read the novel text and list
the names that appear right before a speech verb ("老王说", "小林远远地问") beside a quoted line, with how many times each name speaks and one
example sentence, then write a draft cast.txt you can edit. Rule based and local: no audio, no network, nothing is generated, the novel is never changed.
The draft is a starting point: check it, delete wrong words, add aliases ("老王 = 王师傅"), then use it as the cast list of voice_roles.py.

  python3 scripts/voice_castdraft.py selftest
  python3 scripts/voice_castdraft.py demo -o DIR                  # sample novel; no key, no network
  python3 scripts/voice_castdraft.py scan NOVEL.txt -o OUT [--min 1]
  python3 scripts/voice_castdraft.py verify NOVEL.txt -o OUT      # every name in cast_draft.txt must occur in the novel; scan again gives the same draft

Outputs: cast_draft.txt (one name per line, most lines first), names.csv, report.md. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"
QUOTE = re.compile(r"“([^”]*)”|「([^」]*)」|\"([^\"]*)\"")
VERBS = "说问答喊叫笑叹嚷吼嘀咕低语回应追问补充插话"
STOP_FIRST = set("他她它我你们的了着地得又也还就都才却便这那有没不一两几每各某")
STOP_WORDS = {"然后", "于是", "接着", "但是", "可是", "突然", "忽然", "这时", "此时", "后来", "大家", "众人", "有人", "没人", "对方", "自己", "一个", "那个", "这个", "什么", "怎么", "为什么"}
CLAUSE = re.compile(r"[，。！？；：、\s…—]+")


class Err(Exception):
    pass


def paragraphs(text):
    return [p for p in text.replace("\r\n", "\n").split("\n") if p.strip()]


def pieces(par):
    """Yield (kind, text) for narration pieces and quotes of one paragraph."""
    out, pos = [], 0
    for m in QUOTE.finditer(par):
        if m.start() > pos and par[pos:m.start()].strip():
            out.append(("narr", par[pos:m.start()].strip()))
        out.append(("quote", next(g for g in m.groups() if g is not None).strip()))
        pos = m.end()
    if pos < len(par) and par[pos:].strip():
        out.append(("narr", par[pos:].strip()))
    return out


def name_of(piece, after):
    """Return the candidate name in a narration piece next to a quote, or None."""
    clauses = [c for c in CLAUSE.split(piece) if c]
    if not clauses:
        return None
    sel = clauses[:2] if after else clauses[-2:]
    for c in sel:
        if not re.search("[" + VERBS + "]", piece):
            return None
        n = c[:2]
        if len(n) == 2 and re.fullmatch(r"[\u4e00-\u9fff]{2}", n) and n[0] not in STOP_FIRST and n not in STOP_WORDS and n[1] not in "说问答喊叫":
            if re.search("[" + VERBS + "]", c) or len(clauses) > 1:
                return n
    return None


def scan_text(text, minimum=1):
    found = {}
    for par in paragraphs(text):
        ps = pieces(par)
        for i, (kind, t) in enumerate(ps):
            if kind != "quote":
                continue
            who, ex = None, None
            if i > 0 and ps[i - 1][0] == "narr":
                who = name_of(ps[i - 1][1], after=False)
                ex = par
            if not who and i + 1 < len(ps) and ps[i + 1][0] == "narr":
                who = name_of(ps[i + 1][1], after=True)
                ex = par
            if who:
                rec = found.setdefault(who, [0, ex])
                rec[0] += 1
    rows = []
    for n, (c, ex) in found.items():
        if c >= minimum:
            rows.append((n, c, text.count(n), ex.strip()[:40]))
    rows.sort(key=lambda r: (-r[1], -r[2], r[0]))
    return rows


def run(a):
    if not os.path.isfile(a.novel):
        raise Err("找不到文件：%s" % a.novel)
    text = open(a.novel, encoding="utf-8-sig").read()
    if not QUOTE.search(text):
        raise Err("没有找到引号里的对白（支持 “” 「」 和半角双引号）")
    return text, scan_text(text, a.min)


def write_all(a, text, rows):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "cast_draft.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("# 角色表草稿：按说话次数排序，请删除不是人名的词，别名写成 老王 = 王师傅\n")
        for r in rows:
            f.write("%s\n" % r[0])
    with open(os.path.join(a.output, "names.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["name", "times_speaking", "times_in_text", "example"])
        for r in rows:
            w.writerow(r)
    md = ["# 角色表草稿报告", "", "找到 %d 个可能的说话人（规则：对白旁边的旁白里，说、问、答等动词前面的名字）。" % len(rows), "",
          "| 名字 | 说话次数 | 全文出现 | 例句 |", "|---|---|---|---|"]
    md += ["| %s | %d | %d | %s |" % (r[0], r[1], r[2], r[3].replace("|", " ")) for r in rows]
    md += ["", "这只是草稿：请对照原文删掉不是人名的词，补上别名，再作为 voice_roles.py 的角色表使用。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_scan(a):
    text, rows = run(a)
    write_all(a, text, rows)
    print("找到 %d 个可能的说话人：%s" % (len(rows), "、".join("%s(%d)" % (r[0], r[1]) for r in rows) or "无"))
    print("角色表草稿见 %s/cast_draft.txt；明细见 %s/names.csv" % (a.output, a.output))
    return 0


def cmd_verify(a):
    text, rows = run(a)
    p = os.path.join(a.output, "cast_draft.txt")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 scan" % p)
    names = [l.strip().split("=")[0].strip() for l in open(p, encoding="utf-8").read().split("\n") if l.strip() and not l.startswith("#")]
    miss = [n for n in names if n not in text]
    if miss:
        print("不一致：这些名字在小说里找不到：%s" % "、".join(miss))
        return 1
    if names != [r[0] for r in rows]:
        print("提示：草稿已被你改过（与重新扫描的结果不同），所有名字仍出现在小说里，核对通过")
        return 0
    print("核对通过：草稿里 %d 个名字都在小说里出现，与重新扫描一致" % len(names))
    return 0


DEMO = """码头的灯刚亮起来，阿福就把渔网搬下了船。
“今晚的潮水不错。”阿福说。
老周蹲在一边抽烟，问：“明天还出海吗？”
“出。”阿福笑着答。
“那我多备点冰。”
小米提着饭盒跑过来，喊：“爸，吃饭了！”
老周把烟掐灭，叹道：“你们先吃吧。”
“好！”小米大声回应。
"""


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "novel.txt"), "w", encoding="utf-8", newline="\n").write(DEMO)
    print("已写出示例：%s/novel.txt（虚构的码头小段）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    text = open(d + "/novel.txt", encoding="utf-8").read()
    rows = scan_text(text)
    names = [r[0] for r in rows]
    assert names[0] == "阿福" and set(names) == {"阿福", "老周", "小米"}, rows
    ns = argparse.Namespace(novel=d + "/novel.txt", output=d + "/o", min=1)
    write_all(ns, text, rows)
    assert cmd_verify(ns) == 0
    try:
        run(argparse.Namespace(novel=d + "/none.txt", output=d, min=1))
        assert False
    except Err:
        pass
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_castdraft.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="draft_demo"); x.set_defaults(fn=cmd_demo)
    for nm, fn in (("scan", cmd_scan), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("novel"); x.add_argument("-o", "--output", default="draft_out")
        x.add_argument("--min", type=int, default=1, help="至少说话几次才列入"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
