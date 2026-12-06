#!/usr/bin/env python3
"""Pronunciation fix for voiceover scripts (读音校对): find risky words, keep a lexicon, A/B listen, apply.

  python3 scripts/pron_fix.py selftest
  python3 scripts/pron_fix.py scan SCRIPT.txt [--lexicon LEXICON.txt]
  python3 scripts/pron_fix.py draft SCRIPT.txt -o LEXICON.txt
  python3 scripts/pron_fix.py listen SCRIPT.txt --lexicon LEXICON.txt --voice 角色名 -o OUT [--max 20] [--dry-run]
  python3 scripts/pron_fix.py finalize OUT/listen_sheet.csv -o final_lexicon.txt
  python3 scripts/pron_fix.py apply SCRIPT.txt --lexicon LEXICON.txt -o OUT

LEXICON.txt: one entry per line, "原词=替换写法" (the replacement is what the voice should be given, for example
长行咖啡=常行咖啡, 2026年=二零二六年). Lines starting with # or // are comments. scan lists numbers, symbols, letter words and a
small built-in list of polyphonic words; draft writes the number and symbol suggestions as a lexicon to edit. listen voices the
sentence that holds each entry twice (original, then replaced) into one compare WAV (one beep = original, two beeps = replaced) and
writes listen_sheet.csv; finalize keeps the entries you marked in the 采用 column. apply writes spoken.txt (give this to the voice),
original.txt (keep this for captions) and changes.md. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, json, os, re, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = "# 示例：原词=替换写法\n长行咖啡=常行咖啡\n2026年=二零二六年\n"
MARKS = ("1", "是", "x", "X", "✓", "√", "采用", "y", "Y", "yes")
HEAD = ["词", "原句", "替换句", "原句文件", "替换句文件", "采用", "备注"]
# common readings; the context decides, so scan only asks you to listen
POLY = {"重庆": "chóng", "银行": "háng", "行长": "háng", "行业": "háng", "内行": "háng", "发行": "xíng", "排行": "háng",
        "长大": "zhǎng", "成长": "zhǎng", "校长": "zhǎng", "厂长": "zhǎng", "重复": "chóng", "重新": "chóng",
        "朝阳": "zhāo/cháo", "音乐": "yuè", "乐器": "yuè", "还款": "huán", "还债": "huán", "调整": "tiáo", "调查": "diào",
        "爱好": "hào", "好奇": "hào", "数据": "shù", "数量": "shù", "厦门": "xià", "单于": "chán", "曾国藩": "zēng",
        "着急": "zháo", "觉得": "jué", "睡觉": "jiào", "角色": "jué", "倒闭": "dǎo", "差不多": "chà", "出差": "chāi",
        "传记": "zhuàn", "弹幕": "dàn", "为了": "wèi", "难过": "nán", "难民": "nàn", "载入": "zǎi/zài", "处理": "chǔ",
        "分量": "fèn", "称职": "chèn", "模样": "mú", "供应": "gōng", "供养": "gòng", "把握": "bǎ", "血液": "xuè"}
UNITS = {"%": "百分之", "℃": "摄氏度", "¥": "元", "￥": "元", "$": "美元", "km": "千米", "kg": "千克", "cm": "厘米", "mm": "毫米",
         "ml": "毫升", "GB": "吉字节", "MB": "兆字节", "KB": "千字节"}
DIG = "零一二三四五六七八九"


def digits(s):
    return "".join(DIG[int(c)] for c in s if c.isdigit())


def cardinal(n):
    """int -> Chinese reading, 0 <= n < 10**12"""
    if n == 0:
        return "零"
    out, units = "", ["", "万", "亿"]
    parts = []
    while n:
        parts.append(n % 10000)
        n //= 10000
    for i in range(len(parts) - 1, -1, -1):
        p = parts[i]
        if p == 0:
            if out and not out.endswith("零"):
                out += "零"
            continue
        seg, started = "", False
        for j, (u, d) in enumerate(zip("千百十个", (p // 1000, p // 100 % 10, p // 10 % 10, p % 10))):
            if d:
                if started is None:
                    seg += "零"
                started = True
                seg += DIG[d] + ("" if u == "个" else u)
            elif started:
                started = None
        if p < 1000 and out and not out.endswith("零"):
            seg = "零" + seg
        if p // 10 == 1 and not out and seg.startswith("一十"):
            seg = seg[1:]
        out += seg + units[i]
    return out.rstrip("零") if len(out) > 1 else out


def read_number(tok):
    """Suggest a spoken form for a numeric token; returns (suggestion, kind)."""
    t = tok.replace(",", "")
    suf = ""
    if t and t[-1] in "年月日号" and len(t) > 1:
        t, suf = t[:-1], t[-1]
    if suf and suf != "年":
        s2, k2 = read_number(t)
        return (s2 + suf, k2) if s2 else (None, "")
    if re.fullmatch(r"1[3-9]\d{9}", t):
        return digits(t), "手机号"
    if re.fullmatch(r"(19|20)\d{2}", t):
        return digits(t) + suf, "年份"
    if re.fullmatch(r"\d+(\.\d+)?%", t):
        n = t[:-1]
        return "百分之" + (cardinal(int(n)) if "." not in n else cardinal(int(n.split(".")[0])) + "点" + digits(n.split(".")[1])), "百分数"
    if re.fullmatch(r"\d+\.\d+", t):
        a, b = t.split(".")
        return cardinal(int(a)) + "点" + digits(b), "小数"
    if re.fullmatch(r"\d{1,12}", t):
        if len(t) > 1 and t[0] == "0":
            return digits(t), "编号"
        if len(t) >= 6:
            return digits(t), "长数字（按数字读）"
        return cardinal(int(t)), "整数"
    return None, ""


NUM_RE = re.compile(r"(?<![A-Za-z\d])\d[\d,]*(?:\.\d+)?%?[年月日号]?(?![A-Za-z])")
LETTER_RE = re.compile(r"[A-Za-z][A-Za-z0-9\-\.]*[A-Za-z0-9]|[A-Za-z]")
SYM_RE = re.compile(r"[℃¥￥$~/]|(?<=\d)(?:km|kg|cm|mm|ml|GB|MB|KB)\b")


def read_script(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到文稿：%s" % path)
    return open(path, encoding="utf-8-sig").read().replace("\r", "")


def parse_lexicon(raw):
    out = []
    for ln in raw.replace("\r", "").split("\n"):
        s = ln.strip()
        if not s or s.startswith("#") or s.startswith("//"):
            continue
        if "=" not in s:
            raise K.KitError("词表这一行没有“原词=替换写法”的格式：%s" % s[:24])
        a, b = [x.strip() for x in s.split("=", 1)]
        if not a or not b:
            raise K.KitError("词表里有空的原词或替换写法：%s" % s[:24])
        if any(e["src"] == a for e in out):
            raise K.KitError("词表里原词重复：%s" % a)
        out.append({"src": a, "dst": b})
    return out


def read_lexicon(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到词表：%s（示例在 examples/lexicon.txt）" % path)
    return parse_lexicon(open(path, encoding="utf-8-sig").read())


def find_items(text):
    """-> list of dict(line, hit, kind, hint)"""
    items = []
    for ln, line in enumerate(text.split("\n"), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        for m in NUM_RE.finditer(line):
            sug, kind = read_number(m.group())
            if sug:
                items.append(dict(line=ln, hit=m.group(), kind=kind, hint=sug))
        for m in LETTER_RE.finditer(line):
            items.append(dict(line=ln, hit=m.group(), kind="字母词", hint="写成汉字读法或字母逐个写开，听过再定"))
        for m in SYM_RE.finditer(line):
            h = m.group()
            items.append(dict(line=ln, hit=h, kind="符号单位", hint=UNITS.get(h, "写成汉字读法")))
        for w, r in POLY.items():
            if w in line:
                items.append(dict(line=ln, hit=w, kind="多音字词", hint="常见读音 %s，上下文不同读音会变，请试听" % r))
    seen, out = set(), []
    for it in items:
        k = (it["line"], it["hit"], it["kind"])
        if k not in seen:
            seen.add(k)
            out.append(it)
    return out


def cmd_scan(a):
    text = read_script(a.script)
    lex = read_lexicon(a.lexicon) if a.lexicon else []
    covered = {e["src"] for e in lex}
    items = find_items(text)
    lines = text.split("\n")
    open_items = [i for i in items if not any(c in lines[i["line"] - 1] and i["hit"] in c for c in covered)]
    print("%d 行文稿，发现 %d 处易读错的地方（词表已覆盖 %d 处）" % (len([l for l in text.split("\n") if l.strip()]), len(items), len(items) - len(open_items)))
    kinds = {}
    for i in items:
        kinds[i["kind"]] = kinds.get(i["kind"], 0) + 1
    print("分类：" + "，".join("%s %d" % (k, v) for k, v in sorted(kinds.items())))
    for i in open_items:
        print("  第%d行 %s [%s] → %s" % (i["line"], i["hit"], i["kind"], i["hint"]))
    if not open_items:
        print("没有未处理的项。")
    if a.lexicon is None and open_items:
        print("下一步：python3 scripts/pron_fix.py draft 文稿 -o lexicon.txt 生成词表草稿，再改成你要的写法。")
    return 0


def cmd_draft(a):
    text = read_script(a.script)
    items = find_items(text)
    seen, lines = set(), ["# 读音词表草稿：原词=替换写法。等号右边是建议，请按听感修改；删掉不需要的行。"]
    todo = ["# 以下词需要你自己写替换写法（字母词、多音字词）："]
    for i in items:
        if i["hit"] in seen:
            continue
        seen.add(i["hit"])
        if i["kind"] in ("字母词", "多音字词"):
            todo.append("# %s=" % i["hit"])
        elif i["kind"] == "符号单位":
            todo.append("# %s=%s" % (i["hit"], i["hint"]))
        else:
            lines.append("%s=%s" % (i["hit"], i["hint"]))
    os.makedirs(os.path.dirname(os.path.abspath(a.output)), exist_ok=True)
    open(a.output, "w", encoding="utf-8").write("\n".join(lines + todo) + "\n")
    print("词表草稿 → %s（%d 条可直接用，%d 条待你填写）" % (a.output, len(lines) - 1, len(todo) - 1))
    return 0


def replace_all(text, lex):
    """longest original first; returns (new_text, counts)"""
    counts = {}
    entries = sorted(lex, key=lambda e: -len(e["src"]))
    def part(w):
        return ("(?<!\\d)" if w[0].isdigit() else "") + re.escape(w) + ("(?!\\d)" if w[-1].isdigit() else "")
    pat = re.compile("|".join(part(e["src"]) for e in entries)) if entries else None
    if not pat:
        return text, counts
    dst = {e["src"]: e["dst"] for e in entries}

    def sub(m):
        counts[m.group()] = counts.get(m.group(), 0) + 1
        return dst[m.group()]
    return pat.sub(sub, text), counts


def cmd_apply(a):
    text = read_script(a.script)
    lex = read_lexicon(a.lexicon)
    new, counts = replace_all(text, lex)
    os.makedirs(a.output, exist_ok=True)
    open(a.output + "/spoken.txt", "w", encoding="utf-8").write(new)
    open(a.output + "/original.txt", "w", encoding="utf-8").write(text)
    md = ["# 替换记录", "", "| 原词 | 替换写法 | 次数 |", "|---|---|---|"]
    for e in lex:
        md.append("| %s | %s | %d |" % (e["src"], e["dst"], counts.get(e["src"], 0)))
    unused = [e["src"] for e in lex if not counts.get(e["src"])]
    if unused:
        md += ["", "文稿里没有出现的词条：" + "、".join(unused)]
    open(a.output + "/changes.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("共替换 %d 处（%d 个词条）→ %s/spoken.txt（给配音用）、original.txt（字幕文案用）、changes.md" % (sum(counts.values()), len(counts), a.output))
    for s in unused:
        print("  提示：词条“%s”在文稿里没有出现" % s)
    return 0


def sentence_with(text, term):
    for s in K.sentences(text):
        if term in s:
            return s
    return None


def safe(s):
    return re.sub(r"[^\w\u4e00-\u9fff-]+", "_", s).strip("_")[:12] or "x"


def cmd_listen(a):
    K.check_speed(a.speed)
    text = read_script(a.script)
    lex = read_lexicon(a.lexicon)
    K.require_key(a.dry_run)
    vargs = [] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    jobs = []
    for e in lex:
        s = sentence_with(text, e["src"])
        if s:
            jobs.append((e, s, s.replace(e["src"], e["dst"])))
    if not jobs:
        raise K.KitError("词表里的词在文稿里都没有出现，没有可试听的句子")
    jobs = jobs[: a.max]
    os.makedirs(a.output + "/clips", exist_ok=True)
    os.makedirs(a.output + "/compare", exist_ok=True)
    rows, parts = [], []
    for i, (e, s0, s1) in enumerate(jobs, 1):
        v = ["--dry-run"] if a.dry_run else vargs
        w0 = K.normalize(K.generate(s0, v, a.output + "/cache", a.dry_run, model=a.model, speed=a.speed, label="原句 %s" % e["src"]), -3.0)
        w1 = K.normalize(K.generate(s1, v, a.output + "/cache", a.dry_run, model=a.model, speed=a.speed, label="替换句 %s" % e["src"]), -3.0)
        f0 = "clips/L%02d_%s_原.wav" % (i, safe(e["src"]))
        f1 = "clips/L%02d_%s_替.wav" % (i, safe(e["src"]))
        K.write_wav(a.output + "/" + f0, w0)
        K.write_wav(a.output + "/" + f1, w1)
        b1 = K.tone(880, 0.12, level=0.3) + K.silence(0.35)
        b2 = K.tone(880, 0.12, level=0.3) + K.silence(0.1) + K.tone(880, 0.12, level=0.3) + K.silence(0.35)
        parts += [b1, w0, K.silence(0.6), b2, w1, K.silence(1.2)]
        rows.append([e["src"], s0, s1, f0, f1, "", ""])
    track = K.silence(0)
    for p in parts:
        track = track + p
    K.write_wav(a.output + "/compare/compare_all.wav", track)
    with open(a.output + "/listen_sheet.csv", "w", encoding="utf-8-sig", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(HEAD)
        cw.writerows(rows)
    json.dump({"version": VERSION, "dry_run": bool(a.dry_run), "count": len(rows)},
              open(a.output + "/listen.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d 个词条各试听两遍（原句、替换句）→ %s/compare/compare_all.wav、clips/、listen_sheet.csv%s"
          % (len(rows), a.output, "  [dry-run：占位音频，未调用接口]" if a.dry_run else ""))
    if len(lex) > len(jobs):
        print("  注意：只试听了前 %d 个有出现的词条，其余请加大 --max 或分批" % len(jobs))
    return 0


def cmd_finalize(a):
    if not os.path.isfile(a.sheet):
        raise K.KitError("找不到试听表：%s（先运行 listen）" % a.sheet)
    with open(a.sheet, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or "词" not in rows[0] or "替换句" not in rows[0]:
        raise K.KitError("试听表格式不对，需要 listen 生成的 listen_sheet.csv")
    lines = []
    for r in rows:
        if (r.get("采用") or "").strip() in MARKS:
            src = r["词"]
            s0, s1 = r["原句"], r["替换句"]
            i = s0.find(src)
            j = len(s1) - (len(s0) - i - len(src))
            lines.append("%s=%s" % (src, s1[i:j]))
    os.makedirs(os.path.dirname(os.path.abspath(a.output)), exist_ok=True)
    open(a.output, "w", encoding="utf-8").write("\n".join(lines) + ("\n" if lines else ""))
    print("采用 %d 条，放弃 %d 条 → %s" % (len(lines), len(rows) - len(lines), a.output))
    for l in lines:
        print("  " + l)
    return 0


def cmd_selftest(a):
    assert cardinal(2026) == "二千零二十六", cardinal(2026)
    assert cardinal(15) == "十五" and cardinal(105) == "一百零五" and cardinal(10000) == "一万", (cardinal(15), cardinal(105), cardinal(10000))
    assert cardinal(1200) == "一千二百" and cardinal(30500) == "三万零五百", (cardinal(1200), cardinal(30500))
    assert read_number("2026年")[0] == "二零二六年" and read_number("13812345678")[1] == "手机号"
    assert read_number("3.5")[0] == "三点五" and read_number("30%")[0] == "百分之三十"
    lex = parse_lexicon(SAMPLE)
    assert lex[0] == {"src": "长行咖啡", "dst": "常行咖啡"}
    new, c = replace_all("长行咖啡成立于2026年。", lex)
    assert new == "常行咖啡成立于二零二六年。" and c["长行咖啡"] == 1
    new, _ = replace_all("长行咖啡长行", [{"src": "长行", "dst": "A"}, {"src": "长行咖啡", "dst": "B"}])
    assert new == "BA", new
    for bad in ("没有等号", "=空原词"):
        try:
            parse_lexicon(bad)
            assert False
        except K.KitError:
            pass
    assert any(i["kind"] == "多音字词" for i in find_items("他在银行工作。"))
    d = tempfile.mkdtemp()
    open(d + "/s.txt", "w", encoding="utf-8").write("长行咖啡成立于2026年。\n")
    open(d + "/l.txt", "w", encoding="utf-8").write(SAMPLE)
    import contextlib, io
    ns = argparse.Namespace(script=d + "/s.txt", lexicon=d + "/l.txt", voice=None, actor_id=None, output=d + "/o", model=None,
                            speed=None, max=20, dry_run=True)
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_listen(ns)
    rows = list(csv.DictReader(open(d + "/o/listen_sheet.csv", encoding="utf-8-sig")))
    assert len(rows) == 2 and rows[0]["替换句"] == "常行咖啡成立于2026年。"
    rows[0]["采用"] = "1"
    with open(d + "/o/listen_sheet.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=HEAD)
        w.writeheader()
        w.writerows(rows)
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_finalize(argparse.Namespace(sheet=d + "/o/listen_sheet.csv", output=d + "/f.txt"))
    assert open(d + "/f.txt", encoding="utf-8").read().strip() == "长行咖啡=常行咖啡"
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="pron_fix.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    c = s.add_parser("scan"); c.add_argument("script"); c.add_argument("--lexicon"); c.set_defaults(fn=cmd_scan)
    d = s.add_parser("draft"); d.add_argument("script"); d.add_argument("-o", "--output", default="lexicon.txt"); d.set_defaults(fn=cmd_draft)
    l = s.add_parser("listen"); l.add_argument("script"); l.add_argument("--lexicon", required=True)
    l.add_argument("--voice"); l.add_argument("--actor-id"); l.add_argument("-o", "--output", default="pron_out")
    l.add_argument("--max", type=int, default=20); l.add_argument("--model", choices=("expressive", "standard"))
    l.add_argument("--speed", type=float); l.add_argument("--dry-run", action="store_true"); l.set_defaults(fn=cmd_listen)
    f = s.add_parser("finalize"); f.add_argument("sheet"); f.add_argument("-o", "--output", default="final_lexicon.txt"); f.set_defaults(fn=cmd_finalize)
    ap = s.add_parser("apply"); ap.add_argument("script"); ap.add_argument("--lexicon", required=True)
    ap.add_argument("-o", "--output", default="pron_out"); ap.set_defaults(fn=cmd_apply)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
