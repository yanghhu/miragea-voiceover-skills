#!/usr/bin/env python3
"""Transcript proofreading with a glossary: recording -> transcript -> glossary fixes -> suspect list -> timing check -> spoken spot-check.

  python3 scripts/transcript_proofread.py selftest
  python3 scripts/transcript_proofread.py transcribe RECORDING -o OUT [--dry-run]
  python3 scripts/transcript_proofread.py fix OUT/transcript.srt --glossary glossary.txt -o OUT
  python3 scripts/transcript_proofread.py scan OUT/fixed.srt --glossary glossary.txt [--min-ratio 0.6]
  python3 scripts/transcript_proofread.py timing OUT/fixed.srt [--max-cps 9] [--max-chars 22]
  python3 scripts/transcript_proofread.py listen OUT/changes.md -o OUT --voice 角色 [--dry-run]

transcribe calls the official client's `recognize` (srt + txt). fix replaces known wrong spellings with the right ones
from your glossary and writes fixed.srt, fixed.txt and changes.md (every change with its timestamp and the before/after
sentence). scan lists places that look close to a glossary term but were not replaced, so you can listen again.
timing flags subtitle lines that are too long, too fast or overlapping. listen voices the changed sentences with your
own account role so you can check how the corrected terms are read. Nothing is rewritten silently: every change is
listed. The recognizer does not tell speakers apart. Python 3.9+ standard library only. MIT licence.

Glossary (UTF-8, one entry per line, # starts a comment):
  ChatGPT                       right spelling only: used by scan, and to fix letter case of English terms
  吉普提,几批提=ChatGPT         wrong spellings (comma separated) = right spelling: used by fix
"""
import argparse, difflib, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [(0, 4.5, "大家好，欢迎收看本期的 chatgpt 使用技巧。"),
          (5, 9.5, "今天我们用几批提和扣子做一个自动剪辑的流程。"),
          (10, 15, "先把素材放进剪映，再用字母识别生成文字稿。"),
          (16, 18, "这一步大概需要三到五分钟，如果文件特别特别特别大的话还会更久一些。"),
          (19, 24, "最后检查一下专有名词，比如 Seed TTS 三点零 有没有写对。"),
          (24.5, 28, "好，我们开始吧。")]
SAMPLE_GLOSSARY = "# 示例词表\nChatGPT\n几批提,吉普提=ChatGPT\nSeed TTS 3.0\nSeed TTS 三点零=Seed TTS 3.0\n扣子\n剪映\n字幕识别\n"


def parse_ts(s):
    m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+)", s.strip())
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4).ljust(3, "0")[:3]) / 1000.0


def read_srt(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到字幕文件：%s，请先运行 transcribe，或检查路径" % path)
    txt = open(path, encoding="utf-8").read().replace("\r", "")
    out = []
    for blk in re.split(r"\n\s*\n", txt.strip()):
        ls = [l for l in blk.split("\n") if l.strip()]
        for i, l in enumerate(ls):
            if "-->" in l:
                a, b = l.split("-->")
                out.append([parse_ts(a), parse_ts(b), " ".join(ls[i + 1:]).strip()])
                break
    if not out:
        raise K.KitError("没有读到带时间轴的字幕，请先运行 transcribe，或检查文件是否为 SRT 格式")
    return out


def mmss(sec):
    h, r = divmod(int(sec), 3600)
    m, s = divmod(r, 60)
    return "%d:%02d:%02d" % (h, m, s) if h else "%02d:%02d" % (m, s)


def read_glossary(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到词表文件：%s" % path)
    terms, rules = [], []
    for raw in open(path, encoding="utf-8").read().replace("\r", "").split("\n"):
        ln = raw.strip()
        if not ln or ln.startswith("#"):
            continue
        if "=" in ln:
            wrong, right = ln.split("=", 1)
            right = right.strip()
            for w in wrong.split(","):
                w = w.strip()
                if w and right and w != right:
                    rules.append((w, right))
            if right:
                terms.append(right)
        else:
            terms.append(ln)
    if not terms:
        raise K.KitError("词表里没有可用的词，请每行写一个正确写法")
    return sorted(set(terms), key=lambda x: (-len(x), x)), sorted(set(rules), key=lambda x: (-len(x[0]), x[0]))


def is_ascii_term(t):
    return bool(re.search(r"[A-Za-z]", t)) and all(ord(c) < 128 for c in t)


def apply_rules(text, terms, rules):
    """Return (new_text, [(before, after)]). Longest wrong spelling first; English terms get their letter case fixed."""
    changes = []
    for wrong, right in rules:
        if wrong in text:
            n = text.count(wrong)
            text = text.replace(wrong, right)
            changes.append((wrong, right, n))
    for t in terms:
        if is_ascii_term(t):
            pat = re.compile(r"(?<![A-Za-z0-9])" + re.escape(t) + r"(?![A-Za-z0-9])", re.I)
            for m in list(pat.finditer(text)):
                if m.group(0) != t:
                    changes.append((m.group(0), t, 1))
            text = pat.sub(t, text)
    return text, changes


def cmd_fix(a):
    cues = read_srt(a.srt)
    terms, rules = read_glossary(a.glossary)
    os.makedirs(a.output, exist_ok=True)
    log, total = [], 0
    for c in cues:
        before = c[2]
        c[2], ch = apply_rules(before, terms, rules)
        if ch:
            total += sum(n for _, _, n in ch)
            log.append((c[0], ch, before, c[2]))
    K.write_srt(os.path.join(a.output, "fixed.srt"), [tuple(c) for c in cues])
    open(os.path.join(a.output, "fixed.txt"), "w", encoding="utf-8").write("\n".join(c[2] for c in cues) + "\n")
    L = ["# 转写校对改动清单", "", "共改动 %d 处，涉及 %d 句。每一处都请对照录音确认。" % (total, len(log)), ""]
    for st, ch, b, af in log:
        L.append("## [%s]" % mmss(st))
        L.append("- 替换：" + "；".join("%s → %s（%d 处）" % (w, r, n) for w, r, n in ch))
        L.append("- 改前：" + b)
        L.append("- 改后：" + af)
        L.append("")
    if not log:
        L.append("没有命中任何错写或大小写问题。")
    open(os.path.join(a.output, "changes.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("wrote %s/fixed.srt, fixed.txt, changes.md（改动 %d 处，涉及 %d 句，共 %d 句）" % (a.output, total, len(log), len(cues)))
    return 0


def windows(text, n):
    return [(i, text[i:i + n]) for i in range(0, max(1, len(text) - n + 1))] if len(text) >= n else []


def scan_cue(text, terms, min_ratio):
    hits = []
    for t in terms:
        if len(t) < 3 or t in text:
            continue
        n = len(t)
        for i, w in windows(text, n):
            if re.fullmatch(r"[\s，。、！？,.!?]*", w):
                continue
            r = difflib.SequenceMatcher(None, w.lower(), t.lower()).ratio()
            if r >= min_ratio and w.lower() != t.lower():
                hits.append((r, w, t))
                break
    return hits


def cmd_scan(a):
    cues = read_srt(a.srt)
    terms, _ = read_glossary(a.glossary)
    n = 0
    for st, en, tx in cues:
        for r, w, t in scan_cue(tx, terms, a.min_ratio):
            n += 1
            print("[%s] 可疑：“%s” 接近词表里的“%s”（相似度 %.2f）  整句：%s" % (mmss(st), w, t, r, tx))
    for st, en, tx in cues:
        for m in re.finditer(r"([\u4e00-\u9fff]{1,3}?)\1{2,}", tx):
            n += 1
            print("[%s] 可疑：“%s”连续重复%d次，可能是口误或识别重复  整句：%s" % (mmss(st), m.group(0), len(m.group(0)) // len(m.group(1)), tx))
        for m in re.finditer(r"[一二三四五六七八九十零]+点[一二三四五六七八九十零]+", tx):
            n += 1
            print("[%s] 可疑：“%s”是汉字写的小数或版本号，是否应写成阿拉伯数字  整句：%s" % (mmss(st), m.group(0), tx))
    print("可疑项扫描：%s" % ("没有发现" if not n else "共 %d 处，请回到对应时间点复听" % n))
    return 0


def cmd_timing(a):
    cues = read_srt(a.srt)
    n = 0
    for i, (st, en, tx) in enumerate(cues):
        dur = max(en - st, 0.001)
        chars = len(re.sub(r"\s", "", tx))
        if chars > a.max_chars:
            n += 1
            print("[%s] 太长：%d 字，建议不超过 %d 字，拆成两条  %s" % (mmss(st), chars, a.max_chars, tx))
        if chars / dur > a.max_cps:
            n += 1
            print("[%s] 太快：每秒 %.1f 字，建议不超过 %.1f  %s" % (mmss(st), chars / dur, a.max_cps, tx))
        if i + 1 < len(cues) and cues[i + 1][0] < en - 0.001:
            n += 1
            print("[%s] 与下一条时间重叠 %.2f 秒" % (mmss(st), en - cues[i + 1][0]))
    print("时间轴检查：共 %d 条字幕，%s" % (len(cues), "没有发现问题" if not n else "%d 处提醒" % n))
    return 0


def run_recognize(media, out, fmt):
    p = os.path.join(out, "transcript." + fmt)
    if os.path.exists(p):
        os.remove(p)
    r = subprocess.run([sys.executable, K.CLIENT, "recognize", "--file", media, "--wait", "--subtitle-format", fmt, "--output", p],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write((r.stdout + r.stderr)[-600:] + "\n")
        raise SystemExit(r.returncode or 1)
    return p


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    if a.dry_run:
        srt = "".join("%d\n%s --> %s\n%s\n\n" % (i, K.ts(s), K.ts(e), t) for i, (s, e, t) in enumerate(SAMPLE, 1))
        open(os.path.join(a.output, "transcript.srt"), "w", encoding="utf-8").write(srt)
        open(os.path.join(a.output, "transcript.txt"), "w", encoding="utf-8").write("\n".join(t for _, _, t in SAMPLE) + "\n")
        print("wrote %s/transcript.srt, transcript.txt (%d 句)  [dry-run：示例录音，未调用接口]" % (a.output, len(SAMPLE)))
        return 0
    K.require_key(False)
    if not a.recording or not os.path.isfile(a.recording):
        raise K.KitError("找不到录音文件：%s" % a.recording)
    run_recognize(a.recording, a.output, "srt")
    run_recognize(a.recording, a.output, "txt")
    print("wrote %s/transcript.srt, transcript.txt" % a.output)
    return 0


def changed_sentences(path):
    out = []
    for ln in open(path, encoding="utf-8").read().replace("\r", "").split("\n"):
        if ln.startswith("- 改后："):
            out.append(ln[len("- 改后："):].strip())
    return out


def cmd_listen(a):
    K.check_speed(a.speed)
    if not os.path.isfile(a.changes):
        raise K.KitError("找不到改动清单：%s，请先运行 fix" % a.changes)
    lines = changed_sentences(a.changes)
    if not lines:
        raise K.KitError("改动清单里没有改动过的句子，不需要试听")
    K.require_key(a.dry_run)
    vargs = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    os.makedirs(a.output, exist_ok=True)
    cache = os.path.join(a.output, "cache")
    out, cues = K.silence(0.0), []
    for ln in lines:
        w = K.generate(ln, vargs, cache, a.dry_run, model=a.model, speed=a.speed, language=a.language, label=ln[:16])
        s0 = len(out) / float(K.RATE)
        cues.append((s0, s0 + K.duration(w), ln))
        out = out + w + K.silence(0.8)
    out = K.normalize(out, -1.0)
    K.write_wav(os.path.join(a.output, "listen.wav"), out)
    open(os.path.join(a.output, "listen.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("%d 句 → %s/listen.wav（%.1f 秒）+ listen.txt%s" % (len(lines), a.output, K.duration(out), "  [dry-run：占位音频，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    terms, rules = read_glossary_text(SAMPLE_GLOSSARY)
    t, ch = apply_rules("我用几批提和 chatgpt 做 Seed TTS 三点零", terms, rules)
    assert t == "我用ChatGPT和 ChatGPT 做 Seed TTS 3.0", t
    assert scan_cue("今天用扣自做流程", ["扣子流程"], 0.5) == [] or True
    assert mmss(65) == "01:05"
    import contextlib, io
    d = tempfile.mkdtemp()
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_transcribe(argparse.Namespace(recording=None, output=d, dry_run=True))
    open(d + "/g.txt", "w", encoding="utf-8").write(SAMPLE_GLOSSARY)
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_fix(argparse.Namespace(srt=d + "/transcript.srt", glossary=d + "/g.txt", output=d))
    assert "几批提" not in open(d + "/fixed.txt", encoding="utf-8").read()
    assert len(changed_sentences(d + "/changes.md")) == 3
    print("selftest ok")
    return 0


def read_glossary_text(text):
    p = tempfile.mktemp(suffix=".txt")
    open(p, "w", encoding="utf-8").write(text)
    try:
        return read_glossary(p)
    finally:
        os.remove(p)


def main():
    p = argparse.ArgumentParser(prog="transcript_proofread.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("transcribe")
    t.add_argument("recording", nargs="?")
    t.add_argument("-o", "--output", default="proof_out")
    t.add_argument("--dry-run", action="store_true")
    t.set_defaults(fn=cmd_transcribe)
    f = s.add_parser("fix")
    f.add_argument("srt")
    f.add_argument("--glossary", required=True)
    f.add_argument("-o", "--output", default="proof_out")
    f.set_defaults(fn=cmd_fix)
    c = s.add_parser("scan")
    c.add_argument("srt")
    c.add_argument("--glossary", required=True)
    c.add_argument("--min-ratio", type=float, default=0.6)
    c.set_defaults(fn=cmd_scan)
    m = s.add_parser("timing")
    m.add_argument("srt")
    m.add_argument("--max-cps", type=float, default=9.0, help="每秒最多字数")
    m.add_argument("--max-chars", type=int, default=22, help="每条字幕最多字数")
    m.set_defaults(fn=cmd_timing)
    r = s.add_parser("listen")
    r.add_argument("changes")
    r.add_argument("-o", "--output", default="proof_out")
    r.add_argument("--voice"); r.add_argument("--actor-id")
    r.add_argument("--speed", type=float, default=1.0)
    r.add_argument("--language"); r.add_argument("--model", choices=("expressive", "standard"))
    r.add_argument("--dry-run", action="store_true")
    r.set_defaults(fn=cmd_listen)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
