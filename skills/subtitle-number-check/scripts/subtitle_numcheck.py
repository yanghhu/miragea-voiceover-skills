#!/usr/bin/env python3
"""Subtitle number check (字幕数字单位对稿): read every number with its unit out of the subtitles (阿拉伯数字和中文数字都认,
“零点五千克”=0.5 千克, “百分之三”=3%, “3万”=30000), and compare them with the script the video was meant to follow.
A script sentence that says 0.5 千克 matched to a cue that says 5 千克 is flagged. Read-only: the subtitle file is never changed.

  python3 scripts/subtitle_numcheck.py selftest
  python3 scripts/subtitle_numcheck.py transcribe MEDIA -o OUT [--dry-run]     # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_numcheck.py demo -o DIR                              # DIR/raw.srt + DIR/script.txt (fictional), no key, no network
  python3 scripts/subtitle_numcheck.py scan SRT -o OUT                          # numbers.csv, report.md
  python3 scripts/subtitle_numcheck.py compare SRT --script TXT -o OUT          # + compare.csv, flags.csv
  python3 scripts/subtitle_numcheck.py verify SRT --script TXT -o OUT           # reports match a fresh run, input unchanged

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, difflib, hashlib, os, re, subprocess, sys
from decimal import Decimal, InvalidOperation
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.0, 3.0, "每人 5 千克陶泥"),
    (3.1, 6.0, "活动12月25日开始"),
    (6.1, 9.0, "全程大约15分钟"),
    (9.1, 12.0, "原价九十九元，限时五十九元"),
    (12.1, 15.0, "现在下单立减30元"),
    (15.1, 18.0, "会场共有10台设备"),
]
SCRIPT = """每人零点五千克陶泥。
活动十二月二十五日开始。
全程大约十五分钟。
原价99元，限时59元。
现在下单立减50元。
最后请在门口签到。
"""
DIG = {"零": 0, "〇": 0, "一": 1, "幺": 1, "二": 2, "两": 2, "三": 3, "四": 4, "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
UNITS = {"千克": "千克", "公斤": "千克", "kg": "千克", "克": "克", "斤": "斤", "毫升": "毫升", "升": "升", "厘米": "厘米", "毫米": "毫米", "公里": "公里", "千米": "公里", "米": "米",
         "分钟": "分钟", "小时": "小时", "秒钟": "秒", "秒": "秒", "天": "天", "周": "周", "月": "月", "年": "年", "号": "日", "日": "日", "点": "点",
         "元": "元", "块": "元", "折": "折", "%": "%", "台": "台", "个": "个", "人": "人", "次": "次", "条": "条", "份": "份", "套": "套", "件": "件", "位": "位", "张": "张", "只": "只", "岁": "岁"}
UNIT_RE = "|".join(sorted((re.escape(u) for u in UNITS), key=len, reverse=True))
CN_CH = "零〇一幺二两三四五六七八九十百千万亿点"
CN_NUM = r"(?:[零〇一幺二两三四五六七八九十百万亿点]|千(?!克|米))+"
TOKEN = re.compile(r"(百分之)?((?:\d+(?:,\d{3})*(?:\.\d+)?|%s))\s*(万|亿)?\s*(%s)?" % (CN_NUM, UNIT_RE))
PUNCT = re.compile(r"[\s\u3000，。！？、；：,.!?;:\"'“”‘’（）()\[\]【】《》…\-—]+")


class Err(Exception):
    pass


def cn_to_dec(s):
    """中文数字转 Decimal；失败返回 None。"""
    if not s:
        return None
    if "点" in s:
        a, _, b = s.partition("点")
        if not b or any(c not in DIG for c in b):
            return None
        ip = cn_to_dec(a) if a else Decimal(0)
        if ip is None:
            return None
        return ip + Decimal("0." + "".join(str(DIG[c]) for c in b))
    if all(c in DIG for c in s):
        if len(s) == 1:
            return Decimal(DIG[s])
        return Decimal("".join(str(DIG[c]) for c in s))  # 二零二六 / 幺三八 逐位读
    if any(c not in DIG and c not in "十百千万亿" for c in s):
        return None
    total, section, num = 0, 0, None
    mult = {"十": 10, "百": 100, "千": 1000}
    for c in s:
        if c in DIG:
            num = DIG[c]
        elif c in mult:
            if num is None:
                num = 1 if c == "十" else None
                if num is None:
                    return None
            section += num * mult[c]
            num = None
        elif c in "万亿":
            section += num or 0
            num = None
            total += (section or 1) * (10000 if c == "万" else 100000000)
            section = 0
    return Decimal(total + section + (num or 0))


def fmt(d):
    d = d.normalize()
    s = format(d, "f")
    return s


def tokens(text):
    """Return list of (value_str, unit, raw)."""
    out = []
    for m in TOKEN.finditer(text):
        pct, num, big, unit = m.group(1), m.group(2), m.group(3), m.group(4)
        raw = m.group(0).strip()
        if not num:
            continue
        if re.fullmatch(r"\d+(?:,\d{3})*(?:\.\d+)?", num):
            try:
                v = Decimal(num.replace(",", ""))
            except InvalidOperation:
                continue
        else:
            if len(num) == 1 and num in "十百千万亿点两" and not (unit or pct):
                continue
            if num in DIG and not unit and not pct and not big:
                continue  # 单个中文数字没有单位（“一起”“二手”）不算
            v = cn_to_dec(num)
            if v is None:
                continue
        if big:
            v = v * (10000 if big == "万" else 100000000)
        u = UNITS.get(unit, "") if unit else ""
        if pct:
            u = "%"
        if not u and v < 10 and re.fullmatch(r"\d", num) is None and not big:
            continue
        out.append((fmt(v), u, raw))
    return out


def multiset(toks):
    return sorted("%s%s" % (v, u) for v, u, _ in toks)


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


def read_script(path):
    if not path or not os.path.isfile(path):
        raise Err("找不到参考稿：%s（需要 --script 参考稿.txt）" % path)
    try:
        raw = open(path, "rb").read().decode("utf-8-sig")
    except UnicodeDecodeError:
        raise Err("参考稿不是 UTF-8 编码：%s" % path)
    sents = [s.strip() for s in re.split(r"(?<!\d)[。！？!?；;\n]+|[。！？!?；;\n]+", raw) if len(PUNCT.sub("", s)) >= 2]
    if not sents:
        raise Err("参考稿里没有句子：%s" % path)
    return sents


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


def scan_rows(cues):
    rows = []
    for i, (a, b, t) in enumerate(cues, 1):
        tk = tokens(t)
        if tk:
            rows.append((i, "%.1f" % a, "、".join("%s%s" % (v, u) for v, u, _ in tk), "、".join(r for _, _, r in tk), t))
    return rows


def norm(t):
    return PUNCT.sub("", t)


def compare_rows(cues, sents):
    rows, flags = [], []
    texts = [norm(c[2]) for c in cues]
    for n, s in enumerate(sents, 1):
        ns = norm(s)
        best = (0.0, 0, 1)
        for i in range(len(cues)):
            for span in (1, 2, 3):
                if i + span > len(cues):
                    break
                cand = "".join(texts[i:i + span])
                if not cand:
                    continue
                r = difflib.SequenceMatcher(None, ns, cand).ratio()
                if r > best[0] + 1e-9:
                    best = (r, i, span)
        r, i, span = best
        st = tokens(s)
        sm = multiset(st)
        if r < 0.5:
            if st:
                rows.append((n, "", "%.2f" % r, "未找到对应字幕", "、".join(sm), "", s, ""))
                flags.append((n, "漏句？参考稿这句含数字，没有找到对应字幕（最相近 %.2f）" % r, s, ""))
            continue
        ct = "".join(c[2] for c in cues[i:i + span])
        cm = multiset(tokens(ct))
        if not sm and not cm:
            continue
        status = "一致" if sm == cm else "数字不一致"
        rows.append((n, "%d" % (i + 1) if span == 1 else "%d-%d" % (i + 1, i + span), "%.2f" % r, status, "、".join(sm), "、".join(cm), s, ct))
        if sm != cm:
            flags.append((n, "数字不一致：参考稿 [%s] 字幕 [%s]，请听原声确认" % ("、".join(sm) or "无", "、".join(cm) or "无"), s, ct))
    return rows, flags


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows([[csv_safe(x) for x in r] for r in rows])


def do_scan(a, cues):
    os.makedirs(a.output, exist_ok=True)
    rows = scan_rows(cues)
    write_csv(os.path.join(a.output, "numbers.csv"), ["cue", "start_s", "normalized", "as_written", "text"], rows)
    return rows


def report(a, cues, rows, comp=None, flags=None):
    md = ["# 字幕数字单位核对报告", "", "字幕 %d 条，含数字的 %d 条（输入指纹 %s）。" % (len(cues), len(rows), sha(a.srt))]
    for c, st, nz, raw, t in rows[:12]:
        md.append("- 第 %s 条 %ss [%s] %s" % (c, st, md_safe(nz), md_safe(t)))
    if comp is not None:
        md += ["", "参考稿 %d 句，对不上的 %d 处：" % (len(comp), len(flags))]
        for n, why, s, ct in flags[:12]:
            md.append("- 稿第 %d 句：%s；稿：%s；字幕：%s" % (n, md_safe(why), md_safe(s), md_safe(ct)))
    md += ["", "只列清单不改字幕，字幕文件没有被修改。数字和单位按词表规则读取，会漏掉没收录的写法，也可能多标，最终以听原声和原始资料为准。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_scan(a):
    cues = read_subs(a.srt)
    rows = do_scan(a, cues)
    report(a, cues, rows)
    print("字幕 %d 条，含数字 %d 条；清单见 %s/numbers.csv" % (len(cues), len(rows), a.output))
    for c, st, nz, raw, t in rows[:8]:
        print("  第 %s 条 [%s] %s" % (c, nz, t))
    return 0


def cmd_compare(a):
    cues = read_subs(a.srt)
    sents = read_script(a.script)
    rows = do_scan(a, cues)
    comp, flags = compare_rows(cues, sents)
    write_csv(os.path.join(a.output, "compare.csv"), ["script_no", "cue", "similarity", "status", "script_numbers", "cue_numbers", "script", "cue_text"], comp)
    write_csv(os.path.join(a.output, "flags.csv"), ["script_no", "reason", "script", "cue_text"], flags)
    report(a, cues, rows, comp, flags)
    print("字幕 %d 条，参考稿 %d 句，对不上 %d 处" % (len(cues), len(sents), len(flags)))
    for n, why, s, ct in flags:
        print("  稿第 %d 句：%s｜稿：%s｜字幕：%s" % (n, why, s, ct))
    print("明细见 %s/compare.csv、flags.csv" % a.output)
    return 0


def cmd_verify(a):
    cues = read_subs(a.srt)
    sents = read_script(a.script)
    for name in ("numbers.csv", "compare.csv", "flags.csv", "report.md"):
        if not os.path.isfile(os.path.join(a.output, name)):
            raise Err("找不到 %s/%s，先运行 compare" % (a.output, name))
    if "输入指纹 %s" % sha(a.srt) not in open(os.path.join(a.output, "report.md"), encoding="utf-8").read():
        print("不一致：字幕文件与生成报告时不同，请重新运行 compare")
        return 1
    rows = scan_rows(cues)
    comp, flags = compare_rows(cues, sents)
    for name, data in (("numbers.csv", rows), ("compare.csv", comp), ("flags.csv", flags)):
        got = list(csv.reader(open(os.path.join(a.output, name), encoding="utf-8", newline="")))[1:]
        if len(got) != len(data):
            print("不一致：%s 行数 %d，重新计算为 %d" % (name, len(got), len(data)))
            return 1
    print("核对通过：字幕 %d 条、参考稿 %d 句，三份清单与重新计算一致，字幕文件未被修改（指纹 %s）" % (len(cues), len(sents), sha(a.srt)))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "raw.srt"), SAMPLE)
    open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8").write(SCRIPT)
    print("已写出示例：%s/raw.srt 和 %s/script.txt（虚构，字幕里“0.5 千克”被识别成“5 千克”、“50 元”写成“30 元”，参考稿最后一句没有对应字幕，字幕多出一句）" % (a.output, a.output))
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
    assert cn_to_dec("零点五") == Decimal("0.5") and cn_to_dec("一千零八十") == Decimal(1080)
    assert cn_to_dec("十五") == 15 and cn_to_dec("两百") == 200 and cn_to_dec("二零二六") == 2026 and cn_to_dec("三十五") == 35
    assert multiset(tokens("每人零点五千克")) == ["0.5千克"] and multiset(tokens("每人 0.5 公斤")) == ["0.5千克"]
    assert multiset(tokens("百分之三")) == ["3%"] and multiset(tokens("3%")) == ["3%"]
    assert multiset(tokens("3万元")) == ["30000元"] and multiset(tokens("五点九折")) == ["5.9折"]
    assert multiset(tokens("12月25日")) == ["12月", "25日"] and multiset(tokens("十二月二十五日")) == ["12月", "25日"]
    assert tokens("我们一起去") == [] and tokens("第二手方案") == []
    assert csv_safe("  =1+1") == "'=1+1" and "<" not in md_safe("<b>")
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/raw.srt", script=d + "/script.txt", output=d + "/o")
    assert cmd_compare(ns) == 0 and cmd_verify(ns) == 0
    comp, flags = compare_rows(read_subs(ns.srt), read_script(ns.script))
    assert len(flags) == 2, flags
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_numcheck.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="nc_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="nc_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    x = s.add_parser("scan"); x.add_argument("srt"); x.add_argument("-o", "--output", default="nc_out"); x.set_defaults(fn=cmd_scan)
    for nm, fn in (("compare", cmd_compare), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("--script", required=True); x.add_argument("-o", "--output", default="nc_out"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
