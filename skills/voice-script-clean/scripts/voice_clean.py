#!/usr/bin/env python3
"""Voice script cleaning (配音稿清理): before a script is sent to text-to-speech, strip what a voice should not read aloud: emoji, bare links,
#hashtags, @mentions, Markdown marks (heading #, list bullets, ** bold, `code`, [text](url) links, ![](img) images), zero-width characters and
stray repeated punctuation. Nothing is rewritten or translated; every removal is logged. Text inside brackets is only listed, never removed.
Nothing is sent anywhere; the result is plain text files.

  python3 scripts/voice_clean.py selftest
  python3 scripts/voice_clean.py demo -o DIR                 # writes DIR/script.txt, no key, no network
  python3 scripts/voice_clean.py scan SCRIPT.txt             # list what would be removed, write nothing
  python3 scripts/voice_clean.py convert SCRIPT.txt -o OUT   # OUT/clean.txt, original.txt, changes.csv, review.csv, report.md
  python3 scripts/voice_clean.py verify SCRIPT.txt OUT       # recompute and compare with OUT

SCRIPT.txt: UTF-8, one line per row; blank rows are kept. Every other row is treated as script text (a leading # is a Markdown heading mark here).
Order: 1) images and links, 2) bare URLs, 3) hashtags and @mentions, 4) Markdown marks, 5) emoji and invisible characters,
6) repeated punctuation and spaces. A row that ends up empty stays as an empty row so line numbers do not move.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
IMG_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
LINK_RE = re.compile(r"\[([^\]]+)\]\((?:https?://|www\.)[^)\s]*\)")
URL_RE = re.compile(r"(?:https?://|www\.)[A-Za-z0-9\-._~:/?#\[\]@!$'()*+,;=%]+")
TAG_RE = re.compile(r"(?<![A-Za-z0-9_&])#[^\s#，。！？、；：,.!?]{1,30}#?")
AT_RE = re.compile(r"(?<![A-Za-z0-9_.])@[A-Za-z0-9_\u4e00-\u9fff\-]{1,30}")
HEAD_RE = re.compile(r"^\s{0,3}#{1,6}\s+")
BUL_RE = re.compile(r"^\s{0,3}(?:[-*+•·]|>)\s+")
BOLD_RE = re.compile(r"(\*\*|__)(.+?)\1")
CODE_RE = re.compile(r"`([^`]*)`")
EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\u2300-\u23FF\uFE0F\u200d\u2190-\u21FF]")
INVIS_RE = re.compile("[\u200b\u200c\u2060\ufeff\u00ad]")
BRACKET_RE = re.compile(r"[（(【\[][^）)】\]]{1,40}[）)】\]]")
HEAD_C = ["行号", "类型", "原文", "处理"]
HEAD_R = ["行号", "括号内容", "提示"]


def clean_line(line, no, changes, review):
    s = line

    def log(kind, old, new):
        changes.append([no, kind, old, new])

    def sub(rx, kind, repl, text):
        def f(m):
            out = repl(m) if callable(repl) else repl
            log(kind, m.group(0), out if out else "（删除）")
            return out
        return rx.sub(f, text)
    s = sub(IMG_RE, "图片标记", "", s)
    s = sub(LINK_RE, "链接标记", lambda m: m.group(1), s)
    s = sub(URL_RE, "网址", "", s)
    s = sub(TAG_RE, "话题标签", "", s)
    s = sub(AT_RE, "@提及", "", s)
    if HEAD_RE.match(s):
        log("标题符号", HEAD_RE.match(s).group(0).strip(), "（删除）")
        s = HEAD_RE.sub("", s)
    if BUL_RE.match(s):
        log("列表符号", BUL_RE.match(s).group(0).strip(), "（删除）")
        s = BUL_RE.sub("", s)
    s = sub(BOLD_RE, "加粗标记", lambda m: m.group(2), s)
    s = sub(CODE_RE, "代码标记", lambda m: m.group(1), s)
    s = sub(EMOJI_RE, "表情符号", "", s)
    s = sub(INVIS_RE, "不可见字符", "", s)
    s = sub(re.compile(r"([！？，；、])\1+"), "重复标点", lambda m: m.group(1), s)
    s = sub(re.compile(r"(?:……|。{2,}|\.{3,}){1,}"), "省略号", "……", s)
    s = sub(re.compile(r"[~～]{2,}"), "波浪线", "", s)
    s = sub(re.compile(r"[ \u3000]{2,}"), "多余空格", " ", s)
    s = s.strip()
    for m in BRACKET_RE.finditer(s):
        review.append([no, m.group(0), "括号里的内容会被读出来，请确认是否保留"])
    return s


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
    if not any(l.strip() for l in lines):
        raise K.KitError("%s 里没有可用的句子。" % path)
    return lines


def run_convert(lines):
    out, ch, rv = [], [], []
    for i, l in enumerate(lines, 1):
        out.append(clean_line(l, i, ch, rv) if l.strip() else l)
    return out, ch, rv


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def cmd_scan(a):
    out, ch, rv = run_convert(read_script(a.script))
    for r in ch:
        print("第%d行 [%s] %s -> %s" % tuple(r))
    for r in rv:
        print("第%d行 [括号] %s（%s）" % tuple(r))
    print("共 %d 处可清理，%d 处括号内容待确认" % (len(ch), len(rv)))
    return 0


def cmd_convert(a):
    lines = read_script(a.script)
    out, ch, rv = run_convert(lines)
    os.makedirs(a.output, exist_ok=True)
    for name, data in (("clean.txt", out), ("original.txt", lines)):
        with open(os.path.join(a.output, name), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(data) + "\n")
    write_csv(os.path.join(a.output, "changes.csv"), HEAD_C, ch)
    write_csv(os.path.join(a.output, "review.csv"), HEAD_R, rv)
    kinds = {}
    for r in ch:
        kinds[r[1]] = kinds.get(r[1], 0) + 1
    emptied = [i + 1 for i, (o, n) in enumerate(zip(lines, out)) if o.strip() and not n.strip()]
    rep = ["# 配音稿清理报告", "", "- 行数：%d" % len(lines), "- 清理：%d 处（%s）" % (len(ch), "、".join("%s %d" % kv for kv in sorted(kinds.items())) or "无"),
           "- 整行被清空：%s" % ("、".join(str(x) for x in emptied) or "无"), "- 括号内容待确认：%d 处" % len(rv), "", "## 清理清单", ""]
    rep += ["- 第%d行 [%s] `%s` -> `%s`" % tuple(r) for r in ch] or ["- 无"]
    rep += ["", "## 括号内容（只列出，未删除）", ""] + (["- 第%d行 `%s`：%s" % tuple(r) for r in rv] or ["- 无"])
    with open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(rep) + "\n")
    print("wrote %s/clean.txt, original.txt, changes.csv, review.csv, report.md（清理 %d 处，括号待确认 %d 处）" % (a.output, len(ch), len(rv)))
    return 0


def cmd_verify(a):
    lines = read_script(a.script)
    out, ch, rv = run_convert(lines)
    p = os.path.join(a.output, "clean.txt")
    try:
        got = open(p, encoding="utf-8").read().split("\n")
    except OSError:
        raise K.KitError("找不到 %s，请先运行 convert。" % p)
    if got and got[-1] == "":
        got.pop()
    bad = [i + 1 for i in range(max(len(got), len(out))) if (got[i] if i < len(got) else None) != (out[i] if i < len(out) else None)]
    left = [i + 1 for i, g in enumerate(got) if URL_RE.search(g) or EMOJI_RE.search(g) or IMG_RE.search(g)]
    print("行数 %d / %d，不一致 %d 行，仍含网址或表情的行 %d 行" % (len(lines), len(got), len(bad), len(left)))
    if bad or left:
        print("不通过：" + ("行 %s " % bad if bad else "") + ("仍有网址或表情" if left else ""))
        return 1
    print("verify ok：clean.txt 与重新计算一致，行数相同")
    return 0


DEMO = [
    "# 今日好物分享",
    "大家好😀欢迎来到本期节目！！！",
    "- **限时**活动，详情见 https://example.com/sale?id=12 哦",
    "关注我 @小王 一起聊 #数码测评# #开箱",
    "点击[官方说明](https://example.com/help)了解更多，图片![封面](cover.png)不用读。",
    "",
    "等等……。。。真的吗~~~",
    "这款耳机（降噪版）续航很长，`ANC`模式更省电。",
]


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(DEMO) + "\n")
    print("wrote %s/script.txt（%d 行示例稿）" % (a.output, len(DEMO)))
    return 0


def cmd_selftest(a):
    def c(s):
        ch, rv = [], []
        return clean_line(s, 1, ch, rv)
    assert c("你好😀世界") == "你好世界"
    assert c("看 https://a.com/x?y=1 吧") == "看 吧"
    assert c("# 标题") == "标题"
    assert c("- **重点**内容") == "重点内容"
    assert c("[说明](https://a.com)") == "说明"
    assert c("![图](a.png)文字") == "文字"
    assert c("好#数码#呢") == "好呢"
    assert c("好！！！") == "好！"
    assert c("等等。。。") == "等等……"
    assert c("用`ANC`模式") == "用ANC模式"
    assert c("请联系 a@b.com") == "请联系 a@b.com"
    ch, rv = [], []
    assert clean_line("耳机（降噪版）", 1, ch, rv) == "耳机（降噪版）" and len(rv) == 1
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_clean.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="clean_demo"); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("scan"); c.add_argument("script"); c.set_defaults(fn=cmd_scan)
    c = s.add_parser("convert"); c.add_argument("script"); c.add_argument("-o", "--output", default="clean_out"); c.set_defaults(fn=cmd_convert)
    c = s.add_parser("verify"); c.add_argument("script"); c.add_argument("output"); c.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
