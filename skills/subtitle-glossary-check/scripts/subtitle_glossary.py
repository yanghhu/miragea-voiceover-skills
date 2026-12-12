#!/usr/bin/env python3
"""Subtitle glossary check (字幕术语校对): compare an SRT with your own term list and fix the wrong spellings you listed.

  python3 scripts/subtitle_glossary.py selftest
  python3 scripts/subtitle_glossary.py demo -o OUT                # writes demo.srt and glossary.csv, no key, no network
  python3 scripts/subtitle_glossary.py transcribe MEDIA -o OUT [--dry-run]
  python3 scripts/subtitle_glossary.py check SRT GLOSSARY [--cutoff 0.75]
  python3 scripts/subtitle_glossary.py fix SRT GLOSSARY -o OUT [--cutoff 0.75]

GLOSSARY is a UTF-8 CSV with a header: term,wrong. term is the spelling you want. wrong is optional: wrong spellings that
may appear, separated by |. check reports, per cue: (1) a listed wrong spelling, (2) the term written with a different
case, width or inner spaces (ChatGPT versus chatgpt, full-width letters), (3) a near miss that is not listed (a
similar-looking string found by difflib, only reported), and which terms never appear at all. fix changes (1) and (2)
only and writes fixed.srt (same cue count, same times, only those strings replaced) plus fix_report.md; it re-reads
fixed.srt and checks cue count, times, and that no listed wrong spelling is left. Near misses are never changed because
the tool cannot know what you meant. It does not translate, re-time, or check grammar, and a term split across two cues is
not seen. transcribe calls the official client's recognize (srt) and needs a key; with --dry-run it writes a demo file and
needs neither a key nor a network. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, difflib, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
ARROW = re.compile(r"(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)")
DEMO_SRT = [
    (0.0, 3.0, "今天聊聊 chatgpt 和 Gemini Transcribe 在字幕里的用法。"),
    (3.2, 6.0, "把专业词放进词表，比如 Quips 和 SRT。"),
    (6.2, 9.0, "有人把 Quips 听成了快普斯，还有人写成 S R T。"),
    (9.2, 12.0, "ＳＲＴ 文件里的 Ｇemini Transcribs 也要统一。"),
    (12.2, 15.0, "最后用 check 看一遍，再用 fix 改掉列出的错写。"),
]
DEMO_GLOSSARY = "term,wrong\nChatGPT,\nGemini Transcribe,Gemini Transcribs\nQuips,快普斯|快普思\nSRT,S R T\n"
SAMPLE = DEMO_SRT


def sec(s):
    h, m, r = s.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(r)


def read_srt(path):
    try:
        raw = open(path, "rb").read()
    except OSError:
        raise K.KitError("找不到字幕文件：%s" % path)
    try:
        txt = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        try:
            txt = raw.decode("gb18030")
        except UnicodeDecodeError:
            raise K.KitError("文件不是 UTF-8 也不是 GB18030，请另存为 UTF-8。")
    lines = txt.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    heads = [i for i, l in enumerate(lines) if ARROW.search(l)]
    if not heads:
        raise K.KitError("没有读到时间轴行（形如 00:00:01,000 --> 00:00:02,000）：%s 不是 SRT 文件。" % path)
    cues = []
    for n, h in enumerate(heads):
        end = heads[n + 1] if n + 1 < len(heads) else len(lines)
        if n + 1 < len(heads) and end - 1 > h and re.fullmatch(r"\s*\d+\s*", lines[end - 1]):
            end -= 1
        m = ARROW.search(lines[h])
        text = "\n".join(l for l in lines[h + 1:end] if l.strip())
        cues.append(dict(a=sec(m.group(1)), b=sec(m.group(2)), text=text))
    return cues


def read_glossary(path):
    try:
        raw = open(path, "rb").read().decode("utf-8-sig")
    except OSError:
        raise K.KitError("找不到词表文件：%s" % path)
    except UnicodeDecodeError:
        raise K.KitError("词表不是 UTF-8，请另存为 UTF-8 的 CSV。")
    rows = list(csv.reader(raw.splitlines()))
    if not rows or [c.strip().lower() for c in rows[0][:1]] != ["term"]:
        raise K.KitError("词表第一行应为表头 term,wrong；可先运行 demo 看示例。")
    out = []
    for r in rows[1:]:
        if not r or not r[0].strip():
            continue
        wrong = [w.strip() for w in (r[1] if len(r) > 1 else "").split("|") if w.strip()]
        out.append((r[0].strip(), wrong))
    if not out:
        raise K.KitError("词表里没有任何词。")
    return out


def fold(s):
    """full-width to half-width, lower case"""
    o = []
    for ch in s:
        c = ord(ch)
        if 0xFF01 <= c <= 0xFF5E:
            ch = chr(c - 0xFEE0)
        elif c == 0x3000:
            ch = " "
        o.append(ch)
    return "".join(o).lower()


def spaced_pattern(term):
    """regex matching the term with optional spaces between its characters (letters only), case-insensitive"""
    parts = []
    for ch in term:
        parts.append(r"\s*" if ch == " " else re.escape(ch) + r"\s*")
    pat = "".join(parts).rstrip(r"\s*")
    return pat


def find_hits(text, term, wrong, cutoff):
    """-> list of (kind, found, start, end). kinds: wrong, variant, near"""
    hits = []
    taken = [(m.start(), m.end()) for m in re.finditer(re.escape(term), text)]

    def free(a, b):
        return all(b <= x or a >= y for x, y in taken)
    for w in sorted(wrong, key=len, reverse=True):
        for m in re.finditer(re.escape(w), text):
            if free(m.start(), m.end()):
                hits.append(("wrong", m.group(), m.start(), m.end())); taken.append((m.start(), m.end()))
    ft = fold(term)
    tl = len(term)
    # variants: same characters after folding case and width, or with inner spaces
    for i in range(len(text)):
        for L in range(max(1, tl - 0), tl + 6):
            seg = text[i:i + L]
            if len(seg) < L:
                break
            if seg == term or not free(i, i + L):
                continue
            if fold(seg).replace(" ", "") == ft.replace(" ", "") and fold(seg) != "" and seg != term and re.search(r"[A-Za-z０-Ｚａ-ｚ]", seg):
                if len(seg.strip()) == len(seg) and not (i > 0 and text[i - 1].isalnum() and text[i - 1].isascii()) and not (i + L < len(text) and text[i + L].isalnum() and text[i + L].isascii()):
                    hits.append(("variant", seg, i, i + L)); taken.append((i, i + L))
                    break
    # near misses: only for terms with at least 4 characters, windows of length tl-1..tl+1
    if tl >= 4:
        for i in range(len(text)):
            for L in (tl - 1, tl, tl + 1):
                seg = text[i:i + L]
                if len(seg) < L or not free(i, i + L):
                    continue
                if seg == term or fold(seg) == ft or seg != seg.strip():
                    continue
                if i > 0 and text[i - 1].isalnum() and text[i - 1].isascii() and seg[0].isascii():
                    continue
                if i + L < len(text) and text[i + L].isalnum() and text[i + L].isascii() and seg[-1].isascii():
                    continue
                if difflib.SequenceMatcher(None, fold(seg), ft).ratio() >= cutoff and (fold(seg[0]) == ft[0] or fold(seg[-1]) == ft[-1]):
                    hits.append(("near", seg, i, i + L)); taken.append((i, i + L))
                    break
    return sorted(hits, key=lambda x: x[2])


def scan(cues, gloss, cutoff):
    rows, seen = [], {t: 0 for t, _ in gloss}
    for n, c in enumerate(cues, 1):
        for term, wrong in gloss:
            cnt = c["text"].count(term)
            seen[term] += cnt
            for kind, found, a, b in find_hits(c["text"], term, wrong, cutoff):
                rows.append((n, kind, found, term, c))
                if kind in ("wrong", "variant"):
                    seen[term] += 1
    return rows, seen


KIND = {"wrong": "列出的错写", "variant": "写法不统一", "near": "疑似错写（未列出）"}


def cmd_check(a):
    cues = read_srt(a.srt)
    gloss = read_glossary(a.glossary)
    rows, seen = scan(cues, gloss, a.cutoff)
    print("读到 %d 条字幕、%d 个术语" % (len(cues), len(gloss)))
    for n, kind, found, term, c in rows:
        print("  第 %d 条 %s：%r 应为 %r" % (n, KIND[kind], found, term))
    miss = [t for t, k in seen.items() if k == 0]
    if miss:
        print("  整份字幕里没有出现的术语：" + "、".join(miss))
    fixable = sum(1 for r in rows if r[1] != "near")
    print("共 %d 处：可由 fix 改 %d 处，只报告 %d 处" % (len(rows), fixable, len(rows) - fixable))
    return 0


def apply(text, gloss, cutoff):
    """replace wrong+variant hits with the term, right to left. -> new text, list of (found, term)"""
    edits = []
    for term, wrong in gloss:
        hs = [h for h in find_hits(text, term, wrong, cutoff) if h[0] != "near"]
        for kind, found, a, b in reversed(hs):
            text = text[:a] + term + text[b:]
            edits.append((found, term))
    return text, edits


def cmd_fix(a):
    cues = read_srt(a.srt)
    gloss = read_glossary(a.glossary)
    rows, seen = scan(cues, gloss, a.cutoff)
    out, log = [], []
    for n, c in enumerate(cues, 1):
        t, edits = apply(c["text"], gloss, a.cutoff)
        for f, term in edits:
            log.append((n, f, term))
        out.append((c["a"], c["b"], t))
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "fixed.srt")
    K.write_srt(p, out)
    back = read_srt(p)
    ok = len(back) == len(cues) and all(abs(b["a"] - c["a"]) < 0.002 and abs(b["b"] - c["b"]) < 0.002 for b, c in zip(back, cues))
    left = 0
    for b in back:
        for term, wrong in gloss:
            left += sum(1 for h in find_hits(b["text"], term, wrong, a.cutoff) if h[0] != "near")
    near = [r for r in rows if r[1] == "near"]
    md = ["# 字幕术语校对报告", "", "%d 条字幕，%d 个术语，改动 %d 处。" % (len(cues), len(gloss), len(log)), "", "## 已改", ""]
    md += ["- 第 %d 条：%s → %s" % x for x in log] or ["- 无"]
    md += ["", "## 只报告、没有改（请人工看）", ""]
    md += ["- 第 %d 条：%r 像是 %r，原文：%s" % (r[0], r[2], r[3], r[4]["text"].replace("\n", " ")) for r in near] or ["- 无"]
    miss = [t for t, k in seen.items() if k == 0]
    md += ["", "## 整份字幕里没有出现的术语", ""] + (["- " + t for t in miss] or ["- 无"])
    open(os.path.join(a.output, "fix_report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("OK 回读核对：%d 条，时间%s；列出的错写和写法不统一剩余 %d 处" % (len(back), "一致" if ok else "不一致", left))
    print("改动 %d 处，疑似错写只报告 %d 处" % (len(log), len(near)))
    for n, f, term in log:
        print("  第 %d 条：%s → %s" % (n, f, term))
    print("已写入 %s、%s" % (p, os.path.join(a.output, "fix_report.md")))
    if not ok or left:
        raise K.KitError("回读核对没有通过，请检查源字幕和词表。")
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "demo.srt"), DEMO_SRT)
    open(os.path.join(a.output, "glossary.csv"), "w", encoding="utf-8").write(DEMO_GLOSSARY)
    print("wrote %s、%s（示例字幕和词表）" % (os.path.join(a.output, "demo.srt"), os.path.join(a.output, "glossary.csv")))
    return 0


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "transcript.srt")
    if a.dry_run:
        K.write_srt(p, SAMPLE)
        print("wrote %s（%d 条，示例字幕）  [dry-run：未调用接口]" % (p, len(SAMPLE)))
        return 0
    K.require_key(False)
    if not a.media or not os.path.isfile(a.media):
        raise K.KitError("找不到音视频文件：%s" % a.media)
    r = subprocess.run([sys.executable, K.CLIENT, "recognize", "--file", a.media, "--wait", "--subtitle-format", "srt", "--output", p], capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write((r.stdout + r.stderr)[-600:] + "\n")
        return r.returncode or 1
    print("wrote %s" % p)
    return 0


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    class A: pass
    g = read_glossary(os.path.join(d, "x")) if False else None
    K.write_srt(os.path.join(d, "s.srt"), DEMO_SRT)
    open(os.path.join(d, "g.csv"), "w", encoding="utf-8").write(DEMO_GLOSSARY)
    cues = read_srt(os.path.join(d, "s.srt"))
    gloss = read_glossary(os.path.join(d, "g.csv"))
    rows, seen = scan(cues, gloss, 0.75)
    kinds = [(r[0], r[1]) for r in rows]
    assert (1, "variant") in kinds and (3, "wrong") in kinds and (4, "wrong") in kinds or (4, "variant") in kinds, kinds
    t, e = apply("chatgpt 很好", gloss, 0.75)
    assert t == "ChatGPT 很好", t
    t, e = apply("听成了快普斯", gloss, 0.75)
    assert t == "听成了Quips", t
    assert (4, "near") in kinds, kinds
    t, e = apply("OpenChatGPTX", gloss, 0.75)
    assert t == "OpenChatGPTX", t
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_glossary.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo")
    d.add_argument("-o", "--output", default="glossary_demo")
    d.set_defaults(fn=cmd_demo)
    t = s.add_parser("transcribe")
    t.add_argument("media", nargs="?")
    t.add_argument("-o", "--output", default="glossary_in")
    t.add_argument("--dry-run", action="store_true")
    t.set_defaults(fn=cmd_transcribe)
    for name, fn in (("check", cmd_check), ("fix", cmd_fix)):
        c = s.add_parser(name)
        c.add_argument("srt")
        c.add_argument("glossary")
        c.add_argument("--cutoff", type=float, default=0.75)
        if name == "fix":
            c.add_argument("-o", "--output", default="glossary_out")
        c.set_defaults(fn=fn)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
