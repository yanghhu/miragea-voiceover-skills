#!/usr/bin/env python3
"""Spoken-form converter for Chinese voiceover scripts (配音数字口语读法): rewrite digits, dates, times, percentages, money, decimals,
fractions, ranges and phone numbers in a script as the Chinese words a narrator would say, so the voice no longer has to guess.

  python3 scripts/voice_spoken.py selftest
  python3 scripts/voice_spoken.py demo -o DIR                       # a short sample script, no key, no network
  python3 scripts/voice_spoken.py scan FILE                         # list every written number form and its reading; writes nothing
  python3 scripts/voice_spoken.py convert FILE -o OUT [--yao]       # writes OUT/spoken.txt, original.txt, changes.csv, skipped.csv
  python3 scripts/voice_spoken.py verify FILE OUT                   # spoken.txt must be reproducible and hold no digit outside skipped.csv

FILE is a UTF-8 text file. Rules (each one is explicit and listed by scan): a four-digit year before 年 and any YYYY-MM-DD or
YYYY/MM/DD date is read digit by digit (二零二六年); month and day are read as numbers (十二月十四日); H:MM is read as a clock time
(十点三十分, 两点整); N% is 百分之N; decimals are read 点 and then digit by digit; a/b is b分之a; two numbers joined by - or ~ before a Chinese
character, or two percentages, become 到; currency signs become the unit after the number (¥128 becomes 一百二十八元); a thousands
separator is dropped; an 11-digit number starting with 1 and any digit run of seven or more, or starting with 0, is read digit by
digit (with --yao the digit 1 is read 幺); other whole numbers are read as numbers, and 2 is read 两 before a common measure word or
at the head of 百千万亿. Tokens that mix letters and digits (4K, v2.1, A7-3051) are never rewritten: they are listed in
skipped.csv for you to decide. The script does not translate, does not judge which reading a brand wants and does not edit any
other word; the readings are yours to confirm by listening. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
D = "零一二三四五六七八九"
UNITS = ["", "十", "百", "千"]
BIG = ["", "万", "亿", "万亿"]
MEASURE = "个人天份次位条件台本只块辆家名岁倍场套张期篇组项"


def digits(s, yao=False):
    return "".join(("幺" if (yao and c == "1") else D[int(c)]) for c in s)


def _four(n):
    out, zero = "", False
    for i in range(3, -1, -1):
        d = (n // 10 ** i) % 10
        if d == 0:
            zero = bool(out)
            continue
        if zero:
            out += "零"
            zero = False
        out += D[d] + UNITS[i]
    return out


def cardinal(s, liang=False):
    n = int(s)
    if n == 0:
        return "零"
    parts, i = [], 0
    while n:
        parts.append(n % 10000)
        n //= 10000
    if len(parts) > 4:
        raise K.KitError("数字太大：%s" % s)
    out, need_zero = "", False
    for idx in range(len(parts) - 1, -1, -1):
        p = parts[idx]
        if p == 0:
            need_zero = True
            continue
        seg = _four(p)
        if (need_zero or (out and p < 1000)) and out:
            out += "零"
        need_zero = False
        out += seg + BIG[idx]
    if out.startswith("一十"):
        out = out[1:]
    if liang:
        for a, b in (("二百", "两百"), ("二千", "两千"), ("二万", "两万"), ("二亿", "两亿")):
            if out.startswith(a):
                out = b + out[2:]
        if out == "二":
            out = "两"
    return out


def number(s, nxt="", yao=False):
    s = s.replace(",", "")
    if "." in s:
        a, b = s.split(".", 1)
        return cardinal(a) + "点" + digits(b)
    if len(s) >= 7 or (len(s) > 1 and s[0] == "0"):
        return digits(s, yao)
    meas = bool(nxt[:1]) and nxt[:1] in MEASURE
    liang = (s == "2" and meas) or (len(s) in (3, 4, 5) and s[0] == "2" and set(s[1:]) == {"0"})
    return cardinal(s, liang)


NUM = r"\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?"
RULES = []


def rule(name, pat):
    def deco(f):
        RULES.append((name, re.compile(pat), f))
        return f
    return deco


@rule("日期", r"(?<![\d.])(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})(?![\d])")
def r_date(m, t, o):
    return "%s年%s月%s日" % (digits(m[1]), cardinal(m[2]), cardinal(m[3]))


@rule("年月日", r"(?<![\d.])(\d{4})年(?:(\d{1,2})月(?:(\d{1,2})[日号])?)?")
def r_ymd(m, t, o):
    s = digits(m[1]) + "年"
    if m[2]:
        s += cardinal(m[2]) + "月"
    if m[3]:
        s += cardinal(m[3]) + t[m.end() - 1]
    return s


@rule("月日", r"(?<![\d.])(\d{1,2})月(\d{1,2})([日号])")
def r_md(m, t, o):
    return "%s月%s%s" % (cardinal(m[1]), cardinal(m[2]), m[3])


@rule("时间", r"(?<![\d:.])([01]?\d|2[0-3]):([0-5]\d)(?![\d:])")
def r_time(m, t, o):
    h = "两" if int(m[1]) == 2 else cardinal(m[1])
    if m[2] == "00":
        return h + "点整"
    mi = cardinal(m[2])
    if m[2][0] == "0":
        mi = "零" + mi
    return h + "点" + mi + "分"


@rule("百分比区间", r"(%s)%%\s*[-~～—–]+\s*(%s)%%" % (NUM, NUM))
def r_prange(m, t, o):
    return "百分之%s到百分之%s" % (number(m[1]), number(m[2]))


@rule("百分比", r"(%s)\s*%%" % NUM)
def r_pct(m, t, o):
    return "百分之" + number(m[1])


@rule("金额", r"([¥￥$€£])\s*(%s)(?:\s*([万亿]))?" % NUM)
def r_money(m, t, o):
    unit = {"¥": "元", "￥": "元", "$": "美元", "€": "欧元", "£": "英镑"}[m[1]]
    return number(m[2], yao=o["yao"]) + (m[3] or "") + unit


@rule("电话", r"(?<![\d.])(1\d{10})(?![\d])")
def r_phone(m, t, o):
    return digits(m[1], o["yao"])


@rule("分数", r"(?<![\d./])(\d{1,3})/(\d{1,3})(?![\d/])")
def r_frac(m, t, o):
    return "%s分之%s" % (number(m[2]), number(m[1]))


@rule("范围", r"(?<![\d.])(%s)\s*[-~～—–]\s*(%s)(?=[\u4e00-\u9fff])(?![至到和与及的])" % (NUM, NUM))
def r_range(m, t, o):
    nxt = t[m.end():m.end() + 1]
    return "%s到%s" % (number(m[1], nxt), number(m[2], nxt))


@rule("数字", r"(?<![\dA-Za-z.])(%s)(?![\dA-Za-z])" % NUM)
def r_num(m, t, o):
    return number(m[1], t[m.end():m.end() + 1], o["yao"])


MIXED = re.compile(r"[A-Za-z]+[-.]?\d[A-Za-z0-9_.\-]*|\d[A-Za-z0-9_.\-]*[A-Za-z][A-Za-z0-9_]*")


def convert_line(text, yao=False):
    """Return (spoken text, [(type, original, spoken)])."""
    o = {"yao": yao}
    changes = []
    masked = {}

    def hold(m):
        key = "\u0001" + chr(0xE000 + len(masked)) + "\u0002"
        masked[key] = m.group(0)
        return key
    work = MIXED.sub(hold, text)
    for name, pat, fn in RULES:
        pos, out = 0, ""
        while True:
            m = pat.search(work, pos)
            if not m:
                out += work[pos:]
                break
            out += work[pos:m.start()]
            sp = fn(m, work, o)
            changes.append((name, m.group(0), sp))
            out += sp
            pos = m.end()
        work = out if name != "数字" else out
        # later rules only see what is left, converted words contain no ASCII digit
    for k, v in masked.items():
        work = work.replace(k, v)
    return work, changes, list(masked.values())


def read_text(path):
    return open(path, encoding="utf-8").read().replace("\r\n", "\n").replace("\r", "\n")


def convert_text(text, yao=False):
    lines, ch, sk = [], [], []
    for i, ln in enumerate(text.split("\n"), 1):
        sp, c, s = convert_line(ln, yao)
        lines.append(sp)
        ch += [(i,) + x for x in c]
        sk += [(i, x) for x in s]
    return "\n".join(lines), ch, sk


DEMO = """2026年12月14日上午9:30，我们发布了新版本。
活动时间为12月14日至12月16日，每天10:00到18:00，共3-5场直播。
会员价¥128，原价￥1,280，立减90%，优惠幅度20%-30%。
客服电话13812345678，订单号20261214，请在2个工作日内联系。
今年销量增长3.5倍，是去年的1/2，目标200万人。
新机型支持4K录像，固件版本 v2.1。
"""


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "script.txt")
    open(p, "w", encoding="utf-8").write(DEMO)
    print("已写出示例文稿：%s（%d 行）" % (p, DEMO.count("\n")))


def cmd_scan(a):
    text = read_text(a.file)
    sp, ch, sk = convert_text(text, a.yao)
    print("文稿 %d 行，写法 %d 处会被改写，%d 处混合写法需你决定。" % (text.count("\n") + 1, len(ch), len(sk)))
    for ln, name, o, s in ch:
        print("第%d行 [%s] %s → %s" % (ln, name, o, s))
    for ln, tok in sk:
        print("第%d行 [不改写] %s（字母与数字混写，请自行决定读法）" % (ln, tok))
    return 0


def cmd_convert(a):
    text = read_text(a.file)
    sp, ch, sk = convert_text(text, a.yao)
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "original.txt"), "w", encoding="utf-8", newline="\n").write(text)
    flag = os.path.join(a.output, "yao.flag")
    if a.yao:
        open(flag, "w").write("1")
    elif os.path.exists(flag):
        os.remove(flag)
    open(os.path.join(a.output, "spoken.txt"), "w", encoding="utf-8", newline="\n").write(sp)
    with open(os.path.join(a.output, "changes.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["line", "type", "original", "spoken"])
        for ln, name, o, s in ch:
            w.writerow([ln, name, o, s])
    with open(os.path.join(a.output, "skipped.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f); w.writerow(["line", "token"])
        for ln, tok in sk:
            w.writerow([ln, tok])
    print("已写出 %s/spoken.txt（改写 %d 处）、original.txt、changes.csv、skipped.csv（%d 处未改写）" % (a.output, len(ch), len(sk)))
    return verify(a.file, a.output, quiet=False)


def verify(file, out, quiet=True):
    text = read_text(file)
    orig = read_text(os.path.join(out, "original.txt"))
    spoken = read_text(os.path.join(out, "spoken.txt"))
    yao = os.path.exists(os.path.join(out, "yao.flag"))
    sk = []
    with open(os.path.join(out, "skipped.csv"), encoding="utf-8-sig", newline="") as f:
        sk = [r[1] for r in list(csv.reader(f))[1:]]
    bad = 0
    if orig != text:
        print("核对失败：original.txt 与输入文稿不一致"); bad += 1
    again, _, _ = convert_text(text, yao)
    if again != spoken:
        print("核对失败：重新转换的结果与 spoken.txt 不一致"); bad += 1
    if len(spoken.split("\n")) != len(text.split("\n")):
        print("核对失败：行数不一致"); bad += 1
    rest = spoken
    for tok in sk:
        rest = rest.replace(tok, "", 1)
    left = re.findall(r"\d+", rest)
    if left:
        print("核对失败：spoken.txt 里仍有未登记的数字 %s" % "、".join(left[:5])); bad += 1
    if not bad:
        print("核对通过：行数 %d 一致，除 skipped.csv 登记的混合写法外 spoken.txt 已无阿拉伯数字。" % len(spoken.split("\n")))
    return 1 if bad else 0


def cmd_verify(a):
    return verify(a.file, a.output)


def cmd_selftest(a):
    cases = [("2026年12月14日", "二零二六年十二月十四日"), ("2026-12-14", "二零二六年十二月十四日"), ("9:30", "九点三十分"),
             ("2:00", "两点整"), ("90%", "百分之九十"), ("20%-30%", "百分之二十到百分之三十"), ("3.5倍", "三点五倍"),
             ("¥1,280", "一千二百八十元"), ("1/2", "二分之一"), ("3-5天", "三到五天"), ("2个", "两个"), ("12个", "十二个"),
             ("200万", "两百万"), ("105", "一百零五"), ("10005", "一万零五"), ("20261214", "二零二六一二一四"),
             ("13812345678", "一三八一二三四五六七八"), ("4K", "4K"), ("100", "一百"), ("2", "二")]
    for src, want in cases:
        got = convert_line(src)[0]
        assert got == want, (src, got, want)
    assert convert_line("13812345678", True)[0].startswith("幺三八幺二")
    print("selftest 通过：%d 条规则用例全部一致" % (len(cases) + 1))
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_spoken.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="spoken_demo"); d.set_defaults(fn=cmd_demo)
    x = s.add_parser("scan"); x.add_argument("file"); x.add_argument("--yao", action="store_true"); x.set_defaults(fn=cmd_scan)
    x = s.add_parser("convert"); x.add_argument("file"); x.add_argument("-o", "--output", default="spoken_out"); x.add_argument("--yao", action="store_true"); x.set_defaults(fn=cmd_convert)
    v = s.add_parser("verify"); v.add_argument("file"); v.add_argument("output"); v.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
