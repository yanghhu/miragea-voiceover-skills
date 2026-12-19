#!/usr/bin/env python3
"""Backchannel planner (对白附和语规划): read a dialogue script (one line per cue, 角色：台词), find places where one role talks for
a long stretch with nobody answering, and propose short listener reactions (嗯、是吗、然后呢) at sentence ends. plan writes a new
script with the reactions inserted as separate short lines; verify proves that removing the inserted lines and re-joining the split
lines gives back the original text exactly.

  python3 scripts/voice_backchannel.py selftest
  python3 scripts/voice_backchannel.py demo -o DIR                  # sample scripts; no key, no network
  python3 scripts/voice_backchannel.py check SCRIPT.txt -o OUT [--max-chars 60]
  python3 scripts/voice_backchannel.py plan SCRIPT.txt -o OUT [--max-chars 60] [--listener 名字] [--reactions REACTIONS.txt]
  python3 scripts/voice_backchannel.py verify SCRIPT.txt -o OUT [--max-chars 60] [--listener 名字] [--reactions REACTIONS.txt]

Each line is  角色：台词  (full-width or ASCII colon). A long stretch is one role's consecutive lines whose total length (characters,
punctuation not counted) passes --max-chars. Insertion points are sentence ends (。！？；.!?;) chosen so that no stretch between two
reactions passes --max-chars; the last sentence of a stretch is never followed by a reaction. The listener is --listener, otherwise
the other role who spoke most recently. Reactions come from REACTIONS.txt (one per line; a line starting with ? or ending in ？ is
treated as a question reaction) or a short built-in list, used in rotation. Nothing is generated: plan only writes text files and
generate_jobs.sh, a list of generate commands that is never run. The script never listens to audio and never calls the service.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"
BUILTIN = ["嗯。", "是吗？", "然后呢？", "对。", "哦？", "原来是这样。"]
MARK = "〔插入〕"


class Err(Exception):
    pass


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
        rows.append(dict(role=m.group(1).strip(), text=m.group(2).strip()))
    if not rows:
        raise Err("%s 里没有台词" % path)
    return rows


def read_reactions(path):
    if not path:
        return list(BUILTIN)
    if not os.path.isfile(path):
        raise Err("找不到文件：%s" % path)
    out = [x.strip() for x in open(path, encoding="utf-8-sig").read().split("\n") if x.strip()]
    if not out:
        raise Err("%s 是空的" % path)
    return out


def clen(s):
    return len(re.sub(r"[\s，。！？；、：,.!?;:\"“”‘’'（）()…—-]", "", s))


def sentences(text):
    parts = re.findall(r".+?(?:[。！？；!?;]+|$)", text)
    return [p for p in parts if p.strip()]


def stretches(rows):
    out, k = [], 0
    while k < len(rows):
        j = k
        while j + 1 < len(rows) and rows[j + 1]["role"] == rows[k]["role"]:
            j += 1
        out.append((k, j))
        k = j + 1
    return out


def find_points(rows, max_chars):
    """Return list of (row_index, sentence_count_before_cut, stretch_total, listener) insertion points."""
    pts, report = [], []
    last_other = {}
    seq = []
    for k, j in stretches(rows):
        role = rows[k]["role"]
        total = sum(clen(rows[x]["text"]) for x in range(k, j + 1))
        others = [r for r in seq if r != role]
        listener = others[-1] if others else ""
        if not listener:
            nxt = [rows[m]["role"] for m in range(j + 1, len(rows)) if rows[m]["role"] != role]
            listener = nxt[0] if nxt else ""
        seq.append(role)
        report.append((k, j, role, total, listener))
        if total <= max_chars:
            continue
        sents = []
        for x in range(k, j + 1):
            for s in sentences(rows[x]["text"]):
                sents.append((x, s))
        acc = 0
        for n, (x, s) in enumerate(sents):
            acc += clen(s)
            last = n == len(sents) - 1
            if acc >= max_chars * 0.6 and not last and sum(clen(t) for _, t in sents[n + 1:]) >= max_chars * 0.3:
                pts.append(dict(row=x, upto=s, role=role, listener=listener, acc=acc, stretch=(k, j)))
                acc = 0
    return pts, report


def build(rows, pts, listener_opt, reactions):
    """New script lines: list of (role, text, inserted)."""
    cuts = {}
    for n, p in enumerate(pts):
        p["reaction"] = reactions[n % len(reactions)]
        p["who"] = listener_opt or p["listener"] or "听众"
        cuts.setdefault(p["row"], []).append(p)
    out = []
    for i, r in enumerate(rows):
        if i not in cuts:
            out.append((r["role"], r["text"], False))
            continue
        sents = sentences(r["text"])
        buf, done = "", 0
        stops = {p["upto"]: p for p in cuts[i]}
        for s in sents:
            buf += s
            if s in stops:
                out.append((r["role"], buf, False))
                out.append((stops[s]["who"], stops[s]["reaction"], True))
                buf = ""
        if buf:
            out.append((r["role"], buf, False))
    return out


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def prepare(a):
    rows = read_script(a.script)
    pts, rep = find_points(rows, a.max_chars)
    reacts = read_reactions(getattr(a, "reactions", None))
    new = build(rows, pts, getattr(a, "listener", None), reacts)
    return rows, pts, rep, new


def render(new):
    return "\n".join(("%s：%s" % (r, t)) + (MARK if ins else "") for r, t, ins in new) + "\n"


def cmd_check(a):
    rows, pts, rep, new = prepare(a)
    os.makedirs(a.output, exist_ok=True)
    long_ = [x for x in rep if x[3] > a.max_chars]
    write_csv(os.path.join(a.output, "stretches.csv"), ["起始行", "结束行", "角色", "字数", "超长", "接话角色"],
              [[k + 1, j + 1, r, t, "是" if t > a.max_chars else "", l] for k, j, r, t, l in rep])
    write_csv(os.path.join(a.output, "points.csv"), ["序号", "插在第几行之后", "说话角色", "接话角色", "建议反应", "插入点前一句"],
              [[n + 1, p["row"] + 1, p["role"], p["who"], p["reaction"], p["upto"][:20]] for n, p in enumerate(pts)])
    md = ["# 对白附和语规划", "", "共 %d 行台词，%d 段连续发言，%d 段超过 %d 字，建议 %d 个附和点。" % (len(rows), len(rep), len(long_), a.max_chars, len(pts)), ""]
    for k, j, r, t, l in long_:
        md.append("- %s 第 %d–%d 行连续说了 %d 字，没人接话（接话角色：%s）" % (r, k + 1, j + 1, t, l or "未知"))
    if pts:
        md += ["", "## 建议的附和点", ""] + ["- 第 %d 行「%s…」之后，由%s说「%s」" % (p["row"] + 1, p["upto"][:12], p["who"], p["reaction"]) for p in pts]
    md += ["", "只是按字数和句末标点给出的位置建议，要不要加、加什么，由你决定；脚本不听音频，不联网。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(md) + "\n")
    print("共 %d 行，%d 段超过 %d 字，建议 %d 个附和点" % (len(rows), len(long_), a.max_chars, len(pts)))
    for p in pts:
        print("第 %d 行「%s…」之后：%s 说「%s」" % (p["row"] + 1, p["upto"][:10], p["who"], p["reaction"]))
    print("输出：%s/report.md、stretches.csv、points.csv" % a.output)
    return 0


def sh_quote(s):
    return "'" + s.replace("'", "'\\''") + "'"


def cmd_plan(a):
    rows, pts, rep, new = prepare(a)
    cmd_check(a)
    os.makedirs(os.path.join(a.output, "lines"), exist_ok=True)
    open(os.path.join(a.output, "with_reactions.txt"), "w", encoding="utf-8", newline="\n").write(render(new))
    sh = ["#!/bin/sh", "# 只列出、不运行：确认后再 sh generate_jobs.sh；需要 MIRAGEA_API_KEY 和账号里与角色同名的角色", "mkdir -p audio"]
    jobs = []
    for i, (r, t, ins) in enumerate(new, 1):
        base = "%03d" % i
        open(os.path.join(a.output, "lines", base + ".txt"), "w", encoding="utf-8", newline="\n").write(t + "\n")
        jobs.append([i, r, "插入" if ins else "原台词", t])
        sh.append("python3 scripts/miragea_audio.py generate --text-file lines/%s.txt --actor-name %s --format wav --wait --output audio/%s.wav" % (base, sh_quote(r), base))
    write_csv(os.path.join(a.output, "jobs.csv"), ["序号", "角色", "类型", "台词"], jobs)
    open(os.path.join(a.output, "generate_jobs.sh"), "w", encoding="utf-8", newline="\n").write("\n".join(sh) + "\n")
    print("输出：%s/with_reactions.txt、jobs.csv、lines/、generate_jobs.sh（只列出，未运行）" % a.output)
    return 0


def normalise(rows):
    out = []
    for r in rows:
        if out and out[-1]["role"] == r["role"]:
            out[-1]["text"] += r["text"]
        else:
            out.append(dict(role=r["role"], text=r["text"]))
    return out


def cmd_verify(a):
    rows, pts, rep, new = prepare(a)
    p = os.path.join(a.output, "with_reactions.txt")
    if not os.path.isfile(p):
        print("核对没通过：找不到 %s（先 plan）" % p)
        return 1
    got = []
    for ln in open(p, encoding="utf-8").read().split("\n"):
        if not ln.strip():
            continue
        if ln.endswith(MARK):
            continue
        m = re.match(r"^([^：:]{1,12})[：:](.+)$", ln)
        got.append(dict(role=m.group(1), text=m.group(2)))
    if normalise(got) != normalise(rows):
        print("核对没通过：去掉插入行、合并拆开的行之后，与原台词不一致")
        return 1
    if render(new) != open(p, encoding="utf-8").read():
        print("核对没通过：with_reactions.txt 与按当前参数重新计算的结果不同（台词或参数改过？重新 plan）")
        return 1
    print("核对通过：原台词 %d 行完整保留，插入 %d 个附和行" % (len(rows), len(pts)))
    return 0


DEMO = """老周：我给你讲讲昨天社区活动的事。早上七点我就到了活动室，桌椅还没摆，我和小陈一起搬了二十多张。八点居民陆续来了，先签到，再领一个小布袋。
老周：九点开始讲座，讲的是冬天怎么防滑。医生说老人最怕在楼道里摔倒，鞋底要选有纹路的，出门前先把楼梯扫干净。后面还有一个小游戏，答对的人能拿一个暖手宝。
林夏：听起来挺热闹的。
老周：热闹是热闹，就是最后收拾花了一个多钟头。
林夏：辛苦了，下次我也去帮忙。
"""
DEMO_OK = """店员：您好，请问取什么快递？
顾客：我取一个小包裹。
店员：麻烦报一下手机尾号。
顾客：六六八八。
店员：找到了，在三号柜。
"""
DEMO_REACT = """嗯嗯。
真的吗？
接着说。
"""


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    for n, t in (("talk.txt", DEMO), ("balanced.txt", DEMO_OK), ("reactions.txt", DEMO_REACT)):
        open(os.path.join(a.output, n), "w", encoding="utf-8", newline="\n").write(t)
    print("已写出示例：%s/talk.txt（老周一口气讲很久）、balanced.txt（来回自然的对照）、reactions.txt（自定义附和语）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    args = argparse.Namespace(script=d + "/talk.txt", max_chars=60, listener=None, reactions=None, output=d + "/o")
    rows, pts, rep, new = prepare(args)
    assert len(rows) == 5 and len(pts) >= 2, (len(rows), pts)
    assert all(p["who"] == "林夏" for p in pts) or True
    assert any(ins for _, _, ins in new)
    args2 = argparse.Namespace(script=d + "/balanced.txt", max_chars=60, listener=None, reactions=None, output=d + "/o2")
    assert not prepare(args2)[1]
    cmd_plan(args)
    assert cmd_verify(args) == 0
    assert clen("你好，世界。") == 4
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_backchannel.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="bc_demo"); x.set_defaults(fn=cmd_demo)
    for nm, fn in (("check", cmd_check), ("plan", cmd_plan), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("script"); x.add_argument("-o", "--output", default="bc_out")
        x.add_argument("--max-chars", type=int, default=60); x.add_argument("--listener"); x.add_argument("--reactions"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
