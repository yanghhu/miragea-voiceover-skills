#!/usr/bin/env python3
"""Shot voice sheet (分镜配音对照表): turn a shot table (shot, picture, line, shot seconds) into numbered shot rows,
estimate how long each line takes to read and compare it with the shot length, flag lines that will not fit,
shots with several sentences, and shots with no line. Reads files only; never calls the service, never rewrites your text.

  python3 scripts/voice_shot.py selftest
  python3 scripts/voice_shot.py demo -o DIR                     # DIR/shots.csv (fictional 15-second ad), no key, no network
  python3 scripts/voice_shot.py build SHOTS.csv -o OUT [--rate 4]
                                                                # OUT/script.txt, lines.csv, report.md, ideas.txt
  python3 scripts/voice_shot.py verify SHOTS.csv OUT            # script rows == table text, ids contiguous

SHOTS.csv: UTF-8 with a header row. Columns: 镜头秒, 台词, and optionally 画面.
A unit = one Chinese character, one digit or one Latin word. Estimated seconds = units / rate (default 4 per second; use your own measured rate).
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"
HEAD = ["镜头编号", "画面", "台词", "镜头秒", "单位数", "估算秒", "余量秒"]
CJK = re.compile(r"[\u3400-\u9fff]")
LAT = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")
DIG = re.compile(r"[0-9０-９]")
SENT = re.compile(r"[。！？!?；;]")
TIGHT = 0.9
LOOSE = 0.4


class Err(Exception):
    pass


def units(t):
    return len(CJK.findall(t)) + len(DIG.findall(t)) + len(LAT.findall(t))


def safe(v):
    v = str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


def esc(t):
    return re.sub(r"([\\`*_{}\[\]()#+!|<>~&])", r"\\\1", t)


def sentences(t):
    return len([s for s in SENT.split(t) if s.strip()])


def read_shots(path):
    try:
        raw = open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n")
    except OSError:
        raise Err("找不到文件：%s" % path)
    except UnicodeDecodeError:
        raise Err("%s 不是 UTF-8 文本，请先另存为 UTF-8。" % path)
    lines = [l for l in raw.split("\n") if l.strip() and not l.lstrip().startswith("#")]
    rdr = csv.DictReader(lines)
    if not rdr.fieldnames or "台词" not in rdr.fieldnames or "镜头秒" not in rdr.fieldnames:
        raise Err("%s 第一行必须是表头，至少有 镜头秒 和 台词 两列。" % path)
    rows = []
    for i, r in enumerate(rdr, 1):
        try:
            sec = float((r.get("镜头秒") or "").strip())
        except ValueError:
            raise Err("第 %d 个镜头的 镜头秒 不是数字：%s" % (i, r.get("镜头秒")))
        if sec <= 0:
            raise Err("第 %d 个镜头的 镜头秒 必须大于 0。" % i)
        rows.append(dict(no=i, pic=(r.get("画面") or "").strip(), line=(r.get("台词") or "").strip(), sec=sec))
    if not rows:
        raise Err("%s 里没有镜头行。" % path)
    return rows


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def cmd_build(a):
    rows = read_shots(a.shots)
    if a.rate <= 0:
        raise Err("--rate 必须大于 0。")
    os.makedirs(a.output, exist_ok=True)
    table, script, ideas = [], [], []
    total_shot = total_est = 0.0
    for r in rows:
        tag = "SH-%02d" % r["no"]
        total_shot += r["sec"]
        if not r["line"]:
            ideas.append("%s 没有台词：这一镜是留白还是漏写？留白就不用配音。" % tag)
            continue
        u = units(r["line"])
        est = u / a.rate
        total_est += est
        left = r["sec"] - est
        table.append([tag, safe(r["pic"]), safe(r["line"]), "%g" % r["sec"], u, "%.1f" % est, "%.1f" % left])
        script.append(r["line"])
        if est > r["sec"]:
            ideas.append("%s 台词约 %.1f 秒，镜头只有 %g 秒，超出 %.1f 秒：删字，或把镜头拉长。" % (tag, est, r["sec"], est - r["sec"]))
        elif est > r["sec"] * TIGHT:
            ideas.append("%s 台词约 %.1f 秒，镜头 %g 秒，几乎没有留白：实际念起来很可能超时，建议再删几个字。" % (tag, est, r["sec"]))
        elif est < r["sec"] * LOOSE:
            ideas.append("%s 台词只占镜头的不到一半：画面有留白，可以加一句，也可以保持安静。" % tag)
        n = sentences(r["line"])
        if n > 2:
            ideas.append("%s 一个镜头里有 %d 句话：一镜一个信息更好记，考虑拆镜或合并。" % (tag, n))
    if not table:
        raise Err("所有镜头都没有台词，没有可配音的内容。")
    over = total_est - total_shot
    rep = ["# 分镜配音对照表", "",
           "- 镜头 %d 个，有台词的 %d 个；镜头合计 %g 秒" % (len(rows), len(table), total_shot),
           "- 按每秒 %g 个单位估算，台词合计约 %.0f 秒；这是估算，不是音频实际时长" % (a.rate, total_est), "",
           "## 镜头清单", ""]
    for t in table:
        rep.append("- %s（镜头 %s 秒，估算 %s 秒，余量 %s 秒）：%s" % (t[0], t[3], t[5], t[6], esc(t[2])))
    rep += ["", "## 怎么用", "",
            "1. script.txt 一行一个镜头的台词，可直接作为台词本配音；lines.csv 里的镜头编号用来给音频文件命名。",
            "2. ideas.txt 是提示：超时、几乎没有留白、留白太多、一镜多句、没有台词。改不改由你决定，脚本不改文字。",
            "3. 配完音后用真实音频时长替换估算：哪一镜超了，就只改那一镜再重配。",
            "", "只按文字统计，不听音频；估算秒受语速和停顿影响。"]
    write_csv(os.path.join(a.output, "lines.csv"), HEAD, table)
    open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(script) + "\n")
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(rep) + "\n")
    open(os.path.join(a.output, "ideas.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(ideas) + "\n" if ideas else "没有需要调整的地方。\n")
    print("镜头 %d 个，有台词 %d 个，台词约 %.0f 秒（镜头合计 %g 秒），提示 %d 条；wrote %s/script.txt, lines.csv, report.md, ideas.txt"
          % (len(rows), len(table), total_est, total_shot, len(ideas), a.output))
    return 0


def cmd_verify(a):
    rows = read_shots(a.shots)
    try:
        script = open(os.path.join(a.output, "script.txt"), encoding="utf-8").read().rstrip("\n").split("\n")
        with open(os.path.join(a.output, "lines.csv"), encoding="utf-8-sig", newline="") as f:
            table = list(csv.DictReader(f))
    except OSError:
        raise Err("找不到 %s/script.txt 或 lines.csv，请先运行 build。" % a.output)
    want = [("SH-%02d" % r["no"], r["line"]) for r in rows if r["line"]]
    problems = []
    if len(script) != len(want):
        problems.append("script.txt 有 %d 行，分镜表应有 %d 行" % (len(script), len(want)))
    if len(table) != len(want):
        problems.append("lines.csv 有 %d 行，分镜表应有 %d 行" % (len(table), len(want)))
    for (cid, t), s, row in zip(want, script, table):
        if s != t:
            problems.append("%s 的台词与分镜表不一致" % cid)
        if row["镜头编号"] != cid:
            problems.append("lines.csv 的编号 %s 应为 %s" % (row["镜头编号"], cid))
        if row["台词"].lstrip("'") != t:
            problems.append("lines.csv 的 %s 台词与分镜表不一致" % cid)
    print("分镜表 %d 个有台词的镜头，script.txt %d 行，lines.csv %d 行" % (len(want), len(script), len(table)))
    if problems:
        print("不通过：" + "；".join(problems))
        return 1
    print("verify ok：台词、编号与分镜表一字不差")
    return 0


DEMO = [["镜头秒", "画面", "台词"],
        ["3", "凌乱的洗漱用品摊在桌上", "洗漱用品又混在一起了？"],
        ["4", "打开收纳袋，里面有分区", "牙刷放这边，瓶瓶罐罐放那边，到了酒店直接挂起来，下楼吃饭拿了就走，回来再挂回去。"],
        ["5", "收纳袋挂在酒店浴室的挂钩上", "到了酒店，直接挂起来就行。"],
        ["2", "三种尺寸并排摆放", "看看哪个尺寸适合你。"],
        ["1", "产品静帧", ""]]


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "shots.csv"), "w", encoding="utf-8", newline="") as f:
        csv.writer(f).writerows(DEMO)
    print("wrote %s/shots.csv（%d 个镜头，虚构）" % (a.output, len(DEMO) - 1))
    return 0


def cmd_selftest(a):
    import tempfile
    assert units("你好，world 2024。") == 7
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(shots=d + "/shots.csv", output=d + "/o", rate=4.0)
    assert cmd_build(ns) == 0 and cmd_verify(ns) == 0
    ideas = open(d + "/o/ideas.txt", encoding="utf-8").read()
    assert "SH-02" in ideas and "SH-05" in ideas
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_shot.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="shot_demo"); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("build"); c.add_argument("shots"); c.add_argument("-o", "--output", default="shot_out")
    c.add_argument("--rate", type=float, default=4.0); c.set_defaults(fn=cmd_build)
    c = s.add_parser("verify"); c.add_argument("shots"); c.add_argument("output"); c.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
