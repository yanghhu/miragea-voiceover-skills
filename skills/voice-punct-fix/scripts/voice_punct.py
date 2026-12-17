#!/usr/bin/env python3
"""Punctuation clean-up for voice scripts (配音标点规范): before a Chinese script is sent to text-to-speech, make its punctuation
consistent, because the voice takes its pauses and phrasing from punctuation. Half-width marks next to Chinese become full-width,
"..." / "。。。" become one ellipsis, "--" and a lone dash become one dash, straight double quotes around Chinese become curly quotes,
full-width letters and digits become ordinary ones, and stray spaces between Chinese characters are removed. Lines with no ending mark,
a ~ range, or an odd leftover are listed in review.csv and never changed. Nothing is sent anywhere; the result is plain text files.

  python3 scripts/voice_punct.py selftest
  python3 scripts/voice_punct.py demo -o DIR              # writes DIR/script.txt, no key, no network
  python3 scripts/voice_punct.py scan SCRIPT.txt          # list what would change, write nothing
  python3 scripts/voice_punct.py convert SCRIPT.txt -o OUT   # OUT/fixed.txt, original.txt, changes.csv, review.csv, report.md
  python3 scripts/voice_punct.py verify SCRIPT.txt OUT       # recompute, compare with OUT, check a second pass changes nothing

SCRIPT.txt: UTF-8, one line per row (blank rows and rows starting with # are kept as they are). Only lines that contain Chinese are touched.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
CJK = "\u4e00-\u9fff"
HEAD_C = ["行号", "类型", "原文", "改后"]
HEAD_R = ["行号", "原因", "该行"]
HALF = {",": "，", "?": "？", "!": "！", ":": "：", ";": "；"}


def rules():
    return [
        ("全角字母数字改半角", re.compile("[Ａ-Ｚａ-ｚ０-９]+"), lambda m: "".join(chr(ord(c) - 0xFEE0) for c in m.group(0))),
        ("全角空格改空格", re.compile("\u3000"), " "),
        ("省略号统一", re.compile(r"\.{3,}|。{3,}|…+|·{3,}"), "……"),
        ("破折号统一", re.compile(r"(?<!-)-{2,}(?!-)|(?<!—)—(?!—)|—{3,}"), "——"),
        ("半角标点改全角", re.compile(r"(?<=[%s])\s*([,?!:;])(?!\d)|(?<=[%s])\.(?=\s|$)" % (CJK, CJK)),
         lambda m: HALF.get(m.group(1) or ".", "。")),
        ("半角括号改全角", re.compile(r"\(([^()]*[%s][^()]*)\)" % CJK), lambda m: "（" + m.group(1) + "）"),
        ("直引号改弯引号", re.compile(r'"([^"]*[%s][^"]*)"' % CJK), lambda m: "“" + m.group(1) + "”"),
        ("汉字间多余空格", re.compile("(?<=[%s，。！？、；：”）…—])[ \t]+(?=[%s“（])" % (CJK, CJK)), ""),
        ("行首行尾空格", re.compile(r"^[ \t]+|[ \t]+$"), ""),
    ]


def fix_line(line, no, changes):
    if not re.search("[%s]" % CJK, line):
        return line
    cur = line
    for kind, rx, rep in rules():
        def sub(m, kind=kind, rep=rep):
            new = rep(m) if callable(rep) else rep
            if new != m.group(0):
                changes.append([no, kind, m.group(0), new])
            return new
        cur = rx.sub(sub, cur)
    return cur


def review_line(line, no, review):
    s = line.strip()
    if not s or s.startswith("#") or not re.search("[%s]" % CJK, s):
        return
    if re.search(r"\d\s*[~～]\s*\d", s):
        review.append([no, "数字范围用了 ~，读成“到”还是“至”请人工确认", s])
    elif re.search(r"[~～]", s):
        review.append([no, "含波浪号 ~，是否要读出来请人工确认", s])
    if s[-1] in "，、；：":
        review.append([no, "句末是逗号类标点，配音会停得不完整", s])
    elif s[-1] not in "。！？…”）」』》\"')!?.—":
        review.append([no, "句末没有结束标点，停顿可能不稳", s])
    if re.search("[。]{2}", s):
        review.append([no, "连续句号，可能是输入错误", s])


def read_script(path):
    try:
        raw = open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n")
    except OSError:
        raise K.KitError("找不到文件：%s" % path)
    except UnicodeDecodeError:
        raise K.KitError("%s 不是 UTF-8 文本，请先另存为 UTF-8。" % path)
    lines = raw.split("\n")
    if lines and lines[-1] == "":
        lines.pop()
    if not any(l.strip() and not l.strip().startswith("#") for l in lines):
        raise K.KitError("%s 里没有可用的句子。" % path)
    return lines


def run_convert(lines):
    out, changes, review = [], [], []
    for i, l in enumerate(lines, 1):
        if not l.strip() or l.strip().startswith("#"):
            out.append(l)
            continue
        n = fix_line(l, i, changes)
        out.append(n)
        review_line(n, i, review)
    return out, changes, review


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def summary(changes):
    d = {}
    for _, kind, _, _ in changes:
        d[kind] = d.get(kind, 0) + 1
    return sorted(d.items(), key=lambda kv: (-kv[1], kv[0]))


def cmd_scan(a):
    lines = read_script(a.script)
    _, ch, rv = run_convert(lines)
    for r in ch:
        print("第%d行 [%s] %s -> %s" % (r[0], r[1], r[2], r[3]))
    for r in rv:
        print("第%d行 [待确认] %s" % (r[0], r[1]))
    print("共 %d 处可改写，%d 处待确认" % (len(ch), len(rv)))
    return 0


def cmd_convert(a):
    lines = read_script(a.script)
    out, ch, rv = run_convert(lines)
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "fixed.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    with open(os.path.join(a.output, "original.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    write_csv(os.path.join(a.output, "changes.csv"), HEAD_C, ch)
    write_csv(os.path.join(a.output, "review.csv"), HEAD_R, rv)
    rep = ["# 配音标点规范报告", "", "- 句子行数：%d" % len(lines), "- 改写：%d 处" % len(ch), "- 待人工确认：%d 处" % len(rv), "", "## 改写类型", ""]
    rep += ["- %s：%d 处" % kv for kv in summary(ch)] or ["- 无"]
    rep += ["", "## 待人工确认（脚本不改）", ""] + (["- 第%d行：%s：%s" % (r[0], r[1], r[2]) for r in rv] or ["- 无"])
    with open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(rep) + "\n")
    print("wrote %s/fixed.txt, original.txt, changes.csv, review.csv, report.md（改写 %d 处，待确认 %d 处）" % (a.output, len(ch), len(rv)))
    return 0


def cmd_verify(a):
    lines = read_script(a.script)
    out, ch, rv = run_convert(lines)
    p = os.path.join(a.output, "fixed.txt")
    try:
        got = open(p, encoding="utf-8").read().split("\n")
    except OSError:
        raise K.KitError("找不到 %s，请先运行 convert。" % p)
    if got and got[-1] == "":
        got.pop()
    bad = [i + 1 for i in range(max(len(got), len(out))) if (got[i] if i < len(got) else None) != (out[i] if i < len(out) else None)]
    again = run_convert(got)[1]
    print("行数 %d / %d，不一致 %d 行，再跑一遍仍会改动 %d 处" % (len(lines), len(got), len(bad), len(again)))
    if bad or again:
        print("不通过：" + ("行 %s " % bad if bad else "") + ("第二遍仍有改动" if again else ""))
        return 1
    print("verify ok：fixed.txt 与重新计算一致，行数相同，再跑一遍不再改动")
    return 0


DEMO = [
    "# 示例稿：每行一句",
    "今天聊聊配音,标点很重要!",
    "他说\"明天见\"然后就走了。",
    "等一下...我再想想。",
    "这件事--真的很难说。",
    "价格是３５元，型号为ＡＩ９。",
    "这是 一句 带空格的话。",
    "活动时间 3~5 天(含周末)。",
    "最后一句没有结束标点",
    "你好吗?我很好.",
]


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(DEMO) + "\n")
    print("wrote %s/script.txt（%d 行示例稿）" % (a.output, len(DEMO) - 1))
    return 0


def cmd_selftest(a):
    def c(s):
        return fix_line(s, 1, [])
    assert c("你好,世界!") == "你好，世界！", c("你好,世界!")
    assert c('他说"好的"走了') == "他说“好的”走了", c('他说"好的"走了')
    assert c("等等...好") == "等等……好"
    assert c("等等。。。好") == "等等……好"
    assert c("这件事--难") == "这件事——难", c("这件事--难")
    assert c("共３５元") == "共35元"
    assert c("一 二 三") == "一二三"
    assert c("版本3.5发布") == "版本3.5发布"
    assert c("时间10:30开始") == "时间10:30开始"
    assert c("英文 hello, world") == "英文 hello, world"
    assert c("好(含税)") == "好（含税）"
    assert c("完了.") == "完了。"
    for s in ("你好,世界!", '他说"好"', "等...", "中--文", "３５元 甲 乙"):
        assert c(c(s)) == c(s), s
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_punct.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="punct_demo"); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("scan"); c.add_argument("script"); c.set_defaults(fn=cmd_scan)
    c = s.add_parser("convert"); c.add_argument("script"); c.add_argument("-o", "--output", default="punct_out"); c.set_defaults(fn=cmd_convert)
    c = s.add_parser("verify"); c.add_argument("script"); c.add_argument("output"); c.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
