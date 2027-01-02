#!/usr/bin/env python3
"""Subtitle edit diff (字幕改稿对比): compare the raw recognised SRT with the edited SRT and list what changed: text edits, timing moved,
cues merged, missing or added, and risky edits (numbers, negation words, English names changed). Offline, rule based, read only:
neither input file is modified. `lock` checks that an edit round only touched text (timing, count unchanged).

  python3 scripts/subtitle_diff.py selftest
  python3 scripts/subtitle_diff.py transcribe MEDIA -o OUT [--dry-run]       # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_diff.py demo -o DIR                                # DIR/raw.srt + DIR/edited.srt (fictional), no key, no network
  python3 scripts/subtitle_diff.py compare RAW EDITED -o OUT [--tol 0.05]     # changes.csv, risks.csv, report.md
  python3 scripts/subtitle_diff.py lock RAW EDITED [--tol 0.05]               # exit 0 only if count and timing are unchanged
  python3 scripts/subtitle_diff.py verify RAW EDITED -o OUT [--tol 0.05]      # outputs match a fresh run, inputs unchanged

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, hashlib, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
RAW = [
    (0.0, 3.2, "大家好欢迎来到本期课程"),
    (3.3, 7.0, "今天讲数据分析的入门方法"),
    (7.1, 11.0, "这门课每人5千克陶泥"),
    (11.1, 15.0, "体验课需要提前预约"),
    (15.1, 19.0, "我们用 data partner 管理资产"),
    (19.1, 22.0, "先看第一步"),
    (22.1, 25.0, "再看第二步"),
    (25.1, 30.0, "报名费用是50元"),
]
EDITED = [
    (0.0, 3.2, "大家好，欢迎来到本期课程。"),
    (3.3, 7.0, "今天讲数据分析的入门方法。"),
    (7.1, 11.0, "这门课每人0.5千克陶泥。"),
    (11.1, 15.0, "体验课不需要提前预约。"),
    (15.1, 19.0, "我们用 DataPartner 管理资产。"),
    (19.1, 25.0, "先看第一步，再看第二步。"),
    (25.6, 30.0, "报名费用是30元。"),
]
NEG = ["不", "没", "无", "未", "别", "非", "勿"]
EN_NEG = re.compile(r"\b(not|no|never|without|can't|cannot|don't|doesn't|won't)\b|n't", re.I)


class Err(Exception):
    pass


def ts_parse(s):
    m = re.match(r"\s*(?:(\d+):)?(\d+):(\d+)(?:[,.](\d+))?", s)
    if not m:
        raise Err("时间轴格式不对：%s" % s.strip()[:40])
    frac = m.group(4) or "0"
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(frac) / (10 ** len(frac))


def raw_cues(path):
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
        x, y = lines[idx].split("-->")[:2]
        cues.append((ts_parse(x), ts_parse(y.split()[0] if y.split() else y), " ".join(z.strip() for z in lines[idx + 1:] if z.strip())))
    if not cues:
        raise Err("没有读到字幕：%s" % path)
    return cues


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def csv_safe(x):
    x = re.sub(r"[\x00-\x1f\x7f]", " ", str(x)).lstrip()
    return "'" + x if x[:1] in "=+-@" else x


def md_safe(s):
    s = re.sub(r"[\x00-\x1f\x7f]", " ", str(s))
    for ch, rep in (("&", "＆"), ("<", "＜"), (">", "＞"), ("|", "/"), ("`", "'"), ("*", "＊"), ("_", "＿"), ("[", "（"), ("]", "）")):
        s = s.replace(ch, rep)
    return s


def clock(t):
    t = max(t, 0)
    return "%d:%02d:%02d" % (int(t // 3600), int(t % 3600 // 60), int(t % 60))


def norm(t):
    return re.sub(r"[\s，。、！？；：,.!?;:“”\"'（）()]", "", t)


def nums(t):
    return re.findall(r"\d+(?:\.\d+)?", t)


def neg_count(t):
    return sum(t.count(c) for c in NEG) + len(EN_NEG.findall(t))


def words(t):
    return sorted(set(w.lower() for w in re.findall(r"[A-Za-z][A-Za-z0-9\-]*", t)))


def overlap(a, b):
    return max(0.0, min(a[1], b[1]) - max(a[0], b[0]))


def pair_up(raw, new, tol):
    """Return rows (kind, raw_idx, new_idx). Kinds: 相同 改字 改时间 改字改时间 合并 缺失 新增. Indexes 1-based, 0 = none."""
    best = []
    for i, r in enumerate(raw):
        cand = [(overlap(r, n), j) for j, n in enumerate(new)]
        cand = [c for c in cand if c[0] > 0]
        best.append(max(cand)[1] if cand else None)
    count = {}
    for b in best:
        if b is not None:
            count[b] = count.get(b, 0) + 1
    rows = []
    for i, b in enumerate(best):
        if b is None:
            rows.append(("缺失", i + 1, 0))
            continue
        if count[b] > 1:
            rows.append(("合并", i + 1, b + 1))
            continue
        r, n = raw[i], new[b]
        moved = abs(r[0] - n[0]) > tol + 1e-9 or abs(r[1] - n[1]) > tol + 1e-9
        edited = r[2] != n[2]
        kind = "改字改时间" if moved and edited else "改时间" if moved else "改字" if edited else "相同"
        rows.append((kind, i + 1, b + 1))
    used = set(b for b in best if b is not None)
    for j in range(len(new)):
        if j not in used:
            rows.append(("新增", 0, j + 1))
    return rows


def risks_of(rt, nt):
    out = []
    if nums(rt) != nums(nt):
        out.append(("数字", "改前 %s → 改后 %s" % ("、".join(nums(rt)) or "无", "、".join(nums(nt)) or "无")))
    if neg_count(rt) != neg_count(nt):
        out.append(("否定词", "否定词个数 %d → %d" % (neg_count(rt), neg_count(nt))))
    if words(rt) != words(nt):
        out.append(("英文名称", "改前 %s → 改后 %s" % ("、".join(words(rt)) or "无", "、".join(words(nt)) or "无")))
    return out


def analyse(raw, new, tol):
    rows = pair_up(raw, new, tol)
    changes, risks = [], []
    for kind, i, j in rows:
        if kind == "相同":
            continue
        r = raw[i - 1] if i else None
        n = new[j - 1] if j else None
        changes.append((kind, i or "", j or "", clock(r[0]) if r else clock(n[0]), r[2] if r else "", n[2] if n else "",
                        "%.2f" % (n[0] - r[0]) if r and n else "", "%.2f" % (n[1] - r[1]) if r and n else ""))
        if r and n and kind in ("改字", "改字改时间"):
            for k, d in risks_of(r[2], n[2]):
                risks.append((k, i, j, clock(r[0]), r[2], n[2], d))
        if kind == "合并" and n:
            for k, d in risks_of(r[2], n[2]):
                if k != "英文名称":
                    pass
        if kind == "缺失" and r:
            risks.append(("缺失", i, "", clock(r[0]), r[2], "", "改稿后这一段时间里没有字幕"))
    return rows, changes, risks


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows([[csv_safe(x) for x in r] for r in rows])


CH_HEAD = ["kind", "raw_cue", "edited_cue", "time", "raw_text", "edited_text", "start_shift", "end_shift"]
RK_HEAD = ["risk", "raw_cue", "edited_cue", "time", "raw_text", "edited_text", "detail"]


def write_outputs(a, raw, new):
    os.makedirs(a.output, exist_ok=True)
    rows, changes, risks = analyse(raw, new, a.tol)
    write_csv(os.path.join(a.output, "changes.csv"), CH_HEAD, changes)
    write_csv(os.path.join(a.output, "risks.csv"), RK_HEAD, risks)
    cnt = {}
    for c in changes:
        cnt[c[0]] = cnt.get(c[0], 0) + 1
    md = ["# 字幕改稿对比报告", "",
          "原始 %d 条（指纹 %s），改稿 %d 条（指纹 %s）；有变化 %d 处，需要复核的风险改动 %d 处。" % (len(raw), sha(a.raw), len(new), sha(a.edited), len(changes), len(risks)),
          "时间容差 %g 秒（工作参考值，可用 --tol 调整）。" % a.tol, "",
          "变化统计：" + ("、".join("%s %d" % (k, v) for k, v in sorted(cnt.items())) or "无变化"), ""]
    for k, i, j, t, rt, nt, d in risks:
        md.append("- 风险 %s（原第 %s 条，%s）：%s → %s（%s）" % (k, i, t, md_safe(rt), md_safe(nt) or "无", md_safe(d)))
    md += ["", "风险只是提示：数字、否定词、英文名称被改动时，请回听原音确认改对了，脚本不判断对错，也不改任何字幕。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    return changes, risks, cnt


def cmd_compare(a):
    raw, new = raw_cues(a.raw), raw_cues(a.edited)
    changes, risks, cnt = write_outputs(a, raw, new)
    print("原始 %d 条，改稿 %d 条；有变化 %d 处，风险改动 %d 处" % (len(raw), len(new), len(changes), len(risks)))
    for k, v in sorted(cnt.items()):
        print("  %s：%d" % (k, v))
    for k, i, j, t, rt, nt, d in risks:
        print("  风险 %s（原第 %s 条 %s）：%s → %s" % (k, i, t, rt, nt or "无"))
    print("明细见 %s/changes.csv、risks.csv、report.md" % a.output)
    return 0


def cmd_lock(a):
    raw, new = raw_cues(a.raw), raw_cues(a.edited)
    if len(raw) != len(new):
        print("未通过：条数不同（原始 %d 条，改稿 %d 条）" % (len(raw), len(new)))
        return 1
    bad = [i + 1 for i, (r, n) in enumerate(zip(raw, new)) if abs(r[0] - n[0]) > a.tol + 1e-9 or abs(r[1] - n[1]) > a.tol + 1e-9]
    if bad:
        print("未通过：%d 条时间被改动，第 %s 条" % (len(bad), "、".join(str(x) for x in bad[:10])))
        return 1
    print("通过：%d 条，条数和时间都没变，只改了文字" % len(raw))
    return 0


def cmd_verify(a):
    raw, new = raw_cues(a.raw), raw_cues(a.edited)
    for name in ("changes.csv", "risks.csv", "report.md"):
        if not os.path.isfile(os.path.join(a.output, name)):
            raise Err("找不到 %s/%s，先运行 compare" % (a.output, name))
    rep = open(os.path.join(a.output, "report.md"), encoding="utf-8").read()
    if "指纹 %s" % sha(a.raw) not in rep or "指纹 %s" % sha(a.edited) not in rep:
        print("不一致：字幕文件与生成报告时不同，请重新运行 compare")
        return 1
    _, changes, risks = analyse(raw, new, a.tol)
    got = list(csv.reader(open(os.path.join(a.output, "changes.csv"), encoding="utf-8", newline="")))[1:]
    if [(r[0], r[1], r[2]) for r in got] != [(c[0], str(c[1]), str(c[2])) for c in changes]:
        print("不一致：changes.csv 与重新计算不同（容差参数是否与 compare 时一致？）")
        return 1
    print("核对通过：变化 %d 处，风险 %d 处，两份字幕都未被修改（指纹 %s / %s）" % (len(got), len(risks), sha(a.raw), sha(a.edited)))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "raw.srt"), RAW)
    K.write_srt(os.path.join(a.output, "edited.srt"), EDITED)
    print("已写出示例：%s/raw.srt（8 条）和 %s/edited.srt（7 条），内容虚构" % (a.output, a.output))
    return 0


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "recognized.srt")
    if a.dry_run:
        K.write_srt(p, RAW)
        print("wrote %s（%d 条，示例字幕）  [dry-run：未调用接口]" % (p, len(RAW)))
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
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    raw, new = raw_cues(d + "/raw.srt"), raw_cues(d + "/edited.srt")
    rows, changes, risks = analyse(raw, new, 0.05)
    kinds = [r[0] for r in rows]
    assert kinds == ["改字"] * 5 + ["合并", "合并", "改字改时间"][0:0] + ["改字", "改字"][0:0] + kinds[5:], kinds
    assert kinds[5:7] == ["合并", "合并"] and kinds[7] == "改字改时间", kinds
    rk = sorted(set(r[0] for r in risks))
    assert rk == ["否定词", "数字", "英文名称"], rk
    assert csv_safe("  =1+1") == "'=1+1" and "<" not in md_safe("<b>") and clock(3725) == "1:02:05"
    ns = argparse.Namespace(raw=d + "/raw.srt", edited=d + "/edited.srt", output=d + "/o", tol=0.05)
    assert cmd_compare(ns) == 0 and cmd_verify(ns) == 1 - 1 and cmd_lock(ns) == 1
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_diff.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="df_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="df_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("compare", cmd_compare), ("verify", cmd_verify), ("lock", cmd_lock)):
        x = s.add_parser(nm); x.add_argument("raw"); x.add_argument("edited")
        if nm != "lock":
            x.add_argument("-o", "--output", default="df_out")
        x.add_argument("--tol", type=float, default=0.05); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
