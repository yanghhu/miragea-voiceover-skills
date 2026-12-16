#!/usr/bin/env python3
"""Cast sheet consistency checker (角色声音档案): keep one voice profile per role and make sure every episode of a series is
voiced with it, so a character does not sound like a different actor from one episode to the next.

  python3 scripts/voice_cast.py selftest
  python3 scripts/voice_cast.py demo -o DIR                          # sample cast sheet, two episode scripts, a past job log; no key, no network
  python3 scripts/voice_cast.py check CAST.csv EP1.txt [EP2.txt ...] -o OUT [--strict]
  python3 scripts/voice_cast.py plan CAST.csv EP1.txt [EP2.txt ...] -o OUT
  python3 scripts/voice_cast.py audit CAST.csv JOBS.csv -o OUT [--strict]

CAST.csv (UTF-8) has the columns role, actor_name, model, speed, tags, note; model, speed, tags and note may be empty, several tags
are separated by | . An episode script is UTF-8 text with one line per spoken line written as  角色：台词  (a full-width or ASCII
colon); blank lines and lines starting with # are ignored. check reads the cast sheet and all episode scripts and lists roles that
are not in the sheet, roles in the sheet that never speak, two roles that share one actor_name, a speed outside 0.25 to 4, a missing
actor_name, and how many lines and characters each role speaks in each episode; it writes report.md, per_episode.csv and
issues.csv. plan writes OUT/lines/epNN_NNN.txt, OUT/jobs.csv (episode, number, role, actor_name, model, speed, tags, text) and
OUT/generate_jobs.sh, a list of generate commands with each role's own profile that is written but never run, then reads every
file back and compares it with the scripts. audit reads a log of lines already voiced (columns episode, number, role, actor_name,
model, speed; model and speed may be empty) and lists every row whose actor_name, model or speed differs from the cast sheet; it
writes audit.csv and report.md. The script never judges how a voice sounds, never changes a word and never calls the service.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"
COLS = ["role", "actor_name", "model", "speed", "tags", "note"]


class Err(Exception):
    pass


def read_csv(path, need):
    if not os.path.isfile(path):
        raise Err("找不到文件：%s" % path)
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
        head = [h.strip() for h in (rows[0].keys() if rows else csv.reader(open(path, encoding="utf-8-sig")).__next__())]
    miss = [c for c in need if c not in head]
    if miss:
        raise Err("%s 缺少列：%s" % (path, "、".join(miss)))
    return [{k.strip(): (v or "").strip() for k, v in r.items() if k} for r in rows]


def read_cast(path):
    rows = read_csv(path, ["role", "actor_name"])
    cast, order = {}, []
    for i, r in enumerate(rows, 2):
        if not r["role"]:
            continue
        if r["role"] in cast:
            raise Err("%s 第 %d 行：角色「%s」重复登记" % (path, i, r["role"]))
        cast[r["role"]] = r
        order.append(r["role"])
    if not cast:
        raise Err("%s 里没有角色" % path)
    return cast, order


def read_episode(path):
    if not os.path.isfile(path):
        raise Err("找不到文件：%s" % path)
    out = []
    with open(path, encoding="utf-8-sig") as f:
        for n, raw in enumerate(f, 1):
            s = raw.strip()
            if not s or s.startswith("#"):
                continue
            m = re.match(r"^([^：:]{1,20})[：:]\s*(.+)$", s)
            if not m:
                raise Err("%s 第 %d 行没有「角色：台词」格式：%s" % (path, n, s[:30]))
            out.append((n, m.group(1).strip(), m.group(2).strip()))
    if not out:
        raise Err("%s 里没有台词" % path)
    return out


def ep_name(path):
    return os.path.splitext(os.path.basename(path))[0]


def profile_issues(cast):
    iss = []
    owner = {}
    for role, r in cast.items():
        if not r.get("actor_name"):
            iss.append(("档案", role, "actor_name 为空，生成时不知道用哪个角色"))
        else:
            owner.setdefault(r["actor_name"], []).append(role)
        sp = r.get("speed", "")
        if sp:
            try:
                v = float(sp)
                if not 0.25 <= v <= 4:
                    iss.append(("档案", role, "speed %s 超出 0.25 到 4" % sp))
            except ValueError:
                iss.append(("档案", role, "speed「%s」不是数字" % sp))
        if r.get("model") and r["model"] not in ("expressive", "standard"):
            iss.append(("档案", role, "model「%s」不是 expressive 或 standard" % r["model"]))
    for actor, roles in owner.items():
        if len(roles) > 1:
            iss.append(("提醒", "、".join(roles), "共用同一个 actor_name「%s」，听起来会是同一个声音" % actor))
    return iss


def analyse(cast, order, eps):
    stats, iss = {}, profile_issues(cast)
    spoken = set()
    for p in eps:
        name = ep_name(p)
        for n, role, text in read_episode(p):
            if role not in cast:
                iss.append(("未登记角色", role, "%s 第 %d 行：%s" % (name, n, text[:24])))
                continue
            spoken.add(role)
            c = stats.setdefault((name, role), [0, 0])
            c[0] += 1
            c[1] += len(text)
    for role in order:
        if role not in spoken:
            iss.append(("提醒", role, "已登记但在所给剧本里没有台词"))
    return stats, iss


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def cmd_check(a):
    cast, order = read_cast(a.cast)
    stats, iss = analyse(cast, order, a.episodes)
    os.makedirs(a.output, exist_ok=True)
    names = [ep_name(p) for p in a.episodes]
    rows = [[e, r, stats[(e, r)][0], stats[(e, r)][1], cast[r]["actor_name"], cast[r].get("speed", "")] for e in names for r in order if (e, r) in stats]
    write_csv(os.path.join(a.output, "per_episode.csv"), ["集", "角色", "台词条数", "字数", "actor_name", "speed"], rows)
    write_csv(os.path.join(a.output, "issues.csv"), ["类型", "角色", "说明"], iss)
    hard = [x for x in iss if x[0] != "提醒"]
    md = ["# 角色声音档案核对", "", "登记角色 %d 个，剧本 %d 集，台词 %d 条。需要处理 %d 项，提醒 %d 项。" % (
        len(cast), len(names), sum(v[0] for v in stats.values()), len(hard), len(iss) - len(hard)), ""]
    md += ["| 集 | 角色 | 条数 | 字数 | actor_name | speed |", "|---|---|---|---|---|---|"] + ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    if iss:
        md += ["", "## 需要处理和提醒", ""] + ["- [%s] %s：%s" % x for x in iss]
    with open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md) + "\n")
    print("登记角色 %d 个，剧本 %d 集，台词 %d 条" % (len(cast), len(names), sum(v[0] for v in stats.values())))
    for x in iss:
        print("[%s] %s：%s" % x)
    print("需要处理 %d 项，提醒 %d 项；输出：%s/report.md、per_episode.csv、issues.csv" % (len(hard), len(iss) - len(hard), a.output))
    return 1 if (a.strict and hard) else 0


def sh_quote(s):
    return "'" + s.replace("'", "'\"'\"'") + "'"


def cmd_plan(a):
    cast, order = read_cast(a.cast)
    stats, iss = analyse(cast, order, a.episodes)
    bad = [x for x in iss if x[0] in ("档案", "未登记角色")]
    if bad:
        for x in bad:
            print("[%s] %s：%s" % x)
        raise Err("档案或剧本有问题，先改好再 plan（check 可以看全部）")
    ld = os.path.join(a.output, "lines")
    os.makedirs(ld, exist_ok=True)
    jobs = []
    cmds = ["#!/bin/sh", "# 只生成、不运行：确认后再 sh generate_jobs.sh；需要 MIRAGEA_API_KEY 和账号里同名角色", "mkdir -p audio"]
    for p in a.episodes:
        e = ep_name(p)
        for i, (_, role, text) in enumerate(read_episode(p), 1):
            r = cast[role]
            base = "%s_%03d" % (e, i)
            with open(os.path.join(ld, base + ".txt"), "w", encoding="utf-8", newline="\n") as f:
                f.write(text + "\n")
            jobs.append([e, i, role, r["actor_name"], r.get("model", ""), r.get("speed", ""), r.get("tags", ""), text])
            c = "python3 scripts/miragea_audio.py generate --text-file lines/%s.txt --actor-name %s" % (base, sh_quote(r["actor_name"]))
            if r.get("model"):
                c += " --model " + r["model"]
            if r.get("speed"):
                c += " --speed " + r["speed"]
            for t in [x for x in re.split(r"[|;]", r.get("tags", "")) if x.strip()]:
                c += " --tag " + sh_quote(t.strip())
            cmds.append(c + " --format wav --wait --output audio/%s.wav" % base)
    write_csv(os.path.join(a.output, "jobs.csv"), ["episode", "number", "role", "actor_name", "model", "speed", "tags", "text"], jobs)
    with open(os.path.join(a.output, "generate_jobs.sh"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(cmds) + "\n")
    msg = readback(cast, a.episodes, a.output)
    if msg:
        raise Err("回读核对没通过：" + msg)
    print("共 %d 条任务，回读核对通过：每个文件的文字、角色档案与剧本、档案一致" % len(jobs))
    print("输出：%s/lines/、jobs.csv、generate_jobs.sh（只生成，未运行）" % a.output)
    return 0


def readback(cast, eps, out):
    jp = os.path.join(out, "jobs.csv")
    if not os.path.isfile(jp):
        return "找不到 %s" % jp
    rows = read_csv(jp, ["episode", "number", "role", "actor_name", "text"])
    want = []
    for p in eps:
        for i, (_, role, text) in enumerate(read_episode(p), 1):
            want.append((ep_name(p), str(i), role, text))
    if len(rows) != len(want):
        return "jobs.csv 有 %d 行，剧本有 %d 条台词" % (len(rows), len(want))
    for r, (e, i, role, text) in zip(rows, want):
        if (r["episode"], r["number"], r["role"], r["text"]) != (e, i, role, text):
            return "%s 第 %s 条与剧本不同" % (e, i)
        if r["actor_name"] != cast[role]["actor_name"] or r.get("speed", "") != cast[role].get("speed", ""):
            return "%s 第 %s 条的 actor_name 或 speed 与档案不同" % (e, i)
        fp = os.path.join(out, "lines", "%s_%03d.txt" % (e, int(i)))
        if not os.path.isfile(fp) or open(fp, encoding="utf-8").read().strip() != text:
            return "%s 与剧本不同或不存在" % fp
    return ""


def cmd_verify(a):
    cast, _ = read_cast(a.cast)
    msg = readback(cast, a.episodes, a.output)
    if msg:
        print("核对没通过：" + msg)
        return 1
    print("核对通过：jobs.csv、lines/ 与剧本、档案一致")
    return 0


def cmd_audit(a):
    cast, _ = read_cast(a.cast)
    rows = read_csv(a.jobs, ["episode", "number", "role", "actor_name"])
    out, bad = [], 0
    for r in rows:
        c = cast.get(r["role"])
        if c is None:
            out.append([r["episode"], r["number"], r["role"], "未登记角色", "", ""])
            bad += 1
            continue
        diffs = []
        if r["actor_name"] != c["actor_name"]:
            diffs.append(("actor_name", c["actor_name"], r["actor_name"]))
        if c.get("model") and r.get("model", "") != c["model"]:
            diffs.append(("model", c["model"], r.get("model", "")))
        if c.get("speed") and r.get("speed", "") and float(r["speed"]) != float(c["speed"]):
            diffs.append(("speed", c["speed"], r["speed"]))
        for k, want, got in diffs:
            out.append([r["episode"], r["number"], r["role"], k, want, got])
            bad += 1
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "audit.csv"), ["集", "序号", "角色", "不一致项", "档案值", "实际值"], out)
    md = ["# 已生成台词与档案核对", "", "共核对 %d 条，不一致 %d 处。" % (len(rows), bad), ""]
    md += ["- %s 第 %s 条 %s：%s 档案为「%s」，实际「%s」" % (x[0], x[1], x[2], x[3], x[4], x[5]) for x in out]
    with open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md) + "\n")
    print("共核对 %d 条，不一致 %d 处" % (len(rows), bad))
    for x in out:
        print("%s 第 %s 条 %s：%s 档案「%s」 实际「%s」" % tuple(x))
    print("输出：%s/audit.csv、report.md" % a.output)
    return 1 if (a.strict and bad) else 0


CAST_DEMO = """role,actor_name,model,speed,tags,note
旁白,我的旁白声,standard,1.0,,沉稳
林夏,我的女声,expressive,1.0,温柔,女主
老周,我的男声,expressive,0.9,,配角
陈医生,我的女声,standard,1.0,,和林夏共用了同一个声音
"""
EP1 = """# 第一集
旁白：清晨的小镇，雨刚停。
林夏：你终于来了。
老周：路上堵车，来晚了。
旁白：她把伞收起来，放在门边。
"""
EP2 = """# 第二集
林夏：我昨晚一夜没睡。
老周：先喝口热水吧。
路人：请问，车站怎么走？
旁白：雨又下了起来。
"""
JOBS_DEMO = """episode,number,role,actor_name,model,speed
ep01,1,旁白,我的旁白声,standard,1.0
ep01,2,林夏,我的女声,expressive,1.0
ep01,3,老周,我的男声,expressive,0.9
ep02,1,林夏,我的女声,expressive,1.0
ep02,2,老周,我的男声,expressive,1.3
ep02,4,旁白,我的旁白声,expressive,1.0
"""


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    for n, t in (("cast.csv", CAST_DEMO), ("ep01.txt", EP1), ("ep02.txt", EP2), ("jobs_done.csv", JOBS_DEMO)):
        with open(os.path.join(a.output, n), "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
    print("已写出示例：%s/cast.csv、ep01.txt、ep02.txt、jobs_done.csv（示例里故意有一个未登记角色「路人」、两个角色共用声音、两条与档案不符的已生成记录）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    cast, order = read_cast(d + "/cast.csv")
    stats, iss = analyse(cast, order, [d + "/ep01.txt", d + "/ep02.txt"])
    assert any(x[0] == "未登记角色" and x[1] == "路人" for x in iss), iss
    assert any("共用" in x[2] for x in iss), iss
    assert stats[("ep01", "林夏")][0] == 1
    assert re.match(r"^([^：:]{1,20})[：:]\s*(.+)$", "A:b").group(2) == "b"
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_cast.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="cast_demo"); x.set_defaults(fn=cmd_demo)
    for nm, fn in (("check", cmd_check), ("plan", cmd_plan)):
        x = s.add_parser(nm); x.add_argument("cast"); x.add_argument("episodes", nargs="+"); x.add_argument("-o", "--output", default="cast_out")
        if nm == "check":
            x.add_argument("--strict", action="store_true")
        x.set_defaults(fn=fn)
    x = s.add_parser("verify"); x.add_argument("cast"); x.add_argument("episodes", nargs="+"); x.add_argument("-o", "--output", default="cast_out"); x.set_defaults(fn=cmd_verify)
    x = s.add_parser("audit"); x.add_argument("cast"); x.add_argument("jobs"); x.add_argument("-o", "--output", default="audit_out"); x.add_argument("--strict", action="store_true"); x.set_defaults(fn=cmd_audit)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
