#!/usr/bin/env python3
"""English abbreviation reading for voice scripts (配音英文缩写读法): before a Chinese script is sent to text-to-speech, rewrite all-capital
abbreviations such as GPU, API, PPT or CEO into the Chinese letter names a person would say (GPU -> 吉皮优), so the voice does not guess
between spelling the letters out and reading them as a word. Mixed-case names, letters mixed with digits, single letters, roman numerals and
words known to be read as words are listed, never guessed. Your own glossary always wins. Nothing is sent anywhere; the result is plain text files.

  python3 scripts/voice_abbr.py selftest
  python3 scripts/voice_abbr.py demo -o DIR                          # writes DIR/script.txt and DIR/glossary.csv, no key, no network
  python3 scripts/voice_abbr.py scan SCRIPT.txt [--glossary G.csv]   # list what would change, write nothing
  python3 scripts/voice_abbr.py convert SCRIPT.txt -o OUT [--glossary G.csv]   # OUT/spoken.txt, original.txt, changes.csv, skipped.csv, terms.csv, report.md
  python3 scripts/voice_abbr.py verify SCRIPT.txt OUT [--glossary G.csv]       # recompute and compare with OUT

SCRIPT.txt: UTF-8, one line per row (blank rows and rows starting with # are kept as they are).
Rules, in this order: 1) a term in the glossary (CSV, two columns: term,reading; header row allowed) is replaced by your reading, matched exactly
and case-sensitively; 2) an all-capital term of 2 to 6 letters is replaced by its letter names (A 诶, B 比, C 西 ...); 3) everything else that
looks like a Latin term (iPhone, 4K, H5, WiFi, single letters, roman numerals, NASA-style words) goes to skipped.csv and stays as written.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
LETTERS = {"A": "诶", "B": "比", "C": "西", "D": "迪", "E": "伊", "F": "艾弗", "G": "吉", "H": "艾尺", "I": "爱", "J": "杰", "K": "开",
           "L": "艾勒", "M": "艾姆", "N": "恩", "O": "欧", "P": "皮", "Q": "克由", "R": "阿", "S": "艾斯", "T": "提", "U": "优",
           "V": "维", "W": "达布流", "X": "艾克斯", "Y": "歪", "Z": "贼"}
WORD_LIKE = {"NASA", "UNESCO", "OPEC", "ASEAN", "LASER", "RADAR", "SARS", "COVID", "NATO", "FIFA", "UEFA", "LEGO", "IKEA"}
ROMAN = re.compile(r"^(?:II|III|IV|VI|VII|VIII|IX|XI|XII|XIII|XIV|XV|XX)$")
TERM_RE = re.compile(r"(?<![A-Za-z0-9_@./:#-])[A-Za-z][A-Za-z0-9+&'-]*(?![A-Za-z0-9_@])")
HEAD_C = ["行号", "来源", "原文", "读法"]
HEAD_S = ["行号", "原文", "原因"]
HEAD_T = ["词", "出现次数", "读法", "来源"]


def load_glossary(path):
    if not path:
        return {}
    try:
        raw = open(path, "rb").read().decode("utf-8-sig")
    except OSError:
        raise K.KitError("找不到词表：%s" % path)
    except UnicodeDecodeError:
        raise K.KitError("%s 不是 UTF-8 文本，请先另存为 UTF-8。" % path)
    g = {}
    for row in csv.reader(raw.splitlines()):
        if len(row) < 2 or not row[0].strip() or row[0].strip().startswith("#"):
            continue
        if row[0].strip() in ("词", "term"):
            continue
        g[row[0].strip()] = row[1].strip()
    return g


def spell(term):
    return "".join(LETTERS[c] for c in term)


def classify(term, gloss):
    """-> (kind, reading_or_reason): kind in glossary / letters / skip"""
    if term in gloss:
        return "词表", gloss[term]
    if re.fullmatch(r"[A-Z]{2,6}", term):
        if term in WORD_LIKE:
            return "skip", "通常按单词读，保持原样（可在词表里写读法）"
        if ROMAN.match(term):
            return "skip", "可能是罗马数字，保持原样"
        return "字母", spell(term)
    if re.fullmatch(r"[A-Za-z]", term):
        return "skip", "单个字母，读法有歧义，保持原样"
    if re.search(r"\d", term):
        return "skip", "字母与数字混写，读法需要人工确认"
    if term.isupper():
        return "skip", "超过 6 个字母的全大写词，保持原样"
    return "skip", "大小写混合或小写英文词，保持原样"


def convert_line(line, no, gloss, changes, skipped):
    def sub(m):
        t = m.group(0)
        kind, val = classify(t, gloss)
        if kind == "skip":
            skipped.append([no, t, val])
            return t
        changes.append([no, kind, t, val])
        return val
    return TERM_RE.sub(sub, line)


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


def run_convert(lines, gloss):
    out, changes, skipped = [], [], []
    for i, l in enumerate(lines, 1):
        if not l.strip() or l.strip().startswith("#"):
            out.append(l)
        else:
            out.append(convert_line(l, i, gloss, changes, skipped))
    return out, changes, skipped


def terms_table(changes):
    seen = {}
    for _, kind, t, r in changes:
        e = seen.setdefault(t, [0, r, kind])
        e[0] += 1
    return [[t, v[0], v[1], v[2]] for t, v in sorted(seen.items(), key=lambda kv: (-kv[1][0], kv[0]))]


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def cmd_scan(a):
    lines = read_script(a.script)
    _, ch, sk = run_convert(lines, load_glossary(a.glossary))
    for r in ch:
        print("第%d行 [%s] %s -> %s" % tuple(r))
    for r in sk:
        print("第%d行 [跳过] %s（%s）" % tuple(r))
    print("共 %d 处可改写，%d 处未改" % (len(ch), len(sk)))
    return 0


def cmd_convert(a):
    lines = read_script(a.script)
    out, ch, sk = run_convert(lines, load_glossary(a.glossary))
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "spoken.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    with open(os.path.join(a.output, "original.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    tt = terms_table(ch)
    write_csv(os.path.join(a.output, "changes.csv"), HEAD_C, ch)
    write_csv(os.path.join(a.output, "skipped.csv"), HEAD_S, sk)
    write_csv(os.path.join(a.output, "terms.csv"), HEAD_T, tt)
    rep = ["# 英文缩写读法报告", "", "- 句子行数：%d" % len(lines), "- 改写：%d 处，涉及 %d 个词" % (len(ch), len(tt)),
           "- 未改、保持原样：%d 处" % len(sk), "", "## 读法表（可复制到自己的词表里改读法）", ""]
    rep += ["- `%s` x%d -> `%s`（%s）" % tuple(r) for r in tt] or ["- 无"]
    rep += ["", "## 未改（请人工确认读法）", ""] + (["- 第%d行 `%s`：%s" % tuple(r) for r in sk] or ["- 无"])
    with open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(rep) + "\n")
    print("wrote %s/spoken.txt, original.txt, changes.csv, skipped.csv, terms.csv, report.md（改写 %d 处，未改 %d 处）" % (a.output, len(ch), len(sk)))
    return 0


def cmd_verify(a):
    lines = read_script(a.script)
    gloss = load_glossary(a.glossary)
    out, ch, sk = run_convert(lines, gloss)
    p = os.path.join(a.output, "spoken.txt")
    try:
        got = open(p, encoding="utf-8").read().split("\n")
    except OSError:
        raise K.KitError("找不到 %s，请先运行 convert。" % p)
    if got and got[-1] == "":
        got.pop()
    bad = [i + 1 for i in range(max(len(got), len(out))) if (got[i] if i < len(got) else None) != (out[i] if i < len(out) else None)]
    left = [r for r in run_convert(got, {})[1] if r[1] == "字母"]
    print("行数 %d / %d，不一致 %d 行，残留可改写的全大写缩写 %d 处" % (len(lines), len(got), len(bad), len(left)))
    if bad or left:
        print("不通过：" + ("行 %s " % bad if bad else "") + ("仍有缩写未改写" if left else ""))
        return 1
    print("verify ok：spoken.txt 与重新计算一致，行数相同")
    return 0


DEMO = [
    "# 示例稿：每行一句",
    "今天聊聊AI和GPU的关系，以及API怎么调用。",
    "老板是CEO，开会用PPT，下班后看NBA。",
    "他在NASA做过项目，也用过iPhone15和WiFi。",
    "视频支持4K和H5页面，第II章讲SaaS。",
    "公司的产品叫OKR助手，缩写读作欧开阿。",
]
DEMO_GLOSSARY = ["词,读法", "PPT,幻灯片", "SaaS,萨斯"]


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(DEMO) + "\n")
    with open(os.path.join(a.output, "glossary.csv"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(DEMO_GLOSSARY) + "\n")
    print("wrote %s/script.txt（%d 行示例稿）和 glossary.csv" % (a.output, len(DEMO) - 1))
    return 0


def cmd_selftest(a):
    def c(s, g=None):
        ch, sk = [], []
        return convert_line(s, 1, g or {}, ch, sk), sk
    assert c("用GPU")[0] == "用吉皮优"
    assert c("CEO说")[0] == "西伊欧说"
    assert c("PPT", {"PPT": "幻灯片"})[0] == "幻灯片"
    o, sk = c("iPhone15")
    assert o == "iPhone15" and len(sk) == 1
    assert c("4K")[0] == "4K" and c("H5")[0] == "H5"
    assert c("NASA")[0] == "NASA"
    assert c("第II章")[0] == "第II章"
    assert c("A方案")[0] == "A方案"
    assert c("https://a.com/AI")[0] == "https://a.com/AI"
    assert c("WiFi")[0] == "WiFi"
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_abbr.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="abbr_demo"); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("scan"); c.add_argument("script"); c.add_argument("--glossary"); c.set_defaults(fn=cmd_scan)
    c = s.add_parser("convert"); c.add_argument("script"); c.add_argument("-o", "--output", default="abbr_out"); c.add_argument("--glossary"); c.set_defaults(fn=cmd_convert)
    c = s.add_parser("verify"); c.add_argument("script"); c.add_argument("output"); c.add_argument("--glossary"); c.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
