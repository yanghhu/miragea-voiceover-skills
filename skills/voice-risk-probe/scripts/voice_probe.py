#!/usr/bin/env python3
"""Pronunciation risk probes for voice scripts (配音发音风险抽查): before a long script is voiced, pick out the spans that text-to-speech most
often gets wrong (English words and acronyms, long digit strings, dates and times, percentages and units, a short list of polyphonic place
and company words), cut each one into a short probe sentence with a little context, and write a ready-to-run list of generate and recognize
commands. After you have voiced and recognized the probes, compare the recognized text with the span you expected. Nothing is sent
anywhere by this script; it only reads and writes text files.

  python3 scripts/voice_probe.py selftest
  python3 scripts/voice_probe.py demo -o DIR                       # DIR/script.txt, DIR/heard_ok/, DIR/heard_bad/ (no key, no network)
  python3 scripts/voice_probe.py scan SCRIPT.txt -o OUT [--max 24] [--voice NAME] [--extra-words W1,W2]
  python3 scripts/voice_probe.py compare OUT HEARD_DIR [-o REPORT_DIR]      # HEARD_DIR/probe_001.txt ... recognized text per probe
  python3 scripts/voice_probe.py verify OUT HEARD_DIR REPORT_DIR            # recompute and compare with REPORT_DIR

scan writes OUT/probes.csv, OUT/probe_sentences.txt, OUT/probe_jobs.sh (commands only, never run by this script) and OUT/report.md.
compare writes REPORT_DIR/compare.csv and REPORT_DIR/report.md. A probe is 命中 when the span (or its digit-by-digit Chinese reading for
digits, or its letters with spaces ignored for English) appears in the recognized text; otherwise it is 请回听. A hit means the recognizer
heard the span, not that the voice is perfect. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
POLY = ["重庆", "银行", "行业", "行长", "朝阳", "厦门", "长春", "调查", "单县", "曾经", "还款", "音乐", "解析", "六安", "蚌埠"]
UNIT = r"(?:%|％|℃|°C|公里|千米|公斤|千克|毫升|平方米|立方米|万元|亿元|元|km|kg|ml|GB|MB|KB|Hz|kHz|fps|kW|W|ms|GHz)"
PATTERNS = [
    ("日期时间", re.compile(r"\d{4}年\d{1,2}月\d{1,2}日|\d{1,2}月\d{1,2}日|\d{1,2}:\d{2}(?::\d{2})?|\d{4}年")),
    ("数字单位", re.compile(r"\d+(?:\.\d+)?\s?" + UNIT)),
    ("长数字", re.compile(r"(?<![\d.])\d{5,}(?![\d.])")),
    ("英文", re.compile(r"(?<![A-Za-z0-9_@./:#-])[A-Za-z][A-Za-z0-9+'-]*(?:\s[A-Za-z][A-Za-z0-9+'-]*)?(?![A-Za-z0-9_@])")),
    ("数字", re.compile(r"(?<![\d.])\d{2,}(?:\.\d+)?(?![\d.])")),
]
HEAD = ["序号", "行号", "类别", "片段", "探测句"]
HEAD_C = ["序号", "类别", "片段", "识别文本", "结果", "说明"]
DIG = "零一二三四五六七八九"
DEMO = ["# 示例配音稿：新品发布会口播",
        "2026年12月18日上午10:30，我们在重庆发布新一代GPU服务器。",
        "这台机器的显存提升了35%，功耗只有450W，订单热线是4008123456。",
        "银行客户可以通过API直接接入，行业用户请联系CEO办公室。",
        "全程使用 Wi-Fi 6 连接，延迟低于20ms。",
        "感谢大家的关注。"]


def read_lines(path):
    try:
        raw = open(path, "rb").read().decode("utf-8-sig")
    except OSError:
        raise K.KitError("找不到文件：%s" % path)
    except UnicodeDecodeError:
        raise K.KitError("%s 不是 UTF-8 文本，请先另存为 UTF-8。" % path)
    return raw.splitlines()


def find_spans(line, extra=()):
    spans, taken = [], []

    def free(s, e):
        return all(e <= a or s >= b for a, b in taken)
    for cat, rx in PATTERNS:
        for m in rx.finditer(line):
            if free(m.start(), m.end()):
                taken.append((m.start(), m.end()))
                spans.append((m.start(), cat, m.group(0).strip()))
    words = list(POLY) + [w for w in extra if w]
    for w in words:
        i = line.find(w)
        while i >= 0:
            if free(i, i + len(w)):
                taken.append((i, i + len(w)))
                spans.append((i, "多音词" if w in POLY else "自定义词", w))
            i = line.find(w, i + len(w))
    return sorted(spans)


def probe_sentence(line, start, span, width=10):
    end = start + len(span)
    cut = r"[，。！？；、,.!?;]"
    ls = max([m.end() for m in re.finditer(cut, line[:start])] or [0])
    m = re.search(cut, line[end:])
    re_ = end + (m.start() if m else len(line) - end)
    clause = line[ls:re_]
    i = start - ls
    if len(clause) > 26:
        clause = clause[max(0, i - width):i + len(span) + width]
    return clause.strip() + "。"


def collect(lines, extra=()):
    seen, out = set(), []
    for no, line in enumerate(lines, 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        for pos, cat, span in find_spans(line, extra):
            if span in seen:
                continue
            seen.add(span)
            out.append([no, cat, span, probe_sentence(line, pos, span)])
    return out


def pick(rows, n):
    if n <= 0 or len(rows) <= n:
        return rows
    order = {"数字单位": 0, "日期时间": 1, "长数字": 2, "英文": 3, "多音词": 4, "自定义词": 5, "数字": 6}
    ranked = sorted(range(len(rows)), key=lambda i: (order.get(rows[i][1], 9), i))
    keep = sorted(ranked[:n])
    return [rows[i] for i in keep]


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def shq(s):
    return "'" + s.replace("'", "'\\''") + "'"


def cmd_scan(a):
    lines = read_lines(a.script)
    extra = [w.strip() for w in (a.extra_words or "").split(",")]
    rows = pick(collect(lines, extra), a.max)
    if not rows:
        print("没有找到需要抽查的片段（稿子里没有英文、数字、日期、单位或多音词）。")
        return 0
    os.makedirs(a.output, exist_ok=True)
    body = [[i + 1] + r for i, r in enumerate(rows)]
    write_csv(os.path.join(a.output, "probes.csv"), HEAD, body)
    with open(os.path.join(a.output, "probe_sentences.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join("%03d\t%s" % (r[0], r[4]) for r in body) + "\n")
    voice = a.voice or "你的角色名称"
    cmds = ["#!/bin/sh", "# 只列命令，本脚本不会运行它们。先 export MIRAGEA_API_KEY，并确认角色名称。每条生成会按账号规则计费，先少量抽查。",
            "mkdir -p audio heard"]
    for r in body:
        n = "%03d" % r[0]
        cmds.append("python3 scripts/miragea_audio.py generate --text %s --actor-name %s --format wav --wait --output audio/probe_%s.wav" % (shq(r[4]), shq(voice), n))
        cmds.append("python3 scripts/miragea_audio.py recognize --file audio/probe_%s.wav --subtitle-format txt --wait --output heard/probe_%s.txt" % (n, n))
    with open(os.path.join(a.output, "probe_jobs.sh"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(cmds) + "\n")
    cats = {}
    for r in body:
        cats[r[2]] = cats.get(r[2], 0) + 1
    md = ["# 发音风险抽查清单", "", "共 %d 条探测句（稿子 %d 行）。" % (len(body), len(lines)), "",
          "| 类别 | 条数 |", "|---|---|"] + ["| %s | %d |" % (k, v) for k, v in sorted(cats.items())] + [
          "", "| 序号 | 类别 | 片段 | 探测句 |", "|---|---|---|---|"] + ["| %03d | %s | %s | %s |" % (r[0], r[2], r[3], r[4]) for r in body]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(md) + "\n")
    print("抽出 %d 条探测句，写入 %s（probes.csv、probe_sentences.txt、probe_jobs.sh、report.md）" % (len(body), a.output))
    for k, v in sorted(cats.items()):
        print("  %s：%d" % (k, v))
    return 0


def norm(s):
    return re.sub(r"[\s\W_]+", "", s.lower())


def readings(span):
    alts = {norm(span)}
    digits = re.sub(r"\D", "", span)
    if digits and re.fullmatch(r"[\d.\s:年月日]+", span.strip()):
        alts.add("".join(DIG[int(c)] for c in digits))
    if digits:
        alts.add(norm(re.sub(r"\D", "", span)))
    return {x for x in alts if x}


def judge(span, heard):
    h = norm(heard)
    if not h:
        return "请回听", "没有识别出文字"
    for alt in readings(span):
        if alt in h:
            return "命中", "识别文本里出现了该片段"
    return "请回听", "识别文本里没找到该片段，请回听这一条"


def load_probes(out):
    p = os.path.join(out, "probes.csv")
    try:
        raw = open(p, "rb").read().decode("utf-8-sig")
    except OSError:
        raise K.KitError("找不到 %s，请先运行 scan。" % p)
    rows = list(csv.reader(raw.splitlines()))[1:]
    return [r for r in rows if len(r) >= 5]


def run_compare(out, heard):
    rows = []
    for r in load_probes(out):
        n = int(r[0])
        fp = os.path.join(heard, "probe_%03d.txt" % n)
        if not os.path.exists(fp):
            rows.append([r[0], r[2], r[3], "", "缺识别文本", "没有 probe_%03d.txt" % n])
            continue
        text = read_lines_join(fp)
        res, note = judge(r[3], text)
        rows.append([r[0], r[2], r[3], text.replace("\n", " ")[:80], res, note])
    return rows


def read_lines_join(fp):
    return "\n".join(read_lines(fp))


def cmd_compare(a):
    rows = run_compare(a.output, a.heard)
    rep = a.report or os.path.join(a.output, "compare")
    os.makedirs(rep, exist_ok=True)
    write_csv(os.path.join(rep, "compare.csv"), HEAD_C, rows)
    bad = [r for r in rows if r[4] != "命中"]
    md = ["# 发音抽查对照", "", "共 %d 条，命中 %d 条，需要回听或补齐 %d 条。" % (len(rows), len(rows) - len(bad), len(bad)), "",
          "命中只表示识别结果里听到了该片段，不代表音色和语气没有问题。", "", "| 序号 | 类别 | 片段 | 结果 | 说明 |", "|---|---|---|---|---|"]
    md += ["| %s | %s | %s | %s | %s |" % (r[0], r[1], r[2], r[4], r[5]) for r in rows]
    open(os.path.join(rep, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(md) + "\n")
    print("共 %d 条，命中 %d，请回听/缺文本 %d，报告在 %s" % (len(rows), len(rows) - len(bad), len(bad), rep))
    for r in bad:
        print("  请回听 %s：%s（%s）" % (r[0], r[2], r[5]))
    return 0


def cmd_verify(a):
    rows = run_compare(a.output, a.heard)
    fp = os.path.join(a.report, "compare.csv")
    try:
        old = list(csv.reader(open(fp, "rb").read().decode("utf-8-sig").splitlines()))[1:]
    except OSError:
        raise K.KitError("找不到 %s，请先运行 compare。" % fp)
    if [list(map(str, r)) for r in rows] != old:
        print("核对失败：重新对照的结果和 compare.csv 不一致。")
        return 1
    print("核对通过：%d 条与重新对照一致。" % len(rows))
    return 0


def cmd_demo(a):
    d = a.output
    os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "script.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(DEMO) + "\n")
    rows = pick(collect(DEMO), 24)
    for name, bad in (("heard_ok", False), ("heard_bad", True)):
        os.makedirs(os.path.join(d, name), exist_ok=True)
        for i, r in enumerate(rows, 1):
            heard = r[3]
            if bad and i % 3 == 0:
                heard = re.sub(re.escape(r[2]), "某", heard)
            open(os.path.join(d, name, "probe_%03d.txt" % i), "w", encoding="utf-8", newline="\n").write(heard + "\n")
    print("wrote %s/script.txt 和 heard_ok/、heard_bad/（模拟的识别文本，不是真实识别结果）" % d)
    return 0


def cmd_selftest(a):
    sp = [s[2] for s in find_spans("2026年12月18日在重庆发布GPU，提升35%，热线4008123456。")]
    assert "2026年12月18日" in sp and "重庆" in sp and "GPU" in sp and "35%" in sp and "4008123456" in sp, sp
    assert probe_sentence("我们在重庆发布新品，欢迎大家", 3, "重庆") == "我们在重庆发布新品。"
    assert judge("4008123456", "热线四零零八一二三四五六")[0] == "命中"
    assert judge("GPU", "用 g p u 跑")[0] == "命中"
    assert judge("35%", "提升了三十五")[0] == "请回听"
    assert judge("重庆", "")[0] == "请回听"
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_probe.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="probe_demo"); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("scan"); c.add_argument("script"); c.add_argument("-o", "--output", default="probe_out")
    c.add_argument("--max", type=int, default=24); c.add_argument("--voice"); c.add_argument("--extra-words"); c.set_defaults(fn=cmd_scan)
    c = s.add_parser("compare"); c.add_argument("output"); c.add_argument("heard"); c.add_argument("-o", "--report"); c.set_defaults(fn=cmd_compare)
    c = s.add_parser("verify"); c.add_argument("output"); c.add_argument("heard"); c.add_argument("report"); c.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    try:
        return a.fn(a)
    except K.KitError as e:
        print(str(e), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
