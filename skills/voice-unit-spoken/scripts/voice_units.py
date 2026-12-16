#!/usr/bin/env python3
"""Unit and symbol reading rewrite for voice scripts (配音单位符号读法): before a script is sent to text-to-speech, rewrite measurement units
and math symbols into the Chinese words a person would say, so the voice does not spell out "k m slash h" or skip a "²". Digits are left as
they are (use voice_spoken.py for dates, money, percentages and phone numbers). Anything that looks like a unit but is not in the table is
listed, never guessed. Nothing is sent anywhere; the result is plain text files.

  python3 scripts/voice_units.py selftest
  python3 scripts/voice_units.py demo -o DIR                 # writes DIR/script.txt, no key, no network
  python3 scripts/voice_units.py scan SCRIPT.txt             # list what would change, write nothing
  python3 scripts/voice_units.py convert SCRIPT.txt -o OUT   # OUT/spoken.txt, original.txt, changes.csv, skipped.csv, report.md
  python3 scripts/voice_units.py verify SCRIPT.txt OUT       # recompute and compare with OUT

SCRIPT.txt: UTF-8, one line per row (blank rows and rows starting with # are kept as they are). Rules, applied in this order:
1) number + unit, e.g. 350km/h -> 350千米每小时, 28m² -> 28平方米, 36.5°C -> 36.5摄氏度, -5℃ -> 零下5摄氏度, 6min/km -> 6分钟每千米; the unit must follow the
number directly (one space allowed) and end at a non-letter. 2) symbols: ± 正负, × 乘, ÷ 除以, ≥ 大于等于, ≤ 小于等于, ≠ 不等于, ≈ 约等于,
√ 根号, π 派, ² 的平方, ³ 的立方, ^n 的n次方. 3) formulas: a run of operands joined by = + × ÷ * (and - / ^ inside it) is read as 等于 加 乘 除以 减.
Units that are one capital letter or ambiguous (A, B, N, J, G, K, D ...) and unknown letter groups are written to skipped.csv and left alone.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
BASE = {
    "m": "米", "km": "千米", "cm": "厘米", "mm": "毫米", "nm": "纳米", "µm": "微米", "μm": "微米", "ft": "英尺", "mi": "英里",
    "g": "克", "kg": "千克", "mg": "毫克", "lb": "磅", "oz": "盎司",
    "L": "升", "mL": "毫升", "ml": "毫升",
    "s": "秒", "ms": "毫秒", "min": "分钟", "h": "小时",
    "Hz": "赫兹", "kHz": "千赫兹", "MHz": "兆赫兹", "GHz": "吉赫兹",
    "W": "瓦", "kW": "千瓦", "MW": "兆瓦", "V": "伏", "kV": "千伏", "mV": "毫伏", "mA": "毫安", "Ω": "欧姆", "kΩ": "千欧",
    "kWh": "千瓦时", "kcal": "千卡", "cal": "卡", "kJ": "千焦",
    "Pa": "帕", "kPa": "千帕", "MPa": "兆帕", "dB": "分贝", "rpm": "转每分钟", "mph": "英里每小时",
    "KB": "千字节", "kB": "千字节", "MB": "兆字节", "GB": "吉字节", "TB": "太字节",
    "bps": "比特每秒", "Kbps": "千比特每秒", "Mbps": "兆比特每秒", "Gbps": "吉比特每秒",
    "℃": "摄氏度", "°C": "摄氏度", "°F": "华氏度",
}
TEMP = ("℃", "°C", "°F")
SYMBOLS = [("≥", "大于等于"), ("≤", "小于等于"), ("≠", "不等于"), ("≈", "约等于"), ("±", "正负"), ("√", "根号"), ("π", "派")]
POW = {"²": "的平方", "³": "的立方"}
UTOK = r"[A-Za-z°℃µμΩ]+[23²³]?(?:/[A-Za-z°µμΩ]+[23²³]?)*"
UNIT_RE = re.compile(r"(?:(?<![A-Za-z0-9_.)])(-))?(?<![A-Za-z0-9.])(\d+(?:\.\d+)?) ?(" + UTOK + r")(?![A-Za-z0-9])")
_CW = "|".join(sorted({v for v in BASE.values()}, key=len, reverse=True))
_CU = r"(?:(?:平方|立方)?(?:" + _CW + r")(?:每(?:二次方|三次方)?(?:" + _CW + r"))*)?"
_OPD = r"[A-Za-z0-9.²³()]+" + _CU
FORM_RE = re.compile(r"(?<![A-Za-z0-9_/?&.=\-])" + _OPD + r"(?:\s*[=+×÷*\-/^]\s*" + _OPD + r")+")
OPS = {"=": "等于", "+": "加", "×": "乘", "*": "乘", "÷": "除以", "-": "减", "/": "除以"}
HEAD_C = ["行号", "类型", "原文", "读法"]
HEAD_S = ["行号", "原文", "原因"]


def one(tok):
    """'m2' / 'm²' / 'km' -> Chinese or None."""
    m = re.fullmatch(r"([A-Za-z°℃µμΩ]+)([23²³]?)", tok)
    if not m or m.group(1) not in BASE:
        return None
    w = BASE[m.group(1)]
    p = m.group(2)
    return w, ("2" if p in ("2", "²") else "3" if p in ("3", "³") else "")


def unit_words(tok):
    parts = tok.split("/")
    out = []
    for i, p in enumerate(parts):
        r = one(p)
        if r is None:
            return None
        w, pw = r
        if pw == "2":
            w = ("平方" if i == 0 else "二次方") + w
        elif pw == "3":
            w = ("立方" if i == 0 else "三次方") + w
        out.append(w)
    return "每".join(out)


def convert_line(line, no, changes, skipped):
    def unit_sub(m):
        neg, num, tok = m.group(1), m.group(2), m.group(3)
        w = unit_words(tok)
        if w is None:
            if not re.fullmatch(r"[a-z]", tok):
                skipped.append([no, m.group(0), "未登记的单位或有歧义，保持原样"])
            return m.group(0)
        if neg and tok in TEMP:
            out = "零下" + num + w
        else:
            out = (neg or "") + num + w
        changes.append([no, "单位", m.group(0), out])
        return out
    s = UNIT_RE.sub(unit_sub, line)

    def form_sub(m):
        seg = m.group(0)
        if not re.search(r"[=+×÷*]", seg):
            return seg
        t = re.sub(r"\^(\d+)", lambda x: "的平方" if x.group(1) == "2" else "的立方" if x.group(1) == "3" else "的%s次方" % x.group(1), seg)
        t = re.sub(r"\s*([=+×÷*\-/])\s*", lambda x: OPS[x.group(1)], t)
        changes.append([no, "公式", seg, t])
        return t
    s = FORM_RE.sub(form_sub, s)
    for a, b in SYMBOLS:
        if a in s:
            changes.append([no, "符号", a, b])
            s = s.replace(a, b)
    for a, b in POW.items():
        if a in s:
            changes.append([no, "乘方", "x" + a, "x" + b])
            s = s.replace(a, b)
    s = re.sub(r"\^(\d+)", lambda x: "的%s次方" % x.group(1), s)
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
    if not any(l.strip() and not l.strip().startswith("#") for l in lines):
        raise K.KitError("%s 里没有可用的句子。" % path)
    return lines


def run_convert(lines):
    out, changes, skipped = [], [], []
    for i, l in enumerate(lines, 1):
        if not l.strip() or l.strip().startswith("#"):
            out.append(l)
        else:
            out.append(convert_line(l, i, changes, skipped))
    return out, changes, skipped


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def cmd_scan(a):
    lines = read_script(a.script)
    out, ch, sk = run_convert(lines)
    for r in ch:
        print("第%d行 [%s] %s -> %s" % tuple(r))
    for r in sk:
        print("第%d行 [跳过] %s（%s）" % tuple(r))
    print("共 %d 处可改写，%d 处未登记" % (len(ch), len(sk)))
    return 0


def cmd_convert(a):
    lines = read_script(a.script)
    out, ch, sk = run_convert(lines)
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "spoken.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(out) + "\n")
    with open(os.path.join(a.output, "original.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    write_csv(os.path.join(a.output, "changes.csv"), HEAD_C, ch)
    write_csv(os.path.join(a.output, "skipped.csv"), HEAD_S, sk)
    kinds = {}
    for r in ch:
        kinds[r[1]] = kinds.get(r[1], 0) + 1
    rep = ["# 单位符号读法报告", "", "- 句子行数：%d" % len(lines), "- 改写：%d 处（%s）" % (len(ch), "、".join("%s %d" % kv for kv in sorted(kinds.items())) or "无"),
           "- 未登记、保持原样：%d 处" % len(sk), "", "## 改写清单", ""]
    rep += ["- 第%d行 [%s] `%s` -> `%s`" % tuple(r) for r in ch] or ["- 无"]
    rep += ["", "## 未登记（请人工确认读法）", ""] + (["- 第%d行 `%s`：%s" % tuple(r) for r in sk] or ["- 无"])
    with open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(rep) + "\n")
    print("wrote %s/spoken.txt, original.txt, changes.csv, skipped.csv, report.md（改写 %d 处，未登记 %d 处）" % (a.output, len(ch), len(sk)))
    return 0


def cmd_verify(a):
    lines = read_script(a.script)
    out, ch, sk = run_convert(lines)
    p = os.path.join(a.output, "spoken.txt")
    try:
        got = open(p, encoding="utf-8").read().split("\n")
    except OSError:
        raise K.KitError("找不到 %s，请先运行 convert。" % p)
    if got and got[-1] == "":
        got.pop()
    bad = [i + 1 for i in range(max(len(got), len(out))) if (got[i] if i < len(got) else None) != (out[i] if i < len(out) else None)]
    _, ch2, _ = run_convert(got)
    left = [r for r in ch2 if r[1] == "单位"]
    print("行数 %d / %d，不一致 %d 行，残留可改写的单位 %d 处" % (len(lines), len(got), len(bad), len(left)))
    if bad or left:
        print("不通过：" + ("行 %s " % bad if bad else "") + ("仍有单位未改写" if left else ""))
        return 1
    print("verify ok：spoken.txt 与重新计算一致，行数相同")
    return 0


DEMO = [
    "# 示例稿：每行一句",
    "动车时速350km/h，全程约4.5h。",
    "今天气温-5℃，体感36.5°C的地方也有。",
    "客厅面积28m²，层高2.8m，误差±3%。",
    "勾股定理是x²+y²=z²，质能方程是E=mc²。",
    "这块硬盘2TB，网速500Mbps，内存16GB。",
    "5×3=15，20÷4=5，8-3=5。",
    "他每天跑10km，配速6min/km。",
    "新手机支持5G和4K录像，续航3A。",
]


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(DEMO) + "\n")
    print("wrote %s/script.txt（%d 行示例稿）" % (a.output, len(DEMO) - 1))
    return 0


def cmd_selftest(a):
    def c(s):
        ch, sk = [], []
        return convert_line(s, 1, ch, sk), sk
    assert c("时速350km/h")[0] == "时速350千米每小时"
    assert c("28m²")[0] == "28平方米" and c("20m2")[0] == "20平方米"
    assert c("-5℃")[0] == "零下5摄氏度" and c("36.5°C")[0] == "36.5摄氏度"
    assert c("x²+y²=z²")[0] == "x的平方加y的平方等于z的平方"
    assert c("气温-5℃")[0] == "气温零下5摄氏度"
    assert c("是x²+y²=z²")[0] == "是x的平方加y的平方等于z的平方"
    assert c("5×3=15")[0] == "5乘3等于15"
    assert c("2026-12-16")[0] == "2026-12-16"
    assert c("iPhone15Pro")[0] == "iPhone15Pro"
    o, sk = c("支持5G")
    assert o == "支持5G" and len(sk) == 1
    assert c("5kg+3kg=8kg")[0] == "5千克加3千克等于8千克"
    assert c("a=100km/h")[0] == "a等于100千米每小时"
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_units.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="units_demo"); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("scan"); c.add_argument("script"); c.set_defaults(fn=cmd_scan)
    c = s.add_parser("convert"); c.add_argument("script"); c.add_argument("-o", "--output", default="units_out"); c.set_defaults(fn=cmd_convert)
    c = s.add_parser("verify"); c.add_argument("script"); c.add_argument("output"); c.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
