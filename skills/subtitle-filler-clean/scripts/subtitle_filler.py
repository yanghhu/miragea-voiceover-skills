#!/usr/bin/env python3
"""Subtitle filler cleaner (字幕口头禅清理): clean machine-made SRT/WebVTT (for example speech-recognition output) of spoken filler
syllables and stutters, without touching the original file. Removes filler syllables at the start of a cue or after a comma
(嗯 呃 额 啊 哦 and English um/uh/er), drops cues that contain nothing else, collapses immediate repeats such as 然后然后 or 就是就是,
and only FLAGS (never edits) ambiguous words such as 那个 这个 就是 然后 that may be real content.
Reads files only (except `transcribe`).

  python3 scripts/subtitle_filler.py selftest
  python3 scripts/subtitle_filler.py transcribe MEDIA -o OUT [--dry-run]   # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_filler.py demo -o DIR                            # DIR/raw.srt (fictional machine subtitles), no key, no network
  python3 scripts/subtitle_filler.py scan SRT -o OUT                        # report only: changes.csv, flags.csv, report.md
  python3 scripts/subtitle_filler.py clean SRT -o OUT                       # also writes OUT/clean.srt (the input is never modified)
  python3 scripts/subtitle_filler.py verify SRT -o OUT                      # clean.srt matches a fresh clean; strict exit code

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.0, 1.2, "嗯，"),
    (1.3, 4.0, "呃，大家好，今天我们来讲一下导出字幕。"),
    (4.1, 7.0, "然后然后，打开设置，就是就是找到导出按钮。"),
    (7.1, 9.0, "啊"),
    (9.1, 12.0, "那个，点一下那个，导出就好了。"),
    (12.1, 15.0, "Um, then you choose the format, uh, and save it."),
    (15.1, 17.5, "嗯嗯，好，今天就到这里。"),
]
FILL_ZH = "嗯呃额啊哦唔"
LEAD = re.compile(r"^[\s，,、。.…]*(?:[%s]+[\s，,、。.…]*)+" % FILL_ZH)
MID = re.compile(r"(?<=[，,、])[%s]+[，,、]?" % FILL_ZH)
EN = re.compile(r"\b(?:um+|uh+|er+|erm)\b[,.]?\s*", re.I)
REPEAT = re.compile(r"(然后|就是|那个|这个|所以|对对|嗯嗯)\1+")
FLAGS = ("那个", "这个", "就是", "然后", "其实", "反正")


class Err(Exception):
    pass


def ts_parse(s):
    m = re.match(r"\s*(?:(\d+):)?(\d+):(\d+)(?:[,.](\d+))?", s)
    if not m:
        raise Err("时间轴格式不对：%s" % s.strip()[:40])
    frac = m.group(4) or "0"
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(frac) / (10 ** len(frac))


def read_subs(path):
    if not os.path.isfile(path):
        raise Err("找不到字幕文件：%s" % path)
    try:
        raw = open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    except UnicodeDecodeError:
        raise Err("字幕不是 UTF-8 编码，请另存为 UTF-8：%s" % path)
    cues = []
    for block in re.split(r"\n\s*\n", raw.strip()):
        lines = block.split("\n")
        idx = next((i for i, x in enumerate(lines) if "-->" in x), None)
        if idx is None:
            continue
        a, b = lines[idx].split("-->")[:2]
        cues.append((ts_parse(a), ts_parse(b.split()[0] if b.split() else b), " ".join(x.strip() for x in lines[idx + 1:] if x.strip())))
    if not cues:
        raise Err("没有读到字幕：%s" % path)
    return cues


def clean_text(t):
    """Return cleaned text and the list of what was done."""
    done = []
    o = t
    t2 = REPEAT.sub(lambda m: m.group(1), t)
    if t2 != t:
        done.append("合并重复口头语")
    t = t2
    t2 = LEAD.sub("", t)
    if t2 != t:
        done.append("去掉句首语气词")
    t = t2
    t2 = MID.sub("", t)
    if t2 != t:
        done.append("去掉逗号后语气词")
    t = t2
    t2 = EN.sub("", t)
    if t2 != t:
        done.append("去掉英文 um/uh")
    t = t2
    t = re.sub(r"[，,、]{2,}", "，", t).strip()
    t = re.sub(r"^[，,、\s]+", "", t)
    t = re.sub(r"\s{2,}", " ", t)
    if t and t[0].islower() and o[:1].isupper():
        t = t[0].upper() + t[1:]
    if not re.sub(r"[\W_]", "", t):
        t = ""
    return t, done


def analyse(cues):
    out, changes, flags = [], [], []
    for i, (a, b, t) in enumerate(cues, 1):
        new, done = clean_text(t)
        if not new:
            changes.append((i, "整条删除", t, ""))
            continue
        if done:
            changes.append((i, "、".join(done), t, new))
        for w in FLAGS:
            n = new.count(w)
            if n >= 2:
                flags.append((i, w, "同一条里出现 %d 次，可能是口头禅，也可能是真内容，请自己看" % n))
        out.append((a, b, new))
    return out, changes, flags


def md_safe(s):
    return s.replace("|", "/").replace("`", "'")


def write_report(a, cues, out, changes, flags):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "changes.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cue", "action", "before", "after"])
        w.writerows(changes)
    with open(os.path.join(a.output, "flags.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cue", "word", "note"])
        w.writerows(flags)
    dropped = sum(1 for c in changes if c[1] == "整条删除")
    md = ["# 字幕口头禅清理报告", "", "原字幕 %d 条，清理后 %d 条；改动 %d 条（其中整条删除 %d 条），另有 %d 处只标记不修改。" % (len(cues), len(out), len(changes), dropped, len(flags)), ""]
    for c, act, b, n in changes[:15]:
        md.append("- 第 %d 条 %s：%s → %s" % (c, act, md_safe(b), md_safe(n) or "（删除）"))
    for c, w, note in flags[:10]:
        md.append("- 第 %d 条 标记“%s”：%s" % (c, w, note))
    md += ["", "这是按固定规则做的清理，不是改写：只去掉语气词和连续重复，不会改动其他用词；“那个、就是、然后”这类词可能是真内容，所以只标记。整条删除后时间轴不补齐，相邻字幕保持原来的起止时间。原字幕文件没有被修改，请对着 changes.csv 自己确认。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_scan(a):
    cues = read_subs(a.srt)
    out, changes, flags = analyse(cues)
    write_report(a, cues, out, changes, flags)
    print("原字幕 %d 条，清理后会剩 %d 条，会改动 %d 条，另有 %d 处只标记" % (len(cues), len(out), len(changes), len(flags)))
    for c, act, b, n in changes[:8]:
        print("  第 %d 条 %s：%s → %s" % (c, act, b, n or "（删除）"))
    print("明细见 %s/changes.csv 和 %s/flags.csv" % (a.output, a.output))
    return 0


def cmd_clean(a):
    cmd_scan(a)
    cues = read_subs(a.srt)
    out, _, _ = analyse(cues)
    K.write_srt(os.path.join(a.output, "clean.srt"), out)
    print("已写出 %s/clean.srt（%d 条）；原文件未改动" % (a.output, len(out)))
    return 0


def cmd_verify(a):
    cues = read_subs(a.srt)
    out, _, _ = analyse(cues)
    p = os.path.join(a.output, "clean.srt")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 clean" % p)
    got = read_subs(p)
    want = [(round(x, 2), round(y, 2), t) for x, y, t in out]
    have = [(round(x, 2), round(y, 2), t) for x, y, t in got]
    if want != have:
        print("不一致：clean.srt 与重新清理的结果不同（原字幕可能改过，请重新 clean）")
        return 1
    bad = [i + 1 for i, c in enumerate(got) if c[1] <= c[0] or (i and c[0] < got[i - 1][1] - 1e-6)]
    if bad:
        print("时间轴有问题的条：%s" % bad)
        return 1
    print("核对通过：clean.srt 共 %d 条，与重新清理一致，时间轴保持原样；原字幕 %d 条未被改动" % (len(got), len(cues)))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "raw.srt"), SAMPLE)
    print("已写出示例：%s/raw.srt（虚构的机器识别字幕，含语气词和重复）" % a.output)
    return 0


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "recognized.srt")
    if a.dry_run:
        K.write_srt(p, SAMPLE)
        print("wrote %s（%d 条，示例字幕）  [dry-run：未调用接口]" % (p, len(SAMPLE)))
        return 0
    K.require_key(False)
    if not a.media or not os.path.isfile(a.media):
        raise K.KitError("找不到音视频文件：%s" % a.media)
    if os.path.exists(p):
        os.remove(p)
    r = subprocess.run([sys.executable, K.CLIENT, "recognize", "--file", a.media, "--wait", "--subtitle-format", "srt", "--output", p],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write((r.stdout + r.stderr)[-600:] + "\n")
        raise SystemExit(r.returncode or 1)
    print("wrote %s" % p)
    return 0


def cmd_selftest(a):
    t, d = clean_text("呃，大家好")
    assert t == "大家好", t
    t, d = clean_text("然后然后，打开设置")
    assert t == "然后，打开设置", t
    t, d = clean_text("Um, then you choose")
    assert t == "Then you choose", t
    assert clean_text("啊")[0] == ""
    assert clean_text("好的，我们开始")[0] == "好的，我们开始"
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/raw.srt", output=d + "/o")
    assert cmd_clean(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_filler.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="filler_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="filler_out"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("scan", cmd_scan), ("clean", cmd_clean), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="filler_out"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
