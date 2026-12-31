#!/usr/bin/env python3
"""Subtitle name consistency (字幕人名品牌名一致性检查): in one subtitle file the same person, brand or product name is often written
two or three ways (ChatGPT / chatgpt / Chat GPT, 李明辉 / 李明晖, 云帆学院 / 云帆学苑). This tool needs no word list to FIND them:
  1. Latin names: tokens that differ only by case, spaces, hyphens or dots are grouped;
  2. Chinese names: 3-4 character strings that differ by exactly one character and both occur are listed as suspects (report only).
It writes a draft names file (少数写法=多数写法) that YOU review. `fix --names FILE` then rewrites only the variants you list.
Timing never changes and the input file is never modified. It does not know which spelling is right: the most frequent is only a suggestion.

  python3 scripts/subtitle_names.py selftest
  python3 scripts/subtitle_names.py transcribe MEDIA -o OUT [--dry-run]   # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_names.py demo -o DIR                            # DIR/raw.srt, names.txt (fictional), no key, no network
  python3 scripts/subtitle_names.py scan SRT -o OUT                        # groups.csv, names_draft.txt, report.md
  python3 scripts/subtitle_names.py fix SRT -o OUT --names FILE            # also writes OUT/fixed.srt and changes.csv
  python3 scripts/subtitle_names.py verify SRT -o OUT --names FILE         # fixed.srt matches a fresh fix, all times unchanged

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
from collections import Counter, defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
STOP = set("的了是在有和我你他她它这那个不就都也很说吧吗呢么们来去到把被对要会能可还又再让给跟与及但而或所以因为如果")
LATIN = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:[ .\-][A-Za-z0-9]+){0,2}")
CJK_RUN = re.compile(r"[\u4e00-\u9fff]+")
SAMPLE = [
    (0.0, 3.0, "大家好，我是李明辉，今天聊聊 ChatGPT"),
    (3.1, 6.0, "先说结论：Chat GPT 适合写初稿"),
    (6.1, 9.0, "李明晖老师也建议先列提纲"),
    (9.1, 12.0, "第二个工具是 chatgpt 的插件"),
    (12.1, 15.0, "李明辉老师的课程在云帆学院"),
    (15.1, 18.0, "云帆学苑的作业要按时交"),
    (18.1, 21.0, "云帆学院每周更新一次"),
]
DEMO_NAMES = "# 你确认后的名称对照表，每行 变体=标准写法\nChat GPT=ChatGPT\nchatgpt=ChatGPT\n李明晖=李明辉\n云帆学苑=云帆学院\n"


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


def load_names(path):
    """--names file: one 变体=标准写法 per line, # comments."""
    out = {}
    if path:
        if not os.path.isfile(path):
            raise Err("找不到名称对照表：%s" % path)
        for line in open(path, encoding="utf-8-sig").read().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                k, v = k.strip(), v.strip()
                if k and v and k != v and k not in v:
                    out[k] = v
    return out


def latin_groups(cues):
    seen = defaultdict(Counter)
    first = {}
    for i, (a, b, t) in enumerate(cues, 1):
        for m in LATIN.finditer(t):
            surf = m.group(0)
            key = re.sub(r"[ .\-]", "", surf).lower()
            if len(key) < 3:
                continue
            seen[key][surf] += 1
            first.setdefault((key, surf), i)
    rows = []
    for key, c in seen.items():
        if len(c) >= 2:
            best = sorted(c.items(), key=lambda kv: (-kv[1], first[(key, kv[0])]))
            rows.append(("英文写法", best[0][0], [(s, n, first[(key, s)]) for s, n in best]))
    return rows


def cjk_groups(cues):
    cnt = {3: Counter(), 4: Counter()}
    first = {}
    for i, (a, b, t) in enumerate(cues, 1):
        for run in CJK_RUN.findall(t):
            for n in (3, 4):
                for j in range(len(run) - n + 1):
                    g = run[j:j + n]
                    if any(ch in STOP for ch in g):
                        continue
                    cnt[n][g] += 1
                    first.setdefault(g, i)
    kept, rows = [], []
    for n in (4, 3):
        by_mask = defaultdict(list)
        for g in cnt[n]:
            for p in range(n):
                by_mask[(g[:p], g[p + 1:])].append(g)
        pairs = set()
        for lst in by_mask.values():
            if len(lst) < 2:
                continue
            for x in lst:
                for y in lst:
                    if x < y:
                        pairs.add((x, y))
        for x, y in sorted(pairs):
            big, small = (x, y) if (cnt[n][x], -first[x]) >= (cnt[n][y], -first[y]) else (y, x)
            if cnt[n][big] < 2:
                continue
            if any(big in p or small in q or big in q or small in p for p, q in kept):
                continue
            kept.append((big, small))
            rows.append(("中文名称", big, [(big, cnt[n][big], first[big]), (small, cnt[n][small], first[small])]))
    return rows


def analyse(cues, names=None):
    """returns (fixed cues, changes, groups). Only variants listed in the names table are rewritten."""
    names = names or {}
    groups = latin_groups(cues) + cjk_groups(cues)
    out, changes = [], []
    keys = sorted(names, key=len, reverse=True)
    pats = []
    for k in keys:
        if re.match(r"[A-Za-z0-9]", k) or re.search(r"[A-Za-z0-9]$", k):
            pats.append((re.compile(r"(?<![A-Za-z0-9])" + re.escape(k) + r"(?![A-Za-z0-9])"), names[k]))
        else:
            pats.append((re.compile(re.escape(k)), names[k]))
    for i, (a, b, t) in enumerate(cues, 1):
        new, hits = t, []
        for pat, v in pats:
            def rep(m, v=v):
                hits.append("%s→%s" % (m.group(0), v))
                return v
            new = pat.sub(rep, new)
        if hits:
            changes.append((i, "统一名称", t, new, "；".join(hits)[:60]))
        out.append((a, b, new))
    return out, changes, groups


def md_safe(s):
    s = re.sub(r"[\x00-\x1f\x7f]", " ", str(s))
    for ch, rep in (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;"), ("|", "/"), ("`", "'"), ("*", "＊"), ("_", "＿"), ("[", "（"), ("]", "）")):
        s = s.replace(ch, rep)
    return s


def csv_safe(x):
    x = re.sub(r"[\x00-\x1f\x7f]", " ", str(x)).lstrip()
    return "'" + x if x[:1] in "=+-@" else x


def draft_lines(groups):
    lines = ["# 名称对照表草稿：每行 变体=建议标准写法。请你核对后保留需要的行，再用 --names 传给 fix；删掉不对的行。"]
    for kind, best, items in groups:
        for s, n, c in items:
            if s != items[0][0]:
                lines.append("%s=%s" % (s, items[0][0]))
    return lines


def write_report(a, cues, changes, groups):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "groups.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["kind", "spelling", "count", "first_cue", "suggested"])
        for kind, best, items in groups:
            for s, n, c in items:
                w.writerow([csv_safe(kind), csv_safe(s), n, c, csv_safe(items[0][0])])
    with open(os.path.join(a.output, "changes.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cue", "action", "before", "after", "reason"])
        w.writerows([[csv_safe(c) for c in r] for r in changes])
    open(os.path.join(a.output, "names_draft.txt"), "w", encoding="utf-8").write("\n".join(draft_lines(groups)) + "\n")
    md = ["# 字幕名称一致性检查报告", "", "字幕 %d 条；发现 %d 组写法不一致的名称；按你的对照表统一 %d 条。" % (len(cues), len(groups), len(changes)), ""]
    for kind, best, items in groups[:12]:
        md.append("- %s：%s（建议 %s）" % (kind, "、".join("%s×%d(第%d条)" % (md_safe(s), n, c) for s, n, c in items), md_safe(items[0][0])))
    md += ["", "脚本不知道哪种写法才对，多数写法只是建议；中文名称只是一字之差的疑似项，可能是两个不同的词，请你核对。字幕时间不变，原字幕没有被修改。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_scan(a):
    cues = read_subs(a.srt)
    out, changes, groups = analyse(cues, load_names(a.names))
    write_report(a, cues, changes, groups)
    print("字幕 %d 条，发现 %d 组写法不一致的名称" % (len(cues), len(groups)))
    for kind, best, items in groups[:8]:
        print("  %s：%s" % (kind, "、".join("%s×%d" % (s, n) for s, n, c in items)))
    print("草稿见 %s/names_draft.txt，明细见 groups.csv" % a.output)
    return 0


def cmd_fix(a):
    if not a.names:
        raise Err("fix 需要 --names 名称对照表（先用 scan 生成 names_draft.txt，核对后传入）")
    cmd_scan(a)
    out = analyse(read_subs(a.srt), load_names(a.names))[0]
    K.write_srt(os.path.join(a.output, "fixed.srt"), out)
    print("已写出 %s/fixed.srt（%d 条）；原文件未改动" % (a.output, len(out)))
    return 0


def cmd_verify(a):
    cues = read_subs(a.srt)
    names = load_names(a.names)
    out = analyse(cues, names)[0]
    p = os.path.join(a.output, "fixed.srt")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 fix" % p)
    got = read_subs(p)
    if len(got) != len(cues):
        print("条数不一致：原 %d 条，fixed.srt %d 条" % (len(cues), len(got)))
        return 1
    r = lambda L: [(round(x, 2), round(y, 2), t) for x, y, t in L]
    if r(out) != r(got):
        print("不一致：fixed.srt 与重新检查的结果不同（原字幕可能改过，请重新 fix）")
        return 1
    if any(round(x[0], 2) != round(y[0], 2) or round(x[1], 2) != round(y[1], 2) for x, y in zip(cues, got)):
        print("时间轴被改动：有起点或终点与原字幕不同")
        return 1
    left = len(analyse(got, names)[1])
    if left:
        print("仍有 %d 条含对照表里的变体写法" % left)
        return 1
    print("核对通过：fixed.srt 共 %d 条，与重新检查一致，所有起止时间不变，对照表里的变体写法已统一" % len(got))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "raw.srt"), SAMPLE)
    open(os.path.join(a.output, "names.txt"), "w", encoding="utf-8").write(DEMO_NAMES)
    print("已写出示例：%s/raw.srt、names.txt（虚构字幕，含写法不一的名称）" % a.output)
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
    g = latin_groups(SAMPLE)
    assert len(g) == 1 and g[0][1] == "ChatGPT" or g[0][1] == "chatgpt", g
    c = cjk_groups(SAMPLE)
    names = sorted(x[1] for x in c)
    assert "李明辉" in names and "云帆学院" in names, names
    names_map = load_names(None)
    out, ch, gr = analyse(SAMPLE, {"Chat GPT": "ChatGPT", "chatgpt": "ChatGPT", "李明晖": "李明辉", "云帆学苑": "云帆学院"})
    assert len(ch) == 4 and "Chat GPT" not in out[1][2] and "李明晖" not in out[2][2]
    assert out[3][2] == "第二个工具是 ChatGPT 的插件"
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/raw.srt", output=d + "/o", names=d + "/names.txt")
    assert cmd_fix(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_names.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="nm_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="nm_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("scan", cmd_scan), ("fix", cmd_fix), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="nm_out"); x.add_argument("--names", default=None); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
