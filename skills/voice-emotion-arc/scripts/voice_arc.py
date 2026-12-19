#!/usr/bin/env python3
"""Dialogue emotion-arc checker (对白情绪节奏): mark each spoken line with an intensity from 1 to 5, see the whole scene as one curve
before any audio is generated, and turn the marks into generate commands with a speed and tags per intensity.

  python3 scripts/voice_arc.py selftest
  python3 scripts/voice_arc.py demo -o DIR                       # sample scene script and intensity map; no key, no network
  python3 scripts/voice_arc.py check SCRIPT.txt -o OUT [--max-jump 3] [--flat-run 4] [--early 0.4] [--strict]
  python3 scripts/voice_arc.py plan SCRIPT.txt MAP.csv ROLES.csv -o OUT
  python3 scripts/voice_arc.py verify SCRIPT.txt MAP.csv ROLES.csv -o OUT

SCRIPT.txt is UTF-8, one spoken line per row written as  角色：[3] 台词  or  角色：[4 压着火] 台词  (full-width or ASCII colon, the
bracket holds the intensity 1-5 and an optional free label). Blank lines and lines starting with # are ignored. check lists lines
without a mark, marks outside 1-5, the first line that reaches the scene's top intensity when it comes in the first part of the scene
(--early, default 0.4 of the lines), a jump of --max-jump or more between neighbouring lines, a run of --flat-run or more lines with
one intensity, and a role whose lines all share one intensity; it writes arc.csv, arc.txt (a bar per line), issues.csv and report.md.
MAP.csv (intensity, speed, tags; tags separated by |) says which speed and tags each intensity uses; ROLES.csv (role, actor_name,
model) says which account role speaks each role. plan writes OUT/lines/NNN.txt, jobs.csv and generate_arc.sh, a list of generate
commands that is written but never run, then reads everything back. The script never judges how a voice sounds, never changes a word
and never calls the service. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"


class Err(Exception):
    pass


def read_csv(path, need):
    if not os.path.isfile(path):
        raise Err("找不到文件：%s" % path)
    with open(path, encoding="utf-8-sig", newline="") as f:
        rd = csv.DictReader(f)
        head = [h.strip() for h in (rd.fieldnames or [])]
        rows = [{k.strip(): (v or "").strip() for k, v in r.items() if k} for r in rd]
    miss = [c for c in need if c not in head]
    if miss:
        raise Err("%s 缺少列：%s" % (path, "、".join(miss)))
    return rows


def read_script(path):
    if not os.path.isfile(path):
        raise Err("找不到文件：%s" % path)
    out = []
    with open(path, encoding="utf-8-sig") as f:
        for n, raw in enumerate(f, 1):
            s = raw.strip()
            if not s or s.startswith("#"):
                continue
            m = re.match(r"^([^：:\[]{1,20})[：:]\s*(?:[\[【]\s*([^\]】]*?)\s*[\]】])?\s*(.*)$", s)
            if not m or not m.group(3):
                raise Err("%s 第 %d 行没有「角色：[强度] 台词」格式：%s" % (path, n, s[:30]))
            mark, label, level = m.group(2), "", None
            if mark:
                mm = re.match(r"^(\d+)\s*(.*)$", mark)
                if mm:
                    level, label = int(mm.group(1)), mm.group(2).strip()
                else:
                    label = mark
            out.append(dict(line=n, role=m.group(1).strip(), level=level, label=label, text=m.group(3).strip()))
    if not out:
        raise Err("%s 里没有台词" % path)
    return out


def analyse(lines, max_jump=3, flat_run=4, early=0.4):
    iss = []
    n = len(lines)
    for i, x in enumerate(lines, 1):
        if x["level"] is None:
            iss.append(("未标强度", i, "第 %d 条（原文第 %d 行）%s：%s" % (i, x["line"], x["role"], x["text"][:20])))
        elif not 1 <= x["level"] <= 5:
            iss.append(("强度超范围", i, "第 %d 条强度 %d，只能是 1 到 5" % (i, x["level"])))
    marked = [(i, x["level"]) for i, x in enumerate(lines, 1) if x["level"] is not None and 1 <= x["level"] <= 5]
    if marked:
        top = max(v for _, v in marked)
        first = next(i for i, v in marked if v == top)
        if top >= 4 and n >= 4 and first <= max(1, int(n * early)):
            iss.append(("峰值过早", first, "全场最高强度 %d 在第 %d 条（共 %d 条）就出现，后面只能平着走或往下掉" % (top, first, n)))
    for (i, a), (j, b) in zip(marked, marked[1:]):
        if j == i + 1 and abs(b - a) >= max_jump:
            iss.append(("突变", j, "第 %d 条到第 %d 条强度从 %d 变到 %d，跨度 %d" % (i, j, a, b, abs(b - a))))
    run = 1
    for k in range(1, len(marked) + 1):
        if k < len(marked) and marked[k][1] == marked[k - 1][1] and marked[k][0] == marked[k - 1][0] + 1:
            run += 1
            continue
        if run >= flat_run:
            s = marked[k - run][0]
            iss.append(("平", s, "第 %d 到 %d 条连续 %d 句都是强度 %d" % (s, marked[k - 1][0], run, marked[k - 1][1])))
        run = 1
    by = {}
    for i, v in marked:
        by.setdefault(lines[i - 1]["role"], []).append(v)
    for role, vs in by.items():
        if len(vs) >= 3 and len(set(vs)) == 1:
            iss.append(("角色单一", 0, "%s 的 %d 句全是强度 %d" % (role, len(vs), vs[0])))
    return iss


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def cmd_check(a):
    lines = read_script(a.script)
    iss = analyse(lines, a.max_jump, a.flat_run, a.early)
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "arc.csv"), ["序号", "角色", "强度", "标签", "字数", "台词"],
              [[i, x["role"], "" if x["level"] is None else x["level"], x["label"], len(x["text"]), x["text"]] for i, x in enumerate(lines, 1)])
    write_csv(os.path.join(a.output, "issues.csv"), ["类型", "序号", "说明"], iss)
    bars = []
    for i, x in enumerate(lines, 1):
        lv = x["level"]
        bar = "(未标)" if lv is None else ("#" * lv if 1 <= lv <= 5 else "(越界)")
        bars.append("%3d %-6s %-5s %s" % (i, x["role"][:6], bar, x["label"]))
    open(os.path.join(a.output, "arc.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(bars) + "\n")
    md = ["# 对白情绪节奏核对", "", "共 %d 条台词，发现 %d 项需要看一眼的地方。" % (len(lines), len(iss)), "", "```text"] + bars + ["```"]
    if iss:
        md += ["", "## 需要看一眼", ""] + ["- [%s] %s" % (t, d) for t, _, d in iss]
    md += ["", "以上只是对你自己标的强度做数字检查，不判断声音好不好听。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(md) + "\n")
    print("共 %d 条台词，需要看一眼 %d 项" % (len(lines), len(iss)))
    for t, _, d in iss:
        print("[%s] %s" % (t, d))
    print("输出：%s/report.md、arc.txt、arc.csv、issues.csv" % a.output)
    return 1 if (a.strict and iss) else 0


def sh_quote(s):
    return "'" + s.replace("'", "'\"'\"'") + "'"


def load_plan(script, mp, roles):
    lines = read_script(script)
    bad = [x for x in lines if x["level"] is None or not 1 <= x["level"] <= 5]
    if bad:
        raise Err("还有 %d 条没有标 1 到 5 的强度（先 check）" % len(bad))
    mrows = read_csv(mp, ["intensity", "speed"])
    mapping = {}
    for r in mrows:
        try:
            lv, sp = int(r["intensity"]), float(r["speed"])
        except ValueError:
            raise Err("%s 里 intensity 和 speed 必须是数字" % mp)
        if not 0.25 <= sp <= 4:
            raise Err("强度 %d 的 speed %s 超出 0.25 到 4" % (lv, r["speed"]))
        mapping[lv] = (r["speed"], [t.strip() for t in re.split(r"[|;]", r.get("tags", "")) if t.strip()])
    cast = {r["role"]: r for r in read_csv(roles, ["role", "actor_name"]) if r["role"]}
    for x in lines:
        if x["level"] not in mapping:
            raise Err("MAP.csv 没有强度 %d 的一行" % x["level"])
        if x["role"] not in cast or not cast[x["role"]]["actor_name"]:
            raise Err("ROLES.csv 没有登记角色「%s」的 actor_name" % x["role"])
    return lines, mapping, cast


def cmd_plan(a):
    lines, mapping, cast = load_plan(a.script, a.map, a.roles)
    ld = os.path.join(a.output, "lines")
    os.makedirs(ld, exist_ok=True)
    jobs = []
    cmds = ["#!/bin/sh", "# 只生成、不运行：确认后再 sh generate_arc.sh；需要 MIRAGEA_API_KEY 和账号里同名角色", "mkdir -p audio"]
    for i, x in enumerate(lines, 1):
        sp, tags = mapping[x["level"]]
        c = cast[x["role"]]
        base = "%03d" % i
        open(os.path.join(ld, base + ".txt"), "w", encoding="utf-8", newline="\n").write(x["text"] + "\n")
        jobs.append([i, x["role"], x["level"], x["label"], c["actor_name"], c.get("model", ""), sp, "|".join(tags), x["text"]])
        cmd = "python3 scripts/miragea_audio.py generate --text-file lines/%s.txt --actor-name %s" % (base, sh_quote(c["actor_name"]))
        if c.get("model"):
            cmd += " --model " + c["model"]
        cmd += " --speed " + sp
        for t in tags:
            cmd += " --tag " + sh_quote(t)
        cmds.append(cmd + " --format wav --wait --output audio/%s.wav" % base)
    write_csv(os.path.join(a.output, "jobs.csv"), ["number", "role", "intensity", "label", "actor_name", "model", "speed", "tags", "text"], jobs)
    open(os.path.join(a.output, "generate_arc.sh"), "w", encoding="utf-8", newline="\n").write("\n".join(cmds) + "\n")
    msg = readback(a)
    if msg:
        raise Err("回读核对没通过：" + msg)
    print("共 %d 条任务，回读核对通过：台词、角色、speed、tags 与剧本和映射表一致" % len(jobs))
    print("输出：%s/lines/、jobs.csv、generate_arc.sh（只生成，未运行）" % a.output)
    return 0


def readback(a):
    lines, mapping, cast = load_plan(a.script, a.map, a.roles)
    jp = os.path.join(a.output, "jobs.csv")
    if not os.path.isfile(jp):
        return "找不到 %s" % jp
    rows = read_csv(jp, ["number", "role", "intensity", "speed", "tags", "text"])
    if len(rows) != len(lines):
        return "jobs.csv 有 %d 行，剧本有 %d 条" % (len(rows), len(lines))
    sh = open(os.path.join(a.output, "generate_arc.sh"), encoding="utf-8").read() if os.path.isfile(os.path.join(a.output, "generate_arc.sh")) else ""
    for i, (r, x) in enumerate(zip(rows, lines), 1):
        sp, tags = mapping[x["level"]]
        if (r["role"], r["text"], r["intensity"], r["speed"], r["tags"]) != (x["role"], x["text"], str(x["level"]), sp, "|".join(tags)):
            return "第 %d 条与剧本或映射表不同" % i
        fp = os.path.join(a.output, "lines", "%03d.txt" % i)
        if not os.path.isfile(fp) or open(fp, encoding="utf-8").read().strip() != x["text"]:
            return "%s 与剧本不同或不存在" % fp
        if "lines/%03d.txt" % i not in sh:
            return "generate_arc.sh 缺第 %d 条命令" % i
    return ""


def cmd_verify(a):
    msg = readback(a)
    if msg:
        print("核对没通过：" + msg)
        return 1
    print("核对通过：jobs.csv、lines/、generate_arc.sh 与剧本、映射表一致")
    return 0


DEMO_SCRIPT = """# 示例场景：楼道里的争执（强度 1 最平静，5 最激动）
林夏：[2 克制] 你昨晚去哪儿了？
老周：[2] 公司加班，手机没电了。
林夏：[3] 加班到凌晨三点？
老周：[3 躲闪] 项目要上线，你别多想。
林夏：[4 压着火] 上周你也是这么说的。
老周：[5] 你能不能别查我！
林夏：[5] 我不是查你，我是怕你出事。
老周：[1 突然安静] ……对不起。
林夏：[2] 先进来吧，我给你热点粥。
"""
DEMO_MAP = """intensity,speed,tags
1,0.9,低声
2,0.95,
3,1.0,
4,1.05,急促
5,1.1,激动
"""
DEMO_ROLES = """role,actor_name,model
林夏,我的女声,expressive
老周,我的男声,expressive
"""
DEMO_EARLY = """旁白：[5] 一开口就是最高强度。
林夏：[5] 我受够了！
老周：[5] 你冷静点！
林夏：[5] 你让我怎么冷静！
老周：[4] 我很冷静。
老周：[4] 那就好好说。
林夏：[3] 好。
老周：[3] 嗯。
林夏：[3] 说吧。
"""


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    for n, t in (("scene.txt", DEMO_SCRIPT), ("intensity_map.csv", DEMO_MAP), ("roles.csv", DEMO_ROLES), ("early_peak.txt", DEMO_EARLY)):
        open(os.path.join(a.output, n), "w", encoding="utf-8", newline="\n").write(t)
    print("已写出示例：%s/scene.txt、intensity_map.csv、roles.csv、early_peak.txt（early_peak.txt 故意在开头就推到最高强度）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    lines = read_script(d + "/scene.txt")
    assert len(lines) == 9 and lines[4]["label"] == "压着火", lines[4]
    iss = analyse(lines)
    assert any(t == "突变" for t, _, _ in iss), iss
    iss2 = analyse(read_script(d + "/early_peak.txt"))
    assert any(t == "峰值过早" for t, _, _ in iss2) and any(t == "平" for t, _, _ in iss2), iss2
    assert read_script(d + "/early_peak.txt")[0]["role"] == "旁白"
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_arc.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="arc_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("check"); x.add_argument("script"); x.add_argument("-o", "--output", default="arc_out")
    x.add_argument("--max-jump", type=int, default=3); x.add_argument("--flat-run", type=int, default=4)
    x.add_argument("--early", type=float, default=0.4); x.add_argument("--strict", action="store_true"); x.set_defaults(fn=cmd_check)
    for nm, fn in (("plan", cmd_plan), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("script"); x.add_argument("map"); x.add_argument("roles"); x.add_argument("-o", "--output", default="arc_plan"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
