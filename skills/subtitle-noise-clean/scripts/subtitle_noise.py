#!/usr/bin/env python3
"""Subtitle sound-tag cleaner (字幕杂音条目清理): in an SRT/WebVTT file delete cues that hold only a sound tag
（音乐）[掌声] (laughs) ♪ or only laughing/coughing (哈哈哈 咳咳), and strip such a tag from the start or end of a cue that also has speech.
Kept cues keep their own timestamps; the input file is never modified. Lines that look like AI chat residue are only FLAGGED, never deleted.

  python3 scripts/subtitle_noise.py selftest
  python3 scripts/subtitle_noise.py transcribe MEDIA -o OUT [--dry-run]   # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_noise.py demo -o DIR                            # DIR/raw.srt (fictional), no key, no network
  python3 scripts/subtitle_noise.py scan SRT -o OUT                        # report only: changes.csv, flags.csv, report.md
  python3 scripts/subtitle_noise.py clean SRT -o OUT                       # also writes OUT/clean.srt
  python3 scripts/subtitle_noise.py verify SRT -o OUT                      # clean.srt matches a fresh clean, kept timestamps equal

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.0, 2.5, "[音乐]"),
    (2.6, 6.0, "大家好，今天讲一下字幕里的杂音条目。"),
    (6.1, 8.0, "（掌声）"),
    (8.1, 12.0, "【笑声】先看第一步，打开文件"),
    (12.1, 14.0, "哈哈哈哈"),
    (14.1, 18.0, "然后导出字幕，记得检查结尾 (咳嗽)"),
    (18.1, 20.0, "♪ ♪"),
    (20.1, 24.0, "以下是为您生成的字幕初稿："),
    (24.1, 28.0, "最后保存，谢谢大家"),
]
TAG = r"(?:\[[^\[\]]{1,12}\]|［[^［］]{1,12}］|【[^【】]{1,12}】|\([^()]{1,12}\)|（[^（）]{1,12}）)"
SOUND_WORDS = ("音乐", "掌声", "笑声", "咳嗽", "鼓掌", "欢呼", "叹气", "噪音", "背景音", "音效", "沉默", "静音", "music", "applause", "laughs", "laughter", "cough", "coughs", "noise", "silence", "sigh")
LAUGH = re.compile(r"^[哈呵嘿嘻咳呃嗯啊哦噢呼]{2,}$")
NOTE = re.compile(r"^[♪♫♬\s]+$")
RESIDUE = re.compile(r"(以下是(?:为您|为你|我)?[^，。]{0,8}(?:生成|整理|翻译)|为您生成|作为(?:一个)?AI|希望(?:这|对你|对您)[^，。]{0,6}帮助|Sure, here|Here is the|Here are the|as an AI)", re.I)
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



def is_sound_tag(t):
    m = re.fullmatch(TAG, t)
    if not m:
        return False
    inner = t[1:-1].strip().lower()
    return any(w in inner for w in SOUND_WORDS)


def strip_edge_tags(t):
    removed = []
    for _ in range(3):
        m = re.match(r"^(%s)\s*(.*)$" % TAG, t)
        if m and is_sound_tag(m.group(1)):
            removed.append(m.group(1)); t = m.group(2); continue
        m = re.match(r"^(.*?)\s*(%s)$" % TAG, t)
        if m and is_sound_tag(m.group(2)):
            removed.append(m.group(2)); t = m.group(1); continue
        break
    return t.strip(), removed


def classify(t):
    """returns (action, new_text, note)"""
    s = t.strip()
    if not s:
        return "delete", "", "空条"
    if is_sound_tag(s):
        return "delete", "", "整条只有音效标记"
    if NOTE.match(s):
        return "delete", "", "整条只有音符"
    if LAUGH.match(s):
        return "delete", "", "整条只有笑声咳嗽语气"
    new, removed = strip_edge_tags(s)
    if removed and not new:
        return "delete", "", "整条只有音效标记"
    if removed:
        return "strip", new, "去掉开头或结尾的音效标记 " + " ".join(removed)
    return "keep", s, ""


def analyse(cues):
    out, changes, flags = [], [], []
    for i, (a, b, t) in enumerate(cues, 1):
        act, new, note = classify(t)
        if act == "delete":
            changes.append((i, "删除整条", t, "", note))
            continue
        if act == "strip":
            changes.append((i, "去掉标记", t, new, note))
        if RESIDUE.search(new):
            flags.append((i, new[:20], "像 AI 助手的交互提示语，只标记，不替你删除，请自己决定"))
        out.append((a, b, new))
    return out, changes, flags


def md_safe(s):
    return s.replace("|", "/").replace("`", "'")


def csv_safe(x):
    x = str(x)
    return "'" + x if x[:1] in "=+-@" else x


def write_report(a, cues, out, changes, flags):
    os.makedirs(a.output, exist_ok=True)
    for name, head, rows in (("changes.csv", ["cue", "action", "before", "after", "reason"], changes),
                             ("flags.csv", ["cue", "text", "note"], flags)):
        with open(os.path.join(a.output, name), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(head)
            w.writerows([[csv_safe(c) for c in r] for r in rows])
    dele = sum(1 for c in changes if c[1] == "删除整条")
    md = ["# 字幕杂音条目清理报告", "", "字幕 %d 条；整条删除 %d 条，去掉开头结尾音效标记 %d 条，保留 %d 条；另有 %d 处只标记。" % (len(cues), dele, len(changes) - dele, len(out), len(flags)), ""]
    for c, act, b, n, why in changes[:15]:
        md.append("- 第 %d 条 %s：%s → %s（%s）" % (c, act, md_safe(b), md_safe(n) or "（无）", why))
    for c, w, note in flags[:10]:
        md.append("- 第 %d 条 标记“%s”：%s" % (c, md_safe(w), note))
    md += ["", "只处理整条是音效标记、音符、纯笑声咳嗽的条目，以及夹在有台词条目开头结尾的音效标记；有台词的条目文字不改。保留下来的每条起止时间原样不动，删除后前后会留出空隙。原字幕没有被修改。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_scan(a):
    cues = read_subs(a.srt)
    out, changes, flags = analyse(cues)
    write_report(a, cues, out, changes, flags)
    print("字幕 %d 条，会删除或修改 %d 条，保留 %d 条，另有 %d 处只标记" % (len(cues), len(changes), len(out), len(flags)))
    for c, act, b, n, why in changes[:8]:
        print("  第 %d 条 %s：%s → %s" % (c, act, b, n or "（无）"))
    print("明细见 %s/changes.csv、flags.csv" % a.output)
    return 0


def cmd_clean(a):
    cmd_scan(a)
    out = analyse(read_subs(a.srt))[0]
    K.write_srt(os.path.join(a.output, "clean.srt"), out)
    print("已写出 %s/clean.srt（%d 条）；原文件未改动" % (a.output, len(out)))
    return 0


def cmd_verify(a):
    cues = read_subs(a.srt)
    out = analyse(cues)[0]
    p = os.path.join(a.output, "clean.srt")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 clean" % p)
    got = read_subs(p)
    r = lambda L: [(round(x, 2), round(y, 2), t) for x, y, t in L]
    if r(out) != r(got):
        print("不一致：clean.srt 与重新清理的结果不同（原字幕可能改过，请重新 clean）")
        return 1
    orig = {(round(x, 2), round(y, 2)) for x, y, _ in cues}
    if any((round(x, 2), round(y, 2)) not in orig for x, y, _ in got):
        print("时间轴被改动")
        return 1
    print("核对通过：clean.srt 共 %d 条（原 %d 条），与重新清理一致，保留的每条起止时间与原字幕相同" % (len(got), len(cues)))
    return 0

def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "raw.srt"), SAMPLE)
    print("已写出示例：%s/raw.srt（虚构字幕，夹着音效标记）" % a.output)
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
    assert classify("[音乐]")[0] == "delete"
    assert classify("（掌声）")[0] == "delete"
    assert classify("哈哈哈哈")[0] == "delete"
    assert classify("♪ ♪")[0] == "delete"
    assert classify("【笑声】先看第一步")[:2] == ("strip", "先看第一步")
    assert classify("检查结尾 (咳嗽)")[:2] == ("strip", "检查结尾")
    assert classify("这是（重点）内容")[0] == "keep"
    assert classify("（他说）你好")[0] == "keep"
    assert classify("[Music]")[0] == "delete"
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/raw.srt", output=d + "/o")
    assert cmd_clean(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_noise.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="nz_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="nz_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("scan", cmd_scan), ("clean", cmd_clean), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="nz_out"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
