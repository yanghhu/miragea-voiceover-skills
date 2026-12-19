#!/usr/bin/env python3
"""Dialogue turn-gap checker (对白接话间隔): read a dialogue timeline (SRT with 角色：台词 in each cue), measure the silence or overlap
between neighbouring lines, and list replies that come too fast, too slow, overlaps, and one role talking for a long run.

  python3 scripts/voice_turn.py selftest
  python3 scripts/voice_turn.py demo -o DIR                      # sample timeline files; no key, no network
  python3 scripts/voice_turn.py check TIMELINE.srt -o OUT [--min-reply 0.15] [--max-reply 1.5] [--run 4] [--strict]
  python3 scripts/voice_turn.py verify TIMELINE.srt -o OUT

Every cue text is written as  角色：台词  (full-width or ASCII colon). For each pair of neighbouring cues check measures the gap in seconds
(next start minus previous end; negative means overlap). A gap between two different roles below --min-reply is "接得太紧", above
--max-reply is "冷场", an overlap between two roles is "抢话" (listed so you can keep it when the scene needs an interruption), an
overlap inside one role is "同角色重叠", and --run or more cues in a row from one role is "连说". Cues without a role are listed.
It writes turns.csv, issues.csv, timeline.txt (one row per cue) and report.md; verify recomputes and compares turns.csv. The script
only measures the times you give it, never listens to audio, never edits a file and never calls the service. Python 3.9+ standard
library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"


class Err(Exception):
    pass


def ts(s):
    m = re.match(r"^(\d+):(\d{2}):(\d{2})[,.](\d{1,3})$", s.strip())
    if not m:
        raise Err("时间格式不对：%s" % s)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4).ljust(3, "0")) / 1000.0


def read_srt(path):
    if not os.path.isfile(path):
        raise Err("找不到文件：%s" % path)
    raw = open(path, encoding="utf-8-sig").read().replace("\r\n", "\n")
    cues = []
    for blk in re.split(r"\n\s*\n", raw.strip()):
        ls = [x for x in blk.split("\n") if x.strip()]
        if len(ls) < 2:
            continue
        k = 0
        if "-->" not in ls[0]:
            k = 1
        if k >= len(ls) or "-->" not in ls[k]:
            raise Err("%s 里有一段没有时间行：%s" % (path, ls[0][:30]))
        a, b = ls[k].split("-->")
        text = " ".join(x.strip() for x in ls[k + 1:])
        m = re.match(r"^([^：:]{1,12})[：:]\s*(.+)$", text)
        role, said = (m.group(1).strip(), m.group(2).strip()) if m else ("", text)
        st, en = ts(a), ts(b.split()[0])
        if en <= st:
            raise Err("%s 第 %d 条结束时间不晚于开始时间" % (path, len(cues) + 1))
        cues.append(dict(n=len(cues) + 1, start=st, end=en, role=role, text=said))
    if not cues:
        raise Err("%s 里没有字幕条目" % path)
    return cues


def analyse(cues, min_reply=0.15, max_reply=1.5, run=4):
    rows, iss = [], []
    for i, c in enumerate(cues):
        prev = cues[i - 1] if i else None
        gap = round(c["start"] - prev["end"], 3) if prev else None
        kind = ""
        if not c["role"]:
            iss.append(("没写角色", c["n"], "第 %d 条没有「角色：」前缀：%s" % (c["n"], c["text"][:18])))
        if prev and prev["role"] and c["role"]:
            if prev["role"] != c["role"]:
                if gap < 0:
                    kind = "抢话"
                    iss.append((kind, c["n"], "第 %d 条（%s）在第 %d 条（%s）还没说完时开口，重叠 %.2f 秒" % (c["n"], c["role"], prev["n"], prev["role"], -gap)))
                elif gap < min_reply:
                    kind = "接得太紧"
                    iss.append((kind, c["n"], "第 %d 条接第 %d 条只隔 %.2f 秒（低于 %.2f）" % (c["n"], prev["n"], gap, min_reply)))
                elif gap > max_reply:
                    kind = "冷场"
                    iss.append((kind, c["n"], "第 %d 条接第 %d 条隔了 %.2f 秒（高于 %.2f）" % (c["n"], prev["n"], gap, max_reply)))
            elif gap < 0:
                kind = "同角色重叠"
                iss.append((kind, c["n"], "%s 的第 %d 条和第 %d 条时间重叠 %.2f 秒" % (c["role"], prev["n"], c["n"], -gap)))
        rows.append([c["n"], c["role"], "%.3f" % c["start"], "%.3f" % c["end"], "%.3f" % (c["end"] - c["start"]), "" if gap is None else "%.3f" % gap, kind, c["text"]])
    k = 0
    while k < len(cues):
        j = k
        while j + 1 < len(cues) and cues[j + 1]["role"] and cues[j + 1]["role"] == cues[k]["role"]:
            j += 1
        if cues[k]["role"] and j - k + 1 >= run:
            iss.append(("连说", cues[k]["n"], "%s 从第 %d 条到第 %d 条连说 %d 条，中间没有别人接话" % (cues[k]["role"], cues[k]["n"], cues[j]["n"], j - k + 1)))
        k = j + 1
    return rows, iss


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def cmd_check(a):
    cues = read_srt(a.srt)
    rows, iss = analyse(cues, a.min_reply, a.max_reply, a.run)
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "turns.csv"), ["序号", "角色", "开始", "结束", "时长", "与上一条间隔", "标记", "台词"], rows)
    write_csv(os.path.join(a.output, "issues.csv"), ["类型", "序号", "说明"], iss)
    tl = []
    for r in rows:
        g = "      " if r[5] == "" else "%+5.2f " % float(r[5])
        tl.append("%3d %-5s %s%-8s %s" % (r[0], r[1][:5], g, r[6], r[7][:16]))
    open(os.path.join(a.output, "timeline.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(tl) + "\n")
    talk = {}
    for c in cues:
        talk[c["role"] or "(无角色)"] = talk.get(c["role"] or "(无角色)", 0) + (c["end"] - c["start"])
    md = ["# 对白接话间隔核对", "", "共 %d 条，发现 %d 项需要看一眼的地方。" % (len(cues), len(iss)), "", "## 每个角色的说话时长", ""]
    md += ["- %s：%.1f 秒" % (k, v) for k, v in sorted(talk.items(), key=lambda x: -x[1])]
    md += ["", "## 逐条间隔（秒，负数是重叠）", "", "```text"] + tl + ["```"]
    if iss:
        md += ["", "## 需要看一眼", ""] + ["- [%s] %s" % (t, d) for t, _, d in iss]
    md += ["", "以上只是对你给的时间做数字测量，不听音频；抢话和冷场是不是戏需要，由你决定。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(md) + "\n")
    print("共 %d 条，需要看一眼 %d 项" % (len(cues), len(iss)))
    for t, _, d in iss:
        print("[%s] %s" % (t, d))
    print("输出：%s/report.md、timeline.txt、turns.csv、issues.csv" % a.output)
    return 1 if (a.strict and iss) else 0


def cmd_verify(a):
    cues = read_srt(a.srt)
    rows, _ = analyse(cues, a.min_reply, a.max_reply, a.run)
    p = os.path.join(a.output, "turns.csv")
    if not os.path.isfile(p):
        print("核对没通过：找不到 %s（先 check）" % p)
        return 1
    with open(p, encoding="utf-8-sig", newline="") as f:
        got = list(csv.reader(f))[1:]
    want = [[str(x) for x in r] for r in rows]
    if got != want:
        print("核对没通过：turns.csv 与字幕重新计算的结果不同（字幕或阈值改过？重新 check）")
        return 1
    print("核对通过：turns.csv 的 %d 行与字幕一致" % len(rows))
    return 0


DEMO = """1
00:00:01,000 --> 00:00:03,000
林夏：你昨晚去哪儿了？

2
00:00:03,100 --> 00:00:05,000
老周：公司加班，手机没电了。

3
00:00:05,600 --> 00:00:07,800
林夏：加班到凌晨三点？

4
00:00:07,500 --> 00:00:09,000
老周：项目要上线，你别多想。

5
00:00:12,000 --> 00:00:14,000
林夏：上周你也是这么说的。

6
00:00:14,500 --> 00:00:15,500
林夏：我不是查你。

7
00:00:15,800 --> 00:00:17,000
林夏：我是怕你出事。

8
00:00:17,300 --> 00:00:18,300
林夏：真的。

9
00:00:18,600 --> 00:00:19,800
你先进来吧。
"""
DEMO_OK = """1
00:00:01,000 --> 00:00:03,000
店员：您好，请问取什么快递？

2
00:00:03,500 --> 00:00:05,000
顾客：我取一个小包裹。

3
00:00:05,600 --> 00:00:07,500
店员：麻烦报一下手机尾号。

4
00:00:08,100 --> 00:00:09,200
顾客：六六八八。
"""


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    for n, t in (("scene.srt", DEMO), ("smooth.srt", DEMO_OK)):
        open(os.path.join(a.output, n), "w", encoding="utf-8", newline="\n").write(t)
    print("已写出示例：%s/scene.srt（故意带抢话、冷场、连说）、smooth.srt（接话自然的对照）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    cues = read_srt(d + "/scene.srt")
    assert len(cues) == 9 and cues[0]["role"] == "林夏", cues[0]
    rows, iss = analyse(cues)
    kinds = [t for t, _, _ in iss]
    for k in ("接得太紧", "抢话", "冷场", "连说", "没写角色"):
        assert k in kinds, (k, kinds)
    assert not analyse(read_srt(d + "/smooth.srt"))[1]
    assert abs(ts("00:01:02,500") - 62.5) < 1e-9
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_turn.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="turn_demo"); x.set_defaults(fn=cmd_demo)
    for nm, fn in (("check", cmd_check), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="turn_out")
        x.add_argument("--min-reply", type=float, default=0.15); x.add_argument("--max-reply", type=float, default=1.5)
        x.add_argument("--run", type=int, default=4); x.add_argument("--strict", action="store_true"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
