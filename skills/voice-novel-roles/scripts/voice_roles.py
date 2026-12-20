#!/usr/bin/env python3
"""Novel dialogue roles (小说对白分角色标注): before you voice a novel or a script with several characters, split the text into narration
lines and quoted dialogue lines and name the speaker of each quoted line. The speaker is taken from the narration right before or after
the quote ("老王低声说", "小林问") and only names on your cast list are accepted. When two speakers alternate
in one scene and a line has no tag, the line is marked as inferred. Lines whose speaker cannot be told are kept as "未识别" and listed
in review.csv for you to fill in. Text work only: no audio is heard, no network, nothing is generated, the novel text is never changed.

  python3 scripts/voice_roles.py selftest
  python3 scripts/voice_roles.py demo -o DIR                        # sample novel + cast list; no key, no network
  python3 scripts/voice_roles.py scan NOVEL.txt -o OUT --cast cast.txt
  python3 scripts/voice_roles.py verify NOVEL.txt -o OUT --cast cast.txt            # the lines, put back together, must equal the novel

cast.txt (required): one character per line, "角色名" or "角色名 = 别名1,别名2". Outputs: roles.txt (角色：台词, in reading order), lines.csv,
cast_count.csv, review.csv, report.md. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"
NARR = "旁白"
UNK = "未识别"
QUOTE = re.compile(r"“([^”]*)”|「([^」]*)」|\"([^\"]*)\"")
VERBS = "说道问答喊叫笑叹嚷吼嘀咕低语回应追问补充插话"
TAG = re.compile(r"([\u4e00-\u9fff]{1,4}?)(?:[\u4e00-\u9fff]{0,3})[" + VERBS + r"]")
STOP = set("他她它我你们的了着地得又也还就都才却便这那有没不")


class Err(Exception):
    pass


def read_cast(path):
    if not path:
        return {}
    if not os.path.isfile(path):
        raise Err("找不到角色表：%s" % path)
    cast = {}
    for ln in open(path, encoding="utf-8-sig").read().replace("\r\n", "\n").split("\n"):
        ln = ln.strip()
        if not ln or ln.startswith("#"):
            continue
        name, _, al = ln.partition("=")
        name = name.strip()
        if not name:
            continue
        for k in [name] + [x.strip() for x in re.split(r"[,，、]", al) if x.strip()]:
            cast[k] = name
    return cast


def find_cast(seg, cast, last=False):
    """Return the canonical name of the cast member mentioned in seg (first, or last when last=True)."""
    hits = []
    for k, v in cast.items():
        for m in re.finditer(re.escape(k), seg):
            hits.append((m.start(), len(k), v))
    if not hits:
        return None
    hits.sort(key=lambda h: (h[0], -h[1]))
    return (hits[-1] if last else hits[0])[2]


def find_tag(seg, cast, after):
    """Speaker named in the narration piece next to a quote. after=True: piece follows the quote."""
    seg = seg.strip()
    if not seg:
        return None
    if cast:
        # only a piece that carries a speech verb names a speaker
        if not re.search("[" + VERBS + "]", seg):
            return None
        return find_cast(seg[:14] if after else seg[-14:], cast, last=not after)
    window = seg[:16] if after else seg[-16:]
    m = TAG.search(window)
    if not m:
        return None
    name = m.group(1)
    if name[0] in STOP or name in STOP:
        return None
    return name


def split_text(text):
    """Return segments in order: (kind, text, para) with kind in {'narr','quote'} and the paragraph number."""
    segs = []
    paras = text.replace("\r\n", "\n").split("\n")
    pn = 0
    for ptext in paras:
        if not ptext.strip():
            continue
        pn += 1
        pos = 0
        for m in QUOTE.finditer(ptext):
            if m.start() > pos and ptext[pos:m.start()].strip():
                segs.append(["narr", ptext[pos:m.start()].strip(), pn])
            q = next(g for g in m.groups() if g is not None)
            if q.strip():
                segs.append(["quote", q.strip(), pn])
            pos = m.end()
        if pos < len(ptext) and ptext[pos:].strip():
            segs.append(["narr", ptext[pos:].strip(), pn])
    return segs


def analyse(a):
    if not os.path.isfile(a.novel):
        raise Err("找不到文件：%s" % a.novel)
    text = open(a.novel, encoding="utf-8-sig").read()
    cast = read_cast(a.cast)
    if not cast:
        raise Err("需要用 --cast 给出角色表（每行一个角色名），脚本只认表里的名字，避免把别的词当成角色")
    segs = split_text(text)
    if not any(s[0] == "quote" for s in segs):
        raise Err("没有找到引号里的对白（支持 “” 「」 和半角双引号）")
    rows = []
    for i, (kind, t, pn) in enumerate(segs):
        row = dict(idx=i, kind=kind, text=t, para=pn, role=NARR if kind == "narr" else UNK, how="旁白" if kind == "narr" else "")
        rows.append(row)
    # pass 1: tags in the narration beside the quote (same paragraph only)
    for i, r in enumerate(rows):
        if r["kind"] != "quote":
            continue
        who = None
        if i > 0 and rows[i - 1]["kind"] == "narr" and rows[i - 1]["para"] == r["para"]:
            who = find_tag(rows[i - 1]["text"], cast, after=False)
        if not who and i + 1 < len(rows) and rows[i + 1]["kind"] == "narr" and rows[i + 1]["para"] == r["para"]:
            who = find_tag(rows[i + 1]["text"], cast, after=True)
        if who:
            r["role"], r["how"] = who, "明确"
    # pass 2: alternation inside a run of quotes that have no narration between them
    quotes = [r for r in rows if r["kind"] == "quote"]
    for j, r in enumerate(quotes):
        if r["role"] != UNK or j < 2:
            continue
        p1, p2 = quotes[j - 1], quotes[j - 2]
        if p1["role"] not in (UNK, NARR) and p2["role"] not in (UNK, NARR) and p1["role"] != p2["role"] and r["para"] - p1["para"] <= 1:
            r["role"], r["how"] = p2["role"], "推断"
    # pass 3: a line right after a question or call may be answered by the other speaker of the last two; leave as 未识别
    for r in rows:
        if r["kind"] == "quote" and r["role"] == UNK:
            r["how"] = "未识别"
    if cast:
        for r in rows:
            if r["kind"] == "quote" and r["role"] not in (UNK, NARR) and r["role"] not in set(cast.values()):
                r["how"] = "不在角色表"
    return text, rows, cast


def write_all(a, text, rows, cast):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "roles.txt"), "w", encoding="utf-8", newline="\n") as f:
        for r in rows:
            f.write("%s：%s\n" % (r["role"], r["text"]))
    with open(os.path.join(a.output, "lines.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["no", "paragraph", "kind", "role", "how", "chars", "text"])
        for k, r in enumerate(rows, 1):
            w.writerow([k, r["para"], r["kind"], r["role"], r["how"], len(re.findall(r"\S", r["text"])), r["text"]])
    count = {}
    for r in rows:
        c = count.setdefault(r["role"], [0, 0])
        c[0] += 1
        c[1] += len(re.findall(r"\S", r["text"]))
    with open(os.path.join(a.output, "cast_count.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["role", "lines", "chars"])
        for k, v in sorted(count.items(), key=lambda kv: -kv[1][1]):
            w.writerow([k, v[0], v[1]])
    review = [r for r in rows if r["kind"] == "quote" and r["how"] in ("推断", "未识别", "不在角色表")]
    with open(os.path.join(a.output, "review.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["no", "paragraph", "current_role", "how", "text"])
        for r in review:
            w.writerow([r["idx"] + 1, r["para"], r["role"], r["how"], r["text"]])
    nq = sum(1 for r in rows if r["kind"] == "quote")
    st = {h: sum(1 for r in rows if r["kind"] == "quote" and r["how"] == h) for h in ("明确", "推断", "未识别", "不在角色表")}
    md = ["# 对白分角色报告", "",
          "共 %d 段：旁白 %d 段，对白 %d 句（明确 %d、推断 %d、未识别 %d、不在角色表 %d）。" % (len(rows), len(rows) - nq, nq, st["明确"], st["推断"], st["未识别"], st["不在角色表"]), "",
          "| 角色 | 行数 | 字数 |", "|---|---|---|"]
    for k, v in sorted(count.items(), key=lambda kv: -kv[1][1]):
        md.append("| %s | %d | %d |" % (k, v[0], v[1]))
    md += ["", "## 需要你确认（%d 句）" % len(review), ""]
    md += ["- 第 %d 段｜%s｜%s｜%s" % (r["idx"] + 1, r["how"], r["role"], r["text"][:30]) for r in review] or ["- 没有需要确认的对白"]
    md += ["", "角色来自旁白里的“某某说”，规则很简单，推断和未识别的句子请对照原文确认后再配音。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    return st, nq


def cmd_scan(a):
    text, rows, cast = analyse(a)
    st, nq = write_all(a, text, rows, cast)
    print("共 %d 段：旁白 %d 段，对白 %d 句" % (len(rows), len(rows) - nq, nq))
    print("  明确 %d 句、推断 %d 句、未识别 %d 句、不在角色表 %d 句" % (st["明确"], st["推断"], st["未识别"], st["不在角色表"]))
    names = sorted({r["role"] for r in rows if r["kind"] == "quote" and r["role"] != UNK})
    print("  识别到的角色：%s" % ("、".join(names) or "无"))
    print("角色：台词 见 %s/roles.txt；待确认见 %s/review.csv" % (a.output, a.output))
    return 0


def norm(s):
    return re.sub(r"\s+", "", QUOTE.sub(lambda m: next(g for g in m.groups() if g is not None), s))


def cmd_verify(a):
    text, rows, cast = analyse(a)
    p = os.path.join(a.output, "lines.csv")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 scan" % p)
    got = list(csv.DictReader(open(p, encoding="utf-8")))
    if len(got) != len(rows) or any(g["text"] != r["text"] or g["role"] != r["role"] for g, r in zip(got, rows)):
        print("不一致：lines.csv 与小说重新标注的结果不同，请重新运行 scan")
        return 1
    joined = re.sub(r"\s+", "", "".join(g["text"] for g in got))
    if joined != norm(text):
        print("不一致：各行拼回去与原文不同（可能丢字或多字）")
        return 1
    print("核对通过：%d 行拼回去与小说一致，一字未改" % len(got))
    return 0


DEMO = """傍晚的渡口很安静，老王把船绳绕在木桩上。
“今天还有人过河吗？”小林远远地问。
老王抬头看了看天，说：“风大了，最后一趟。”
“那我先上船。”
“慢点，别踩湿的板子。”
小林笑着跳上船头，“我给你带了热包子。”
老王没有接话，只是把桨递了过去。
“谁在那儿？”岸上有人喊。
"""
DEMO_CAST = """# 每行一个角色，可用 = 写别名
老王 = 王师傅
小林
"""


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "novel.txt"), "w", encoding="utf-8", newline="\n").write(DEMO)
    open(os.path.join(a.output, "cast.txt"), "w", encoding="utf-8", newline="\n").write(DEMO_CAST)
    print("已写出示例：%s/novel.txt（虚构的渡口小段）、cast.txt（角色表）" % a.output)
    return 0


def selftest_args(n, o, c=None):
    return argparse.Namespace(novel=n, output=o, cast=c)


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    text, rows, cast = analyse(selftest_args(d + "/novel.txt", d + "/o", d + "/cast.txt"))
    q = [(r["role"], r["how"]) for r in rows if r["kind"] == "quote"]
    assert q[0] == ("小林", "明确"), q
    assert q[1] == ("老王", "明确"), q
    assert q[2] == ("小林", "推断"), q
    assert q[3] == ("老王", "推断"), q
    assert q[4] == ("小林", "明确") and q[5][0] == UNK, q
    write_all(selftest_args(d + "/novel.txt", d + "/o", d + "/cast.txt"), text, rows, cast)
    assert cmd_verify(selftest_args(d + "/novel.txt", d + "/o", d + "/cast.txt")) == 0
    try:
        analyse(selftest_args(d + "/novel.txt", d + "/o2"))
        assert False
    except Err:
        pass
    assert len(split_text("她说：“好。”\n")) == 2
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_roles.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="roles_demo"); x.set_defaults(fn=cmd_demo)
    for nm, fn in (("scan", cmd_scan), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("novel"); x.add_argument("-o", "--output", default="roles_out")
        x.add_argument("--cast", default=None, help="角色表文件"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
