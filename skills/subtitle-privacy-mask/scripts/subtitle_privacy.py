#!/usr/bin/env python3
"""Subtitle privacy mask (字幕隐私信息打码): find mobile numbers, ID card numbers, bank card numbers, e-mail addresses and
spoken digit strings in an SRT, show them only in masked form in every report, and replace them with solid placeholders
([手机号] / [身份证号] / [银行卡号] / [邮箱] / [数字串]) or block characters. Timing never changes, input is never modified.
Pattern matching only: it cannot find names or addresses and it is not a compliance check. Read the result before publishing.

  python3 scripts/subtitle_privacy.py selftest
  python3 scripts/subtitle_privacy.py transcribe MEDIA -o OUT [--dry-run]   # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_privacy.py demo -o DIR                           # DIR/raw.srt (fictional)
  python3 scripts/subtitle_privacy.py scan SRT -o OUT                       # flags.csv (masked preview only), report.md
  python3 scripts/subtitle_privacy.py fix SRT -o OUT [--style tag|block]    # also masked.srt, changes.csv
  python3 scripts/subtitle_privacy.py verify SRT -o OUT [--style tag|block] # masked.srt has no hit left, all times unchanged

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.0, 3.0, "有问题可以加我微信，手机号是13800138000"),
    (3.1, 6.0, "邮箱写 demo.user@example.com 就行"),
    (6.1, 9.0, "核对身份请报身份证号 11010519491231002X"),
    (9.1, 12.0, "卡号是 6222 0200 1234 5678 903，别外传"),
    (12.1, 15.0, "语音留言是幺三八零零幺三八零零零"),
    (15.1, 18.0, "这节课只讲剪辑，没有联系方式"),
]
TAGS = {"phone": "[手机号]", "idcard": "[身份证号]", "bank": "[银行卡号]", "email": "[邮箱]", "spoken": "[数字串]"}
NAMES = {"phone": "手机号", "idcard": "身份证号", "bank": "银行卡号", "email": "邮箱", "spoken": "口述数字串"}
D = "零〇一二三四五六七八九幺两"
RE_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+")
RE_ID = re.compile(r"(?<!\d)[1-9]\d{5}(?:19|20)\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\d{3}[0-9Xx](?!\d)")
RE_PHONE = re.compile(r"(?<!\d)(?:\+?86[ \-]?)?1[3-9]\d(?:[ \-]?\d){8}(?!\d)")
RE_BANK = re.compile(r"(?<!\d)\d(?:[ \-]?\d){12,18}(?!\d)")
RE_SPOKEN = re.compile("[%s]{11,}" % D)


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


def luhn(d):
    s, alt = 0, False
    for ch in reversed(d):
        n = int(ch)
        if alt:
            n *= 2
            n -= 9 if n > 9 else 0
        s += n
        alt = not alt
    return s % 10 == 0


def id_ok(v):
    w = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    c = "10X98765432"[sum(int(x) * y for x, y in zip(v[:17], w)) % 11]
    return v[17].upper() == c


def find_spans(t):
    """Return non-overlapping (start, end, kind, valid_note) spans, earlier rule wins."""
    spans, taken = [], [False] * len(t)

    def add(m, kind, note=""):
        s, e = m.span()
        if any(taken[s:e]):
            return
        for i in range(s, e):
            taken[i] = True
        spans.append((s, e, kind, note))
    for m in RE_EMAIL.finditer(t):
        add(m, "email")
    for m in RE_ID.finditer(t):
        add(m, "idcard", "校验位通过" if id_ok(m.group(0)) else "校验位未通过，仍按疑似处理")
    for m in RE_PHONE.finditer(t):
        add(m, "phone")
    for m in RE_BANK.finditer(t):
        digits = re.sub(r"\D", "", m.group(0))
        if 13 <= len(digits) <= 19 and luhn(digits):
            add(m, "bank", "Luhn 通过")
    for m in RE_SPOKEN.finditer(t):
        add(m, "spoken")
    return sorted(spans)


def preview(v, kind):
    if kind == "email":
        u, _, dom = v.partition("@")
        return u[:1] + "***@" + dom[:1] + "***"
    d = re.sub(r"[\s\-]", "", v)
    if kind in ("phone", "idcard", "bank") and len(d) >= 8:
        return d[:3] + "*" * (len(d) - 5) + d[-2:]
    return v[:2] + "*" * max(len(v) - 2, 1)


def mask_text(t, style):
    out, pos = [], 0
    for s, e, kind, _ in find_spans(t):
        out.append(t[pos:s])
        out.append(TAGS[kind] if style == "tag" else "█" * 6)
        pos = e
    out.append(t[pos:])
    return "".join(out)


def md_safe(s):
    s = re.sub(r"[\x00-\x1f\x7f]", " ", str(s))
    for ch, r in (("&", "&amp;"), ("<", "&lt;"), (">", "&gt;"), ("|", "/"), ("`", "'"), ("*", "＊"), ("_", "＿"), ("[", "（"), ("]", "）")):
        s = s.replace(ch, r)
    return s


def csv_safe(x):
    x = re.sub(r"[\x00-\x1f\x7f]", " ", str(x)).lstrip()
    return "'" + x if x and x[0] in "=+-@" else x


def collect(cues):
    hits = []
    for i, (a, b, t) in enumerate(cues, 1):
        for s, e, kind, note in find_spans(t):
            hits.append((i, kind, preview(t[s:e], kind), note, a))
    return hits


def apply_mask(cues, style):
    return [(a, b, mask_text(t, style)) for a, b, t in cues]


def write_report(a, cues, hits, changed):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "flags.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["cue", "start_sec", "type", "masked_preview", "note"])
        w.writerows([[i, "%.2f" % st, NAMES[k], csv_safe(p), csv_safe(n)] for i, k, p, n, st in hits])
    if changed is not None:
        with open(os.path.join(a.output, "changes.csv"), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["cue", "type", "replaced_with"])
            w.writerows([[i, NAMES[k], TAGS[k] if a.style == "tag" else "██████"] for i, k, p, n, st in hits])
    cnt = {}
    for _, k, _, _, _ in hits:
        cnt[k] = cnt.get(k, 0) + 1
    md = ["# 字幕隐私信息打码报告", "", "字幕 %d 条；%d 条含疑似隐私信息，共 %d 处。" % (len(cues), len({h[0] for h in hits}), len(hits)), ""]
    for k, n in sorted(cnt.items()):
        md.append("- %s：%d 处" % (NAMES[k], n))
    md += [""]
    for i, k, p, n, st in hits[:15]:
        md.append("- 第 %d 条（%.1f 秒）：%s %s" % (i, st, NAMES[k], md_safe(p)))
    md += ["", "所有报告只显示打码后的预览，不写出完整号码。脚本只按格式匹配，找不到姓名、住址和不规则写法，不是合规检查；发布前请通读一遍。字幕时间不变，原字幕没有被修改。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_scan(a):
    cues = read_subs(a.srt)
    hits = collect(cues)
    write_report(a, cues, hits, None)
    print("字幕 %d 条，%d 条含疑似隐私信息，共 %d 处" % (len(cues), len({h[0] for h in hits}), len(hits)))
    for i, k, p, n, st in hits[:8]:
        print("  第 %d 条：%s %s" % (i, NAMES[k], p))
    print("明细见 %s/flags.csv（只含打码预览）" % a.output)
    return 0


def cmd_fix(a):
    cues = read_subs(a.srt)
    hits = collect(cues)
    write_report(a, cues, hits, True)
    out = apply_mask(cues, a.style)
    K.write_srt(os.path.join(a.output, "masked.srt"), out)
    print("已写出 %s/masked.srt（%d 条，替换 %d 处）；原文件未改动" % (a.output, len(out), len(hits)))
    return 0


def cmd_verify(a):
    cues = read_subs(a.srt)
    p = os.path.join(a.output, "masked.srt")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 fix" % p)
    got = read_subs(p)
    if len(got) != len(cues):
        print("条数不一致：原 %d 条，masked.srt %d 条" % (len(cues), len(got)))
        return 1
    if any(round(x[0], 2) != round(y[0], 2) or round(x[1], 2) != round(y[1], 2) for x, y in zip(cues, got)):
        print("时间轴被改动：有起点或终点与原字幕不同")
        return 1
    left = collect(got)
    if left:
        print("masked.srt 里仍有 %d 处疑似隐私信息，请重新 fix" % len(left))
        return 1
    want = [(round(x, 2), round(y, 2), t) for x, y, t in apply_mask(cues, a.style)]
    if want != [(round(x, 2), round(y, 2), t) for x, y, t in got]:
        print("masked.srt 与重新打码的结果不同（原字幕可能改过，请重新 fix）")
        return 1
    print("核对通过：masked.srt 共 %d 条，已无命中，所有起止时间不变" % len(got))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "raw.srt"), SAMPLE)
    print("已写出示例：%s/raw.srt（虚构字幕，号码均为虚构）" % a.output)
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
    kinds = [k for _, _, k, _ in find_spans(SAMPLE[0][2])]
    assert kinds == ["phone"], kinds
    assert [k for _, _, k, _ in find_spans(SAMPLE[1][2])] == ["email"]
    sp = find_spans(SAMPLE[2][2])
    assert sp and sp[0][2] == "idcard" and "通过" in sp[0][3], sp
    assert [k for _, _, k, _ in find_spans(SAMPLE[3][2])] == ["bank"]
    assert [k for _, _, k, _ in find_spans(SAMPLE[4][2])] == ["spoken"]
    assert find_spans(SAMPLE[5][2]) == []
    assert "13800138000" not in mask_text(SAMPLE[0][2], "tag") and "[手机号]" in mask_text(SAMPLE[0][2], "tag")
    assert csv_safe("=1+1").startswith("'")
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/raw.srt", output=d + "/o", style="tag")
    assert cmd_fix(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_privacy.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="pv_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="pv_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("scan", cmd_scan), ("fix", cmd_fix), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="pv_out"); x.add_argument("--style", choices=["tag", "block"], default="tag"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
