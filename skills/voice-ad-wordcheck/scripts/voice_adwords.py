#!/usr/bin/env python3
"""Ad-wording checker for Chinese voiceover scripts (配音文案违禁词检查): scan a script for absolute claims, cure and efficacy claims,
guarantees, first-person sensory claims and fake endorsements BEFORE it is voiced, mark every hit in place and write a report.

  python3 scripts/voice_adwords.py selftest
  python3 scripts/voice_adwords.py demo -o DIR                       # a short sample script and a sample extra-word file
  python3 scripts/voice_adwords.py list [--words WORDS.csv]           # print the word list that check will use
  python3 scripts/voice_adwords.py check FILE -o OUT [--words WORDS.csv] [--strict]
  python3 scripts/voice_adwords.py verify FILE OUT [--words WORDS.csv]

FILE is a UTF-8 text file, one paragraph or sentence per line. check writes OUT/report.csv (line, category, hit, context, hint),
OUT/report.md (counts per category and a to-do list) and OUT/marked.txt (the script with every hit wrapped in the marks and the
closing mark, nothing else changed). The built-in list is a short set of common example words and patterns, not a legal list: add
your own rows with --words (CSV: category,word,hint; a word starting with re: is a regular expression). A hit means "look at this
sentence", never "this is illegal": whether a claim is allowed depends on the law, the platform rules and your evidence. The script
does not rewrite, does not translate and does not give legal advice. Exit code 0 unless --strict is given and something was found.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
OPEN, CLOSE = "\u27e6", "\u27e7"

HINTS = {
    "绝对化用语": "改成能核实的事实（具体数据、范围、来源），或者删掉比较级和唯一性说法",
    "功效与医疗": "普通商品不写治疗、治愈等医疗词；功效说法要有依据，不确定就删掉",
    "保证与承诺": "去掉保证、包退、稳赚等结果承诺，改写成可以履行的服务说明",
    "第一人称体验": "虚拟主播没有真实体验，改成产品参数、成分、用法等可核对的信息",
    "背书与特供": "没有书面授权和证明就不要提机构、媒体、认证和特供字样",
}
BUILTIN = [
    ("绝对化用语", "re:最(?:佳|好|优|大|强|先进|便宜|时尚|专业|权威|受欢迎|实惠|划算)"),
    ("绝对化用语", "re:第一(?![次天章节步批期])"),
    ("绝对化用语", "唯一"), ("绝对化用语", "顶级"), ("绝对化用语", "顶尖"), ("绝对化用语", "国家级"), ("绝对化用语", "最高级"),
    ("绝对化用语", "首个"), ("绝对化用语", "首选"), ("绝对化用语", "独一无二"), ("绝对化用语", "绝无仅有"), ("绝对化用语", "全网最低"),
    ("绝对化用语", "史上最低"), ("绝对化用语", "最低价"), ("绝对化用语", "万能"), ("绝对化用语", "100%"),
    ("功效与医疗", "治疗"), ("功效与医疗", "治愈"), ("功效与医疗", "根治"), ("功效与医疗", "药到病除"), ("功效与医疗", "疗效"),
    ("功效与医疗", "消炎"), ("功效与医疗", "抗菌"), ("功效与医疗", "速效"), ("功效与医疗", "立竿见影"), ("功效与医疗", "无副作用"),
    ("功效与医疗", "纯天然"), ("功效与医疗", "零添加"), ("功效与医疗", "促进消化"), ("功效与医疗", "祛斑"),
    ("保证与承诺", "保证"), ("保证与承诺", "包退"), ("保证与承诺", "无效退款"), ("保证与承诺", "无效不要钱"), ("保证与承诺", "稳赚"),
    ("保证与承诺", "即买即赚"), ("保证与承诺", "无风险"), ("保证与承诺", "保本"), ("保证与承诺", "包过"), ("保证与承诺", "保过"),
    ("第一人称体验", "re:我(?:自己)?(?:已经|也)?(?:吃|戴|涂|用|闻|喝|穿)(?:了|过|着)"),
    ("背书与特供", "央视推荐"), ("背书与特供", "国家认证"), ("背书与特供", "特供"), ("背书与特供", "专供"), ("背书与特供", "内供"),
]


def read_text(path):
    try:
        raw = open(path, "rb").read()
    except OSError:
        raise K.KitError("找不到文件：%s" % path)
    try:
        return raw.decode("utf-8-sig").replace("\r\n", "\n")
    except UnicodeDecodeError:
        raise K.KitError("%s 不是 UTF-8 文本，请先另存为 UTF-8" % path)


def load_words(extra):
    rows = list(BUILTIN)
    if extra:
        t = read_text(extra)
        for i, r in enumerate(csv.reader(t.split("\n")), 1):
            if not r or not "".join(r).strip() or r[0].lstrip().startswith("#") or r[0].strip() in ("category", "类别"):
                continue
            if len(r) < 2 or not r[1].strip():
                raise K.KitError("%s 第 %d 行格式不对，需要 类别,词（可选第三列提示）" % (extra, i))
            cat, word = r[0].strip(), r[1].strip()
            if word.startswith("re:"):
                try:
                    re.compile(word[3:])
                except re.error as e:
                    raise K.KitError("%s 第 %d 行正则不对：%s" % (extra, i, e))
            rows.append((cat, word, r[2].strip()) if len(r) > 2 and r[2].strip() else (cat, word))
    return rows


def find_hits(line, rows):
    found = []
    for r in rows:
        cat, word = r[0], r[1]
        hint = r[2] if len(r) > 2 else HINTS.get(cat, "请对照法规、平台规则和证据复核这一句")
        pat = re.compile(word[3:]) if word.startswith("re:") else re.compile(re.escape(word))
        for m in pat.finditer(line):
            if m.end() > m.start():
                found.append((m.start(), m.end(), cat, m.group(0), hint))
    found.sort(key=lambda x: (x[0], -(x[1] - x[0])))
    out, end = [], -1
    for h in found:
        if h[0] >= end:
            out.append(h)
            end = h[1]
    return out


def scan(text, rows):
    hits, marked = [], []
    for ln, line in enumerate(text.split("\n"), 1):
        hs = find_hits(line, rows)
        pos, buf = 0, ""
        for s, e, cat, w, hint in hs:
            buf += line[pos:s] + OPEN + line[s:e] + CLOSE
            pos = e
            a, b = max(0, s - 8), min(len(line), e + 8)
            hits.append((ln, cat, w, line[a:b], hint))
        marked.append(buf + line[pos:])
    return hits, "\n".join(marked)


DEMO = """大家好，今天给大家推荐这款风味酸奶，我自己吃了一个月，真的很舒服。
它是全网最低价，行业第一，品质顶级，卖到脱销。
促进消化、纯天然、零添加，宝宝也能放心喝。
买了无效退款，保证三天见效，稳赚不赔。
最近天气转凉，第一次下单的朋友再送一份赠品。
本品为央视推荐的特供产品，库存有限，下单请联系客服。
"""
DEMO_WORDS = """# 类别,词,提示（第三列可省略；词以 re: 开头表示正则）
品牌禁语,脱销,不要写无法核对的销量
品牌禁语,re:宝宝也能,涉及婴幼儿的说法请单独审核
"""


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8").write(DEMO)
    open(os.path.join(a.output, "words.csv"), "w", encoding="utf-8").write(DEMO_WORDS)
    print("已写出示例文稿 %s/script.txt（%d 行）和补充词表 %s/words.csv" % (a.output, DEMO.count("\n"), a.output))
    return 0


def cmd_list(a):
    rows = load_words(a.words)
    cats = []
    for r in rows:
        if r[0] not in cats:
            cats.append(r[0])
    for c in cats:
        ws = [r[1] for r in rows if r[0] == c]
        print("%s（%d 条）：%s" % (c, len(ws), "、".join(ws)))
    print("共 %d 条。这是示例清单，不是法律清单；用 --words 补充你自己的词。" % len(rows))
    return 0


def write_out(out, text, hits, marked):
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "marked.txt"), "w", encoding="utf-8", newline="\n").write(marked)
    with open(os.path.join(out, "report.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["line", "category", "hit", "context", "hint"])
        for h in hits:
            w.writerow(h)
    cnt = {}
    for h in hits:
        cnt[h[1]] = cnt.get(h[1], 0) + 1
    L = ["# 配音文案违禁词检查报告", "", "- 文稿 %d 行，命中 %d 处，涉及 %d 行" % (text.count("\n") + 1, len(hits), len({h[0] for h in hits})),
         "- 命中只表示这句话需要复核，不表示违法；是否可以说取决于法律法规、平台规则和你手里的证据", ""]
    L += ["## 按类别", ""] + ["- %s：%d 处" % (k, v) for k, v in cnt.items()] if cnt else ["## 按类别", "", "- 没有命中"]
    L += ["", "## 待办（逐句复核后手工改稿）", ""]
    for ln, cat, w, ctx, hint in hits:
        L.append("- 第%d行 [%s] %s：%s" % (ln, cat, w, hint))
    open(os.path.join(out, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")


def cmd_check(a):
    text = read_text(a.file)
    if OPEN in text or CLOSE in text:
        raise K.KitError("文稿里已经含有标记符号 %s%s，请先去掉" % (OPEN, CLOSE))
    rows = load_words(a.words)
    hits, marked = scan(text, rows)
    write_out(a.output, text, hits, marked)
    print("文稿 %d 行，词表 %d 条，命中 %d 处（涉及 %d 行）。" % (text.count("\n") + 1, len(rows), len(hits), len({h[0] for h in hits})))
    for ln, cat, w, ctx, hint in hits:
        print("第%d行 [%s] %s  …%s…" % (ln, cat, w, ctx))
    print("已写出 %s/marked.txt、report.csv、report.md；命中只表示需要复核。" % a.output)
    if verify(a.file, a.output, a.words, quiet=True):
        return 1
    return 1 if (a.strict and hits) else 0


def verify(file, out, words, quiet=False):
    text = read_text(file)
    rows = load_words(words)
    hits, marked = scan(text, rows)
    bad = 0
    got = read_text(os.path.join(out, "marked.txt"))
    if got.replace(OPEN, "").replace(CLOSE, "") != text:
        print("核对失败：去掉标记后的 marked.txt 与原文稿不一致"); bad += 1
    if got != marked:
        print("核对失败：marked.txt 与重新扫描的结果不一致（词表或文稿有变动？）"); bad += 1
    with open(os.path.join(out, "report.csv"), encoding="utf-8-sig", newline="") as f:
        n = len(list(csv.reader(f))) - 1
    if n != len(hits) or got.count(OPEN) != len(hits):
        print("核对失败：report.csv 条数 %d、标记数 %d、重新扫描 %d 不一致" % (n, got.count(OPEN), len(hits))); bad += 1
    if not bad and not quiet:
        print("核对通过：原文未被改动，标记 %d 处与 report.csv 一致，重新扫描结果相同。" % len(hits))
    return bad


def cmd_verify(a):
    return 1 if verify(a.file, a.output, a.words) else 0


def cmd_selftest(a):
    rows = load_words(None)
    def hit(s):
        return [h[3] for h in find_hits(s, rows)]
    assert hit("行业第一") == ["第一"] and hit("第一次下单") == [] and hit("最近很忙") == []
    assert hit("全网最低价") == ["全网最低"] and hit("最佳选择") == ["最佳"]
    assert hit("我吃了一个月") == ["我吃了"] and hit("保证三天见效") == ["保证"]
    assert hit("纯天然零添加") == ["纯天然", "零添加"] and hit("今天天气很好") == []
    hs, mk = scan("这是顶级产品，保证有效。", rows)
    assert mk == "这是" + OPEN + "顶级" + CLOSE + "产品，" + OPEN + "保证" + CLOSE + "有效。" and len(hs) == 2
    print("selftest 通过：%d 条用例全部一致" % 11)
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_adwords.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="adwords_demo"); d.set_defaults(fn=cmd_demo)
    l = s.add_parser("list"); l.add_argument("--words"); l.set_defaults(fn=cmd_list)
    c = s.add_parser("check"); c.add_argument("file"); c.add_argument("-o", "--output", default="adwords_out"); c.add_argument("--words"); c.add_argument("--strict", action="store_true"); c.set_defaults(fn=cmd_check)
    v = s.add_parser("verify"); v.add_argument("file"); v.add_argument("output"); v.add_argument("--words"); v.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
