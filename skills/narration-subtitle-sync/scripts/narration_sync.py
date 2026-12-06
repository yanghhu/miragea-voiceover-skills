#!/usr/bin/env python3
"""Narration and subtitle sync (旁白字幕对齐): voice a script sentence by sentence and cut subtitles from the real durations.

  python3 scripts/narration_sync.py selftest
  python3 scripts/narration_sync.py check SCRIPT.txt [--max-chars 18]
  python3 scripts/narration_sync.py build SCRIPT.txt -o OUT --voice 角色名称 [--actor-id ID] [--max-chars 18]
        [--gap 0.25] [--para-gap 0.7] [--speed 1.0] [--model expressive|standard] [--keep-punct] [--lrc] [--dry-run]
  python3 scripts/narration_sync.py audit SUBS.srt [AUDIO.wav] [--max-cps 9] [--max-chars 18] [--min-dur 0.8]
  python3 scripts/narration_sync.py shift SUBS.srt -o OUT.srt [--offset 0.3] [--scale 1.0]

build: every sentence is one request to the official client (cached, so a rerun only voices changed sentences), the
sentences are joined with short pauses into narration.wav, and subs.srt / subs.csv / timeline.json are written from the
measured length of each sentence. Long sentences are cut at punctuation into several subtitle cues, the time is shared
by character count. audit: checks an SRT for overlaps, cues that outrun the audio, too-fast and too-long cues. shift:
moves an existing SRT by a fixed offset and an optional stretch factor (for a whole-file drift). Blank line = new
paragraph (longer pause); lines starting with # or // are comments. Python 3.9+ standard library only. MIT licence.
"""
import argparse, array, csv, json, os, re, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
CLAUSE_RE = re.compile(r"(?<=[，,、：:；;])")
TAIL_PUNCT = "，。！？、；：,.!?;:…"
SRT_RE = re.compile(r"(\d+):(\d\d):(\d\d)[,.](\d{1,3})\s*-->\s*(\d+):(\d\d):(\d\d)[,.](\d{1,3})")
SAMPLE = "大家好，今天讲字幕对齐。\n\n字幕的时间来自每一句配音的真实时长，不靠手拖。\n"


def read_script(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到旁白稿：%s（示例在 examples/narration.txt）" % path)
    return parse_script(open(path, encoding="utf-8-sig").read())


def parse_script(raw):
    """-> [{'n', 'text', 'newpara'}] one entry per sentence."""
    items, newpara = [], False
    for ln in raw.replace("\r", "").split("\n"):
        s = ln.strip()
        if not s:
            newpara = bool(items)
            continue
        if s.startswith("#") or s.startswith("//"):
            continue
        for sent in K.sentences(s):
            items.append({"n": len(items) + 1, "text": sent, "newpara": newpara})
            newpara = False
    if not items:
        raise K.KitError("旁白稿里没有可用的句子")
    return items


def cut_cues(text, max_chars, keep_punct=False):
    """One sentence -> subtitle pieces, each at most max_chars where a punctuation break allows."""
    parts = [p for p in CLAUSE_RE.split(text) if p.strip()]
    pieces, cur = [], ""
    for p in parts:
        if cur and len(cur) + len(p) > max_chars:
            pieces.append(cur)
            cur = p
        else:
            cur += p
    if cur:
        pieces.append(cur)
    out = []
    for p in pieces:
        while len(p) > max_chars * 2:
            out.append(p[:max_chars * 2])
            p = p[max_chars * 2:]
        out.append(p)
    if not keep_punct:
        out = [o.strip().rstrip(TAIL_PUNCT) or o.strip() for o in out]
    return [o.strip() for o in out if o.strip()]


def make_cues(items, durations, gap, para_gap, max_chars, keep_punct):
    """-> (cues [(start, end, text, sentence_no)], total_seconds). Sentences run one after another."""
    t, cues = 0.0, []
    for it, dur in zip(items, durations):
        if it["newpara"] and cues:
            t += para_gap
        pieces = cut_cues(it["text"], max_chars, keep_punct)
        weights = [max(1, len(p)) for p in pieces]
        total_w, acc = float(sum(weights)), t
        for p, w in zip(pieces, weights):
            span = dur * w / total_w
            cues.append((acc, acc + span, p, it["n"]))
            acc += span
        it["start"], it["end"] = t, t + dur
        t += dur + gap
    return cues, max(0.0, t - gap)


def cmd_check(a):
    items = read_script(a.script)
    total, hard = 0.0, 0
    cues = 0
    for it in items:
        total += K.estimate_seconds(it["text"])
        pieces = cut_cues(it["text"], a.max_chars)
        cues += len(pieces)
        hard += sum(1 for p in pieces if len(p) > a.max_chars)
    print("%d 句，预计 %d 条字幕（每条尽量不超过 %d 字），按阅读速度估算总长约 %.0f 秒（不含停顿）" % (len(items), cues, a.max_chars, total))
    if hard:
        print("提示：有 %d 条字幕超过 %d 字，旁白稿里加逗号可以让断行更自然。" % (hard, a.max_chars))
    longest = max(items, key=lambda x: len(x["text"]))
    print("最长的一句 %d 字：%s" % (len(longest["text"]), longest["text"][:30]))
    return 0


def cmd_build(a):
    K.check_speed(a.speed)
    items = read_script(a.script)
    K.require_key(a.dry_run)
    vargs = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    out = a.output
    os.makedirs(out, exist_ok=True)
    wavs = []
    for it in items:
        w = K.generate(it["text"], vargs, out + "/cache", a.dry_run, model=a.model, speed=a.speed,
                       label="%d/%d %s" % (it["n"], len(items), it["text"][:14]))
        wavs.append(K.normalize(w, -3.0))
    durs = [K.duration(w) for w in wavs]
    cues, total = make_cues(items, durs, a.gap, a.para_gap, a.max_chars, a.keep_punct)
    n = int(round(total * K.RATE)) + 1
    track = array.array("h", bytes(2 * n))
    for it, w in zip(items, wavs):
        i = int(round(it["start"] * K.RATE))
        track[i:i + len(w)] = w[:max(0, n - i)]
    K.write_wav(out + "/narration.wav", track)
    K.write_srt(out + "/subs.srt", [(s, e, t) for s, e, t, _ in cues])
    if a.lrc:
        K.write_lrc(out + "/subs.lrc", [(s, e, t) for s, e, t, _ in cues])
    with open(out + "/subs.csv", "w", encoding="utf-8-sig", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(["cue", "start", "end", "sentence", "text"])
        for i, (s, e, t, sn) in enumerate(cues, 1):
            cw.writerow([i, "%.2f" % s, "%.2f" % e, sn, t])
    json.dump({"version": VERSION, "dry_run": bool(a.dry_run), "seconds": round(total, 2), "sentences": len(items),
               "cues": len(cues), "max_chars": a.max_chars,
               "sentence_times": [{"n": it["n"], "start": round(it["start"], 2), "end": round(it["end"], 2), "text": it["text"]} for it in items]},
              open(out + "/timeline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d 句、%d 条字幕、总长 %.1f 秒 → %s/（narration.wav，subs.srt，subs.csv，timeline.json）%s"
          % (len(items), len(cues), total, out, "  [dry-run：占位音频，未调用接口]" if a.dry_run else ""))
    for i, (s, e, t, _) in enumerate(cues, 1):
        print("  %02d %s --> %s  %s" % (i, K.ts(s), K.ts(e), t))
    return 0


def read_srt(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到字幕文件：%s" % path)
    raw = open(path, encoding="utf-8-sig").read().replace("\r", "")
    cues = []
    for block in re.split(r"\n\s*\n", raw.strip()):
        lines = [x for x in block.split("\n") if x.strip()]
        for i, ln in enumerate(lines):
            m = SRT_RE.search(ln)
            if m:
                g = [int(x) for x in m.groups()]
                s = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000.0
                e = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000.0
                cues.append((s, e, "\n".join(lines[i + 1:])))
                break
    if not cues:
        raise K.KitError("没有读到字幕条目，请确认是 SRT 格式")
    return cues


def cmd_audit(a):
    cues = read_srt(a.srt)
    audio_len = K.duration(K.read_wav_file(a.audio)) if a.audio else None
    problems = []
    for i, (s, e, t) in enumerate(cues, 1):
        flat = t.replace("\n", "")
        dur = e - s
        if dur <= 0:
            problems.append("第 %d 条结束早于开始" % i)
            continue
        if dur < a.min_dur:
            problems.append("第 %d 条只显示 %.2f 秒，太短：%s" % (i, dur, flat[:12]))
        if len(flat) / dur > a.max_cps:
            problems.append("第 %d 条每秒 %.1f 字，读不过来：%s" % (i, len(flat) / dur, flat[:12]))
        if max(len(x) for x in t.split("\n")) > a.max_chars:
            problems.append("第 %d 条一行超过 %d 字：%s" % (i, a.max_chars, flat[:12]))
        if i > 1 and s < cues[i - 2][1] - 1e-6:
            problems.append("第 %d 条与上一条重叠 %.2f 秒" % (i, cues[i - 2][1] - s))
        if audio_len is not None and e > audio_len + 0.05:
            problems.append("第 %d 条结束于 %.2f 秒，超出音频长度 %.2f 秒" % (i, e, audio_len))
    if audio_len is not None:
        print("音频 %.2f 秒，最后一条字幕结束于 %.2f 秒（相差 %.2f 秒）" % (audio_len, cues[-1][1], audio_len - cues[-1][1]))
    for p in problems:
        print("  - " + p)
    print("%d 条字幕，%s" % (len(cues), "没有发现问题" if not problems else "发现 %d 个问题" % len(problems)))
    return 1 if problems else 0


def cmd_shift(a):
    if a.scale <= 0:
        raise K.KitError("--scale 必须大于 0")
    out = [(max(0.0, s * a.scale + a.offset), max(0.0, e * a.scale + a.offset), t) for s, e, t in read_srt(a.srt)]
    K.write_srt(a.output, out)
    print("%d 条字幕已按 偏移 %+.2f 秒、拉伸 x%.4f 处理 → %s" % (len(out), a.offset, a.scale, a.output))
    return 0


def cmd_selftest(a):
    items = parse_script(SAMPLE)
    assert len(items) == 2 and items[1]["newpara"] and not items[0]["newpara"]
    pieces = cut_cues("先说结论，字幕的时间不要靠手拖，而要来自每一句配音的真实时长。", 12)
    assert len(pieces) >= 2 and not pieces[0].endswith("，")
    its = [dict(n=1, text="你好，世界。", newpara=False), dict(n=2, text="再见。", newpara=True)]
    cues, total = make_cues(its, [2.0, 1.0], 0.25, 0.7, 18, False)
    assert abs(cues[0][0]) < 1e-9 and abs(cues[-1][1] - total) < 1e-9 and abs(its[1]["start"] - 2.95) < 1e-9
    for bad in ("", "# only comment\n"):
        try:
            parse_script(bad)
            assert False
        except K.KitError:
            pass
    d = tempfile.mkdtemp()
    open(d + "/s.txt", "w", encoding="utf-8").write(SAMPLE)
    import contextlib, io
    ns = argparse.Namespace(script=d + "/s.txt", output=d + "/o", voice=None, actor_id=None, max_chars=18, gap=0.25, para_gap=0.7,
                            speed=None, model=None, keep_punct=False, lrc=False, dry_run=True)
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_build(ns)
        assert cmd_audit(argparse.Namespace(srt=d + "/o/subs.srt", audio=d + "/o/narration.wav", max_cps=30.0, max_chars=18, min_dur=0.3)) == 0
        cmd_shift(argparse.Namespace(srt=d + "/o/subs.srt", output=d + "/s2.srt", offset=0.5, scale=1.0))
    a0, a1 = read_srt(d + "/o/subs.srt")[0], read_srt(d + "/s2.srt")[0]
    assert abs(a1[0] - a0[0] - 0.5) < 0.002
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="narration_sync.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    c = s.add_parser("check"); c.add_argument("script"); c.add_argument("--max-chars", type=int, default=18); c.set_defaults(fn=cmd_check)
    b = s.add_parser("build"); b.add_argument("script"); b.add_argument("-o", "--output", default="sync_out")
    b.add_argument("--voice", help="账号里已有的角色名称"); b.add_argument("--actor-id")
    b.add_argument("--max-chars", type=int, default=18); b.add_argument("--gap", type=float, default=0.25)
    b.add_argument("--para-gap", type=float, default=0.7); b.add_argument("--speed", type=float)
    b.add_argument("--model", choices=("expressive", "standard")); b.add_argument("--keep-punct", action="store_true")
    b.add_argument("--lrc", action="store_true"); b.add_argument("--dry-run", action="store_true"); b.set_defaults(fn=cmd_build)
    u = s.add_parser("audit"); u.add_argument("srt"); u.add_argument("audio", nargs="?")
    u.add_argument("--max-cps", type=float, default=9.0); u.add_argument("--max-chars", type=int, default=18)
    u.add_argument("--min-dur", type=float, default=0.8); u.set_defaults(fn=cmd_audit)
    h = s.add_parser("shift"); h.add_argument("srt"); h.add_argument("-o", "--output", required=True)
    h.add_argument("--offset", type=float, default=0.0); h.add_argument("--scale", type=float, default=1.0); h.set_defaults(fn=cmd_shift)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
