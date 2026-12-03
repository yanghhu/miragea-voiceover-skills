#!/usr/bin/env python3
"""Follow-reading audio (课文跟读 / 逐句跟读): a text, one sentence per line -> one practice track in which every sentence is
read, then followed by a silent gap as long as the sentence itself (times a ratio) so the learner can repeat it aloud.

  python3 scripts/follow_read.py selftest
  python3 scripts/follow_read.py check TEXT.txt [--ratio 1.2 --min-gap 2 --times 2]
  python3 scripts/follow_read.py build TEXT.txt -o OUT --voice 角色名 [--language en] [--slow 0.8] [--times 2]
        [--ratio 1.2] [--min-gap 2] [--hint] [--recap] [--number] [--only 3,4] [--dry-run]

TEXT.txt (UTF-8): one sentence per line; optional `句子 | 中文意思`; `== Unit 1 Part A ==` starts a section (read aloud);
a line starting with # or // is a comment. Nothing is translated or rewritten: you provide the text.
Per sentence: [slow pass at --slow speed + gap] then [normal pass + gap], or the normal pass repeated --times times
when --slow is not given. --hint reads the meaning after the sentence; --recap reads each section once without gaps
at the end; --number announces the sentence number; --only rebuilds chosen sentence numbers.
Outputs in OUT/: followreading.wav, followreading.lrc, followreading.srt, script.txt, info.json, cache/.
Python 3.9+ standard library only. MIT licence (see LICENSE.txt).
"""
import argparse
import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SECTION_RE = re.compile(r"^==\s*(.+?)\s*==$")


def parse(path):
    items, section = [], None
    for raw in open(path, encoding="utf-8-sig").read().splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("//"):
            continue
        m = SECTION_RE.match(line)
        if m:
            items.append({"section": m.group(1)})
            continue
        text, _, hint = (x.strip() for x in line.partition("|"))
        if text:
            items.append({"text": text, "hint": hint or None})
    if not any("text" in i for i in items):
        raise K.KitError("文本里没有句子：每行一句，可写成 `句子 | 中文意思`")
    return items


def gap_for(seconds, a):
    return max(a.min_gap, seconds * a.ratio)


def passes(a):
    """-> list of speeds (None = default speed), one entry per reading of a sentence."""
    if a.slow is not None:
        return [a.slow, None]
    return [None] * a.times


def estimate(items, a):
    total, n = 0.0, 0
    for it in items:
        if "section" in it:
            total += K.estimate_seconds(it["section"]) + 1.5
            continue
        n += 1
        s = K.estimate_seconds(it["text"])
        for sp in passes(a):
            d = s / (sp or 1.0)
            total += d + gap_for(d, a) + 0.4
        if a.hint and it.get("hint"):
            total += K.estimate_seconds(it["hint"]) + 0.6
        if a.number:
            total += 1.2
    return total


def cmd_check(a):
    items = parse(a.text)
    n = sum(1 for i in items if "text" in i)
    print("%d 句，每句读 %d 遍、每遍后留出句长×%.1f 的跟读时间（至少 %.0f 秒）→ 全长约 %.1f 分钟（粗估）" % (
        n, len(passes(a)), a.ratio, a.min_gap, estimate(items, a) / 60))
    k = 0
    for it in items:
        if "section" in it:
            print("  == %s ==" % it["section"])
            continue
        k += 1
        s = K.estimate_seconds(it["text"])
        warn = "  ← 句子较长，建议拆成两句" if len(it["text"]) > a.max_chars else ""
        print("  %2d. %s（读约 %.1f 秒，留 %.1f 秒）%s" % (k, it["text"], s, gap_for(s, a), warn))
    return 0


def cmd_build(a):
    K.check_speed(a.speed)
    K.check_speed(a.slow)
    if a.times < 1 or a.times > 5:
        raise K.KitError("--times 取 1–5")
    items = parse(a.text)
    only = set(int(x) for x in a.only.split(",")) if a.only else None
    K.require_key(a.dry_run)
    v = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    out = a.output
    cache = os.path.join(out, "cache")
    os.makedirs(out, exist_ok=True)

    def say(text, lang, speed, label):
        return K.generate(text, v, cache, a.dry_run, model=a.model, speed=speed, language=lang, label=label)

    pcm, cues, t, k = K.silence(0.5), [], 0.5, 0
    script, block = [], []
    total = sum(1 for i in items if "text" in i)

    def flush_recap():
        nonlocal pcm, t, block
        if a.recap and block:
            title = "连读一遍"
            start = t
            for text in block:
                audio = say(text, a.language, a.speed, "recap")
                pcm += audio + K.silence(0.5)
                t += K.duration(audio) + 0.5
            cues.append((start, t, "== %s ==" % title))
            pcm += K.silence(1.5)
            t += 1.5
        block = []

    for it in items:
        if "section" in it:
            flush_recap()
            audio = say(it["section"], a.hint_language, None, it["section"])
            cues.append((t, t + K.duration(audio), "== %s ==" % it["section"]))
            pcm += audio + K.silence(1.5)
            t += K.duration(audio) + 1.5
            script.append("\n== %s ==" % it["section"])
            continue
        k += 1
        script.append("%d. %s%s" % (k, it["text"], "　（%s）" % it["hint"] if it.get("hint") else ""))
        block.append(it["text"])
        if only and k not in only:
            continue
        start = t
        if a.number:
            audio = say("第%d句" % k, a.hint_language, None, "%d/%d" % (k, total))
            pcm += audio + K.silence(0.5)
            t += K.duration(audio) + 0.5
        for sp in passes(a):
            audio = say(it["text"], a.language, sp if sp is not None else a.speed, "%d/%d  %s" % (k, total, it["text"][:20]))
            d = K.duration(audio)
            pcm += audio + K.silence(0.4 + gap_for(d, a))
            t += d + 0.4 + gap_for(d, a)
        if a.hint and it.get("hint"):
            audio = say(it["hint"], a.hint_language, None, "%d/%d hint" % (k, total))
            pcm += audio + K.silence(0.6)
            t += K.duration(audio) + 0.6
        cues.append((start, t, "%d. %s" % (k, it["text"])))
    flush_recap()
    pcm = K.normalize(pcm, a.peak)
    K.write_wav(os.path.join(out, "followreading.wav"), pcm)
    title = os.path.splitext(os.path.basename(a.text))[0]
    K.write_lrc(os.path.join(out, "followreading.lrc"), cues, title)
    K.write_srt(os.path.join(out, "followreading.srt"), cues)
    open(os.path.join(out, "script.txt"), "w", encoding="utf-8").write("跟读文本：%s（共 %d 句）\n%s\n" % (title, total, "\n".join(script)))
    json.dump({"sentences": total, "seconds": round(t, 2), "passes": len(passes(a)), "ratio": a.ratio, "min_gap": a.min_gap,
               "slow": a.slow, "recap": a.recap, "dry_run": a.dry_run},
              open(os.path.join(out, "info.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d 句，%.1f 分钟 → %s/followreading.wav + followreading.lrc + script.txt%s" % (
        total, t / 60, out, "  [dry-run：占位提示音，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "t.txt")
    open(p, "w", encoding="utf-8").write("== Unit 1 ==\nGood morning. | 早上好\n# c\nHow are you?\n")
    items = parse(p)
    assert items[0] == {"section": "Unit 1"} and items[1] == {"text": "Good morning.", "hint": "早上好"}

    class A:
        pass
    x = A()
    x.text, x.output, x.voice, x.actor_id, x.model, x.speed, x.slow = p, d + "/o", None, None, None, None, 0.8
    x.dry_run, x.times, x.ratio, x.min_gap, x.language, x.hint_language = True, 2, 1.2, 2.0, "en", "zh"
    x.hint, x.recap, x.number, x.only, x.peak, x.max_chars = True, True, True, None, -1.0, 60
    assert passes(x) == [0.8, None]
    cmd_build(x)
    assert "（早上好）" in open(d + "/o/script.txt", encoding="utf-8").read()
    assert json.load(open(d + "/o/info.json"))["sentences"] == 2
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="follow_read.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    for name in ("check", "build"):
        c = s.add_parser(name)
        c.add_argument("text")
        c.add_argument("--times", type=int, default=2, help="readings per sentence when --slow is not used (1-5)")
        c.add_argument("--slow", type=float, help="first reading at this speed (e.g. 0.8), then a normal reading")
        c.add_argument("--ratio", type=float, default=1.2, help="gap = sentence length x ratio")
        c.add_argument("--min-gap", type=float, default=2.0, help="shortest gap in seconds")
        c.add_argument("--hint", action="store_true", help="read the meaning after the sentence")
        c.add_argument("--recap", action="store_true", help="read each section once without gaps at the end")
        c.add_argument("--number", action="store_true", help="announce 第N句")
        if name == "check":
            c.add_argument("--max-chars", type=int, default=60, help="warn when a sentence is longer than this")
        if name == "build":
            c.add_argument("-o", "--output", default="followreading_out")
            c.add_argument("--voice", help="exact role name in your account")
            c.add_argument("--actor-id")
            c.add_argument("--language", help="language hint for the sentences, e.g. en or zh")
            c.add_argument("--hint-language", default="zh", help="language hint for meanings, numbers and section titles")
            c.add_argument("--speed", type=float, help="0.25-4 for the normal reading")
            c.add_argument("--model", choices=("expressive", "standard"))
            c.add_argument("--only", help="rebuild only these sentence numbers, e.g. 3,4")
            c.add_argument("--peak", type=float, default=-1.0)
            c.add_argument("--dry-run", action="store_true", help="offline: placeholder tones, no key, no API call")
        c.set_defaults(fn=cmd_check if name == "check" else cmd_build)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
