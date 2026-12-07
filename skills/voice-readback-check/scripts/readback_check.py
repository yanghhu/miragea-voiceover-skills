#!/usr/bin/env python3
"""Read-back check: compare a voice-over audio file with its script by recognising the audio and diffing the text.

  python3 scripts/readback_check.py selftest
  python3 scripts/readback_check.py transcribe AUDIO -o OUT [--dry-run]
  python3 scripts/readback_check.py compare SCRIPT.txt OUT/transcript.srt -o OUT [--threshold 0.9]
  python3 scripts/readback_check.py verify SCRIPT.txt AUDIO -o OUT [--threshold 0.9]

transcribe calls the official client's `recognize` (srt + txt) on a local audio or video file. compare splits the script
into sentences, matches it against the recognised text character by character (punctuation and spaces ignored) and writes
report.md (overall match rate, every sentence below the threshold with what was recognised instead, extra text that is not
in the script, time of the place when an SRT is given) and retake.txt (the flagged sentences, one per line, ready to
re-generate). verify = transcribe + compare. The match rate says how close the recognised text is to the script: the
recogniser can also be wrong, so every flagged place needs a listen. It does not score voice quality or emotion.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, difflib, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE_SCRIPT = ["大家好，欢迎收听今天的节目。", "这一期我们聊三件和睡眠有关的小事。", "第一，睡前一小时放下手机。",
                 "第二，每天固定起床的时间。", "第三，午后不再喝咖啡。", "谢谢收听，我们下期再见。"]
SAMPLE_RECOGNISED = [(0, 3.2, "大家好，欢迎收听今天的节目。"), (3.5, 8.0, "这一期我们聊三件和睡眠有关的小事。"),
                     (8.4, 11.0, "第一，睡前一个钟头放下手机。"), (11.4, 14.0, "第二，每天固定起床的时间。"),
                     (14.4, 17.0, "好，谢谢收听，我们下期再见。")]
PUNCT = re.compile(r"[\s\u3000，。、！？；：“”‘’（）《》【】…—·,.!?;:\"'()\[\]<>~\-_*#/\\|]+")


def norm(text):
    return PUNCT.sub("", text).lower()


def parse_ts(s):
    m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+)", s.strip())
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4).ljust(3, "0")[:3]) / 1000.0


def mmss(sec):
    h, r = divmod(int(sec), 3600)
    m, s = divmod(r, 60)
    return "%d:%02d:%02d" % (h, m, s) if h else "%02d:%02d" % (m, s)


def read_transcript(path):
    """-> [(start or None, text)]; SRT keeps times, plain text gets None."""
    if not os.path.isfile(path):
        raise K.KitError("找不到识别结果：%s，请先运行 transcribe，或检查路径" % path)
    raw = open(path, encoding="utf-8").read().replace("\r", "")
    cues = []
    if "-->" in raw:
        for blk in re.split(r"\n\s*\n", raw.strip()):
            ls = [l for l in blk.split("\n") if l.strip()]
            for i, l in enumerate(ls):
                if "-->" in l:
                    cues.append((parse_ts(l.split("-->")[0]), " ".join(ls[i + 1:]).strip()))
                    break
    else:
        cues = [(None, l.strip()) for l in raw.split("\n") if l.strip()]
    if not cues:
        raise K.KitError("识别结果是空的：%s" % path)
    return cues


def read_script(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到文稿：%s" % path)
    lines = [l for l in open(path, encoding="utf-8").read().replace("\r", "").split("\n") if not l.strip().startswith("#")]
    sents = [s for s in K.sentences("\n".join(lines), limit=200) if norm(s)]
    if not sents:
        raise K.KitError("文稿里没有可核对的句子")
    return sents


def analyse(script, cues):
    S, owner = "", []
    for i, s in enumerate(script):
        n = norm(s)
        S += n
        owner += [i] * len(n)
    T, cue_of = "", []
    for j, (_, t) in enumerate(cues):
        n = norm(t)
        T += n
        cue_of += [j] * len(n)
    sm = difflib.SequenceMatcher(None, S, T, autojunk=False)
    matched_s = [False] * len(S)
    matched_t = [False] * len(T)
    first = {}
    last = {}
    for a, b, size in sm.get_matching_blocks():
        for k in range(size):
            matched_s[a + k] = True
            matched_t[b + k] = True
            i = owner[a + k]
            first.setdefault(i, b + k)
            last[i] = b + k
    rows, prev_end = [], 0
    for i, s in enumerate(script):
        n = len(norm(s))
        got = sum(1 for k, o in enumerate(owner) if o == i and matched_s[k]) if n else 0
        nxt = next((first[j] for j in range(i + 1, len(script)) if j in first), len(T))
        lo = first.get(i, prev_end)
        hi = last[i] + 1 if i in last else max(prev_end, min(nxt, prev_end + 2 * n))
        snippet = T[lo:hi] if i in first else T[prev_end:min(nxt, prev_end + 2 * n)]
        if i in last:
            prev_end = last[i] + 1
        t0 = cues[cue_of[lo]][0] if cue_of and lo < len(cue_of) else None
        rows.append(dict(i=i + 1, text=s, n=n, ratio=(got / n if n else 1.0), snippet=snippet, t=t0))
    extra, k = [], 0
    while k < len(T):
        if not matched_t[k]:
            e = k
            while e < len(T) and not matched_t[e]:
                e += 1
            if e - k >= 3:
                extra.append((cues[cue_of[k]][0], T[k:e]))
            k = e
        else:
            k += 1
    total = len(S)
    overall = sum(1 for x in matched_s if x) / total if total else 1.0
    return rows, extra, overall, len(T)


def cmd_compare(a):
    script = read_script(a.script)
    cues = read_transcript(a.transcript)
    rows, extra, overall, tlen = analyse(script, cues)
    os.makedirs(a.output, exist_ok=True)
    bad = [r for r in rows if r["ratio"] < a.threshold]
    L = ["# 配音核对报告", "",
         "- 文稿 %d 句，共 %d 个字符（去掉标点）；识别文本 %d 个字符" % (len(rows), sum(r["n"] for r in rows), tlen),
         "- 整体吻合率：%.1f%%（识别文本与文稿逐字比对，识别本身也可能出错）" % (overall * 100),
         "- 低于 %.0f%% 的句子：%d 句；识别结果里多出文稿没有的内容：%d 处" % (a.threshold * 100, len(bad), len(extra)), ""]
    if bad:
        L.append("## 需要回听的句子")
        L.append("")
        for r in bad:
            where = "[%s] " % mmss(r["t"]) if r["t"] is not None else ""
            kind = "疑似漏读" if r["ratio"] < 0.3 else ("疑似读错或识别出入" if r["ratio"] < 0.7 else "个别字有出入")
            L.append("### 第 %d 句 %s（吻合 %.0f%%，%s）" % (r["i"], where, r["ratio"] * 100, kind))
            L.append("- 文稿：" + r["text"])
            L.append("- 识别：" + (r["snippet"] or "（没有对应内容）"))
            if re.search(r"\d", r["text"]):
                L.append("- 提示：这句含阿拉伯数字，识别结果可能写成汉字，请直接回听。")
            L.append("")
    if extra:
        L.append("## 识别结果里多出的内容")
        L.append("")
        for t0, txt in extra:
            L.append("- %s%s" % ("[%s] " % mmss(t0) if t0 is not None else "", txt))
        L.append("")
    if not bad and not extra:
        L.append("没有发现需要回听的句子。")
        L.append("")
    L.append("说明：只比对文字，不评价音色、情绪和停顿；标出的位置请回听确认后再决定是否重做。")
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    open(os.path.join(a.output, "retake.txt"), "w", encoding="utf-8").write("".join(r["text"] + "\n" for r in bad))
    print("整体吻合率 %.1f%%：文稿 %d 句，需回听 %d 句，多出内容 %d 处 → %s/report.md、retake.txt" % (overall * 100, len(rows), len(bad), len(extra), a.output))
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
        srt = "".join("%d\n%s --> %s\n%s\n\n" % (i, K.ts(s), K.ts(e), t) for i, (s, e, t) in enumerate(SAMPLE_RECOGNISED, 1))
        open(os.path.join(a.output, "transcript.srt"), "w", encoding="utf-8").write(srt)
        open(os.path.join(a.output, "transcript.txt"), "w", encoding="utf-8").write("\n".join(t for _, _, t in SAMPLE_RECOGNISED) + "\n")
        print("wrote %s/transcript.srt, transcript.txt (%d 句)  [dry-run：示例识别结果，未调用接口]" % (a.output, len(SAMPLE_RECOGNISED)))
        return 0
    K.require_key(False)
    if not a.audio or not os.path.isfile(a.audio):
        raise K.KitError("找不到音频文件：%s" % a.audio)
    run_recognize(a.audio, a.output, "srt")
    run_recognize(a.audio, a.output, "txt")
    print("wrote %s/transcript.srt, transcript.txt" % a.output)
    return 0


def cmd_verify(a):
    cmd_transcribe(argparse.Namespace(audio=a.audio, output=a.output, dry_run=a.dry_run))
    return cmd_compare(argparse.Namespace(script=a.script, transcript=os.path.join(a.output, "transcript.srt"), output=a.output, threshold=a.threshold))


def cmd_selftest(a):
    cues = [(0, "大家好，欢迎收听。"), (3, "第一，睡前放下手机。")]
    rows, extra, overall, _ = analyse(["大家好，欢迎收听。", "第一，睡前一小时放下手机。", "谢谢收听。"], cues)
    assert rows[0]["ratio"] == 1.0 and rows[2]["ratio"] == 0.0, rows
    assert 0.5 < overall < 1.0
    assert norm("A, b！ 1") == "ab1"
    d = tempfile.mkdtemp()
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_transcribe(argparse.Namespace(audio=None, output=d, dry_run=True))
    open(d + "/s.txt", "w", encoding="utf-8").write("\n".join(SAMPLE_SCRIPT) + "\n")
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_compare(argparse.Namespace(script=d + "/s.txt", transcript=d + "/transcript.srt", output=d, threshold=0.9))
    assert "第 3 句" in open(d + "/report.md", encoding="utf-8").read()
    assert len(open(d + "/retake.txt", encoding="utf-8").read().splitlines()) >= 2
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="readback_check.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("transcribe")
    t.add_argument("audio", nargs="?")
    t.add_argument("-o", "--output", default="check_out")
    t.add_argument("--dry-run", action="store_true")
    t.set_defaults(fn=cmd_transcribe)
    c = s.add_parser("compare")
    c.add_argument("script")
    c.add_argument("transcript")
    c.add_argument("-o", "--output", default="check_out")
    c.add_argument("--threshold", type=float, default=0.9)
    c.set_defaults(fn=cmd_compare)
    v = s.add_parser("verify")
    v.add_argument("script")
    v.add_argument("audio")
    v.add_argument("-o", "--output", default="check_out")
    v.add_argument("--threshold", type=float, default=0.9)
    v.add_argument("--dry-run", action="store_true")
    v.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
