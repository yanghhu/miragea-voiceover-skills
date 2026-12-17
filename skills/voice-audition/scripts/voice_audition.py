#!/usr/bin/env python3
"""Voice audition kit (配音音色试听对比): pick one voice for a project by trying the SAME lines on several roles of your account
and scoring them blind. This script plans the audition and reads the results; it never calls the service itself.

  python3 scripts/voice_audition.py selftest
  python3 scripts/voice_audition.py demo -o DIR                 # DIR/script.txt + DIR/actors.csv, no key, no network
  python3 scripts/voice_audition.py plan SCRIPT.txt ACTORS.csv -o OUT [--seed 7] [--speed 1.0] [--model standard]
        # OUT/jobs.csv, blind_key.csv, score_sheet.csv, generate_audition.sh (written, NOT run), report.md
  python3 scripts/voice_audition.py check OUT AUDIO_DIR         # files present? duration, loudness gap between voices
  python3 scripts/voice_audition.py rank OUT [SCORES.csv]       # average the filled score sheet per voice, reveal the ranking
  python3 scripts/voice_audition.py verify OUT                  # plan is consistent (counts, unique labels, commands)
  python3 scripts/voice_audition.py fake OUT                    # trial-run only: tone placeholders + sample scores (not speech)

SCRIPT.txt: UTF-8, one test line per row (blank rows and rows starting with # skipped).
ACTORS.csv: header row, column 名称 (exact role name) or actor_id, optional 备注.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, math, os, random, shlex, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
CRIT = ["自然度", "清晰度", "情绪贴合", "适合本项目"]
HEAD_J = ["标签", "行号", "文本", "角色名称", "actor_id", "文件"]
HEAD_K = ["标签", "角色名称", "actor_id"]
HEAD_S = ["标签", "行号"] + CRIT + ["备注"]


def read_lines(path):
    try:
        raw = open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n")
    except OSError:
        raise K.KitError("找不到文件：%s" % path)
    except UnicodeDecodeError:
        raise K.KitError("%s 不是 UTF-8 文本，请先另存为 UTF-8。" % path)
    rows = [(i, l.strip()) for i, l in enumerate(raw.split("\n"), 1) if l.strip() and not l.strip().startswith("#")]
    if not rows:
        raise K.KitError("%s 里没有可用的试听句。" % path)
    return rows


def read_actors(path):
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))
    except OSError:
        raise K.KitError("找不到文件：%s" % path)
    except UnicodeDecodeError:
        raise K.KitError("%s 不是 UTF-8 文本，请先另存为 UTF-8。" % path)
    out, seen = [], set()
    for r in rows:
        name = (r.get("名称") or r.get("name") or "").strip()
        aid = (r.get("actor_id") or "").strip()
        if not name and not aid:
            continue
        key = aid or name
        if key in seen:
            raise K.KitError("角色重复：%s" % key)
        seen.add(key)
        out.append((name, aid))
    if len(out) < 2:
        raise K.KitError("至少要 2 个角色才能对比，当前 %d 个。" % len(out))
    if len(out) > 26:
        raise K.KitError("一轮最多 26 个角色，请分批试听。")
    return out


def labels(n, seed):
    idx = list(range(n))
    random.Random(seed).shuffle(idx)
    return ["V%02d" % (i + 1) for i in idx]  # idx[k] = label of actor k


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
        raise K.KitError("找不到文件：%s，请先运行 plan。" % path)


def build_plan(lines, actors, seed, speed, model):
    lab = labels(len(actors), seed)
    jobs, key, cmds = [], [], ["#!/bin/sh", "# 试听生成命令：只写出来，不会自动运行；检查无误后自己执行。", "# 需要环境变量 MIRAGEA_API_KEY；一次生成 %d 条音频。" % (len(lines) * len(actors)), "mkdir -p audition"]
    for (name, aid), lb in zip(actors, lab):
        key.append([lb, name, aid])
        for no, text in lines:
            fn = "audition/%s_L%02d.wav" % (lb, no)
            jobs.append([lb, no, text, name, aid, fn])
            who = ("--actor-id " + shlex.quote(aid)) if aid else ("--actor-name " + shlex.quote(name))
            c = "python3 scripts/miragea_audio.py generate --text %s %s --format wav" % (shlex.quote(text), who)
            if model:
                c += " --model " + model
            if speed and abs(speed - 1.0) > 1e-9:
                c += " --speed %g" % speed
            c += " --wait --output " + fn
            cmds.append(c)
    jobs.sort(key=lambda r: (r[0], r[1]))
    key.sort()
    sheet = [[r[0], r[1]] + [""] * (len(CRIT) + 1) for r in jobs]
    return jobs, key, sheet, cmds


def cmd_plan(a):
    lines = read_lines(a.script)
    actors = read_actors(a.actors)
    if a.speed is not None and not (0.25 <= a.speed <= 4):
        raise K.KitError("speed 要在 0.25 到 4 之间。")
    jobs, key, sheet, cmds = build_plan(lines, actors, a.seed, a.speed, a.model)
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "jobs.csv"), HEAD_J, jobs)
    write_csv(os.path.join(a.output, "blind_key.csv"), HEAD_K, key)
    write_csv(os.path.join(a.output, "score_sheet.csv"), HEAD_S, sheet)
    with open(os.path.join(a.output, "generate_audition.sh"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(cmds) + "\n")
    rep = ["# 配音音色试听计划", "", "- 试听句：%d 句" % len(lines), "- 候选角色：%d 个" % len(actors), "- 待生成音频：%d 条" % len(jobs),
           "- 随机种子：%d（同一种子、同一批角色，标签顺序可复现）" % a.seed, "", "## 怎么试听", "",
           "1. 检查 generate_audition.sh，确认角色和文本无误后自己运行（会消耗账号点数，脚本不自动运行）。",
           "2. 听的时候只看标签 V01、V02……，不看 blind_key.csv，避免先入为主。",
           "3. 在 score_sheet.csv 里给每条打 1 到 5 分，不确定的留空。",
           "4. 运行 rank 揭晓：按角色汇总平均分。", "", "## 试听句", ""] + ["- 第%d行：%s" % (n, t) for n, t in lines]
    with open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(rep) + "\n")
    print("wrote %s/jobs.csv, blind_key.csv, score_sheet.csv, generate_audition.sh, report.md（%d 句 x %d 个角色 = %d 条）" % (a.output, len(lines), len(actors), len(jobs)))
    return 0


def cmd_verify(a):
    jobs = read_csv(os.path.join(a.output, "jobs.csv"))
    key = read_csv(os.path.join(a.output, "blind_key.csv"))
    sheet = read_csv(os.path.join(a.output, "score_sheet.csv"))
    try:
        sh = [l for l in open(os.path.join(a.output, "generate_audition.sh"), encoding="utf-8").read().split("\n") if "miragea_audio.py generate" in l]
    except OSError:
        raise K.KitError("找不到 generate_audition.sh，请先运行 plan。")
    problems = []
    if len({r["标签"] for r in key}) != len(key):
        problems.append("标签有重复")
    if len(jobs) != len(sheet) or len(jobs) != len(sh):
        problems.append("条数不一致：jobs %d / 评分表 %d / 命令 %d" % (len(jobs), len(sheet), len(sh)))
    if len({r["文件"] for r in jobs}) != len(jobs):
        problems.append("输出文件名有重复")
    keys = {r["标签"] for r in key}
    if any(r["标签"] not in keys for r in jobs):
        problems.append("jobs 里有未登记的标签")
    for r in jobs:
        if not any(r["文件"] in c for c in sh):
            problems.append("命令里缺少 " + r["文件"]); break
    print("角色 %d 个，音频 %d 条，评分行 %d 行，命令 %d 条" % (len(key), len(jobs), len(sheet), len(sh)))
    if problems:
        print("不通过：" + "；".join(problems))
        return 1
    print("verify ok：标签唯一，条数一致，文件名不重复，每条音频都有对应命令")
    return 0


def rms_db(s):
    if not len(s):
        return -120.0
    e = math.sqrt(sum(v * v for v in s) / len(s))
    return 20 * math.log10(e / 32768.0) if e > 0 else -120.0


def cmd_check(a):
    jobs = read_csv(os.path.join(a.output, "jobs.csv"))
    if not os.path.isdir(a.audio):
        raise K.KitError("找不到音频目录：%s" % a.audio)
    miss, bad, per, rows = [], [], {}, []
    for r in jobs:
        p = os.path.join(a.audio, os.path.basename(r["文件"]))
        if not os.path.exists(p):
            miss.append(r["文件"]); continue
        try:
            s = K.read_wav_file(p)
        except K.KitError:
            bad.append(r["文件"]); continue
        d = K.duration(s)
        if d < 0.3:
            bad.append(r["文件"] + "（不到 0.3 秒）"); continue
        db = rms_db(s)
        per.setdefault(r["标签"], []).append(db)
        rows.append([r["标签"], r["行号"], "%.2f" % d, "%.1f" % db])
    avg = {k: sum(v) / len(v) for k, v in per.items()}
    spread = (max(avg.values()) - min(avg.values())) if avg else 0.0
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "audio_check.csv"), ["标签", "行号", "时长秒", "响度dBFS"], rows)
    print("已找到 %d / %d 条，缺失 %d 条，读不开或过短 %d 条" % (len(rows), len(jobs), len(miss), len(bad)))
    for m in miss[:20]:
        print("缺失：" + m)
    for b in bad[:20]:
        print("有问题：" + b)
    for k in sorted(avg):
        print("%s 平均响度 %.1f dBFS" % (k, avg[k]))
    if avg:
        print("角色之间响度差 %.1f dB" % spread)
    if miss or bad:
        print("不通过：先补齐缺失或损坏的音频再打分")
        return 1
    if spread > 3.0:
        print("提示：响度差超过 3 dB，较响的声音容易被打高分；试听前先统一音量再打分。")
    print("check ok：音频齐全，可以开始盲听打分")
    return 0


def num(x):
    try:
        v = float(x)
        return v if 1 <= v <= 5 else None
    except (TypeError, ValueError):
        return None


def cmd_rank(a):
    key = {r["标签"]: (r["角色名称"] or r["actor_id"]) for r in read_csv(os.path.join(a.output, "blind_key.csv"))}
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
        raise K.KitError("评分表里还没有 1 到 5 的分数，请先盲听打分。")
    rows = []
    for who, d in agg.items():
        means = [sum(d[c]) / len(d[c]) if c in d else None for c in CRIT]
        got = [m for m in means if m is not None]
        rows.append([who, key[who], cnt[who]] + ["%.2f" % m if m is not None else "" for m in means] + ["%.2f" % (sum(got) / len(got))])
    rows.sort(key=lambda r: (-float(r[-1]), r[1]))
    write_csv(os.path.join(a.output, "ranking.csv"), ["标签", "角色", "评分条数"] + CRIT + ["总平均"], rows)
    rep = ["# 配音音色试听结果", "", "| 名次 | 角色 | 标签 | 评分条数 | 总平均 |", "|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        rep.append("| %d | %s | %s | %s | %s |" % (i, r[1], r[0], r[2], r[-1]))
    rep += ["", "分数只反映你这一轮、这几句的主观听感，换稿子或换听的人可能不同；前两名差距很小时，多加几句再试一轮。"]
    with open(os.path.join(a.output, "ranking.md"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(rep) + "\n")
    for i, r in enumerate(rows, 1):
        print("第%d名 %s（%s）总平均 %s，评分 %s 条" % (i, r[1], r[0], r[-1], r[2]))
    print("wrote %s/ranking.csv, ranking.md" % a.output)
    return 0


def cmd_fake(a):
    jobs = read_csv(os.path.join(a.output, "jobs.csv"))
    os.makedirs(os.path.join(a.output, "audition"), exist_ok=True)
    labs = sorted({r["标签"] for r in jobs})
    for r in jobs:
        i = labs.index(r["标签"])
        s = K.tone(150 + 25 * i, K.estimate_seconds(r["文本"]), level=0.05 + 0.04 * i)
        K.write_wav(os.path.join(a.output, "audition", os.path.basename(r["文件"])), s)
    rnd = random.Random(3)
    rows = []
    for r in read_csv(os.path.join(a.output, "score_sheet.csv")):
        base = 2 + (labs.index(r["标签"]) % 3)
        rows.append([r["标签"], r["行号"]] + [min(5, max(1, base + rnd.choice((0, 1)))) for _ in CRIT] + ["示例评分"])
    write_csv(os.path.join(a.output, "score_demo.csv"), HEAD_S, rows)
    print("wrote %s/audition/ (%d 个音调占位文件，不是语音) 和 score_demo.csv（示例评分）" % (a.output, len(jobs)))
    return 0


DEMO_LINES = ["# 试听句：选 3 到 5 句最能代表你这个项目的稿子",
              "大家好，欢迎收听今天的节目，我是你们的主播。",
              "这款产品只需要三步就能上手，现在我来演示一遍。",
              "等一下……你说的是真的吗？我有点不敢相信。",
              "最后提醒一句：本内容由 AI 生成，请注意甄别。"]
DEMO_ACTORS = [["名称", "actor_id", "备注"], ["我的声音一号", "", "温和，适合讲解"], ["我的声音二号", "", "偏活泼"], ["我的声音三号", "", "偏沉稳"]]


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(DEMO_LINES) + "\n")
    write_csv(os.path.join(a.output, "actors.csv"), DEMO_ACTORS[0], DEMO_ACTORS[1:])
    print("wrote %s/script.txt（%d 句）和 actors.csv（%d 个角色名，请换成你账号里真实的角色）" % (a.output, len(DEMO_LINES) - 1, len(DEMO_ACTORS) - 1))
    return 0


def cmd_selftest(a):
    assert sorted(labels(5, 1)) == ["V01", "V02", "V03", "V04", "V05"]
    assert labels(5, 7) == labels(5, 7)
    jobs, key, sheet, cmds = build_plan([(1, "你好。"), (2, "再见。")], [("甲", ""), ("乙", "id9")], 1, 1.2, "standard")
    assert len(jobs) == 4 and len(sheet) == 4 and len(key) == 2
    assert sum("--actor-id id9" in c for c in cmds) == 2 and sum("--speed 1.2" in c for c in cmds) == 4
    assert abs(rms_db(K.tone(200, 0.5, level=0.5)) + 9.0) < 0.5
    assert num("6") is None and num("4") == 4.0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_audition.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="audition_demo"); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("plan"); c.add_argument("script"); c.add_argument("actors"); c.add_argument("-o", "--output", default="audition_plan")
    c.add_argument("--seed", type=int, default=7); c.add_argument("--speed", type=float); c.add_argument("--model", choices=("expressive", "standard")); c.set_defaults(fn=cmd_plan)
    c = s.add_parser("check"); c.add_argument("output"); c.add_argument("audio"); c.set_defaults(fn=cmd_check)
    c = s.add_parser("rank"); c.add_argument("output"); c.add_argument("scores", nargs="?"); c.set_defaults(fn=cmd_rank)
    c = s.add_parser("verify"); c.add_argument("output"); c.set_defaults(fn=cmd_verify)
    c = s.add_parser("fake"); c.add_argument("output"); c.set_defaults(fn=cmd_fake)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
