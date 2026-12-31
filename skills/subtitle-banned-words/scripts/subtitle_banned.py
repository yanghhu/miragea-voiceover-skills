#!/usr/bin/env python3
"""Subtitle extreme-word check (字幕极限词检查): list subtitle cues that contain advertising-style absolute words
(最、第一、顶级、国家级、唯一、100%、万能 ...) from a built-in list plus your own word list, so you can review them before publishing.
It only flags. It does NOT decide what is allowed: whether a word is a problem depends on context, platform rules and local law.
`fix --map FILE` rewrites only the words you list as 词=替换词 (empty replacement removes it). Timing never changes, input is never modified.

  python3 scripts/subtitle_banned.py selftest
  python3 scripts/subtitle_banned.py transcribe MEDIA -o OUT [--dry-run]   # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_banned.py demo -o DIR                           # DIR/raw.srt, replace.txt, words.txt (fictional)
  python3 scripts/subtitle_banned.py scan SRT -o OUT [--words FILE]        # flags.csv, review.txt, report.md
  python3 scripts/subtitle_banned.py fix SRT -o OUT --map FILE [--words FILE]   # also fixed.srt, changes.csv
  python3 scripts/subtitle_banned.py verify SRT -o OUT --map FILE          # fixed.srt matches a fresh fix, all times unchanged

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
BUILTIN = ["第一", "最佳", "最好", "最强", "最低价", "最低", "最高", "最大", "最先进", "最优", "最新", "唯一", "首选", "顶级", "顶尖", "极致",
           "国家级", "世界级", "全网最", "史上最", "万能", "绝对", "100%", "百分百", "永久", "根治", "祖传", "无副作用", "零风险", "稳赚", "包过", "保证有效"]
SAMPLE = [
    (0.0, 3.0, "这是全网最低价的课程"),
    (3.1, 6.0, "我们是行业第一，效果100%有保证"),
    (6.1, 9.0, "讲师讲得很清楚，适合新手"),
    (9.1, 12.0, "这款软件是万能的剪辑助手"),
    (12.1, 15.0, "你可以先试用一周再决定"),
]
DEMO_MAP = "# 每行 词=替换词，替换词留空表示删掉该词\n全网最低价=价格很有竞争力\n第一=靠前\n万能的=很灵活的\n"
DEMO_WORDS = "# 你自己的补充词，每行一个\n保证有效\n"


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


def load_lines(path, what):
    out = []
    if path:
        if not os.path.isfile(path):
            raise Err("找不到%s：%s" % (what, path))
        for line in open(path, encoding="utf-8-sig").read().splitlines():
            line = line.strip()
            if line and not line.startswith("#"):
                out.append(line)
    return out


def load_map(path):
    out = {}
    for line in load_lines(path, "替换表"):
        if "=" in line:
            k, v = line.split("=", 1)
            if k.strip():
                out[k.strip()] = v.strip()
    return out


def find_words(cues, extra):
    words = sorted(set(BUILTIN) | set(extra), key=lambda w: (-len(w), w))
    flags = []
    for i, (a, b, t) in enumerate(cues, 1):
        used, hit = t, []
        for w in words:
            if w in used:
                hit.append(w)
                used = used.replace(w, "\x00" * len(w))
        for w in hit:
            flags.append((i, w, t))
    return flags


def apply_map(cues, rep):
    out, changes = [], []
    keys = sorted(rep, key=lambda w: (-len(w), w))
    for i, (a, b, t) in enumerate(cues, 1):
        new = t
        for k in keys:
            new = new.replace(k, rep[k])
        if new != t:
            changes.append((i, "替换", t, new, "按替换表"))
        out.append((a, b, new))
    return out, changes


def md_safe(s):
    s = re.sub(r"[\x00-\x1f\x7f]", " ", str(s))
    for ch, r in (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;"), ("|", "/"), ("`", "'"), ("*", "＊"), ("_", "＿"), ("[", "（"), ("]", "）")):
        s = s.replace(ch, r)
    return s


def csv_safe(x):
    x = re.sub(r"[\x00-\x1f\x7f]", " ", str(x)).lstrip()
    return "'" + x if x[:1] in "=+-@" else x


def write_report(a, cues, flags, changes):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "flags.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cue", "word", "text"])
        w.writerows([[i, csv_safe(wd), csv_safe(t)] for i, wd, t in flags])
    with open(os.path.join(a.output, "changes.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cue", "action", "before", "after", "reason"])
        w.writerows([[csv_safe(c) for c in r] for r in changes])
    words = sorted({wd for _, wd, _ in flags})
    review = ["# 待核对清单：每行 词=替换词（先留空=删掉该词）。保留需要改的行，改好等号右边，再用 --map 传给 fix。"] + ["%s=" % wd for wd in words]
    open(os.path.join(a.output, "review.txt"), "w", encoding="utf-8").write("\n".join(review) + "\n")
    md = ["# 字幕极限词检查报告", "", "字幕 %d 条；%d 条含极限词，共 %d 处；按你的替换表改动 %d 条。" % (len(cues), len({i for i, _, _ in flags}), len(flags), len(changes)), ""]
    for i, wd, t in flags[:15]:
        md.append("- 第 %d 条：%s ——%s" % (i, md_safe(wd), md_safe(t)))
    md += ["", "脚本只标记，不判断是否违规：同一个词放在不同语境里结论可能不同，是否能用请对照平台规则和当地法规，必要时请专业人士确认。字幕时间不变，原字幕没有被修改。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def extra_words(a):
    return load_lines(getattr(a, "words", None), "补充词表")


def cmd_scan(a):
    cues = read_subs(a.srt)
    flags = find_words(cues, extra_words(a))
    rep = load_map(getattr(a, "map", None))
    changes = apply_map(cues, rep)[1] if rep else []
    write_report(a, cues, flags, changes)
    print("字幕 %d 条，%d 条含极限词，共 %d 处" % (len(cues), len({i for i, _, _ in flags}), len(flags)))
    for i, wd, t in flags[:8]:
        print("  第 %d 条：%s" % (i, wd))
    print("待核对清单见 %s/review.txt，明细见 flags.csv" % a.output)
    return 0


def cmd_fix(a):
    if not a.map:
        raise Err("fix 需要 --map 替换表（先用 scan 生成 review.txt，核对并填好替换词后传入）")
    cmd_scan(a)
    out = apply_map(read_subs(a.srt), load_map(a.map))[0]
    K.write_srt(os.path.join(a.output, "fixed.srt"), out)
    print("已写出 %s/fixed.srt（%d 条）；原文件未改动" % (a.output, len(out)))
    return 0


def cmd_verify(a):
    cues = read_subs(a.srt)
    rep = load_map(a.map)
    out = apply_map(cues, rep)[0]
    p = os.path.join(a.output, "fixed.srt")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 fix" % p)
    got = read_subs(p)
    if len(got) != len(cues):
        print("条数不一致：原 %d 条，fixed.srt %d 条" % (len(cues), len(got)))
        return 1
    r = lambda L: [(round(x, 2), round(y, 2), t) for x, y, t in L]
    if r(out) != r(got):
        print("不一致：fixed.srt 与重新替换的结果不同（原字幕可能改过，请重新 fix）")
        return 1
    if any(round(x[0], 2) != round(y[0], 2) or round(x[1], 2) != round(y[1], 2) for x, y in zip(cues, got)):
        print("时间轴被改动：有起点或终点与原字幕不同")
        return 1
    left = [k for k in rep if rep[k] and any(k in t for _, _, t in got)]
    if left:
        print("仍有对照表里的词没改完：%s" % "、".join(left))
        return 1
    print("核对通过：fixed.srt 共 %d 条，与重新替换一致，所有起止时间不变" % len(got))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "raw.srt"), SAMPLE)
    open(os.path.join(a.output, "replace.txt"), "w", encoding="utf-8").write(DEMO_MAP)
    open(os.path.join(a.output, "words.txt"), "w", encoding="utf-8").write(DEMO_WORDS)
    print("已写出示例：%s/raw.srt、replace.txt、words.txt（虚构字幕）" % a.output)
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
    fl = find_words(SAMPLE, [])
    ws = {w for _, w, _ in fl}
    assert "全网最" in ws or "最低价" in ws, ws
    assert "第一" in ws and "100%" in ws and "万能" in ws, ws
    out, ch = apply_map(SAMPLE, {"第一": "靠前"})
    assert "靠前" in out[1][2] and len(ch) == 1
    assert csv_safe("=1+1").startswith("'")
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/raw.srt", output=d + "/o", map=d + "/replace.txt", words=d + "/words.txt")
    assert cmd_fix(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_banned.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="bw_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="bw_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("scan", cmd_scan), ("fix", cmd_fix), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="bw_out"); x.add_argument("--map", default=None); x.add_argument("--words", default=None); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
