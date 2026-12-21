#!/usr/bin/env python3
"""Spoken-style checker (口播稿口语化检查): before generating voiceover, scan a script (one line per sentence, optionally
"角色：台词") for wording that reads fine on paper but sounds stiff aloud: very long sentences, written-style connectives
(因此/然而/此外...), stacked 的 chains, semicolons and bracketed asides. It lists each hit with a plain-speech suggestion.
Local and rule based: nothing is rewritten, nothing is generated, no network, no audio. The script text is never changed.

  python3 scripts/voice_colloq.py selftest
  python3 scripts/voice_colloq.py demo -o DIR                       # sample script; no key, no network
  python3 scripts/voice_colloq.py check SCRIPT.txt -o OUT [--max-chars 40]
  python3 scripts/voice_colloq.py verify SCRIPT.txt -o OUT [--max-chars 40]   # review.csv matches the script and a fresh scan

Outputs: review.csv (one row per hit), report.md (counts and worst lines), suggestions.txt (hit -> plainer wording, for you to apply by hand).
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"
WRITTEN = [("与此同时", "同时"), ("综上所述", "总的来说"), ("之所以", "为什么会"), ("不仅如此", "而且"), ("因此", "所以"), ("然而", "可是"),
           ("此外", "另外"), ("并且", "而且"), ("鉴于", "考虑到"), ("旨在", "想要"), ("以便", "好让"), ("从而", "这样就"), ("予以", "给"),
           ("进行", "做"), ("如下", "下面这些"), ("该", "这个"), ("其", "它的")]
SPLIT = re.compile(r"^\s*([^：:\s]{1,12})[：:]\s*(.+)$")
SKIP = re.compile(r"[\s，,、；;：:。.！!？?…—\-“”\"'‘’（）()《》【】]")
BRACKET = re.compile(r"[（(][^）)]{1,40}[）)]")
CLAUSE = re.compile(r"[，,；;。.！!？?]")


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
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = SPLIT.match(line)
        rows.append((m.group(1), m.group(2).strip()) if m else ("", line))
    return rows


def scan(rows, max_chars):
    hits = []
    for i, (who, body) in enumerate(rows, 1):
        n = len(SKIP.sub("", body))
        if n > max_chars:
            hits.append((i, "long_sentence", "%d 字" % n, "拆成两三句短句，每句一个意思"))
        seen = set()
        for w, alt in WRITTEN:
            if w in body and not any(w in s for s in seen):
                if w in ("该", "其") and not re.search(r"(?<![\u4e00-\u9fff])" + w + r"|" + w + r"(?=[\u4e00-\u9fff])", body):
                    continue
                seen.add(w)
                hits.append((i, "written_word", w, "口语可说：" + alt))
        for part in CLAUSE.split(body):
            if part.count("的") >= 3:
                hits.append((i, "de_chain", part[:20], "一个短句里“的”出现 %d 次，拆开或改成动词说法" % part.count("的")))
                break
        if "；" in body or ";" in body:
            hits.append((i, "semicolon", "；", "口播里分号听不出来，改成句号另起一句"))
        for b in BRACKET.findall(body):
            hits.append((i, "bracket", b, "括号里的话朗读时会被念出来，要么删掉要么并进句子"))
    return hits


def write_all(a, rows, hits):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "review.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["line", "speaker", "kind", "hit", "suggestion", "text"])
        for i, kind, hit, sug in hits:
            w.writerow([i, safe(rows[i - 1][0]), kind, safe(hit), sug, safe(rows[i - 1][1])])
    with open(os.path.join(a.output, "suggestions.txt"), "w", encoding="utf-8", newline="\n") as f:
        for i, kind, hit, sug in hits:
            f.write("第%d行 [%s] %s：%s\n" % (i, kind, hit, sug))
    cnt = {}
    for h in hits:
        cnt[h[1]] = cnt.get(h[1], 0) + 1
    per = {}
    for h in hits:
        per[h[0]] = per.get(h[0], 0) + 1
    worst = sorted(per.items(), key=lambda kv: (-kv[1], kv[0]))[:3]
    md = ["# 口播稿口语化检查报告", "", "共 %d 行，发现 %d 处书面腔：" % (len(rows), len(hits)), ""]
    names = {"long_sentence": "过长的句子", "written_word": "书面连接词", "de_chain": "“的”字串", "semicolon": "分号", "bracket": "括号旁白"}
    md += ["- %s：%d 处" % (names[k], cnt[k]) for k in names if k in cnt] or ["- 没有发现需要改的地方"]
    md += ["", "问题最多的行：", ""]
    md += ["- 第 %d 行（%d 处）：%s" % (i, c, md_safe(rows[i - 1][1][:30])) for i, c in worst] or ["- 无"]
    md += ["", "这是按规则查出的提示，不是实测，也没有改动你的台词。是否修改由你决定，改完再检查一次。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def load(a):
    if not os.path.isfile(a.script):
        raise Err("找不到文件：%s" % a.script)
    rows = parse(open(a.script, encoding="utf-8-sig").read())
    if not rows:
        raise Err("台词本里没有可用的行（空行和 # 开头的行会被跳过）")
    if a.max_chars < 5:
        raise Err("--max-chars 至少为 5")
    return rows


def cmd_check(a):
    rows = load(a)
    hits = scan(rows, a.max_chars)
    write_all(a, rows, hits)
    print("共 %d 行，发现 %d 处书面腔，涉及 %d 行" % (len(rows), len(hits), len({h[0] for h in hits})))
    print("明细见 %s/review.csv；建议见 %s/suggestions.txt" % (a.output, a.output))
    return 0


def cmd_verify(a):
    rows = load(a)
    p = os.path.join(a.output, "review.csv")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 check" % p)
    got = list(csv.DictReader(open(p, encoding="utf-8", newline="")))
    for r in got:
        i = int(r["line"])
        if i < 1 or i > len(rows) or r["text"].lstrip("'") != rows[i - 1][1]:
            print("不一致：review.csv 第 %s 行的文字与台词本不同（台词本可能改过，请重新 check）" % r["line"])
            return 1
    fresh = scan(rows, a.max_chars)
    if len(fresh) != len(got):
        print("不一致：review.csv 有 %d 条，重新检查是 %d 条（参数不同或台词本改过）" % (len(got), len(fresh)))
        return 1
    print("核对通过：%d 条提示都对得上台词本原文，数量与重新检查一致" % len(got))
    return 0


DEMO = """# 虚构的口播稿，用来演示流程
主播：大家好，今天我们来聊一聊，关于如何在短视频平台上做好新手账号的内容并把它变成大家愿意看的内容的方法。
主播：因此，第一步是确定选题；然而，很多人忽略了这一点。
主播：该方法旨在帮助你进行高效的内容规划（以下简称规划法）。
主播：好，先说结论，选题要小。
"""


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8", newline="\n").write(DEMO)
    print("已写出示例：%s/script.txt（虚构的口播稿）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(script=d + "/script.txt", output=d + "/o", max_chars=40)
    rows = load(ns)
    hits = scan(rows, 40)
    kinds = {h[1] for h in hits}
    assert {"long_sentence", "written_word", "de_chain", "semicolon", "bracket"} <= kinds, kinds
    assert not [h for h in hits if h[0] == 4], hits
    write_all(ns, rows, hits)
    assert cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_colloq.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="colloq_demo"); x.set_defaults(fn=cmd_demo)
    for nm, fn in (("check", cmd_check), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("script"); x.add_argument("-o", "--output", default="colloq_out")
        x.add_argument("--max-chars", type=int, default=40, help="单句字数上限"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
