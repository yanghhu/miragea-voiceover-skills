#!/usr/bin/env python3
"""Subtitle speaker labels (字幕说话人标注): put who-is-speaking labels on an SRT from a turns file you write, and split by speaker.

  python3 scripts/subtitle_speaker.py selftest
  python3 scripts/subtitle_speaker.py demo -o OUT                      # writes demo_interview.srt and demo_turns.txt; no key, no network
  python3 scripts/subtitle_speaker.py transcribe MEDIA -o OUT [--dry-run]
  python3 scripts/subtitle_speaker.py check TURNS.txt [--srt FILE.srt]
  python3 scripts/subtitle_speaker.py label FILE.srt TURNS.txt -o OUT [--style prefix|bracket|dash] [--min-piece 0.6]

The turns file has one turn per line: START END NAME, for example "0:00 0:12 主持人" or "00:00:12-00:00:30 嘉宾". START and END are
seconds (12.5), m:ss or h:mm:ss, separated by a space, a dash, "-->" or "到"; a line starting with # is a comment. YOU decide who
speaks when (listen once, note the turns); the script never guesses speakers and has no speaker-detection model.
label writes OUT/labeled.srt (the label is added to each cue; a cue that crosses a turn is split at the turn edge, the text is
split in proportion to time and snapped to the nearest punctuation, and reported as an estimate), OUT/speaker_transcript.txt
(consecutive cues of one speaker grouped), OUT/speakers.csv (cues, seconds, characters per speaker) and OUT/label_report.csv
(every cue, its speaker and a note: split estimate, not covered by any turn, overlapping turns). The text of every cue is
compared with the original after writing; a mismatch stops the run. Styles: prefix 名字：文本, bracket 【名字】文本, dash a "- "
line start only where the speaker changes from the previous cue.
It does not detect speakers, change any wording, translate or re-time cues except for the split. transcribe calls the official
client's recognize (srt) and needs a key; --dry-run needs neither a key nor a network. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
ARROW = re.compile(r"(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)")
TURN = re.compile(r"^\s*([\d:.]+)\s*(?:-->|->|-|–|—|~|到|\s)\s*([\d:.]+)\s+(\S.*?)\s*$")
SNAP = "。！？!?；;，,、：:.… "


def sec(s):
    h, m, r = s.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(r)


def tsec(v):
    try:
        parts = [float(x) for x in str(v).strip().split(":")]
    except ValueError:
        raise K.KitError("时间 %r 读不懂，请写成秒数（90）、1:30 或 0:01:30。" % v)
    if not 1 <= len(parts) <= 3:
        raise K.KitError("时间 %r 读不懂，请写成秒数（90）、1:30 或 0:01:30。" % v)
    t = 0.0
    for p in parts:
        t = t * 60 + p
    return t


def read_cues(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到字幕文件：%s" % path)
    raw = open(path, "rb").read()
    txt = None
    for enc in ("utf-8-sig", "gb18030"):
        try:
            txt = raw.decode(enc)
            break
        except UnicodeDecodeError:
            pass
    if txt is None:
        raise K.KitError("%s 不是 UTF-8 也不是 GB18030，请另存为 UTF-8。" % path)
    lines = txt.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    heads = [i for i, l in enumerate(lines) if ARROW.search(l)]
    if not heads:
        raise K.KitError("%s 里没有读到时间轴行（形如 00:00:01,000 --> 00:00:02,000），不是 SRT 文件。" % path)
    cues = []
    for n, h in enumerate(heads):
        end = heads[n + 1] if n + 1 < len(heads) else len(lines)
        if n + 1 < len(heads) and end - 1 > h and re.fullmatch(r"\s*\d+\s*", lines[end - 1]):
            end -= 1
        m = ARROW.search(lines[h])
        cues.append((sec(m.group(1)), sec(m.group(2)), "\n".join(l.strip() for l in lines[h + 1:end] if l.strip())))
    return cues


def read_turns(path):
    """Return (turns, problems). turns = [(start, end, name)] sorted by start."""
    if not os.path.isfile(path):
        raise K.KitError("找不到轮次文件：%s（格式：每行 开始 结束 名字，例如 0:00 0:12 主持人）" % path)
    turns, problems = [], []
    for n, line in enumerate(open(path, encoding="utf-8-sig").read().splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = TURN.match(line)
        if not m:
            problems.append("第 %d 行读不懂：%s" % (n, line.strip()))
            continue
        try:
            a, b = tsec(m.group(1)), tsec(m.group(2))
        except K.KitError:
            problems.append("第 %d 行时间读不懂：%s" % (n, line.strip()))
            continue
        if b <= a:
            problems.append("第 %d 行结束不晚于开始：%s" % (n, line.strip()))
            continue
        turns.append((a, b, m.group(3).strip()))
    turns.sort()
    return turns, problems


def turn_notes(turns):
    notes = []
    for i in range(len(turns) - 1):
        a, b = turns[i], turns[i + 1]
        if b[0] < a[1]:
            notes.append("重叠：%s %s–%s 与 %s %s–%s 有 %.1f 秒重叠" % (a[2], K.ts(a[0])[:8], K.ts(a[1])[:8], b[2], K.ts(b[0])[:8], K.ts(b[1])[:8], a[1] - b[0]))
    return notes


def speaker_at(turns, t):
    """Names of turns that cover time t (usually one)."""
    return [n for a, b, n in turns if a <= t < b]


def snap_cut(text, ratio):
    """Character index to cut at: ratio of the text, moved to the nearest punctuation or space within 6 chars (after it)."""
    n = len(text)
    pos = max(1, min(n - 1, int(round(n * ratio))))
    best = None
    for d in range(0, 7):
        for p in (pos - d, pos + d):
            if 1 <= p <= n - 1 and text[p - 1] in SNAP:
                best = p
                break
        if best:
            break
    return best or pos


def pieces_for_cue(a, b, turns, min_piece):
    """Split [a,b] at turn edges. Returns [(start, end, name or None)] merged; pieces shorter than min_piece join a neighbour."""
    edges = sorted({a, b} | {x for t in turns for x in (t[0], t[1]) if a < x < b})
    raw = []
    for s, e in zip(edges, edges[1:]):
        names = speaker_at(turns, (s + e) / 2)
        raw.append([s, e, names[0] if names else None, len(names) > 1])
    merged = []
    for p in raw:
        if merged and merged[-1][2] == p[2]:
            merged[-1][1] = p[1]
            merged[-1][3] = merged[-1][3] or p[3]
        else:
            merged.append(p)
    changed = True
    while changed and len(merged) > 1:
        changed = False
        for i, p in enumerate(merged):
            if p[1] - p[0] < min_piece:
                j = i - 1 if i > 0 else i + 1
                if i > 0 and i + 1 < len(merged) and (merged[i + 1][1] - merged[i + 1][0]) > (merged[i - 1][1] - merged[i - 1][0]):
                    j = i + 1
                q = merged[j]
                q[0], q[1] = min(q[0], p[0]), max(q[1], p[1])
                del merged[i]
                changed = True
                break
        k = 0
        while k + 1 < len(merged):
            if merged[k][2] == merged[k + 1][2]:
                merged[k][1] = merged[k + 1][1]
                merged[k][3] = merged[k][3] or merged[k + 1][3]
                del merged[k + 1]
                changed = True
            else:
                k += 1
    return [(p[0], p[1], p[2], p[3]) for p in merged]


def label_cues(cues, turns, min_piece=0.6):
    """Return (out, rows) with out = [(start, end, name or None, text)] and rows for the report."""
    out, rows = [], []
    for i, (a, b, text) in enumerate(cues, 1):
        flat = text.replace("\n", "")
        ps = pieces_for_cue(a, b, turns, min_piece)
        notes = []
        if len(ps) == 1:
            name = ps[0][2]
            if name is None:
                notes.append("未被任何轮次覆盖")
            if ps[0][3]:
                notes.append("落在重叠轮次，按先开始的算")
            out.append((a, b, name, text))
            rows.append((i, K.ts(a), K.ts(b), name or "", "；".join(notes)))
            continue
        flat_text = text.replace("\n", " ")
        pos_done = a
        remaining = flat_text
        for k, (s, e, name, ov) in enumerate(ps):
            if k == len(ps) - 1:
                part = remaining
            else:
                ratio = (e - pos_done) / (b - pos_done) if b - pos_done > 0 else 1.0
                cut = snap_cut(remaining, min(max(ratio, 0.0), 1.0))
                part, remaining = remaining[:cut], remaining[cut:]
                pos_done = e
            part = part.strip()
            nn = ["跨说话人拆分，文字按时间估算"]
            if name is None:
                nn.append("该段未被任何轮次覆盖")
            if ov:
                nn.append("落在重叠轮次")
            out.append((s, e, name, part))
            rows.append((i, K.ts(s), K.ts(e), name or "", "；".join(nn)))
    return out, rows


def fmt(name, text, style, prev):
    if not name:
        return text
    if style == "bracket":
        return "【%s】%s" % (name, text)
    if style == "dash":
        return ("- " + text) if name != prev else text
    return "%s：%s" % (name, text)


def squash(s):
    return re.sub(r"\s+", "", s)


def cmd_check(a):
    turns, problems = read_turns(a.turns)
    for p in problems:
        print("问题：" + p)
    if not turns:
        raise K.KitError("轮次文件里没有读到有效的行。")
    names = sorted({t[2] for t in turns})
    ov = turn_notes(turns)
    for n in ov:
        print("提醒：" + n)
    gaps = [(turns[i + 1][0] - turns[i][1]) for i in range(len(turns) - 1) if turns[i + 1][0] > turns[i][1]]
    print("%s：%d 个轮次，%d 位说话人（%s），%d 处重叠，%d 处空档" % (os.path.basename(a.turns), len(turns), len(names), "、".join(names), len(ov), len(gaps)))
    if a.srt:
        cues = read_cues(a.srt)
        out, rows = label_cues(cues, turns)
        unc = [r for r in rows if "未被任何轮次覆盖" in r[4] or "未被任何轮次" in r[4]]
        spl = len({r[0] for r in rows if "跨说话人" in r[4]})
        print("对照 %s：%d 条字幕，%d 处需要跨说话人拆分，%d 段没被轮次覆盖" % (os.path.basename(a.srt), len(cues), spl, len(unc)))
    return 1 if problems else 0


def cmd_label(a):
    cues = read_cues(a.srt)
    turns, problems = read_turns(a.turns)
    if problems:
        for p in problems:
            print("问题：" + p, file=sys.stderr)
        raise K.KitError("轮次文件有 %d 行读不懂，请先改好（可用 check 检查）。" % len(problems))
    if not turns:
        raise K.KitError("轮次文件里没有读到有效的行。")
    out, rows = label_cues(cues, turns, a.min_piece)
    # the text must survive: pieces of one cue, joined, equal the original text
    by_cue = {}
    for (idx, *_), (s, e, name, text) in zip(rows, out):
        by_cue.setdefault(idx, []).append(text)
    for i, (_, _, t) in enumerate(cues, 1):
        if squash("".join(by_cue[i])) != squash(t):
            raise K.KitError("第 %d 条字幕拆分后文字对不上原文，已停止。" % i)
    os.makedirs(a.output, exist_ok=True)
    final, prev = [], None
    for s, e, name, text in out:
        final.append((s, e, fmt(name, text, a.style, prev)))
        prev = name
    path = os.path.join(a.output, "labeled.srt")
    K.write_srt(path, final)
    back = read_cues(path)
    if len(back) != len(final) or any(abs(x[0] - y[0]) > 0.002 or abs(x[1] - y[1]) > 0.002 for x, y in zip(back, final)):
        raise K.KitError("写出的 labeled.srt 回读核对不一致，已停止。")
    with open(os.path.join(a.output, "label_report.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["原字幕序号", "开始", "结束", "说话人", "备注"])
        w.writerows(rows)
    stats, order = {}, []
    for s, e, name, text in out:
        k = name or "（未标）"
        if k not in stats:
            stats[k] = [0, 0.0, 0]
            order.append(k)
        stats[k][0] += 1
        stats[k][1] += e - s
        stats[k][2] += len(squash(text))
    with open(os.path.join(a.output, "speakers.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["说话人", "字幕条数", "说话秒数", "字数"])
        for k in order:
            w.writerow([k, stats[k][0], "%.1f" % stats[k][1], stats[k][2]])
    blocks = []
    for s, e, name, text in out:
        k = name or "（未标）"
        if blocks and blocks[-1][0] == k:
            blocks[-1][2] += (" " if re.search(r"[A-Za-z0-9]$", blocks[-1][2]) else "") + text
        else:
            blocks.append([k, s, text])
    with open(os.path.join(a.output, "speaker_transcript.txt"), "w", encoding="utf-8") as f:
        for k, s, text in blocks:
            f.write("%s  %s\n%s\n\n" % (k, K.ts(s)[:8], text))
    split_n = len({r[0] for r in rows if "跨说话人" in r[4]})
    unc = sum(1 for r in rows if "未被任何轮次" in r[4] or "未覆盖" in r[4])
    for k in order:
        print("%s：%d 条，%.1f 秒，%d 字" % (k, stats[k][0], stats[k][1], stats[k][2]))
    print("原字幕 %d 条 → 写出 %d 条（其中 %d 条因跨说话人被拆开，文字按时间估算，请抽查）；%d 条/段没被任何轮次覆盖" % (len(cues), len(final), split_n, unc))
    print("已写入 %s、label_report.csv、speakers.csv、speaker_transcript.txt；文字与原文逐条核对一致" % path)
    for n in turn_notes(turns):
        print("提醒：" + n)
    return 0


DEMO = [(0.0, 4.0, "欢迎来到本期访谈，今天请到了一位做字幕工具的朋友。"), (4.5, 9.0, "大家好，我是做开源字幕工具的，很高兴来聊聊。"),
        (9.5, 14.0, "先说说你们最近遇到的最大麻烦是什么？"), (14.5, 22.0, "最麻烦的是两个人说话经常叠在一起，对，就是话赶话。"),
        (22.5, 27.0, "那你们现在怎么处理这种情况呢？"), (27.5, 33.0, "先标好谁在什么时候说话，再去整理字幕。"),
        (33.5, 38.0, "这个办法听起来很朴素，但是好用。感谢分享。")]
DEMO_TURNS = """# 开始 结束 名字（时间可写 m:ss 或 秒数；每行一个轮次；下面是示例）
0:00 0:04.2 主持人
0:04.2 0:09.2 嘉宾
0:09.2 0:14.2 主持人
14.2 19.4 嘉宾
19.4-27.2 主持人
27.2 到 33.2 嘉宾
33.2 38 主持人
"""


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "demo_interview.srt"), DEMO)
    open(os.path.join(a.output, "demo_turns.txt"), "w", encoding="utf-8").write(DEMO_TURNS)
    print("wrote %s（demo_interview.srt 7 条、demo_turns.txt 7 个轮次，示例；第 4 条里嘉宾和主持人先后说话，会被拆成两条）" % a.output)
    return 0


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "transcript.srt")
    if a.dry_run:
        K.write_srt(p, DEMO)
        print("wrote %s（%d 条，示例字幕）  [dry-run：未调用接口]" % (p, len(DEMO)))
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
    assert squash("a b\nc") == "abc"
    turns = [(0.0, 5.0, "甲"), (5.0, 10.0, "乙")]
    out, rows = label_cues([(1.0, 4.0, "你好。"), (4.0, 8.0, "先说前半句，再说后半句。"), (11.0, 12.0, "无人")], turns, 0.6)
    assert out[0][2] == "甲" and len(out) == 4, out
    assert out[1][2] == "甲" and out[2][2] == "乙", out
    assert squash(out[1][3] + out[2][3]) == "先说前半句，再说后半句。", out
    assert out[3][2] is None
    d = tempfile.mkdtemp()
    open(d + "/t.txt", "w", encoding="utf-8").write("0:00 0:05 甲\n5 到 10 乙\n坏行\n")
    t, p = read_turns(d + "/t.txt")
    assert len(t) == 2 and len(p) == 1
    assert fmt("甲", "x", "dash", "甲") == "x" and fmt("乙", "x", "dash", "甲") == "- x"
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_speaker.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="speaker_demo"); d.set_defaults(fn=cmd_demo)
    t = s.add_parser("transcribe"); t.add_argument("media", nargs="?"); t.add_argument("-o", "--output", default="speaker_in")
    t.add_argument("--dry-run", action="store_true"); t.set_defaults(fn=cmd_transcribe)
    c = s.add_parser("check"); c.add_argument("turns"); c.add_argument("--srt"); c.set_defaults(fn=cmd_check)
    l = s.add_parser("label"); l.add_argument("srt"); l.add_argument("turns"); l.add_argument("-o", "--output", default="speaker_out")
    l.add_argument("--style", choices=["prefix", "bracket", "dash"], default="prefix")
    l.add_argument("--min-piece", type=float, default=0.6); l.set_defaults(fn=cmd_label)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
