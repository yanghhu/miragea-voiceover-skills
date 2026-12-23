#!/usr/bin/env python3
"""Voiceover speaking-rate calibration (口播语速校准): turn a few lines you really timed (your own reading or a test dub)
into a units-per-second rate, then check how long a script will run and how many units a target length allows.
The script reads files only; it never calls the service, never plays audio and never changes your lines.

  python3 scripts/voice_rate.py selftest
  python3 scripts/voice_rate.py demo -o DIR                    # DIR/samples.csv, DIR/script.txt, no key, no network
  python3 scripts/voice_rate.py fit SAMPLES.csv -o OUT         # OUT/rate.json, fit.csv, report.md
  python3 scripts/voice_rate.py budget OUT/rate.json --seconds 30
  python3 scripts/voice_rate.py check SCRIPT.txt OUT/rate.json --seconds 30 -o OUT2   # OUT2/est.csv, report.md, trim.txt
  python3 scripts/voice_rate.py verify SCRIPT.txt OUT2         # est.csv rows match the script, total adds up

SAMPLES.csv: UTF-8, header 文本,秒数 ; one timed line per row. SCRIPT.txt: one line per row (blank and # rows skipped).
A unit = one Chinese character, one digit, or one Latin word; punctuation is not counted.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, json, os, re, statistics, sys

VERSION = "1.0.0"
HEAD = ["行号", "单位数", "估算秒数", "文本"]
FHEAD = ["序号", "单位数", "秒数", "每秒单位数", "判断", "文本"]
CJK = re.compile(r"[\u3400-\u9fff]")
LAT = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")
DIG = re.compile(r"[0-9０-９]")


class Err(Exception):
    pass


def units(t):
    return len(CJK.findall(t)) + len(DIG.findall(t)) + len(LAT.findall(t))


def safe(v):
    v = str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


def esc(t):
    return re.sub(r"([\\`*_{}\[\]()#+!|<>~&])", r"\\\1", t)


def read_text(path):
    try:
        return open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n")
    except OSError:
        raise Err("找不到文件：%s" % path)
    except UnicodeDecodeError:
        raise Err("%s 不是 UTF-8 文本，请先另存为 UTF-8。" % path)


def read_lines(path):
    rows = [(i, l.strip()) for i, l in enumerate(read_text(path).split("\n"), 1) if l.strip() and not l.strip().startswith("#")]
    if not rows:
        raise Err("%s 里没有可用的台词行。" % path)
    return rows


def read_samples(path):
    text = read_text(path)
    rows = list(csv.DictReader(text.split("\n")))
    if not rows or "文本" not in rows[0] or "秒数" not in rows[0]:
        raise Err("%s 需要表头 文本,秒数。" % path)
    out = []
    for i, r in enumerate(rows, 1):
        t = (r["文本"] or "").strip()
        if not t or t.startswith("#"):
            continue
        try:
            sec = float(r["秒数"])
        except (TypeError, ValueError):
            raise Err("第 %d 条样本的秒数不是数字：%r" % (i, r["秒数"]))
        if sec <= 0:
            raise Err("第 %d 条样本的秒数必须大于 0。" % i)
        n = units(t)
        if n == 0:
            raise Err("第 %d 条样本里没有可数的字。" % i)
        out.append((i, n, sec, t))
    return out


def load_rate(path):
    try:
        d = json.load(open(path, encoding="utf-8"))
        float(d["rate"]); float(d["slow"]); float(d["fast"])
        return d
    except OSError:
        raise Err("找不到文件：%s，请先运行 fit。" % path)
    except (ValueError, KeyError, TypeError):
        raise Err("%s 不是 fit 生成的 rate.json。" % path)


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def cmd_fit(a):
    s = read_samples(a.samples)
    if len(s) < 3:
        raise Err("至少需要 3 条计时样本（建议 5 条以上，长短不同）。")
    rates = [n / sec for _, n, sec, _ in s]
    med = statistics.median(rates)
    rows, good = [], []
    for (i, n, sec, t), r in zip(s, rates):
        flag = "偏离" if (r < med * 0.75 or r > med * 1.25) else "采用"
        if flag == "采用":
            good.append(r)
        rows.append([i, n, "%.2f" % sec, "%.2f" % r, flag, safe(t)])
    use = statistics.median(good)
    slow, fast = min(good), max(good)
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "fit.csv"), FHEAD, rows)
    data = dict(rate=round(use, 3), slow=round(slow, 3), fast=round(fast, 3), samples=len(s), used=len(good), unit="字/词每秒")
    json.dump(data, open(os.path.join(a.output, "rate.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    rep = ["# 口播语速校准", "",
           "- 样本：%d 条，采用 %d 条，偏离 %d 条（偏离指每秒单位数比中位数快或慢 25%% 以上）" % (len(s), len(good), len(s) - len(good)),
           "- 校准语速：每秒 %.2f 个单位（中位数）；较慢 %.2f，较快 %.2f" % (use, slow, fast),
           "- 单位：一个汉字、一个数字或一个英文单词算一个，标点不算", "", "## 逐条", ""]
    for r in rows:
        rep.append("- 第%s条：%s 单位，%s 秒，每秒 %s（%s）：%s" % (r[0], r[1], r[2], r[3], r[4], esc(r[5].lstrip("'"))))
    rep += ["", "## 怎么用", "",
            "1. 偏离的样本多半是停顿特别多或特别少，换一条更接近正式台词的再计时。",
            "2. 用 budget 看目标时长能放多少单位，用 check 估算整份台词本。",
            "3. 这是你这批样本的语速，换角色、换语速档、换语气后要重新校准。",
            "", "语速来自你自己填的秒数；脚本不听音频，也不保证成品时长与估算一致。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(rep) + "\n")
    print("样本 %d 条，采用 %d 条；每秒 %.2f 个单位（较慢 %.2f，较快 %.2f）；wrote %s/rate.json, fit.csv, report.md"
          % (len(s), len(good), use, slow, fast, a.output))
    return 0


def cmd_budget(a):
    d = load_rate(a.rate)
    if a.seconds <= 0:
        raise Err("--seconds 必须大于 0。")
    print("目标 %.1f 秒：约 %d 个单位（较慢语速下 %d，较快语速下 %d）"
          % (a.seconds, round(a.seconds * d["rate"]), int(a.seconds * d["slow"]), round(a.seconds * d["fast"])))
    return 0


def cmd_check(a):
    d = load_rate(a.rate)
    rows = read_lines(a.script)
    table, tot_u, tot_s = [], 0, 0.0
    for no, t in rows:
        n = units(t)
        sec = n / d["rate"]
        tot_u += n; tot_s += sec
        table.append([no, n, "%.1f" % sec, safe(t)])
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "est.csv"), HEAD, table)
    lo, hi = tot_u / d["fast"], tot_u / d["slow"]
    rep = ["# 口播时长估算", "",
           "- 台词：%d 行，共 %d 个单位，校准语速每秒 %.2f" % (len(rows), tot_u, d["rate"]),
           "- 估算总时长：%.1f 秒（较快语速 %.1f 秒，较慢语速 %.1f 秒）" % (tot_s, lo, hi)]
    trim = []
    if a.seconds:
        over = tot_s - a.seconds
        if over > 0:
            cut = int(over * d["rate"] + 0.999)
            rep.append("- 目标 %.1f 秒：按校准语速超出约 %.1f 秒，约需删减 %d 个单位" % (a.seconds, over, cut))
            order = sorted(table, key=lambda r: -r[1])[:3]
            for r in order:
                trim.append("第%d行 %d 个单位，可考虑精简：%s" % (r[0], r[1], r[3].lstrip("'")))
        else:
            rep.append("- 目标 %.1f 秒：按校准语速还剩约 %.1f 秒" % (a.seconds, -over))
    rep += ["", "## 逐行估算", ""]
    for r in table:
        rep.append("- 第%d行：%d 单位，约 %s 秒：%s" % (r[0], r[1], r[2], esc(r[3].lstrip("'"))))
    rep += ["", "## 怎么用", "",
            "1. 超出目标时，先看 trim.txt 里最长的几行，自己决定怎么精简；脚本不会改台词。",
            "2. 改完台词再 check，直到估算落在目标内。",
            "3. 配音后用成品实际时长再校准一次，下一份台词会更准。",
            "", "这是按字数换算的估算，不含画面停顿和片头片尾。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(rep) + "\n")
    with open(os.path.join(a.output, "trim.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(trim) + "\n" if trim else "没有需要精简的行。\n")
    print("台词 %d 行，%d 个单位，估算 %.1f 秒；wrote %s/est.csv, report.md, trim.txt" % (len(rows), tot_u, tot_s, a.output))
    return 0


def cmd_verify(a):
    rows = read_lines(a.script)
    text = dict(rows)
    try:
        with open(os.path.join(a.output, "est.csv"), encoding="utf-8-sig", newline="") as f:
            table = list(csv.DictReader(f))
    except OSError:
        raise Err("找不到 %s/est.csv，请先运行 check。" % a.output)
    problems, seen = [], set()
    for r in table:
        no = int(r["行号"])
        if no in seen:
            problems.append("第 %d 行重复" % no)
        seen.add(no)
        t = r["文本"]
        if text.get(no) != t and text.get(no) != t.lstrip("'"):
            problems.append("第 %d 行与台词本不一致" % no)
        if int(r["单位数"]) != units(text.get(no, "")):
            problems.append("第 %d 行单位数不对" % no)
    miss = sorted(set(text) - seen)
    if miss:
        problems.append("台词本里这些行没进清单：" + "、".join(map(str, miss[:5])))
    print("台词 %d 行，清单 %d 行" % (len(rows), len(table)))
    if problems:
        print("不通过：" + "；".join(problems))
        return 1
    print("verify ok：清单里每一行都与台词本一字不差，单位数正确，没有重复也没有遗漏")
    return 0


DEMO_SAMPLES = [("大家好，这里是青禾社区的周末通知。", 3.4),
                ("本周六上午九点，社区活动室有免费的手机使用课。", 4.6),
                ("请带上自己的手机和充电器，课程大约一小时。", 4.3),
                ("名额有限，报名请到一楼服务台，或者拨打服务电话。", 5.0),
                ("谢谢大家。", 1.2)]
DEMO_SCRIPT = ["# 虚构的社区活动口播：只用来试跑",
               "大家好，这里是青禾社区的周末通知。",
               "本周六上午九点，社区活动室开设手机使用课，适合第一次用智能手机的居民。",
               "课程分三个部分：打电话和发消息、拍照和分享、识别常见的诈骗短信。",
               "请带上自己的手机和充电器，课程大约一小时，中间有十分钟休息。",
               "报名请到一楼服务台登记姓名和电话，名额有限，先到先得。",
               "谢谢大家，周六见。"]


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "samples.csv"), ["文本", "秒数"], [[t, s] for t, s in DEMO_SAMPLES])
    open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(DEMO_SCRIPT) + "\n")
    print("wrote %s/samples.csv（%d 条，虚构计时）和 script.txt（%d 行，虚构）" % (a.output, len(DEMO_SAMPLES), len(DEMO_SCRIPT) - 1))
    return 0


def cmd_selftest(a):
    import tempfile
    assert units("你好，world 2024。") == 2 + 1 + 4
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    assert cmd_fit(argparse.Namespace(samples=d + "/samples.csv", output=d + "/f")) == 0
    assert cmd_budget(argparse.Namespace(rate=d + "/f/rate.json", seconds=30.0)) == 0
    ns = argparse.Namespace(script=d + "/script.txt", rate=d + "/f/rate.json", seconds=20.0, output=d + "/o")
    assert cmd_check(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_rate.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="rate_demo"); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("fit"); c.add_argument("samples"); c.add_argument("-o", "--output", default="rate_out"); c.set_defaults(fn=cmd_fit)
    c = s.add_parser("budget"); c.add_argument("rate"); c.add_argument("--seconds", type=float, required=True); c.set_defaults(fn=cmd_budget)
    c = s.add_parser("check"); c.add_argument("script"); c.add_argument("rate"); c.add_argument("--seconds", type=float, default=0.0)
    c.add_argument("-o", "--output", default="rate_check"); c.set_defaults(fn=cmd_check)
    c = s.add_parser("verify"); c.add_argument("script"); c.add_argument("output"); c.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
