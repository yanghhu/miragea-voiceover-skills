#!/usr/bin/env python3
"""Article to audio (文章转语音 / 公众号文章转音频): a Markdown or plain-text article becomes one audio per section
plus a full audio, subtitles, chapter list and the exact text that was read aloud.

Before voicing, the text is cleaned (links, images, code blocks, HTML tags, emoji) and normalised for speech:
percent, decimals, dates, clock times, phone numbers, ranges and common units are written out the way they are read,
and your own pronunciation table (词=读法, one per line) fixes names and polyphonic words. Nothing is translated or rewritten.

  python3 scripts/article_audio.py selftest
  python3 scripts/article_audio.py preview ARTICLE.md [--lexicon 读音表.txt]       # show the text that will be read
  python3 scripts/article_audio.py check ARTICLE.md [--lexicon 读音表.txt] [--speed 1.0]
  python3 scripts/article_audio.py build ARTICLE.md -o OUT --voice 角色名称 [--lexicon 读音表.txt]
        [--no-title] [--intro 开场白] [--outro 结束语] [--ai-label] [--only 1,3] [--speed 1.0] [--no-normalize] [--dry-run]

Article file (UTF-8): a line starting with `#` opens a section (its title is read aloud unless --no-title); text before the
first heading becomes section 1. Blank lines separate paragraphs. Pronunciation table: `词=读法`, lines starting with # are comments.
Outputs: OUT/sections/01_<title>.wav, OUT/article.wav, OUT/article.srt, OUT/chapters.txt, OUT/spoken_text.txt, OUT/items.csv, cache/.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
D = "零一二三四五六七八九"
HEAD_RE = re.compile(r"^\s{0,3}#{1,6}\s*(.+?)\s*#*\s*$")

UNITS = [("km/h", "千米每小时"), ("kg", "千克"), ("km", "千米"), ("cm", "厘米"), ("mm", "毫米"), ("ml", "毫升"), ("mL", "毫升"),
         ("GB", "吉字节"), ("MB", "兆字节"), ("KB", "千字节"), ("℃", "摄氏度"), ("°C", "摄氏度"), ("元/月", "元每月")]


# ------------------------------------------------------------------ cleaning

def clean_markup(raw):
    t = raw.replace("\r", "")
    t = re.sub(r"```.*?```", "\n", t, flags=re.S)
    t = re.sub(r"<!--.*?-->", "", t, flags=re.S)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t)
    t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)
    t = re.sub(r"https?://\S+", "", t)
    t = re.sub(r"<[^>\n]+>", "", t)
    t = re.sub(r"`([^`]*)`", r"\1", t)
    t = re.sub(r"(\*\*|__|\*|~~)", "", t)
    t = re.sub(r"[\U0001F000-\U0001FAFF\u2600-\u27BF\uFE0F\u200d]", "", t)
    lines = []
    for ln in t.split("\n"):
        s = ln.rstrip()
        if re.match(r"^\s*\|?[\s:\-|]+\|?\s*$", s) and "|" in s:
            continue  # table separator row
        if s.lstrip().startswith("|"):
            s = "，".join(c.strip() for c in s.strip().strip("|").split("|") if c.strip()) + "。"
        s = re.sub(r"^\s*>\s?", "", s)
        s = re.sub(r"^(\s*)([-*+]|\d+[.、)])\s+", r"\1", s) if not HEAD_RE.match(s) else s
        s = re.sub(r"^\s*(-{3,}|\*{3,}|_{3,})\s*$", "", s)
        lines.append(s)
    return "\n".join(lines)


def parse(path, title_default="正文"):
    text = clean_markup(open(path, encoding="utf-8-sig").read())
    secs, cur = [], None
    for ln in text.split("\n"):
        m = HEAD_RE.match(ln)
        if m:
            cur = {"no": len(secs) + 1, "title": m.group(1).strip(), "paras": [[]]}
            secs.append(cur)
            continue
        if cur is None:
            if not ln.strip():
                continue
            cur = {"no": 1, "title": title_default, "paras": [[]]}
            secs.append(cur)
        if not ln.strip():
            if cur["paras"][-1]:
                cur["paras"].append([])
            continue
        cur["paras"][-1].append(ln.strip())
    out = []
    for s in secs:
        paras = [K.sentences("".join(x if re.search(r"[。！？!?；;，,：:、…）)」”]$", x) else x + "。" for x in p[:-1]) + (p[-1] if p else "")) for p in s["paras"] if p]
        paras = [p for p in paras if p]
        if paras:
            s["paras"] = paras
            out.append(s)
    for i, s in enumerate(out, 1):
        s["no"] = i
    if not out:
        raise K.KitError("没有可朗读的正文：请检查文章文件是否为空，或内容是否全是图片和链接")
    return out


# ------------------------------------------------------------------ speech normalisation

def cn_int(n):
    n = int(n)
    if n == 0:
        return "零"
    def sec(x):
        s, zero = "", False
        for i, ch in enumerate(str(x).zfill(4)):
            d = int(ch)
            if d == 0:
                zero = True
                continue
            if zero and s:
                s += "零"
            zero = False
            s += D[d] + ["千", "百", "十", ""][i]
        return s
    yi, wan, low = n // 10 ** 8, (n // 10 ** 4) % 10 ** 4, n % 10 ** 4
    parts = ""
    if yi:
        parts += (cn_int(yi) if yi >= 10 ** 4 else sec(yi)) + "亿"
    if wan:
        if parts and wan < 1000:
            parts += "零"
        parts += sec(wan) + "万"
    if low:
        if parts and low < 1000:
            parts += "零"
        parts += sec(low)
    if parts.startswith("一十"):
        parts = parts[1:]
    return parts


def digits(s):
    return "".join(D[int(c)] for c in s if c.isdigit())


def cn_num(s):
    if "." in s:
        a, b = s.split(".", 1)
        return cn_int(a) + "点" + digits(b)
    return cn_int(s) if len(s) <= 12 and not (len(s) > 1 and s[0] == "0") else digits(s)


def load_lexicon(path):
    pairs = []
    if not path:
        return pairs
    for ln in open(path, encoding="utf-8-sig").read().replace("\r", "").split("\n"):
        ln = ln.strip()
        if not ln or ln.startswith("#") or "=" not in ln:
            continue
        a, b = ln.split("=", 1)
        if a.strip():
            pairs.append((a.strip(), b.strip()))
    return sorted(pairs, key=lambda p: -len(p[0]))


def normalize(text, lexicon=(), numbers=True, stats=None):
    """-> text as it will be read aloud. stats (a dict) counts what was changed."""
    st = stats if stats is not None else {}
    def hit(k):
        st[k] = st.get(k, 0) + 1
    for a, b in lexicon:
        if a in text:
            st["读音表"] = st.get("读音表", 0) + text.count(a)
            text = text.replace(a, b)
    if not numbers:
        return text
    t = text
    def sub(pat, fn, key):
        nonlocal t
        def w(m):
            hit(key)
            return fn(m)
        t = re.sub(pat, w, t)
    t = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", t)
    sub(r"(\d{4})-(\d{1,2})-(\d{1,2})", lambda m: digits(m.group(1)) + "年" + cn_int(m.group(2)) + "月" + cn_int(m.group(3)) + "日", "日期")
    sub(r"(?<!\d)(\d{1,2}):(\d{2})(?!\d)", lambda m: cn_int(m.group(1)) + "点" + ("整" if m.group(2) == "00" else ("零" if m.group(2)[0] == "0" else "") + cn_int(m.group(2)) + "分"), "时间")
    sub(r"(?<!\d)(\d{4})年", lambda m: digits(m.group(1)) + "年", "年份")
    sub(r"(\d+(?:\.\d+)?)\s*%", lambda m: "百分之" + cn_num(m.group(1)), "百分比")
    sub(r"(?<!\d)1[3-9]\d{9}(?!\d)", lambda m: digits(m.group(0)), "手机号")
    sub(r"(?<!\d)(\d{1,4})\s*[~～–—]\s*(\d{1,4})(?!\d)", lambda m: cn_num(m.group(1)) + "到" + cn_num(m.group(2)), "范围")
    for u, r in UNITS:
        t = re.sub(r"(?<=\d)\s*" + re.escape(u), lambda m, r=r: (hit("单位") or r), t)
    sub(r"(?<![\d.])\d{8,}(?![\d.])", lambda m: digits(m.group(0)), "长数字")
    sub(r"(?<![\d.])\d+\.\d+(?![\d.])", lambda m: cn_num(m.group(0)), "小数")
    sub(r"(?<![\d.])\d+(?![\d.])", lambda m: cn_num(m.group(0)), "整数")
    return t


# ------------------------------------------------------------------ commands

def load(a):
    secs = parse(a.article)
    lex = load_lexicon(a.lexicon) if a.lexicon else []
    return secs, lex


def section_seconds(s, a, title=True):
    t = (K.estimate_seconds(s["title"]) + a.section_gap / 2) if title else 0.0
    for p in s["paras"]:
        for sent in p:
            t += K.estimate_seconds(sent) / (a.speed or 1.0) + a.sentence_gap
        t += a.para_gap
    return t


def cmd_preview(a):
    secs, lex = load(a)
    st = {}
    for s in secs:
        print("== %02d %s" % (s["no"], s["title"]))
        for p in s["paras"]:
            print("".join(normalize(x, lex, not a.no_normalize, st) for x in p))
            print()
    print("改动统计：" + ("、".join("%s %d 处" % kv for kv in st.items()) if st else "无"))
    return 0


def cmd_check(a):
    secs, lex = load(a)
    st, total = {}, 0.0
    for s in secs:
        sents = sum(len(p) for p in s["paras"])
        chars = sum(len(x) for p in s["paras"] for x in p)
        sec = section_seconds(s, a)
        total += sec
        for p in s["paras"]:
            for x in p:
                normalize(x, lex, not a.no_normalize, st)
        print("%02d  %s  %d 段  %d 句  %d 字  约 %.0f 秒" % (s["no"], s["title"], len(s["paras"]), sents, chars, sec))
    print("共 %d 节，全文约 %.1f 分钟（粗估，以 build 实际结果为准）" % (len(secs), total / 60))
    print("读法改动：" + ("、".join("%s %d 处" % kv for kv in st.items()) if st else "无") + "（用 preview 查看改后的文字）")
    return 0


def fname(s):
    t = re.sub(r"[\\/:*?\"<>|\s]+", "_", s["title"]).strip("_")[:24] or "section"
    return "%02d_%s.wav" % (s["no"], t)


def cmd_build(a):
    K.check_speed(a.speed)
    secs, lex = load(a)
    only = None
    if a.only:
        try:
            only = {int(v) for v in a.only.split(",") if v.strip()}
        except ValueError:
            raise K.KitError("--only 要写成序号，例如 --only 1,3")
        if not only & {s["no"] for s in secs}:
            raise K.KitError("--only 里的序号在文章里都不存在")
    K.require_key(a.dry_run)
    vargs = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    cache = os.path.join(a.output, "cache")
    os.makedirs(os.path.join(a.output, "sections"), exist_ok=True)
    st = {}

    def say(display, s, label="读"):
        spoken = normalize(display, lex, not a.no_normalize, st)
        w = K.generate(spoken, vargs, cache, a.dry_run, model=a.model, speed=a.speed, language=a.language,
                       label="%02d %s" % (s["no"], label))
        return w, spoken

    full, cues, rows, spoken_all, chapters = K.silence(0.5), [], [], [], []
    for s in secs:
        if only and s["no"] not in only:
            continue
        item = K.silence(0.3)
        spoken_sec = []
        local = []
        if s["no"] == min(x["no"] for x in secs if not only or x["no"] in only) and a.intro:
            w, sp = say(a.intro, s, "开场")
            local.append((K.duration(item), a.intro))
            item = item + w + K.silence(a.section_gap / 2)
            spoken_sec.append(sp)
        if not a.no_title and s["title"] != "正文":
            w, sp = say(s["title"] + "。", s, "标题")
            local.append((K.duration(item), s["title"]))
            item = item + w + K.silence(a.section_gap / 2)
            spoken_sec.append(sp)
        for p in s["paras"]:
            line = []
            for sent in p:
                w, sp = say(sent, s)
                local.append((K.duration(item), sent))
                item = item + w + K.silence(a.sentence_gap)
                line.append(sp)
            item = item + K.silence(a.para_gap)
            spoken_sec.append("".join(line))
        last = (s["no"] == max(x["no"] for x in secs if not only or x["no"] in only))
        if last:
            for txt in ([a.outro] if a.outro else []) + (["本音频由人工智能合成。"] if a.ai_label else []):
                w, sp = say(txt, s, "结尾")
                local.append((K.duration(item), txt))
                item = item + w + K.silence(a.sentence_gap)
                spoken_sec.append(sp)
        item = K.normalize(item + K.silence(0.8), a.peak)
        K.write_wav(os.path.join(a.output, "sections", fname(s)), item)
        t0 = K.duration(full)
        chapters.append((t0, s["title"]))
        for ts_, txt in local:
            cues.append((t0 + ts_, t0 + ts_ + max(1.0, K.estimate_seconds(txt)), txt))
        full = full + item + K.silence(a.section_gap)
        rows.append((s["no"], s["title"], fname(s), round(K.duration(item), 1)))
        spoken_all.append("== %02d %s\n%s\n" % (s["no"], s["title"], "\n".join(spoken_sec)))
    K.write_wav(os.path.join(a.output, "article.wav"), K.normalize(full, a.peak))
    K.write_srt(os.path.join(a.output, "article.srt"), cues)
    with open(os.path.join(a.output, "chapters.txt"), "w", encoding="utf-8") as f:
        for t, title in chapters:
            f.write("%02d:%02d %s\n" % (int(t) // 60, int(t) % 60, title))
    open(os.path.join(a.output, "spoken_text.txt"), "w", encoding="utf-8").write("\n".join(spoken_all))
    with open(os.path.join(a.output, "items.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["no", "title", "file", "seconds"])
        w.writerows(rows)
    print("%d 节 → %s/（sections/ 每节一个音频 / article.wav / article.srt / chapters.txt / spoken_text.txt / items.csv）全文约 %.1f 分钟，读法改动 %d 处%s" % (
        len(rows), a.output, K.duration(full) / 60, sum(st.values()), "  [dry-run：占位音频，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    assert cn_int(0) == "零" and cn_int(10) == "十" and cn_int(12) == "十二" and cn_int(105) == "一百零五"
    assert cn_int(2026) == "两千零二十六".replace("两", "二") and cn_int(10000) == "一万" and cn_int(10500) == "一万零五百"
    assert cn_int(100000000) == "一亿" and cn_int(1234567) == "一百二十三万四千五百六十七", cn_int(1234567)
    n = lambda x, lex=(): normalize(x, lex)
    assert n("2026年12月5日") == "二零二六年十二月五日", n("2026年12月5日")
    assert n("9:30开门，20:30闭馆") == "九点三十分开门，二十点三十分闭馆", n("9:30开门，20:30闭馆")
    assert n("增长12.5%") == "增长百分之十二点五"
    assert n("电话13800138000") == "电话一三八零零一三八零零零"
    assert n("3~5天，2.5kg") == "三到五天，二点五千克", n("3~5天，2.5kg")
    assert n("1,200元") == "一千二百元"
    assert n("银行开通Wi-Fi", [("银行", "银杭"), ("Wi-Fi", "无线网络")]) == "银杭开通无线网络"
    d = tempfile.mkdtemp()
    p = os.path.join(d, "a.md")
    open(p, "w", encoding="utf-8").write("# 标题\n前言一句。**重点**[链接](http://x.y)看这里 ![图](a.png)\n\n## 第二节\n- 要点一\n- 要点二，共3项。\n\n```\ncode\n```\n")
    secs = parse(p)
    assert [s["title"] for s in secs] == ["标题", "第二节"], secs
    assert "http" not in "".join(x for s in secs for q in s["paras"] for x in q)
    class A: pass
    x = A(); x.article = p; x.output = d + "/o"; x.lexicon = None; x.only = x.model = x.language = x.voice = x.actor_id = None
    x.intro = "开场。"; x.outro = None; x.ai_label = True; x.no_title = False; x.no_normalize = False
    x.speed, x.sentence_gap, x.para_gap, x.section_gap, x.peak, x.dry_run = 1.0, 0.25, 0.6, 1.5, -1.0, True
    cmd_build(x)
    for f in ("article.wav", "article.srt", "chapters.txt", "spoken_text.txt", "items.csv", "sections/01_标题.wav", "sections/02_第二节.wav"):
        assert os.path.exists(d + "/o/" + f), f
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="article_audio.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    for name in ("preview", "check", "build"):
        c = s.add_parser(name)
        c.add_argument("article")
        c.add_argument("--lexicon", help="读音表：每行 词=读法")
        c.add_argument("--no-normalize", action="store_true", help="不把数字、百分比、日期等改写成读法（读音表仍生效）")
        c.add_argument("--speed", type=float, default=1.0)
        c.add_argument("--sentence-gap", type=float, default=0.25)
        c.add_argument("--para-gap", type=float, default=0.6)
        c.add_argument("--section-gap", type=float, default=1.5)
        if name == "build":
            c.add_argument("-o", "--output", default="article_out")
            c.add_argument("--voice", help="账号里的角色名称")
            c.add_argument("--actor-id")
            c.add_argument("--only", help="只重做这些节，例如 1,3")
            c.add_argument("--no-title", action="store_true", help="不朗读节标题")
            c.add_argument("--intro", help="开场白，只放在第一节前")
            c.add_argument("--outro", help="结束语，只放在最后一节后")
            c.add_argument("--ai-label", action="store_true", help="结尾加一句“本音频由人工智能合成。”")
            c.add_argument("--language"); c.add_argument("--model", choices=("expressive", "standard"))
            c.add_argument("--peak", type=float, default=-1.0)
            c.add_argument("--dry-run", action="store_true")
        c.set_defaults(fn={"preview": cmd_preview, "check": cmd_check, "build": cmd_build}[name])
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
