#!/usr/bin/env python3
"""Subtitle repair (字幕修复): read a damaged or sloppy SRT leniently, list what is wrong, and write a clean SRT plus a report.

  python3 scripts/subtitle_repair.py selftest
  python3 scripts/subtitle_repair.py demo -o OUT                 # writes a deliberately damaged demo SRT, no key, no network
  python3 scripts/subtitle_repair.py transcribe MEDIA -o OUT [--dry-run]
  python3 scripts/subtitle_repair.py check SRT [--max-sec 10] [--max-chars 84]
  python3 scripts/subtitle_repair.py fix SRT -o OUT [--min-gap 0.0] [--max-sec 10] [--max-chars 84]

The reader accepts: a UTF-8 byte order mark, CRLF or CR line ends, a file in UTF-8 or (as a fallback) GB18030, time stamps
written with a dot instead of a comma, one-digit fields, missing hours, a single dash arrow, cues that are not separated by a
blank line, wrong or repeated index numbers, and simple tags such as bold or font. check lists problems and changes nothing:
index numbers that do not run 1,2,3, empty cues, a start time later than the end time, a cue that ends after the next one
starts, cues out of order, identical neighbouring cues, and cues longer than --max-sec seconds or --max-chars characters.
fix writes repaired.srt (sorted by start time, empty cues dropped, start and end swapped when reversed, an overlap resolved by
moving the earlier end back to the later start minus --min-gap, numbers 1..N, standard 00:00:00,000 time stamps, UTF-8 without
a byte order mark, LF line ends) and fix_report.md that lists every change; it re-reads repaired.srt and compares the
cue count and text with what it kept. It never rewrites wording, translates, or guesses a missing time: a cue whose times
cannot be read is reported and left out. Overlong cues are only reported. transcribe calls the official client's recognize
(srt) and needs a key; with --dry-run it writes a demo file and needs neither a key nor a network. Python 3.9+ standard
library only. MIT licence.
"""
import argparse, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
TS = r"(\d+(?::\d+){1,2}(?:[.,]\d+)?)"
ARROW = re.compile(TS + r"\s*-{1,2}>?\s*" + TS)
DEMO = (
    "\ufeff1\r\n00:00:00.500 --> 00:00:03.000\r\n大家好，欢迎收看今天的视频。\r\n"
    "1\r\n00:00:02,800 --> 00:00:06,400\r\n这一期讲怎么修好打不开的字幕文件。\r\n"
    "00:07,000 --> 00:06,000\r\n这一条的开始和结束写反了。\r\n"
    "9\r\n00:00:08,000 --> 00:00:09,000\r\n\r\n"
    "4\r\n00:00:10,000 --> 00:00:12,500\r\n先看编号，再看时间。\r\n"
    "5\r\n00:00:10,000 --> 00:00:12,500\r\n先看编号，再看时间。\r\n"
    "6\r\n0:0:13,000 -> 0:0:15,500\r\n<b>最后</b>导出干净的 SRT。\r\n"
)
SAMPLE = [(0.5, 3.0, "大家好，欢迎收看今天的视频。"), (3.4, 6.4, "这一期讲怎么修好打不开的字幕文件。"), (6.5, 8.0, "先看编号，再看时间。"), (10.0, 12.5, "最后导出干净的 SRT。")]


def sec(s):
    s = s.replace(",", ".")
    parts = s.split(":")
    v = 0.0
    for p in parts:
        v = v * 60 + float(p)
    return v


def decode(raw):
    if raw.startswith(b"\xef\xbb\xbf"):
        return raw[3:].decode("utf-8"), "UTF-8（带 BOM）"
    try:
        return raw.decode("utf-8"), "UTF-8"
    except UnicodeDecodeError:
        try:
            return raw.decode("gb18030"), "GB18030（已转成 UTF-8）"
        except UnicodeDecodeError:
            raise K.KitError("文件不是 UTF-8 也不是 GB18030，无法读取，请另存为 UTF-8。")


def parse(path):
    """-> (cues, enc, notes). cue = dict(idx, a, b, text, order)"""
    txt, enc = decode(open(path, "rb").read())
    txt = txt.replace("\r\n", "\n").replace("\r", "\n")
    lines = txt.split("\n")
    heads = [i for i, l in enumerate(lines) if ARROW.search(l)]
    if not heads:
        raise K.KitError("没有读到任何时间轴行（形如 00:00:01,000 --> 00:00:02,000）：%s 不是 SRT 文件。可先运行 demo 看示例。" % path)
    cues, bad = [], []
    for n, h in enumerate(heads):
        end = heads[n + 1] if n + 1 < len(heads) else len(lines)
        idx = None
        body_end = end
        if n + 1 < len(heads) and end - 1 > h and re.fullmatch(r"\s*\d+\s*", lines[end - 1]):
            body_end = end - 1
        if h > 0 and re.fullmatch(r"\s*\d+\s*", lines[h - 1]):
            idx = int(lines[h - 1])
        body = [re.sub(r"</?[a-zA-Z][^>]*>|\{\\[^}]*\}", "", l).strip() for l in lines[h + 1:body_end]]
        body = [l for l in body if l]
        m = ARROW.search(lines[h])
        try:
            a, b = sec(m.group(1)), sec(m.group(2))
        except ValueError:
            bad.append(h + 1)
            continue
        cues.append(dict(idx=idx, a=a, b=b, text="\n".join(body), order=len(cues) + 1, line=h + 1))
    return cues, enc, bad


def ts(x):
    return K.ts(x)


def problems(cues, max_sec, max_chars):
    rows = []
    prev_idx = 0
    for n, c in enumerate(cues, 1):
        if c["idx"] != n:
            rows.append((n, "编号", "写的是 %s，应为 %d" % (c["idx"] if c["idx"] is not None else "空", n)))
        if not c["text"]:
            rows.append((n, "空条", "没有文字"))
        if c["b"] < c["a"]:
            rows.append((n, "时间倒挂", "开始 %s 晚于结束 %s" % (ts(c["a"]), ts(c["b"]))))
        elif c["b"] == c["a"]:
            rows.append((n, "时长为零", "开始等于结束"))
        if c["b"] - c["a"] > max_sec:
            rows.append((n, "显示过久", "%.1f 秒，超过 %.1f" % (c["b"] - c["a"], max_sec)))
        if max(len(l) for l in (c["text"].split("\n") or [""])) > max_chars:
            rows.append((n, "行过长", "单行超过 %d 个字符" % max_chars))
        if n > 1:
            p = cues[n - 2]
            if c["a"] < p["a"]:
                rows.append((n, "顺序", "开始时间早于上一条"))
            elif c["a"] < p["b"] and p["b"] >= p["a"]:
                rows.append((n, "重叠", "与上一条重叠 %.3f 秒" % (p["b"] - c["a"])))
            if c["text"] and c["text"] == p["text"] and abs(c["a"] - p["a"]) < 0.01:
                rows.append((n, "重复", "与上一条文字和时间完全相同"))
    return rows


def cmd_check(a):
    cues, enc, bad = parse(a.srt)
    print("编码 %s；读到 %d 条字幕%s" % (enc, len(cues), ("；第 %s 行时间读不出" % "、".join(map(str, bad))) if bad else ""))
    rows = problems(cues, a.max_sec, a.max_chars)
    for n, kind, note in rows:
        print("  第 %d 条 %s：%s" % (n, kind, note))
    print("问题 %d 处" % len(rows) if rows else "没有发现问题")
    return 0


def repair(cues, min_gap):
    log = []
    kept = []
    for c in cues:
        c = dict(c)
        if not c["text"]:
            log.append("删除空条（原第 %d 条，%s）" % (c["order"], ts(c["a"])))
            continue
        if c["b"] < c["a"]:
            c["a"], c["b"] = c["b"], c["a"]
            log.append("原第 %d 条开始结束对调" % c["order"])
        kept.append(c)
    srt = sorted(kept, key=lambda x: (x["a"], x["order"]))
    if [c["order"] for c in srt] != [c["order"] for c in kept]:
        log.append("按开始时间重新排序")
    out = []
    for c in srt:
        if out and c["text"] == out[-1]["text"] and abs(c["a"] - out[-1]["a"]) < 0.01:
            log.append("删除与上一条完全重复的字幕（%s）" % ts(c["a"]))
            continue
        out.append(c)
    for i in range(1, len(out)):
        p, c = out[i - 1], out[i]
        if c["a"] < p["b"]:
            new_end = c["a"] - min_gap
            if new_end <= p["a"]:
                new_end = p["a"] + 0.001
                log.append("原第 %d 条与下一条重叠过多，只能保留 1 毫秒显示，请人工处理" % p["order"])
            else:
                log.append("原第 %d 条结束 %s 提前到 %s（让出重叠）" % (p["order"], ts(p["b"]), ts(new_end)))
            p["b"] = new_end
    return out, log


def cmd_fix(a):
    cues, enc, bad = parse(a.srt)
    rows = problems(cues, a.max_sec, a.max_chars)
    out, log = repair(cues, a.min_gap)
    if not out:
        raise K.KitError("修复后没有剩下任何字幕。")
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "repaired.srt")
    K.write_srt(p, [(c["a"], c["b"], c["text"]) for c in out])
    back, _, _ = parse(p)
    same = len(back) == len(out) and all(b["text"] == c["text"] and abs(b["a"] - c["a"]) < 0.002 and abs(b["b"] - c["b"]) < 0.002 for b, c in zip(back, out))
    left = problems(back, a.max_sec, a.max_chars)
    md = ["# 字幕修复报告", "", "原文件编码 %s；读到 %d 条，修复后 %d 条。" % (enc, len(cues), len(out)), ""]
    if bad:
        md += ["时间读不出而未收入的条目所在行：%s。" % "、".join(map(str, bad)), ""]
    md += ["## 发现的问题（%d 处）" % len(rows), ""] + (["- 第 %d 条 %s：%s" % r for r in rows] or ["- 无"]) + ["", "## 做了哪些改动", ""] + (["- " + x for x in log] or ["- 没有需要改的内容，仅统一了编号与格式"]) + ["", "## 修复后仍需人工看的（只报告，不改）", ""]
    keep = [r for r in left if r[1] in ("显示过久", "行过长", "时长为零")]
    md += ["- 第 %d 条 %s：%s" % r for r in keep] or ["- 无"]
    open(os.path.join(a.output, "fix_report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("OK 回读核对：%d 条，文字和时间%s" % (len(back), "一致" if same else "不一致"))
    print("发现问题 %d 处，改动 %d 项，修复后剩余可疑 %d 处" % (len(rows), len(log), len(keep)))
    for x in log:
        print("  " + x)
    print("已写入 %s、%s" % (p, os.path.join(a.output, "fix_report.md")))
    if not same:
        raise K.KitError("回读核对不一致，请检查源字幕。")
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "broken.srt")
    open(p, "wb").write(DEMO.encode("utf-8"))
    print("wrote %s（故意写坏的示例字幕）" % p)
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
    p = os.path.join(d, "b.srt")
    open(p, "wb").write(DEMO.encode("utf-8"))
    cues, enc, bad = parse(p)
    assert len(cues) == 7 and "BOM" in enc, (len(cues), enc)
    assert abs(cues[0]["a"] - 0.5) < 1e-6 and abs(cues[6]["b"] - 15.5) < 1e-6
    out, log = repair(cues, 0.0)
    assert len(out) == 5, len(out)
    assert all(out[i]["b"] <= out[i + 1]["a"] for i in range(len(out) - 1))
    open(os.path.join(d, "g.srt"), "wb").write("1\n00:00:01,000 --> 00:00:02,000\n你好\n".encode("gb18030"))
    c2, e2, _ = parse(os.path.join(d, "g.srt"))
    assert c2[0]["text"] == "你好" and "GB18030" in e2
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_repair.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo")
    d.add_argument("-o", "--output", default="repair_demo")
    d.set_defaults(fn=cmd_demo)
    t = s.add_parser("transcribe")
    t.add_argument("media", nargs="?")
    t.add_argument("-o", "--output", default="repair_in")
    t.add_argument("--dry-run", action="store_true")
    t.set_defaults(fn=cmd_transcribe)
    for name, fn in (("check", cmd_check), ("fix", cmd_fix)):
        c = s.add_parser(name)
        c.add_argument("srt")
        c.add_argument("--max-sec", type=float, default=10.0)
        c.add_argument("--max-chars", type=int, default=84)
        if name == "fix":
            c.add_argument("--min-gap", type=float, default=0.0)
            c.add_argument("-o", "--output", default="repair_out")
        c.set_defaults(fn=fn)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
