#!/usr/bin/env python3
"""Workout voice cues (健身口令 / 运动计时语音提示): a plan of timed moves -> one audio track in which a voice names each move
at its start, calls the halfway point, counts the last three seconds, and announces rests and the next move.

  python3 scripts/workout_cues.py selftest
  python3 scripts/workout_cues.py check PLAN.txt [--rounds 1 --prep 5 --half-min 20 --count-min 8]
  python3 scripts/workout_cues.py build PLAN.txt -o OUT --voice 角色名 [--rounds 2] [--prep 5] [--no-next] [--no-half] [--no-count]
        [--end-text 训练结束，辛苦了] [--speed 1.0] [--dry-run]

PLAN.txt (UTF-8): one step per line: `动作名 | 秒数` or `动作名 | 秒数 | 提示语`. A step named 休息 (or 休息 加任何字) is a rest.
`== 第一组 ==` is a label for your own reading (not spoken). A line starting with # or // is a comment.
Each step lasts exactly its seconds: the voice is laid on a silent timeline (move name at 0 s, 过半 at half time,
三 二 一 at the last three seconds, 下一个 at the start of a rest). A line that does not fit before the next cue is cut there and
reported by `check`. Nothing is translated or rewritten. This is a timing aid, not training or medical advice.
Outputs in OUT/: workout.wav, workout.lrc, workout.srt, timeline.txt, info.json, cache/.
Python 3.9+ standard library only. MIT licence (see LICENSE.txt).
"""
import argparse
import array
import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
LABEL_RE = re.compile(r"^==\s*(.+?)\s*==$")
DIGITS = {1: "一", 2: "二", 3: "三"}


def parse(path):
    steps, errors = [], []
    for no, raw in enumerate(open(path, encoding="utf-8-sig").read().replace("\r", "").split("\n"), 1):
        ln = raw.strip()
        if not ln or ln.startswith("#") or ln.startswith("//") or LABEL_RE.match(ln):
            continue
        parts = [p.strip() for p in re.split(r"[|｜]", ln)]
        if len(parts) < 2 or not parts[0]:
            errors.append("第 %d 行应写成 动作名 | 秒数 [| 提示语]：%s" % (no, ln))
            continue
        try:
            sec = float(parts[1])
        except ValueError:
            errors.append("第 %d 行的秒数不是数字：%s" % (no, parts[1]))
            continue
        if not 3 <= sec <= 3600:
            errors.append("第 %d 行的秒数应在 3–3600 之间：%s" % (no, parts[1]))
            continue
        steps.append({"name": parts[0], "sec": sec, "tip": parts[2] if len(parts) > 2 and parts[2] else None,
                      "rest": parts[0].startswith("休息")})
    if errors:
        raise K.KitError("计划文件有问题：\n  " + "\n  ".join(errors))
    if not any(not s["rest"] for s in steps):
        raise K.KitError("计划里没有训练动作：每行写成 `动作名 | 秒数`")
    return steps


def expand(steps, rounds):
    return [dict(s) for _ in range(rounds) for s in steps]


def cues_for(seq, a):
    """-> list of (start_seconds, text, step_index, kind) on the absolute timeline, plus total seconds."""
    out, t = [], 0.0
    first = next(s for s in seq if not s["rest"])
    if a.prep > 0:
        out.append((0.0, "准备，第一个动作：%s" % first["name"], -1, "prep"))
        t = float(a.prep)
    for i, s in enumerate(seq):
        nxt = next((x for x in seq[i + 1:] if not x["rest"]), None)
        if s["rest"]:
            text = s["name"] + ("，下一个：%s" % nxt["name"] if (nxt and a.next) else "")
        else:
            text = s["name"] + ("，" + s["tip"] if s["tip"] else "")
        out.append((t, text, i, "start"))
        if a.half and s["sec"] >= a.half_min:
            out.append((t + s["sec"] / 2.0, "过半", i, "half"))
        if a.count and s["sec"] >= a.count_min:
            for k in (3, 2, 1):
                out.append((t + s["sec"] - k, DIGITS[k], i, "count"))
        t += s["sec"]
    out.sort(key=lambda c: c[0])
    return out, t


def fits(cues, total):
    """-> list of (cue, available_seconds, estimated_seconds)."""
    rows = []
    for j, c in enumerate(cues):
        end = cues[j + 1][0] if j + 1 < len(cues) else total
        rows.append((c, end - c[0], K.estimate_seconds(c[1])))
    return rows


def fmt(sec):
    return "%d:%02d" % (int(sec) // 60, int(sec) % 60)


def cmd_check(a):
    seq = expand(parse(a.plan), a.rounds)
    cues, total = cues_for(seq, a)
    n = sum(1 for s in seq if not s["rest"])
    r = sum(1 for s in seq if s["rest"])
    print("%d 个训练动作、%d 次休息、%d 轮，准备 %.0f 秒 → 全长 %s（%.0f 秒），共 %d 条口令" % (n, r, a.rounds, a.prep, fmt(total), total, len(cues)))
    warns = 0
    for c, avail, est in fits(cues, total):
        tag = "" if est <= avail else "  ← 读不完（约 %.1f 秒，只有 %.1f 秒）" % (est, avail)
        warns += bool(tag)
        if c[3] in ("prep", "start") or tag:
            print("  %s  %s%s" % (fmt(c[0]), c[1], tag))
    print("检查完成：%d 条口令可能被下一条截断" % warns if warns else "检查完成：每条口令都读得完")
    return 0


def cmd_build(a):
    K.check_speed(a.speed)
    seq = expand(parse(a.plan), a.rounds)
    cues, total = cues_for(seq, a)
    K.require_key(a.dry_run)
    v = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    cache = os.path.join(a.output, "cache")
    os.makedirs(a.output, exist_ok=True)
    rate = K.RATE
    end_audio = K.generate(a.end_text, v, cache, a.dry_run, model=a.model, speed=a.speed, language=a.language, label="结束语") if a.end_text else K.silence(0)
    n = int(round((total + 0.3) * rate)) + len(end_audio)
    buf = array.array("h", bytes(2 * n))
    cut = 0
    lrc = []
    for c, avail, est in fits(cues, total):
        audio = K.generate(c[1], v, cache, a.dry_run, model=a.model, speed=a.speed, language=a.language, label="%s  %s" % (fmt(c[0]), c[1][:20]))
        room = int(avail * rate)
        if len(audio) > room:
            audio = audio[:room]
            cut += 1
        s0 = int(round(c[0] * rate))
        for i, x in enumerate(audio):
            buf[s0 + i] = x
        lrc.append((c[0], c[0] + K.duration(audio), c[1]))
    if a.end_text:
        s0 = int(round(total * rate)) + int(0.3 * rate)
        for i, x in enumerate(end_audio):
            buf[s0 + i] = x
        lrc.append((total + 0.3, total + 0.3 + K.duration(end_audio), a.end_text))
    pcm = K.normalize(buf, a.peak)
    K.write_wav(os.path.join(a.output, "workout.wav"), pcm)
    K.write_lrc(os.path.join(a.output, "workout.lrc"), lrc, os.path.splitext(os.path.basename(a.plan))[0])
    K.write_srt(os.path.join(a.output, "workout.srt"), lrc)
    lines = ["%s  %s" % (fmt(c[0]), c[1]) for c in cues if c[3] in ("prep", "start")]
    open(os.path.join(a.output, "timeline.txt"), "w", encoding="utf-8").write("全长 %s\n%s\n" % (fmt(total), "\n".join(lines)))
    json.dump({"steps": len(seq), "rounds": a.rounds, "prep": a.prep, "seconds": round(K.duration(pcm), 2), "cues": len(cues),
               "cut_cues": cut, "dry_run": a.dry_run}, open(os.path.join(a.output, "info.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d 步、%d 条口令，全长 %s → %s/workout.wav + workout.lrc + timeline.txt%s%s" % (
        len(seq), len(cues), fmt(total), a.output, "，%d 条被截断（见 check）" % cut if cut else "",
        "  [dry-run：占位提示音，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "p.txt")
    open(p, "w", encoding="utf-8").write("== 第一组 ==\n开合跳 | 30 | 手臂打直\n休息 | 10\n深蹲 | 20\n")
    s = parse(p)
    assert [x["rest"] for x in s] == [False, True, False] and s[0]["tip"] == "手臂打直"

    class A:
        pass
    x = A()
    x.plan, x.output, x.voice, x.actor_id, x.model, x.speed, x.language = p, d + "/o", None, None, None, None, None
    x.dry_run, x.rounds, x.prep, x.half, x.half_min, x.count, x.count_min = True, 1, 5, True, 20.0, True, 8.0
    x.next, x.end_text, x.peak = True, "结束", -1.0
    cues, total = cues_for(expand(s, 1), x)
    assert total == 65.0 and cues[0][1].startswith("准备") and any(c[1] == "过半" for c in cues)
    assert 32.0 in [c[0] for c in cues if c[1] == "三"]
    cmd_build(x)
    assert json.load(open(d + "/o/info.json"))["steps"] == 3
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="workout_cues.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    for name in ("check", "build"):
        c = s.add_parser(name)
        c.add_argument("plan")
        c.add_argument("--rounds", type=int, default=1, help="repeat the whole plan (1-20)")
        c.add_argument("--prep", type=float, default=5.0, help="seconds of 准备 before the first move (0 = none)")
        c.add_argument("--half-min", type=float, default=20.0, help="call 过半 only in steps at least this long")
        c.add_argument("--count-min", type=float, default=8.0, help="count 三二一 only in steps at least this long")
        c.add_argument("--no-half", dest="half", action="store_false", help="no 过半 call")
        c.add_argument("--no-count", dest="count", action="store_false", help="no 三二一 countdown")
        c.add_argument("--no-next", dest="next", action="store_false", help="do not announce the next move during rests")
        if name == "build":
            c.add_argument("-o", "--output", default="workout_out")
            c.add_argument("--voice", help="exact role name in your account")
            c.add_argument("--actor-id")
            c.add_argument("--language")
            c.add_argument("--speed", type=float, help="0.25-4")
            c.add_argument("--model", choices=("expressive", "standard"))
            c.add_argument("--end-text", default="训练结束，辛苦了", help="closing line, empty string for none")
            c.add_argument("--peak", type=float, default=-1.0)
            c.add_argument("--dry-run", action="store_true", help="offline: placeholder tones, no key, no API call")
        c.set_defaults(fn=cmd_check if name == "check" else cmd_build)
    a = p.parse_args()
    if not 1 <= getattr(a, "rounds", 1) <= 20:
        raise K.KitError("--rounds 取 1–20")
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
