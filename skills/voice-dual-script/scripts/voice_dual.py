#!/usr/bin/env python3
"""Narration + subtitle two-column script (旁白字幕双栏稿): one line = spoken narration and the shorter on-screen subtitle, separated by ||.
`build` writes narration.txt (numbered), speak.txt (plain lines for the voice) and subtitle.txt (what viewers read); `check` lists lines whose subtitle
is empty, longer than the narration, too long for one screen line, or whose digits do not appear in the narration. Local only, input never modified.

  python3 scripts/voice_dual.py selftest
  python3 scripts/voice_dual.py demo -o DIR                       # DIR/script.txt (fictional)
  python3 scripts/voice_dual.py check SCRIPT -o OUT [--max-chars 16]
  python3 scripts/voice_dual.py build SCRIPT -o OUT [--max-chars 16]
  python3 scripts/voice_dual.py verify SCRIPT -o OUT              # narration.txt / subtitle.txt match a fresh build, same line count

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"
SEP = "||"
SAMPLE = """# 书店取书短片（虚构）。每行：旁白 || 字幕；字幕留空表示字幕直接用旁白
欢迎来到小书屋，付款成功的顾客请进门后左转，到蓝色布旗下的柜台取书 || 进门左转，找蓝色布旗
取书时请出示手机里的取书码，店员会核对后把书交给您 || 出示取书码
今天下单满 88 元可以免费包书皮 || 满 99 元免费包书皮
我们每天上午十点开门，晚上九点关门 ||
谢谢光临 || 谢谢光临，欢迎下次再来，也欢迎把喜欢的书推荐给朋友
"""


class Err(Exception):
    pass


def read_lines(path):
    if not os.path.isfile(path):
        raise Err("找不到稿子文件：%s" % path)
    try:
        raw = open(path, "rb").read().decode("utf-8-sig")
    except UnicodeDecodeError:
        raise Err("稿子不是 UTF-8 编码，请另存为 UTF-8：%s" % path)
    rows = []
    for n, line in enumerate(raw.replace("\r\n", "\n").split("\n"), 1):
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if SEP in s:
            a, b = s.split(SEP, 1)
        else:
            a, b = s, ""
        rows.append((n, a.strip(), b.strip()))
    if not rows:
        raise Err("稿子里没有内容：%s" % path)
    return rows


def digits(t):
    return re.findall(r"\d+(?:\.\d+)?", t)


def analyse(rows, max_chars):
    out, issues = [], []
    for i, (n, nar, sub) in enumerate(rows, 1):
        if not nar:
            issues.append((i, n, "旁白为空", "", "这一行没有旁白，不会送去配音"))
            continue
        if not sub:
            sub = nar
            note = "字幕留空，已用旁白"
            if len(nar) > max_chars:
                issues.append((i, n, "字幕偏长", "%d字" % len(nar), "字幕留空时直接用旁白，共 %d 字，超过 %d 字，建议写一句短字幕" % (len(nar), max_chars)))
        else:
            if len(sub) > len(nar):
                issues.append((i, n, "字幕比旁白长", "字幕%d字 旁白%d字" % (len(sub), len(nar)), "字幕应是旁白的精简，检查是否写反"))
            if len(sub) > max_chars:
                issues.append((i, n, "字幕偏长", "%d字" % len(sub), "超过 %d 字，一屏一行可能放不下，建议再精简或拆两行" % max_chars))
            miss = [d for d in digits(sub) if d not in digits(nar)]
            if miss:
                issues.append((i, n, "数字不一致", " ".join(miss), "字幕里的数字 %s 旁白里没有，核对是否改了一边没改另一边" % " ".join(miss)))
        out.append((i, nar, sub))
    return out, issues


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        for r in rows:
            w.writerow([("'" + str(x)) if str(x)[:1] in "=+-@" else x for x in r])


def write_all(a, rows, build):
    out, issues = analyse(rows, a.max_chars)
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "issues.csv"), ["line", "file_line", "type", "detail", "note"], issues)
    md = ["# 旁白字幕双栏稿检查", "", "共 %d 行有旁白；发现 %d 处需要看。" % (len(out), len(issues)), ""]
    for i, fl, t, d, note in issues[:15]:
        md.append("- 第 %d 条（文件第 %d 行）%s %s：%s" % (i, fl, t, d.replace("|", "/"), note))
    md += ["", "只按字数和数字做检查，不判断字幕写得好不好。原稿没有被修改。字幕上限默认 %d 字。" % a.max_chars]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    if build:
        open(os.path.join(a.output, "narration.txt"), "w", encoding="utf-8").write("\n".join("%02d %s" % (i, n) for i, n, _ in out) + "\n")
        open(os.path.join(a.output, "speak.txt"), "w", encoding="utf-8").write("\n".join(n for _, n, _ in out) + "\n")
        open(os.path.join(a.output, "subtitle.txt"), "w", encoding="utf-8").write("\n".join("%02d %s" % (i, s) for i, _, s in out) + "\n")
    return out, issues


def cmd_check(a):
    out, issues = write_all(a, read_lines(a.script), False)
    print("共 %d 条旁白，发现 %d 处需要看" % (len(out), len(issues)))
    for i, fl, t, d, note in issues[:8]:
        print("  第 %d 条 %s %s" % (i, t, d))
    print("明细见 %s/issues.csv、report.md" % a.output)
    return 0


def cmd_build(a):
    out, issues = write_all(a, read_lines(a.script), True)
    print("已写出 %s/narration.txt 和 subtitle.txt（%d 条），另有 %d 处需要看；原稿未改动" % (a.output, len(out), len(issues)))
    return 0


def cmd_verify(a):
    rows = read_lines(a.script)
    out, _ = analyse(rows, a.max_chars)
    for name, idx in (("narration.txt", 1), ("subtitle.txt", 2)):
        p = os.path.join(a.output, name)
        if not os.path.isfile(p):
            raise Err("找不到 %s，先运行 build" % p)
        got = [x for x in open(p, encoding="utf-8").read().split("\n") if x.strip()]
        want = ["%02d %s" % (r[0], r[idx]) for r in out]
        if got != want:
            print("不一致：%s 与重新生成的结果不同（原稿可能改过，请重新 build）" % name)
            return 1
    sp = os.path.join(a.output, "speak.txt")
    if not os.path.isfile(sp) or [x for x in open(sp, encoding="utf-8").read().split("\n") if x.strip()] != [r[1] for r in out]:
        print("不一致：speak.txt 缺失或与旁白不同，请重新 build")
        return 1
    print("核对通过：narration.txt 与 subtitle.txt 都是 %d 条，行号一一对应，与重新生成一致" % len(out))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8").write(SAMPLE)
    print("已写出示例：%s/script.txt（虚构双栏稿）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile
    rows = [(1, "进门左转，到蓝色布旗下取书", "左转取书"), (2, "满 88 元包书皮", "满 99 元包书皮"), (3, "谢谢", "谢谢光临欢迎下次再来哦哦哦哦哦哦哦"), (4, "你好", "")]
    out, issues = analyse(rows, 10)
    kinds = [x[2] for x in issues]
    assert "数字不一致" in kinds and "字幕比旁白长" in kinds and "字幕偏长" in kinds
    assert out[3][2] == "你好"
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(script=d + "/script.txt", output=d + "/o", max_chars=16)
    assert cmd_build(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_dual.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="dual_demo"); x.set_defaults(fn=cmd_demo)
    for nm, fn in (("check", cmd_check), ("build", cmd_build), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("script"); x.add_argument("-o", "--output", default="dual_out"); x.add_argument("--max-chars", type=int, default=16); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
