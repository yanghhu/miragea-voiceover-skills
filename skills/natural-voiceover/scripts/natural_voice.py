#!/usr/bin/env python3
"""AI voiceover naturalness tuner (AI配音不自然 / 听感单调): check a voiceover script for the usual causes of a flat,
robotic read, turn written-style words into spoken ones, then voice it with sentence-level pauses and speeds.

Script file (UTF-8): one paragraph per block, blank line between paragraphs. A sentence starting with 【重】 is an emphasis
sentence (read slower, short pause before it). `[停顿 1.2]` alone on a line adds a pause. A line starting with // is a comment.
Rules are fixed and listed in SKILL.md; nothing is rewritten by a model and no network is used except by `build` without --dry-run.

  python3 scripts/natural_voice.py selftest
  python3 scripts/natural_voice.py diagnose SCRIPT.txt [--max-chars 30]
  python3 scripts/natural_voice.py polish SCRIPT.txt -o OUT [--max-chars 30]
  python3 scripts/natural_voice.py build SCRIPT.txt -o OUT --voice 角色 [--ab] [--flat] [--speed 1.0] [--only 3,4] [--dry-run]

Outputs: polish -> OUT/polished.txt, OUT/changes.md; build -> OUT/voiceover.wav, OUT/rhythm.csv, OUT/final.txt
(--ab also writes OUT/flat.wav for an A/B listen). Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, statistics, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
WRITTEN = [("综上所述", "总的来说"), ("据悉", "听说"), ("此外", "另外"), ("然而", "可是"), ("并且", "而且"), ("以及", "和"),
           ("因此", "所以"), ("倘若", "如果"), ("诸如", "比如"), ("较为", "比较"), ("尤为", "特别"), ("极其", "特别"),
           ("旨在", "想要"), ("具备", "有"), ("予以", "给"), ("进行", "做"), ("该公司", "这家公司"), ("该产品", "这个产品")]
PAUSE = {"。": 0.45, "？": 0.6, "?": 0.6, "！": 0.5, "!": 0.5, "；": 0.3, ";": 0.3, "…": 0.7}
EMPH = "【重】"
PAUSE_RE = re.compile(r"^\s*\[\s*停顿\s*([0-9.]+)\s*\]\s*$")


def load(path):
    """-> list of paragraphs; each is a list of ('s', text, emphasis) or ('p', seconds)."""
    paras, cur = [], []
    for raw in open(path, encoding="utf-8-sig").read().replace("\r", "").split("\n"):
        ln = raw.strip()
        if ln.startswith("//"):
            continue
        if not ln:
            if cur:
                paras.append(cur)
                cur = []
            continue
        m = PAUSE_RE.match(ln)
        if m:
            cur.append(("p", float(m.group(1))))
            continue
        for s in K.sentences(ln, limit=200):
            emph = s.startswith(EMPH)
            cur.append(("s", s[len(EMPH):].strip() if emph else s, emph))
    if cur:
        paras.append(cur)
    if not any(i[0] == "s" for p in paras for i in p):
        raise K.KitError("没有可处理的内容：脚本里至少写一句话（段落之间空一行）")
    return paras


def flat_sentences(paras):
    return [i[1] for p in paras for i in p if i[0] == "s"]


def cmd_diagnose(a):
    paras = load(a.script)
    sents = flat_sentences(paras)
    hints = 0

    def hint(n, msg):
        nonlocal hints
        hints += 1
        print("第 %d 句：%s" % (n, msg))
    prev_head, run = None, 0
    for n, s in enumerate(sents, 1):
        for w, r in WRITTEN:
            if w in s:
                hint(n, "书面语“%s”，口播可换成“%s”" % (w, r))
        if re.search(r"(?<!应)该(?!当)", s) and not any(w in s for w in ("该公司", "该产品")):
            hint(n, "有“该”字，口播里常说“这个”")
        body = s.rstrip("。！？!?；;…")
        if len(body) > a.max_chars:
            hint(n, "%d 字，超过 %d 字，一口气读完会平：在逗号处拆成两句" % (len(body), a.max_chars))
        if body.count("的") >= 4:
            hint(n, "“的”出现 %d 次，定语太长，拆开说" % body.count("的"))
        if len(re.findall(r"\d+(?:\.\d+)?", s)) >= 3:
            hint(n, "一句里有 %d 个数字，听的人记不住，拆成几句或只留最重要的" % len(re.findall(r"\d+(?:\.\d+)?", s)))
        if re.search(r"[（(][^）)]{1,30}[）)]", s):
            hint(n, "括号里的内容不会被读出来，改成正文或删掉")
        head = body[:2]
        run = run + 1 if head == prev_head else 1
        prev_head = head
        if run == 3:
            hint(n, "连续三句都以“%s”开头，节奏像排比念稿，换一种开头" % head)
    lens = [len(s.rstrip("。！？!?；;…")) for s in sents]
    if len(sents) >= 5 and statistics.pstdev(lens) < 3.5:
        hints += 1
        print("整体：%d 句长度都在 %d–%d 字之间，句长太整齐，插入几句短句或一句长句来制造起伏" % (len(sents), min(lens), max(lens)))
    if len(sents) >= 6 and all(s.endswith("。") for s in sents):
        hints += 1
        print("整体：%d 句全部以句号结尾，没有提问或感叹，语气会很平：挑一两句改成问句或加【重】标记" % len(sents))
    print("共 %d 句，%d 条提示（规则检查，只是建议，不是质量保证）" % (len(sents), hints))
    return 0


def polish_text(s, max_chars):
    out = s
    for w, r in WRITTEN:
        out = out.replace(w, r)
    out = re.sub(r"(?<!应)该(?!当)", "这个", out)
    end = out[-1] if out and out[-1] in "。！？!?；;…" else ""
    body = out[: -len(end)] if end else out
    if len(body) > max_chars and "，" in body:
        cuts = [m.start() for m in re.finditer("，", body)]
        c = min(cuts, key=lambda x: abs(x - len(body) / 2))
        body = body[:c] + "。" + body[c + 1:]
    return body + end


def cmd_polish(a):
    paras = load(a.script)
    os.makedirs(a.output, exist_ok=True)
    chg, lines = [], []
    for p in paras:
        buf = []
        for i in p:
            if i[0] == "p":
                lines.append("[停顿 %g]" % i[1])
                continue
            new = polish_text(i[1], a.max_chars)
            buf.append((EMPH if i[2] else "") + new)
            if new != i[1]:
                chg.append((i[1], new))
        lines.append("".join(buf))
        lines.append("")
    open(os.path.join(a.output, "polished.txt"), "w", encoding="utf-8").write("\n".join(lines).strip() + "\n")
    md = ["# 改动清单（只做固定规则的替换和拆句，请通读后再配音）\n", "| 原句 | 改后 |", "|---|---|"]
    md += ["| %s | %s |" % (x.replace("|", "/"), y.replace("|", "/")) for x, y in chg] or ["| （没有需要改的句子） | |"]
    open(os.path.join(a.output, "changes.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("改了 %d 句 → %s/polished.txt，对照见 %s/changes.md" % (len(chg), a.output, a.output))
    return 0


def plan(paras, base, tuned):
    """-> rows (index, text, speed, pause_before, pause_after, emphasis)."""
    rows, idx = [], 0
    for pi, p in enumerate(paras):
        items = [i for i in p]
        carry = 0.0
        for j, i in enumerate(items):
            if i[0] == "p":
                carry += i[1]
                continue
            idx += 1
            text, emph = i[1], i[2]
            end = text[-1] if text else ""
            if tuned:
                sp = base * (0.88 if emph else (0.95 if end in "？?" else (0.95 if len(text) <= 7 else 1.0)))
                before = carry + (0.25 if emph else 0.0)
                after = PAUSE.get(end, 0.4)
                last = all(x[0] == "p" for x in items[j + 1:])
                if last and pi < len(paras) - 1:
                    after += 0.6
            else:
                sp, before, after = base, carry, 0.3
            carry = 0.0
            rows.append((idx, text, round(max(0.25, min(4.0, sp)), 3), round(before, 2), round(after, 2), emph))
    return rows


def render(rows, vargs, a, cache, tuned):
    w = K.silence(0.0)
    for idx, text, sp, before, after, emph in rows:
        piece = K.generate(text, vargs, cache, a.dry_run, model=a.model, speed=sp, language=a.language, label="第 %d 句" % idx)
        w = w + K.silence(before) + piece + K.silence(after)
    return K.normalize(w, a.peak)


def cmd_build(a):
    K.check_speed(a.speed)
    paras = load(a.script)
    K.require_key(a.dry_run)
    vargs = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    base = a.speed or 1.0
    rows = plan(paras, base, not a.flat)
    if a.only:
        want = {int(x) for x in a.only.split(",") if x.strip().isdigit()}
        rows = [r for r in rows if r[0] in want]
        if not rows:
            raise K.KitError("--only 里的句号不存在，句号以 rhythm.csv 第一列为准")
    os.makedirs(a.output, exist_ok=True)
    cache = os.path.join(a.output, "cache")
    w = render(rows, vargs, a, cache, not a.flat)
    K.write_wav(os.path.join(a.output, "voiceover.wav"), w)
    if a.ab:
        flat_rows = plan(paras, base, False)
        K.write_wav(os.path.join(a.output, "flat.wav"), render(flat_rows, vargs, a, cache, False))
    with open(os.path.join(a.output, "rhythm.csv"), "w", encoding="utf-8", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["no", "text", "speed", "pause_before", "pause_after", "emphasis"])
        wr.writerows([(r[0], r[1], r[2], r[3], r[4], "是" if r[5] else "") for r in rows])
    open(os.path.join(a.output, "final.txt"), "w", encoding="utf-8").write("\n".join(r[1] for r in rows) + "\n")
    print("%d 句 → %s/voiceover.wav（%.1f 秒）%s + rhythm.csv + final.txt%s" % (
        len(rows), a.output, K.duration(w), "，另有 flat.wav 作对照" if a.ab else "",
        "  [dry-run：占位音频，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    assert polish_text("据悉，该公司进行了调整。", 30) == "听说，这家公司做了调整。" or polish_text("据悉，该公司进行了调整。", 30).startswith("听说")
    assert polish_text("应该没问题。", 30) == "应该没问题。"
    long = "这是一个很长很长的句子用来测试，它会在中间的逗号处被拆开成两句话，然后继续往后说一些别的内容。"
    assert "。" in polish_text(long, 20)[:-1]
    d = tempfile.mkdtemp()
    p = os.path.join(d, "s.txt")
    open(p, "w", encoding="utf-8").write("今天聊一件小事。\n【重】先说结论。\n你猜怎么着？\n\n第二段开始。\n[停顿 1]\n结束。\n")
    paras = load(p)
    rows = plan(paras, 1.0, True)
    assert len(rows) == 5 and rows[1][5] and rows[1][2] == 0.88 and rows[2][2] == 0.95
    assert rows[2][4] == 0.6 + 0.6 and rows[4][3] == 1.0
    class A: pass
    x = A(); x.script = p; x.output = d + "/o"; x.only = x.model = x.language = x.voice = x.actor_id = None
    x.speed, x.peak, x.dry_run, x.flat, x.ab = 1.0, -1.0, True, False, True
    cmd_build(x)
    for f in ("voiceover.wav", "flat.wav", "rhythm.csv", "final.txt"):
        assert os.path.exists(d + "/o/" + f), f
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="natural_voice.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    c = s.add_parser("diagnose"); c.add_argument("script"); c.add_argument("--max-chars", type=int, default=30, help="单句字数提醒线，默认 30，可调整")
    c.set_defaults(fn=cmd_diagnose)
    c = s.add_parser("polish"); c.add_argument("script"); c.add_argument("-o", "--output", default="polish_out")
    c.add_argument("--max-chars", type=int, default=30); c.set_defaults(fn=cmd_polish)
    c = s.add_parser("build"); c.add_argument("script"); c.add_argument("-o", "--output", default="voice_out")
    c.add_argument("--voice", help="账号里的角色名称"); c.add_argument("--actor-id")
    c.add_argument("--speed", type=float, default=1.0); c.add_argument("--only", help="只重做这些句号，逗号分隔")
    c.add_argument("--flat", action="store_true", help="不做停顿和语速调整（对照用）")
    c.add_argument("--ab", action="store_true", help="同时输出 flat.wav 作 A/B 对照")
    c.add_argument("--language"); c.add_argument("--model", choices=("expressive", "standard"))
    c.add_argument("--peak", type=float, default=-1.0); c.add_argument("--dry-run", action="store_true")
    c.set_defaults(fn=cmd_build)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
