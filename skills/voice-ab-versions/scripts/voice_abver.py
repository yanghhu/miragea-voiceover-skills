#!/usr/bin/env python3
"""Voiceover A/B versions planner (口播多版本A/B对照): make several versions of ONE script with the SAME role of your account, changing only
speed, model and emotion tags, so a blind listen or an ad test compares tone and not wording. This script plans the versions and reads
the scores; it never calls the service itself and never changes your lines.

  python3 scripts/voice_abver.py selftest
  python3 scripts/voice_abver.py demo -o DIR                  # DIR/script.txt + DIR/versions.csv, no key, no network
  python3 scripts/voice_abver.py plan SCRIPT.txt VERSIONS.csv -o OUT --voice 角色名称 [--actor-id ID] [--seed 7]
        # OUT/jobs.csv, blind_key.csv, score_sheet.csv, generate_ab.sh (written, NOT run), report.md
  python3 scripts/voice_abver.py verify SCRIPT.txt OUT        # counts match, labels unique, every line unchanged in every version
  python3 scripts/voice_abver.py rank OUT [SCORES.csv]        # average the filled score sheet per version, reveal the ranking

SCRIPT.txt: UTF-8, one line per row (blank rows and rows starting with # skipped).
VERSIONS.csv: header row; columns 版本名, speed (0.25 to 4, optional), model (expressive or standard, optional), tags (optional, separate several with |).
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, random, re, shlex, sys

VERSION = "1.0.0"
CRIT = ["抓耳度", "自然度", "信息清楚", "适合投放"]
HEAD_J = ["标签", "行号", "文本", "speed", "model", "tags", "文件"]
HEAD_K = ["标签", "版本名", "speed", "model", "tags"]
HEAD_S = ["标签", "行号"] + CRIT + ["备注"]


class Err(Exception):
    pass


def safe(v):
    v = str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


def read_lines(path):
    try:
        raw = open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n")
    except OSError:
        raise Err("找不到文件：%s" % path)
    except UnicodeDecodeError:
        raise Err("%s 不是 UTF-8 文本，请先另存为 UTF-8。" % path)
    rows = [(i, l.strip()) for i, l in enumerate(raw.split("\n"), 1) if l.strip() and not l.strip().startswith("#")]
    if not rows:
        raise Err("%s 里没有可用的台词行。" % path)
    return rows


def read_versions(path):
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    except OSError:
        raise Err("找不到文件：%s" % path)
    except UnicodeDecodeError:
        raise Err("%s 不是 UTF-8 文本，请先另存为 UTF-8。" % path)
    out, seen = [], set()
    for r in rows:
        name = (r.get("版本名") or "").strip()
        if not name:
            continue
        if name in seen:
            raise Err("版本名重复：%s" % name)
        seen.add(name)
        sp = (r.get("speed") or "").strip()
        if sp:
            try:
                v = float(sp)
            except ValueError:
                raise Err("版本“%s”的 speed 不是数字：%s" % (name, sp))
            if not 0.25 <= v <= 4:
                raise Err("版本“%s”的 speed 要在 0.25 到 4 之间：%s" % (name, sp))
        model = (r.get("model") or "").strip()
        if model not in ("", "expressive", "standard"):
            raise Err("版本“%s”的 model 只能是 expressive 或 standard：%s" % (name, model))
        tags = [t.strip() for t in (r.get("tags") or "").split("|") if t.strip()]
        if any(re.search(r"[\s\"'`$;&<>\\]", t) for t in tags):
            raise Err("版本“%s”的 tags 含空格或特殊符号，请照 capabilities 里的写法填写" % name)
        out.append((name, sp, model, tags))
    if len(out) < 2:
        raise Err("至少要 2 个版本才能对照，当前 %d 个。" % len(out))
    if len(out) > 12:
        raise Err("一轮最多 12 个版本，请分批。")
    return out


def labels(n, seed):
    idx = list(range(n))
    random.Random(seed).shuffle(idx)
    return ["A%02d" % (i + 1) for i in idx]


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def read_csv(path):
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    except OSError:
        raise Err("找不到文件：%s，请先运行 plan。" % path)


def cmd_of(text, who, sp, model, tags, fn):
    c = "python3 scripts/miragea_audio.py generate --text %s %s --format wav" % (shlex.quote(text), who)
    if model:
        c += " --model " + model
    if sp:
        c += " --speed " + sp
    for t in tags:
        c += " --tag " + shlex.quote(t)
    return c + " --wait --output " + fn


def build_plan(lines, versions, seed, voice, actor_id):
    lab = labels(len(versions), seed)
    who = ("--actor-id " + shlex.quote(actor_id)) if actor_id else ("--actor-name " + shlex.quote(voice))
    jobs, key = [], []
    cmds = ["#!/bin/sh", "# 多版本生成命令：只写出来，不会自动运行；检查无误后自己执行。",
            "# 需要环境变量 MIRAGEA_API_KEY；一次生成 %d 条音频，按账号规则计费。" % (len(lines) * len(versions)), "mkdir -p ab_audio"]
    for (name, sp, model, tags), lb in zip(versions, lab):
        key.append([lb, name, sp, model, "|".join(tags)])
        for no, text in lines:
            fn = "ab_audio/%s_L%02d.wav" % (lb, no)
            jobs.append([lb, no, text, sp, model, "|".join(tags), fn])
            cmds.append(cmd_of(text, who, sp, model, tags, fn))
    jobs.sort(key=lambda r: (r[0], r[1]))
    key.sort()
    sheet = [[r[0], r[1]] + [""] * (len(CRIT) + 1) for r in jobs]
    return jobs, key, sheet, cmds


def cmd_plan(a):
    if not a.voice and not a.actor_id:
        raise Err("请用 --voice 角色名称 或 --actor-id 指定同一个角色。")
    lines = read_lines(a.script)
    versions = read_versions(a.versions)
    jobs, key, sheet, cmds = build_plan(lines, versions, a.seed, a.voice, a.actor_id)
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "jobs.csv"), HEAD_J, [[safe(c) for c in r] for r in jobs])
    write_csv(os.path.join(a.output, "blind_key.csv"), HEAD_K, [[safe(c) for c in r] for r in key])
    write_csv(os.path.join(a.output, "score_sheet.csv"), HEAD_S, sheet)
    with open(os.path.join(a.output, "generate_ab.sh"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(cmds) + "\n")
    rep = ["# 口播多版本 A/B 对照计划", "", "- 台词：%d 行，每个版本都用同一份、一字不改" % len(lines), "- 版本：%d 个，同一个角色，只改 speed、model、tags" % len(versions),
           "- 待生成音频：%d 条" % len(jobs), "- 随机种子：%d（同一种子、同一批版本，标签顺序可复现）" % a.seed, "", "## 怎么对照", "",
           "1. 检查 generate_ab.sh，确认角色、参数和文本无误后自己运行（会按账号规则计费，脚本不自动运行）。",
           "2. 听的时候只看标签 A01、A02……，不看 blind_key.csv。",
           "3. 在 score_sheet.csv 里给每条打 1 到 5 分，不确定的留空。",
           "4. 运行 rank 揭晓：按版本汇总平均分。投放对照时，素材之外的变量保持一致。", "", "## 台词", ""] + ["- 第%d行：%s" % (n, re.sub(r"([\\`*_{}\[\]()#+!|<>~&])", r"\\\1", t)) for n, t in lines]
    with open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(rep) + "\n")
    print("wrote %s/jobs.csv, blind_key.csv, score_sheet.csv, generate_ab.sh, report.md（%d 行 x %d 个版本 = %d 条）" % (a.output, len(lines), len(versions), len(jobs)))
    return 0


def cmd_verify(a):
    lines = read_lines(a.script)
    jobs = read_csv(os.path.join(a.output, "jobs.csv"))
    key = read_csv(os.path.join(a.output, "blind_key.csv"))
    sheet = read_csv(os.path.join(a.output, "score_sheet.csv"))
    try:
        sh = [l for l in open(os.path.join(a.output, "generate_ab.sh"), encoding="utf-8").read().split("\n") if "miragea_audio.py generate" in l]
    except OSError:
        raise Err("找不到 generate_ab.sh，请先运行 plan。")
    problems = []
    if len({r["标签"] for r in key}) != len(key):
        problems.append("标签有重复")
    if len(jobs) != len(sheet) or len(jobs) != len(sh) or len(jobs) != len(lines) * len(key):
        problems.append("条数不一致：jobs %d / 评分表 %d / 命令 %d / 应有 %d" % (len(jobs), len(sheet), len(sh), len(lines) * len(key)))
    if len({r["文件"] for r in jobs}) != len(jobs):
        problems.append("输出文件名有重复")
    want = {n: t for n, t in lines}
    for r in jobs:
        if want.get(int(r["行号"])) != r["文本"].lstrip("'") and want.get(int(r["行号"])) != r["文本"]:
            problems.append("第 %s 行在版本 %s 里和台词本不一致" % (r["行号"], r["标签"])); break
    for r in jobs:
        if not any(r["文件"] in c for c in sh):
            problems.append("命令里缺少 " + r["文件"]); break
    print("版本 %d 个，音频 %d 条，评分行 %d 行，命令 %d 条" % (len(key), len(jobs), len(sheet), len(sh)))
    if problems:
        print("不通过：" + "；".join(problems))
        return 1
    print("verify ok：标签唯一，条数一致，每个版本的台词都与台词本一字不差，每条音频都有对应命令")
    return 0


def num(x):
    try:
        v = float(x)
        return v if 1 <= v <= 5 else None
    except (TypeError, ValueError):
        return None


def cmd_rank(a):
    key = {r["标签"]: r["版本名"] for r in read_csv(os.path.join(a.output, "blind_key.csv"))}
    path = a.scores or os.path.join(a.output, "score_sheet.csv")
    agg, cnt = {}, {}
    for r in read_csv(path):
        who = r.get("标签")
        if who not in key:
            continue
        vals = [num(r.get(c)) for c in CRIT]
        if all(v is None for v in vals):
            continue
        cnt[who] = cnt.get(who, 0) + 1
        for c, v in zip(CRIT, vals):
            if v is not None:
                agg.setdefault(who, {}).setdefault(c, []).append(v)
    if not agg:
        raise Err("评分表里还没有 1 到 5 的分数，请先盲听打分。")
    rows = []
    for who, d in agg.items():
        means = [sum(d[c]) / len(d[c]) if c in d else None for c in CRIT]
        got = [m for m in means if m is not None]
        rows.append([who, key[who], cnt[who]] + ["%.2f" % m if m is not None else "" for m in means] + ["%.2f" % (sum(got) / len(got))])
    rows.sort(key=lambda r: (-float(r[-1]), r[1]))
    write_csv(os.path.join(a.output, "ranking.csv"), ["标签", "版本名", "评分条数"] + CRIT + ["总平均"], [[safe(c) for c in r] for r in rows])
    rep = ["# 口播多版本对照结果", "", "| 名次 | 版本 | 标签 | 评分条数 | 总平均 |", "|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        rep.append("| %d | %s | %s | %s | %s |" % (i, re.sub(r"([\\`*_{}\[\]()#+!|<>~&])", r"\\\1", r[1]), r[0], r[2], r[-1]))
    rep += ["", "分数只反映这一轮、这几句、你自己的主观听感；真实投放结果以平台数据为准，前两名差距很小时多听几句再比。"]
    with open(os.path.join(a.output, "ranking.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(rep) + "\n")
    for i, r in enumerate(rows, 1):
        print("第%d名 %s（%s）总平均 %s，评分 %s 条" % (i, r[1], r[0], r[-1], r[2]))
    print("wrote %s/ranking.csv, ranking.md" % a.output)
    return 0


DEMO_LINES = ["# 虚构的限时优惠口播：每个版本都用同样的字",
              "今晚十二点前下单，满两百减五十。",
              "活动只到明天中午，库存卖完就没有了。",
              "点下方链接就能领券，一单一券，不能叠加。"]
DEMO_VERS = [["版本名", "speed", "model", "tags"], ["急促版", "1.2", "expressive", ""], ["亲切版", "0.95", "expressive", ""], ["稳重版", "0.9", "standard", ""]]


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(DEMO_LINES) + "\n")
    write_csv(os.path.join(a.output, "versions.csv"), DEMO_VERS[0], DEMO_VERS[1:])
    print("wrote %s/script.txt（%d 行，虚构）和 versions.csv（%d 个版本；tags 列要照 capabilities 实时返回的语气标签填写）" % (a.output, len(DEMO_LINES) - 1, len(DEMO_VERS) - 1))
    return 0


def cmd_selftest(a):
    import tempfile
    assert sorted(labels(4, 1)) == ["A01", "A02", "A03", "A04"] and labels(4, 7) == labels(4, 7)
    jobs, key, sheet, cmds = build_plan([(1, "你好。"), (2, "再见。")], [("甲", "1.2", "standard", ["calm"]), ("乙", "", "", [])], 1, "我的声音", "")
    assert len(jobs) == 4 and len(sheet) == 4 and len(key) == 2
    assert sum("--speed 1.2" in c for c in cmds) == 2 and sum("--tag calm" in c for c in cmds) == 2
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(script=d + "/script.txt", versions=d + "/versions.csv", output=d + "/o", voice="我的声音", actor_id=None, seed=7)
    assert cmd_plan(ns) == 0 and cmd_verify(argparse.Namespace(script=ns.script, output=ns.output)) == 0
    assert num("6") is None and num("4") == 4.0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_abver.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="ab_demo"); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("plan"); c.add_argument("script"); c.add_argument("versions"); c.add_argument("-o", "--output", default="ab_plan")
    c.add_argument("--voice"); c.add_argument("--actor-id"); c.add_argument("--seed", type=int, default=7); c.set_defaults(fn=cmd_plan)
    c = s.add_parser("verify"); c.add_argument("script"); c.add_argument("output"); c.set_defaults(fn=cmd_verify)
    c = s.add_parser("rank"); c.add_argument("output"); c.add_argument("scores", nargs="?"); c.set_defaults(fn=cmd_rank)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
