#!/usr/bin/env python3
"""News briefing audio (新闻播报 / 语音简报 / 资讯早报): turn a plain-text briefing into one spoken audio file with
an opening, one block per news item, an ending, chapter timestamps and subtitles.

Briefing file (UTF-8):  `# 栏目名` (first line, the programme name)  ·  `@日期 2026年12月3日 星期四` (optional)
`## 新闻标题` starts an item; the lines under it are its body. `[停顿 1.5]` alone on a line adds a pause.
A line starting with // is a comment. Nothing is rewritten, summarised or translated: you write the briefing.
Dates, clock times and percentages are turned into spoken Chinese before voicing (the text files keep your original).

  python3 scripts/news_brief.py selftest
  python3 scripts/news_brief.py check BRIEF.txt [--max-chars 25] [--lexicon LEX.txt]
  python3 scripts/news_brief.py build BRIEF.txt -o OUT --voice 角色 [--lexicon LEX.txt] [--numbered] [--split]
        [--only 2,3] [--gap 0.9] [--speed 1.0] [--dry-run]

Lexicon file: one `原词=读法` per line (for names the voice reads wrongly); a line starting with // is a comment.
Outputs: OUT/briefing.wav, OUT/chapters.txt, OUT/briefing.srt, OUT/transcript.txt, OUT/lexicon_used.txt, cache/;
with --split also OUT/items/NN.wav. Python 3.9+ standard library only. MIT licence.
"""
import argparse, os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
D = "零一二三四五六七八九"
PAUSE_RE = re.compile(r"^\s*\[\s*停顿\s*([0-9.]+)\s*\]\s*$")
DATE_RE = re.compile(r"^\s*@\s*日期\s*[:：]?\s*(.+?)\s*$")


def cn_int(n):
    """0..99999999 -> spoken Chinese (105 -> 一百零五, 20 -> 二十)."""
    if n < 10:
        return D[n]
    if n < 100:
        t, u = divmod(n, 10)
        return ("" if t == 1 else D[t]) + "十" + (D[u] if u else "")
    if n < 10000:
        out, rest, started = "", n, False
        for unit, name in ((1000, "千"), (100, "百"), (10, "十")):
            q, rest = divmod(rest, unit)
            if q:
                out += D[q] + name
                started = True
            elif started and (rest or unit > 10) and not out.endswith("零"):
                out += "零"
        if rest:
            out += D[rest]
        return out.rstrip("零")
    hi, lo = divmod(n, 10000)
    return cn_int(hi) + "万" + ("" if lo == 0 else ("零" if lo < 1000 else "") + cn_int(lo))


def cn_num(s):
    """'12' -> 十二, '3.5' -> 三点五"""
    if "." in s:
        a, b = s.split(".", 1)
        return cn_int(int(a)) + "点" + "".join(D[int(c)] for c in b)
    return cn_int(int(s))


def speak(text):
    """Years digit by digit, dates, clock times, percentages in spoken form; everything else is left to the voice."""
    t = re.sub(r"(?<!\d)(\d{4})(?=\s*年)", lambda m: "".join(D[int(c)] for c in m.group(1)), text)
    t = re.sub(r"(?<!\d)(\d{1,2})月(\d{1,2})([日号])", lambda m: cn_int(int(m.group(1))) + "月" + cn_int(int(m.group(2))) + m.group(3), t)
    t = re.sub(r"(?<!\d)(\d{1,2})月(?!\d)", lambda m: cn_int(int(m.group(1))) + "月", t)

    def clock(m):
        h, mi = int(m.group(1)), int(m.group(2))
        if h > 24 or mi > 59:
            return m.group(0)
        return cn_int(h) + "点" + ("" if mi == 0 else (cn_int(mi) + "分" if mi >= 10 else "零" + cn_int(mi) + "分"))
    t = re.sub(r"(?<![\d:])(\d{1,2}):(\d{2})(?![\d:])", clock, t)
    t = re.sub(r"(\d+(?:\.\d+)?)\s*[%％]", lambda m: "百分之" + cn_num(m.group(1)), t)
    return t


def load_lexicon(path):
    pairs = []
    if not path:
        return pairs
    for no, raw in enumerate(open(path, encoding="utf-8-sig").read().replace("\r", "").split("\n"), 1):
        ln = raw.strip()
        if not ln or ln.startswith("//"):
            continue
        if "=" not in ln:
            raise K.KitError("读音表第 %d 行应写成 原词=读法" % no)
        a, b = ln.split("=", 1)
        if not a.strip():
            raise K.KitError("读音表第 %d 行原词为空" % no)
        pairs.append((a.strip(), b.strip()))
    return sorted(pairs, key=lambda p: -len(p[0]))


def apply_lex(text, lex, used):
    for a, b in lex:
        if a in text:
            text = text.replace(a, b)
            used[a] = b
    return text


def parse(path):
    name, date, items, cur = "", "", [], None
    for no, raw in enumerate(open(path, encoding="utf-8-sig").read().replace("\r", "").split("\n"), 1):
        ln = raw.strip()
        if not ln or ln.startswith("//"):
            continue
        m = DATE_RE.match(ln)
        if m:
            date = m.group(1)
            continue
        if ln.startswith("##"):
            cur = {"title": ln.lstrip("#").strip(), "body": [], "line": no}
            if not cur["title"]:
                raise K.KitError("第 %d 行 ## 后面要写新闻标题" % no)
            items.append(cur)
            continue
        if ln.startswith("#"):
            if not name and cur is None:
                name = ln.lstrip("#").strip()
                continue
            raise K.KitError("第 %d 行：栏目名只能写在第一个新闻标题之前，一份简报只有一个 # 栏目名；新闻标题用 ##" % no)
        if cur is None:
            raise K.KitError("第 %d 行在新闻标题之前：先写 ## 标题" % no)
        m = PAUSE_RE.match(ln)
        cur["body"].append(("pause", float(m.group(1))) if m else ("text", ln))
    if not items:
        raise K.KitError("没有新闻条目：用 ## 标题 开一条，下面写正文")
    return name, date, items


def body_text(it):
    return "".join(v for k, v in it["body"] if k == "text")


def cmd_check(a):
    name, date, items = parse(a.script)
    lex = load_lexicon(a.lexicon)
    warns, total, titles = [], 0.0, {}
    for n, it in enumerate(items, 1):
        txt = body_text(it)
        sents = K.sentences(speak(txt), limit=300)
        sec = K.estimate_seconds(speak(it["title"])) + sum(K.estimate_seconds(s) for s in sents) + a.gap
        total += sec
        print("%2d  %-16s %3d 字  约 %3.0f 秒" % (n, it["title"][:14], len(txt), sec))
        if not txt:
            warns.append("第 %d 条《%s》没有正文" % (n, it["title"]))
        for s in sents:
            body = s.rstrip("。！？!?；;…")
            if len(body) > a.max_chars:
                warns.append("第 %d 条有一句 %d 字，超过 %d 字，听的人容易跟丢：%s……" % (n, len(body), a.max_chars, body[:12]))
        for w in sorted(set(re.findall(r"[A-Za-z]{2,}", re.sub(r"https?://\S+|www\.\S+", "", it["title"] + txt)))):
            if not any(w in p[0] for p in lex):
                warns.append("第 %d 条出现英文“%s”：先试听读音，读错就写进读音表" % (n, w))
        if re.search(r"\d{5,}", re.sub(r"\d{4}年", "", txt)):
            warns.append("第 %d 条有五位以上的数字：改成“几万”“几亿”这样的说法，听的人才记得住" % n)
        if re.search(r"https?://|www\.", txt):
            warns.append("第 %d 条含网址：网址念出来没人记得住，改成“详见文字版”" % n)
        if re.search(r"[（(][^）)]{1,30}[）)]", txt):
            warns.append("第 %d 条括号里的内容会被一并读出来，口播最好改成正文或删掉" % n)
        if it["title"] in titles:
            warns.append("第 %d 条与第 %d 条标题重复" % (n, titles[it["title"]]))
        titles[it["title"]] = n
    if len(items) > a.max_items:
        warns.append("共 %d 条，超过 %d 条：一期太长，建议拆成两期或只留最重要的" % (len(items), a.max_items))
    if not name:
        warns.append("没有栏目名（第一行写 # 栏目名），开场白会省略栏目名")
    if not date:
        warns.append("没有日期（写一行 @日期 2026年12月3日），开场白会省略日期")
    print("共 %d 条，全程约 %.1f 分钟（按平均语速粗估，实际以 build 结果为准）" % (len(items), total / 60))
    for w in warns:
        print("提醒：" + w)
    print("简报检查：%s" % ("无提醒" if not warns else "%d 条提醒（只是建议，不影响 build）" % len(warns)))
    return 0


def cmd_build(a):
    K.check_speed(a.speed)
    name, date, items = parse(a.script)
    lex = load_lexicon(a.lexicon)
    only = None
    if a.only:
        only = {int(x) for x in a.only.split(",") if x.strip().isdigit()}
        bad = only - set(range(1, len(items) + 1))
        if bad or not only:
            raise K.KitError("--only 要写条目序号（从 1 开始），当前共 %d 条" % len(items))
    K.require_key(a.dry_run)
    vargs = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    cache = os.path.join(a.output, "cache")
    os.makedirs(a.output, exist_ok=True)
    used, cues, chapters, trans = {}, [], [], []
    st = {"out": K.silence(0.0)}

    def add(w):
        st["out"] = st["out"] + w

    def say(text, shown, label):
        w = K.generate(apply_lex(speak(text), lex, used), vargs, cache, a.dry_run, model=a.model, speed=a.speed,
                       language=a.language, label=label)
        start = len(st["out"]) / float(K.RATE)
        cues.append((start, start + K.duration(w), shown))
        add(w)
        add(K.silence(0.25))

    if not a.no_intro and (name or date):
        intro = a.intro or "{name}，{date}。今天共{n}条。"
        t = intro.replace("{name}", name).replace("{date}", date).replace("{n}", str(len(items)))
        t = re.sub(r"[，,]\s*[，,]", "，", t).replace("，。", "。").lstrip("，, ")
        chapters.append((0.0, "开场"))
        say(t, t, "开场")
        add(K.silence(a.gap * 0.6))
        trans.append("== 开场\n" + t + "\n")
    split_dir = os.path.join(a.output, "items")
    for n, it in enumerate(items, 1):
        if only is not None and n not in only:
            continue
        i0 = len(st["out"])
        chapters.append((i0 / float(K.RATE), "%d. %s" % (n, it["title"])))
        lines = ["【" + it["title"] + "】"]
        if a.numbered:
            say("第%s条。" % cn_int(n), "第%d条" % n, "第 %d 条" % n)
        say(it["title"] + ("" if it["title"][-1] in "。！？!?" else "。"), it["title"], "%d 标题" % n)
        add(K.silence(0.3))
        for kind, v in it["body"]:
            if kind == "pause":
                add(K.silence(v))
                continue
            for sent in K.sentences(v, limit=a.max_request):
                say(sent, sent, "%d 正文" % n)
                lines.append(sent)
        if a.split:
            K.write_wav(os.path.join(split_dir, "%02d.wav" % n), K.normalize(st["out"][i0:], a.peak))
        add(K.silence(a.gap))
        trans.append("== %d %s\n%s\n" % (n, it["title"], "\n".join(lines)))
    if not a.no_outro and (name or a.outro):
        outro = a.outro or "以上就是今天的{name}，感谢收听。"
        t = outro.replace("{name}", name).replace("{date}", date).replace("{n}", str(len(items)))
        say(t, t, "结束语")
        trans.append("== 结束语\n" + t + "\n")
    full = K.normalize(st["out"], a.peak)
    K.write_wav(os.path.join(a.output, "briefing.wav"), full)
    K.write_srt(os.path.join(a.output, "briefing.srt"), cues)
    with open(os.path.join(a.output, "chapters.txt"), "w", encoding="utf-8") as f:
        for s0, title in chapters:
            m, s = divmod(int(s0), 60)
            f.write("%02d:%02d %s\n" % (m, s, title))
    open(os.path.join(a.output, "transcript.txt"), "w", encoding="utf-8").write("\n".join(trans))
    with open(os.path.join(a.output, "lexicon_used.txt"), "w", encoding="utf-8") as f:
        for k, v in used.items():
            f.write("%s=%s\n" % (k, v))
    print("%d 条 → %s/briefing.wav（%.1f 秒）+ chapters.txt + briefing.srt + transcript.txt%s" % (
        len(items) if only is None else len(only), a.output, K.duration(full), "  [dry-run：占位音频，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    assert cn_int(105) == "一百零五" and cn_int(20) == "二十" and cn_int(12) == "十二" and cn_int(2500) == "二千五百"
    assert cn_int(10000) == "一万" and cn_int(30500) == "三万零五百"
    assert speak("12月3日上午8:30开始") == "十二月三日上午八点三十分开始"
    assert speak("增长12.5%") == "增长百分之十二点五" and speak("2026年") == "二零二六年" and speak("共12位") == "共12位"
    d = tempfile.mkdtemp()
    p = os.path.join(d, "b.txt")
    open(p, "w", encoding="utf-8").write("# 早安资讯\n@日期 2026年12月3日\n## 第一条\n今天气温18度。\n[停顿 0.5]\n明天有雨。\n## 第二条\n某某圩开市。\n")
    nm, dt, its = parse(p)
    assert nm == "早安资讯" and dt == "2026年12月3日" and len(its) == 2 and its[0]["body"][1] == ("pause", 0.5)
    lx = os.path.join(d, "l.txt")
    open(lx, "w", encoding="utf-8").write("圩=围\n")
    class A: pass
    x = A(); x.script = p; x.output = d + "/o"; x.only = x.model = x.language = x.voice = x.actor_id = x.intro = x.outro = None
    x.lexicon = lx
    x.speed, x.gap, x.peak, x.dry_run, x.numbered, x.split, x.no_intro, x.no_outro, x.max_request = 1.0, 0.9, -1.0, True, True, True, False, False, 120
    cmd_build(x)
    for f in ("briefing.wav", "briefing.srt", "chapters.txt", "transcript.txt", "lexicon_used.txt", "items/01.wav", "items/02.wav"):
        assert os.path.exists(d + "/o/" + f), f
    ch = open(d + "/o/chapters.txt", encoding="utf-8").read().splitlines()
    assert ch[0].startswith("00:00 开场") and "1. 第一条" in ch[1] and "2. 第二条" in ch[2], ch
    assert open(d + "/o/lexicon_used.txt", encoding="utf-8").read().strip() == "圩=围"
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="news_brief.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    for nm in ("check", "build"):
        c = s.add_parser(nm)
        c.add_argument("script")
        c.add_argument("--lexicon", help="读音表文件，每行 原词=读法")
        c.add_argument("--gap", type=float, default=0.9, help="条与条之间停顿秒数")
        if nm == "check":
            c.add_argument("--max-chars", type=int, default=25, help="单句字数提醒线，默认 25，可调整")
            c.add_argument("--max-items", type=int, default=15, help="一期条数提醒线，默认 15，可调整")
        else:
            c.add_argument("-o", "--output", default="brief_out")
            c.add_argument("--voice", help="账号里的角色名称")
            c.add_argument("--actor-id", help="角色ID")
            c.add_argument("--only", help="只重做这些条目序号，逗号分隔；其余条目不进入本次输出")
            c.add_argument("--numbered", action="store_true", help="每条前报“第几条”")
            c.add_argument("--split", action="store_true", help="另外每条输出一个 items/NN.wav")
            c.add_argument("--intro", help="开场白模板，可用 {name} {date} {n}")
            c.add_argument("--outro", help="结束语模板，可用 {name} {date} {n}")
            c.add_argument("--no-intro", action="store_true"); c.add_argument("--no-outro", action="store_true")
            c.add_argument("--speed", type=float, default=1.0)
            c.add_argument("--language"); c.add_argument("--model", choices=("expressive", "standard"))
            c.add_argument("--peak", type=float, default=-1.0)
            c.add_argument("--max-request", type=int, default=120, help="单次请求最长字数，超出在标点处切开")
            c.add_argument("--dry-run", action="store_true")
        c.set_defaults(fn={"check": cmd_check, "build": cmd_build}[nm])
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
