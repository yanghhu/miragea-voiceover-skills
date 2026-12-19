#!/usr/bin/env python3
"""Cast load check (对白角色台词量统计): read a dialogue script (one line per cue, 角色：台词) and count, per role, how many lines,
how many characters, the longest line, the share of the whole script and an estimated speaking time. It flags a role that carries
too much of the script, a role with a single line, lines that are too long for one generate call, and (optionally) role names that
are not in your list of account roles. Text work only: no audio is heard, nothing is generated, no network.

  python3 scripts/voice_castload.py selftest
  python3 scripts/voice_castload.py demo -o DIR                   # sample scripts; no key, no network
  python3 scripts/voice_castload.py check SCRIPT.txt -o OUT [--max-share 0.7] [--max-line 120] [--cps 4.5] [--roles ROLES.txt]
  python3 scripts/voice_castload.py verify SCRIPT.txt -o OUT      # recount from the script and compare with OUT/roles.csv

Each line is  角色：台词  (full-width or ASCII colon). Characters are counted without spaces and punctuation. The estimated time is
characters divided by --cps (characters per second, default 4.5, a planning number you can change; it is not a measurement of any voice).
Outputs: report.md, roles.csv, lines.csv, flags.csv. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"


class Err(Exception):
    pass


def clen(s):
    return len(re.sub(r"[\s，。！？；、：,.!?;:\"“”‘’'（）()…—-]", "", s))


def read_script(path):
    if not os.path.isfile(path):
        raise Err("找不到文件：%s" % path)
    rows = []
    for i, ln in enumerate(open(path, encoding="utf-8-sig").read().replace("\r\n", "\n").split("\n"), 1):
        if not ln.strip():
            continue
        m = re.match(r"^([^：:]{1,12})[：:]\s*(.+)$", ln.strip())
        if not m:
            raise Err("第 %d 行没有「角色：」前缀：%s" % (i, ln.strip()[:20]))
        rows.append(dict(no=len(rows) + 1, src=i, role=m.group(1).strip(), text=m.group(2).strip()))
    if not rows:
        raise Err("%s 里没有台词" % path)
    return rows


def read_roles(path):
    if not path:
        return None
    if not os.path.isfile(path):
        raise Err("找不到文件：%s" % path)
    return [x.strip() for x in open(path, encoding="utf-8-sig").read().split("\n") if x.strip()]


def stats(rows, cps):
    total = sum(clen(r["text"]) for r in rows) or 1
    out = {}
    for r in rows:
        n = clen(r["text"])
        o = out.setdefault(r["role"], dict(role=r["role"], lines=0, chars=0, longest=0))
        o["lines"] += 1
        o["chars"] += n
        o["longest"] = max(o["longest"], n)
    for o in out.values():
        o["share"] = o["chars"] / total
        o["secs"] = o["chars"] / cps
    return sorted(out.values(), key=lambda x: -x["chars"]), total


def analyse(a):
    rows = read_script(a.script)
    roles = read_roles(a.roles)
    st, total = stats(rows, a.cps)
    flags = []
    if len(st) >= 2:
        for o in st:
            if o["share"] > a.max_share:
                flags.append(("角色台词占比过高", o["role"], "占全部字数 %.0f%%，超过 %.0f%%" % (o["share"] * 100, a.max_share * 100)))
    else:
        flags.append(("只有一个角色", st[0]["role"], "整本只有一个角色，不是对白"))
    for o in st:
        if o["lines"] == 1 and len(st) >= 2:
            flags.append(("只有一句台词", o["role"], "整本只有 1 行，确认是不是角色名写错"))
    for r in rows:
        if clen(r["text"]) > a.max_line:
            flags.append(("单行过长", r["role"], "第 %d 行 %d 字，超过 %d，建议拆开再生成" % (r["no"], clen(r["text"]), a.max_line)))
    if roles is not None:
        for o in st:
            if o["role"] not in roles:
                flags.append(("角色不在账号角色表", o["role"], "ROLES.txt 里没有这个名字，生成前先创建或改名"))
    return rows, st, total, flags


def write_all(a, rows, st, total, flags):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "roles.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["role", "lines", "chars", "longest_line", "share_pct", "est_seconds"])
        for o in st:
            w.writerow([o["role"], o["lines"], o["chars"], o["longest"], "%.1f" % (o["share"] * 100), "%.1f" % o["secs"]])
    with open(os.path.join(a.output, "lines.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["no", "script_line", "role", "chars", "text"])
        for r in rows:
            w.writerow([r["no"], r["src"], r["role"], clen(r["text"]), r["text"]])
    with open(os.path.join(a.output, "flags.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["flag", "role", "detail"])
        w.writerows(flags)
    md = ["# 角色台词量报告", "", "共 %d 行、%d 个角色、%d 字（不含标点）；估算时长按每秒 %.1f 字计，只是计划用数字。" % (len(rows), len(st), total, a.cps), "",
          "| 角色 | 行数 | 字数 | 最长一行 | 占比 | 估算秒数 |", "|---|---|---|---|---|---|"]
    for o in st:
        md.append("| %s | %d | %d | %d | %.0f%% | %.0f |" % (o["role"], o["lines"], o["chars"], o["longest"], o["share"] * 100, o["secs"]))
    md += ["", "## 提醒（%d 条）" % len(flags), ""]
    md += ["- %s｜%s｜%s" % f for f in flags] or ["- 没有需要处理的地方"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_check(a):
    rows, st, total, flags = analyse(a)
    write_all(a, rows, st, total, flags)
    print("共 %d 行、%d 个角色、%d 字" % (len(rows), len(st), total))
    for o in st:
        print("  %s：%d 行 %d 字（%.0f%%）约 %.0f 秒" % (o["role"], o["lines"], o["chars"], o["share"] * 100, o["secs"]))
    print("提醒 %d 条，详见 %s/report.md" % (len(flags), a.output))
    return 0


def cmd_verify(a):
    rows = read_script(a.script)
    p = os.path.join(a.output, "roles.csv")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 check" % p)
    got = list(csv.DictReader(open(p, encoding="utf-8")))
    lines = sum(int(g["lines"]) for g in got)
    chars = sum(int(g["chars"]) for g in got)
    want_chars = sum(clen(r["text"]) for r in rows)
    if lines != len(rows) or chars != want_chars:
        print("不一致：roles.csv 行数 %d / 字数 %d，台词本行数 %d / 字数 %d" % (lines, chars, len(rows), want_chars))
        return 1
    print("核对通过：%d 行、%d 字，与台词本一致" % (lines, chars))
    return 0


DEMO = """主持人：欢迎收听本周的社区广播，今天聊聊冬天的用电安全。
主持人：先说取暖器，不要贴着窗帘放，也不要用它烘衣服。再说插线板，一个插线板同时插好几个大功率电器很容易发热。
主持人：出门前检查一遍，最好把取暖器的电源拔掉。夜里睡觉也一样，睡前断电比定时更放心。
主持人：还有一点，老小区的电线用得久了会老化，发现插座发烫、有焦味，要马上找物业。
嘉宾：我补充一句，家里的旧插线板可以换了。
主持人：好，下面进入听众来信环节。
群众：我是三号楼的住户。
"""
DEMO_OK = """甲：今天的会议室订在几点？
乙：下午两点，订了一个小时。
甲：投影仪测过了吗？
乙：测过了，能用。
丙：我带了转接头，以防万一。
甲：好，那就这样。
丙：散会后我把会议纪要发群里。
"""
DEMO_ROLES = """主持人
嘉宾
听众
"""


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    for n, t in (("cast.txt", DEMO), ("balanced.txt", DEMO_OK), ("roles.txt", DEMO_ROLES)):
        open(os.path.join(a.output, n), "w", encoding="utf-8", newline="\n").write(t)
    print("已写出示例：%s/cast.txt（主持人戏份过重）、balanced.txt（三人均衡的对照）、roles.txt（账号角色表）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    args = argparse.Namespace(script=d + "/cast.txt", output=d + "/o", max_share=0.7, max_line=120, cps=4.5, roles=d + "/roles.txt")
    rows, st, total, flags = analyse(args)
    assert len(rows) == 7 and st[0]["role"] == "主持人" and st[0]["lines"] == 5, st
    kinds = {f[0] for f in flags}
    assert {"角色台词占比过高", "只有一句台词", "角色不在账号角色表"} <= kinds, kinds
    write_all(args, rows, st, total, flags)
    assert cmd_verify(args) == 0
    args2 = argparse.Namespace(script=d + "/balanced.txt", output=d + "/o2", max_share=0.7, max_line=120, cps=4.5, roles=None)
    assert not analyse(args2)[3]
    assert clen("你好，世界。") == 4
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_castload.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="cast_demo"); x.set_defaults(fn=cmd_demo)
    for nm, fn in (("check", cmd_check), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("script"); x.add_argument("-o", "--output", default="cast_out")
        x.add_argument("--max-share", type=float, default=0.7); x.add_argument("--max-line", type=int, default=120)
        x.add_argument("--cps", type=float, default=4.5); x.add_argument("--roles"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
