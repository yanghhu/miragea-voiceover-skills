#!/usr/bin/env python3
"""Translation fit check (配音译文时长预算): before you voice a translated script, check whether each translated line can be spoken
inside the time window of the original line. Each line of the sheet is  开始-结束 | 原文 | 译文  (times in seconds or mm:ss.s).
The script counts the units of the translation (characters for Chinese, Japanese, Korean; words for other languages), estimates the
speaking time from a rate you set, and flags lines that run past the window, lines that are far too short for it, and writes a
shorten list with the unit budget of every line that needs a rewrite. Text work only: no audio is heard, no network, nothing is generated.

  python3 scripts/voice_tfit.py selftest
  python3 scripts/voice_tfit.py demo -o DIR                       # sample sheets; no key, no network
  python3 scripts/voice_tfit.py check SHEET.txt -o OUT [--cps 4.5] [--wps 2.5] [--tol 0.1] [--min-fill 0.4]
  python3 scripts/voice_tfit.py verify SHEET.txt -o OUT           # recount and compare with OUT/fit.csv

--cps is characters per second (used when the translation is mostly Chinese, Japanese or Korean), --wps is words per second (other
languages). Both are planning numbers you can change; they are not measurements of any voice. Calibrate them from a short sample you
generated yourself. Outputs: report.md, fit.csv, shorten.txt. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, math, os, re, sys

VERSION = "1.0.0"


class Err(Exception):
    pass


CJK = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")


def tsec(s):
    s = s.strip()
    if ":" in s:
        parts = s.split(":")
        if len(parts) > 3:
            raise ValueError(s)
        v = 0.0
        for p in parts:
            v = v * 60 + float(p)
        return v
    return float(s)


def units(text):
    """Return (units, kind): characters when mostly CJK, else words."""
    cj = len(CJK.findall(text))
    letters = len(re.findall(r"[^\W_]", text))
    if letters and cj / letters > 0.5:
        return len(re.findall(r"[^\W_]", text)), "字"
    return len(re.findall(r"[^\W_]+(?:['’-][^\W_]+)*", text)), "词"


def read_sheet(path):
    if not os.path.isfile(path):
        raise Err("找不到文件：%s" % path)
    rows = []
    for i, ln in enumerate(open(path, encoding="utf-8-sig").read().replace("\r\n", "\n").split("\n"), 1):
        if not ln.strip() or ln.lstrip().startswith("#"):
            continue
        parts = [p.strip() for p in re.split(r"[|｜]", ln)]
        if len(parts) != 3 or not parts[2]:
            raise Err("第 %d 行格式应为「开始-结束 | 原文 | 译文」：%s" % (i, ln.strip()[:24]))
        m = re.match(r"^([\d:.]+)\s*[-~–]\s*([\d:.]+)$", parts[0])
        if not m:
            raise Err("第 %d 行时间写法不对：%s" % (i, parts[0]))
        try:
            a, b = tsec(m.group(1)), tsec(m.group(2))
        except ValueError:
            raise Err("第 %d 行时间写法不对：%s" % (i, parts[0]))
        if b <= a:
            raise Err("第 %d 行结束时间不晚于开始时间" % i)
        rows.append(dict(no=len(rows) + 1, src=i, start=a, end=b, source=parts[1], target=parts[2]))
    if not rows:
        raise Err("%s 里没有内容" % path)
    return rows


def analyse(a):
    rows = read_sheet(a.sheet)
    out, flags = [], []
    for r in rows:
        n, kind = units(r["target"])
        rate = a.cps if kind == "字" else a.wps
        slot = r["end"] - r["start"]
        est = n / rate
        ratio = est / slot
        budget = int(math.floor(slot * rate))
        status = "ok"
        if ratio > 1 + a.tol:
            status = "超出"
            flags.append(("译文超出时间窗", r["no"], "估算 %.1f 秒，窗口 %.1f 秒；预算约 %d%s，现在 %d%s" % (est, slot, budget, kind, n, kind)))
        elif ratio < a.min_fill:
            status = "过短"
            flags.append(("译文明显偏短", r["no"], "估算 %.1f 秒，窗口 %.1f 秒（填满 %.0f%%），确认有没有漏译" % (est, slot, ratio * 100)))
        out.append(dict(r, units=n, kind=kind, slot=slot, est=est, ratio=ratio, budget=budget, status=status))
    return out, flags


def write_all(a, out, flags):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "fit.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["no", "start", "end", "slot_sec", "units", "unit_kind", "est_sec", "fill_pct", "budget_units", "status", "target"])
        for o in out:
            w.writerow([o["no"], "%.2f" % o["start"], "%.2f" % o["end"], "%.2f" % o["slot"], o["units"], o["kind"], "%.2f" % o["est"],
                        "%.0f" % (o["ratio"] * 100), o["budget"], o["status"], o["target"]])
    bad = [o for o in out if o["status"] == "超出"]
    with open(os.path.join(a.output, "shorten.txt"), "w", encoding="utf-8", newline="\n") as f:
        for o in bad:
            f.write("第 %d 条｜窗口 %.1f 秒｜预算约 %d%s｜现在 %d%s｜原文：%s｜现译文：%s\n" % (o["no"], o["slot"], o["budget"], o["kind"], o["units"], o["kind"], o["source"], o["target"]))
    md = ["# 译文时长预算报告", "",
          "共 %d 条；估算速度为每秒 %.1f 字或每秒 %.1f 词，只是计划用数字，请按自己生成过的样本调整。" % (len(out), a.cps, a.wps), "",
          "| 条 | 窗口秒 | 译文量 | 估算秒 | 填满 | 预算 | 状态 |", "|---|---|---|---|---|---|---|"]
    for o in out:
        md.append("| %d | %.1f | %d%s | %.1f | %.0f%% | %d%s | %s |" % (o["no"], o["slot"], o["units"], o["kind"], o["est"], o["ratio"] * 100, o["budget"], o["kind"], o["status"]))
    md += ["", "## 提醒（%d 条）" % len(flags), ""]
    md += ["- %s｜第 %d 条｜%s" % f for f in flags] or ["- 没有需要处理的地方"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_check(a):
    out, flags = analyse(a)
    write_all(a, out, flags)
    n_over = sum(1 for o in out if o["status"] == "超出")
    n_short = sum(1 for o in out if o["status"] == "过短")
    print("共 %d 条：超出 %d 条、过短 %d 条、合格 %d 条" % (len(out), n_over, n_short, len(out) - n_over - n_short))
    for o in out:
        print("  第 %d 条：窗口 %.1f 秒，译文 %d%s，估算 %.1f 秒（%s）" % (o["no"], o["slot"], o["units"], o["kind"], o["est"], o["status"]))
    print("提醒 %d 条，详见 %s/report.md；需缩短的见 %s/shorten.txt" % (len(flags), a.output, a.output))
    return 0


def cmd_verify(a):
    out, _ = analyse(a)
    p = os.path.join(a.output, "fit.csv")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 check" % p)
    got = list(csv.DictReader(open(p, encoding="utf-8")))
    if len(got) != len(out) or any(int(g["units"]) != o["units"] or g["status"] != o["status"] for g, o in zip(got, out)):
        print("不一致：fit.csv 与翻译表重新统计的结果不同，请重新运行 check")
        return 1
    print("核对通过：%d 条，与翻译表一致" % len(out))
    return 0


DEMO = """# 开始-结束 | 原文 | 译文
0.0-3.0 | 今天我们来看一下社区的冬季用电安全。 | Today we take a look at winter electrical safety in our community, including heaters, power strips and old wiring.
3.0-5.0 | 先说取暖器。 | Heaters first.
5.0-9.0 | 不要贴着窗帘放，也不要用它烘衣服。 | Keep them away from curtains, and never dry clothes on them.
9.0-14.0 | 出门前，把电源拔掉。 | OK.
"""
DEMO_OK = """# 开始-结束 | 原文 | 译文
0:00.0-0:03.0 | 欢迎收听本期节目。 | Welcome to this episode.
0:03.0-0:07.0 | 今天聊聊冬天怎么安全取暖。 | Today we talk about staying warm safely this winter.
0:07.0-0:10.0 | 先从取暖器说起。 | Let us start with heaters.
"""


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    for n, t in (("translation.txt", DEMO), ("translation_ok.txt", DEMO_OK)):
        open(os.path.join(a.output, n), "w", encoding="utf-8", newline="\n").write(t)
    print("已写出示例：%s/translation.txt（有超出和过短的译文）、translation_ok.txt（合格对照）" % a.output)
    return 0


def mk(sheet, out, cps=4.5, wps=2.5, tol=0.1, min_fill=0.4):
    return argparse.Namespace(sheet=sheet, output=out, cps=cps, wps=wps, tol=tol, min_fill=min_fill)


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    out, flags = analyse(mk(d + "/translation.txt", d + "/o"))
    st = [o["status"] for o in out]
    assert st == ["超出", "ok", "ok", "过短"], st
    write_all(mk(d + "/translation.txt", d + "/o"), out, flags)
    assert cmd_verify(mk(d + "/translation.txt", d + "/o")) == 0
    out2, f2 = analyse(mk(d + "/translation_ok.txt", d + "/o2"))
    assert not f2, f2
    assert units("你好，世界。") == (4, "字") and units("Don't stop now") == (3, "词")
    assert tsec("1:02.5") == 62.5
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_tfit.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="tfit_demo"); x.set_defaults(fn=cmd_demo)
    for nm, fn in (("check", cmd_check), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("sheet"); x.add_argument("-o", "--output", default="tfit_out")
        x.add_argument("--cps", type=float, default=4.5); x.add_argument("--wps", type=float, default=2.5)
        x.add_argument("--tol", type=float, default=0.1); x.add_argument("--min-fill", type=float, default=0.4); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
