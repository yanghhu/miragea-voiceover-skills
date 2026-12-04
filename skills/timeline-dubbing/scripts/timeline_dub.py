#!/usr/bin/env python3
"""Timeline dubbing (时间轴配音 / 按秒卡点配音): a cue sheet with start and end times -> every line voiced and placed
at its start time on one track, with a per-line report of how much each line overruns its slot.

  python3 scripts/timeline_dub.py selftest
  python3 scripts/timeline_dub.py check CUES.txt [--max-speed 1.3]
  python3 scripts/timeline_dub.py build CUES.txt -o OUT --voice 角色名 [--fit] [--max-speed 1.3] [--total 秒]
        [--model expressive|standard] [--language zh] [--dry-run]

CUES.txt (UTF-8): one cue per line: `开始 | 结束 | 台词`. Times are seconds (`12.5`) or `m:ss` / `m:ss.s` / `h:mm:ss`.
A line starting with # or // is a comment. check estimates each line's length from its character count (a reference value,
not a measurement) and flags lines that probably do not fit, cues that overlap and cues whose end is before the start.
build voices each line, places it at its start time in OUT/timeline.wav and writes OUT/clips/NN.wav, report.csv, timeline.lrc,
info.json. With --fit, a line longer than its slot is requested again at a higher speed (never above --max-speed, default 1.3 =
own default, not a standard); if it still does not fit it is kept as is and marked as overrun in the report.
Python 3.9+ standard library only. MIT licence (see LICENSE.txt).
"""
import argparse
import array
import csv
import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
TIME_RE = re.compile(r"^\d+(?::\d{1,2}){0,2}(?:\.\d+)?$")


def parse_time(s, where=""):
    s = s.strip().replace("：", ":")
    if not TIME_RE.match(s):
        raise K.KitError("%s时间格式不对：%s（写秒如 12.5，或 分:秒 如 1:05.5）" % (where, s))
    parts = s.split(":")
    sec = float(parts[-1])
    for mult, p in zip((60, 3600), reversed(parts[:-1])):
        sec += int(p) * mult
    return sec


def fmt(sec):
    m, s = divmod(sec, 60)
    return "%d:%04.1f" % (int(m), s)


def parse(path):
    cues, errors = [], []
    for no, raw in enumerate(open(path, encoding="utf-8-sig").read().replace("\r", "").split("\n"), 1):
        ln = raw.strip()
        if not ln or ln.startswith("#") or ln.startswith("//"):
            continue
        parts = [p.strip() for p in re.split(r"[|｜]", ln, maxsplit=2)]
        if len(parts) < 3 or not parts[2]:
            errors.append("第 %d 行应写成 开始 | 结束 | 台词：%s" % (no, ln[:40]))
            continue
        try:
            a, b = parse_time(parts[0], "第 %d 行开始" % no), parse_time(parts[1], "第 %d 行结束" % no)
        except K.KitError as e:
            errors.append(str(e))
            continue
        cues.append({"line": no, "start": a, "end": b, "text": parts[2]})
    if errors:
        raise K.KitError("时间轴台词表有问题：\n  " + "\n  ".join(errors))
    if not cues:
        raise K.KitError("时间轴台词表是空的：每行写成 `开始 | 结束 | 台词`")
    return cues


def problems(cues, max_speed):
    """-> list of (index, [notes]) using the character-count estimate."""
    out = []
    for i, c in enumerate(cues):
        notes = []
        slot = c["end"] - c["start"]
        est = K.estimate_seconds(c["text"])
        if slot <= 0:
            notes.append("结束时间不晚于开始时间")
        else:
            if est > slot * max_speed:
                notes.append("估算约 %.1f 秒，时间格只有 %.1f 秒，加速到 %.1f 倍也放不下，建议精简台词或放宽时间格" % (est, slot, max_speed))
            elif est > slot:
                notes.append("估算约 %.1f 秒，时间格 %.1f 秒，需要 --fit 加速约 %.2f 倍" % (est, slot, est / slot))
        if i + 1 < len(cues) and cues[i + 1]["start"] < c["end"]:
            notes.append("与下一条时间重叠（下一条 %s 开始）" % fmt(cues[i + 1]["start"]))
        out.append((i, notes))
    return out


def mix_at(track, clip, start, rate=K.RATE):
    off = int(round(start * rate))
    need = off + len(clip)
    if len(track) < need:
        track.extend(array.array("h", bytes(2 * (need - len(track)))))
    for j, v in enumerate(clip):
        x = track[off + j] + v
        track[off + j] = 32767 if x > 32767 else -32768 if x < -32768 else x


def cmd_check(a):
    cues = parse(a.script)
    bad = 0
    print("%d 条台词，最大加速倍数 %.2f（--max-speed，自定默认值，不是行业标准）" % (len(cues), a.max_speed))
    for i, notes in problems(cues, a.max_speed):
        c = cues[i]
        est = K.estimate_seconds(c["text"])
        bad += bool(notes)
        print("  %02d %s → %s  时间格 %.1f 秒  估算 %.1f 秒  %d 字%s" % (
            i + 1, fmt(c["start"]), fmt(c["end"]), c["end"] - c["start"], est, len(c["text"]), "  ← " + "；".join(notes) if notes else ""))
    print("检查完成：%d 条需要处理" % bad if bad else "检查完成：每条都应放得下（估算值，以 build 后的 report.csv 为准）")
    return 0


def cmd_build(a):
    K.check_speed(a.speed)
    if not 1.0 <= a.max_speed <= 4:
        raise K.KitError("--max-speed 取 1–4")
    cues = parse(a.script)
    if any(c["end"] <= c["start"] for c in cues):
        raise K.KitError("有的结束时间不晚于开始时间，先运行 check 查看")
    K.require_key(a.dry_run)
    v = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    cache = os.path.join(a.output, "cache")
    clips_dir = os.path.join(a.output, "clips")
    os.makedirs(clips_dir, exist_ok=True)
    track, rows, lrc, over = array.array("h"), [], [], 0
    for n, c in enumerate(cues, 1):
        slot = c["end"] - c["start"]
        speed = a.speed
        audio = K.generate(c["text"], v, cache, a.dry_run, model=a.model, speed=speed, language=a.language, label="%02d %s" % (n, c["text"][:16]))
        used = speed or 1.0
        if a.fit and K.duration(audio) > slot and used < a.max_speed:
            used = min(a.max_speed, round(used * K.duration(audio) / slot * 1.02, 2))
            audio = K.generate(c["text"], v, cache, a.dry_run, model=a.model, speed=used, language=a.language, label="%02d 加速重生成 %.2f" % (n, used))
        dur = K.duration(audio)
        diff = dur - slot
        status = "超出" if diff > 0.05 else "放得下"
        over += status == "超出"
        K.write_wav(os.path.join(clips_dir, "%02d.wav" % n), K.normalize(audio, a.peak))
        mix_at(track, audio, c["start"])
        rows.append([n, round(c["start"], 2), round(c["end"], 2), round(slot, 2), round(dur, 2), round(diff, 2), used, status, c["text"]])
        lrc.append((c["start"], c["start"] + dur, c["text"]))
    if a.total and a.total * K.RATE > len(track):
        track.extend(K.silence(a.total - K.duration(track)))
    K.write_wav(os.path.join(a.output, "timeline.wav"), K.normalize(track, a.peak))
    K.write_lrc(os.path.join(a.output, "timeline.lrc"), lrc, "timeline-dubbing")
    with open(os.path.join(a.output, "report.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["编号", "开始秒", "结束秒", "时间格秒", "实际秒", "差值秒", "语速倍数", "状态", "台词"])
        w.writerows(rows)
    json.dump({"cues": len(cues), "overrun": over, "total_seconds": round(K.duration(track), 2), "fit": a.fit, "dry_run": a.dry_run},
              open(os.path.join(a.output, "info.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d 条台词 → %s/timeline.wav（全长 %s）+ clips/ + report.csv + timeline.lrc；%d 条超出时间格%s" % (
        len(cues), a.output, fmt(K.duration(track)), over, "  [dry-run：占位提示音，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    assert parse_time("1:05.5") == 65.5 and parse_time("12") == 12 and parse_time("1:00:01") == 3601
    d = tempfile.mkdtemp()
    p = os.path.join(d, "c.txt")
    open(p, "w", encoding="utf-8").write("// c\n0:01 | 0:05 | 第一句话。\n6 | 9.5 | 第二句话也不长。\n")
    cs = parse(p)
    assert len(cs) == 2 and cs[1]["start"] == 6 and cs[1]["end"] == 9.5
    tr = array.array("h")
    mix_at(tr, array.array("h", [100] * 10), 1.0)
    assert len(tr) == K.RATE + 10 and tr[K.RATE] == 100

    class A:
        pass
    x = A()
    x.script, x.output, x.voice, x.actor_id, x.model, x.speed, x.language = p, d + "/o", None, None, None, None, None
    x.dry_run, x.fit, x.max_speed, x.peak, x.total = True, True, 1.3, -1.0, 12.0
    cmd_build(x)
    assert json.load(open(d + "/o/info.json"))["cues"] == 2 and os.path.exists(d + "/o/timeline.wav")
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="timeline_dub.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    for name in ("check", "build"):
        c = s.add_parser(name)
        c.add_argument("script")
        c.add_argument("--max-speed", type=float, default=1.3, help="highest speed multiple --fit may use (own default, not a standard)")
        if name == "build":
            c.add_argument("-o", "--output", default="timeline_out")
            c.add_argument("--voice", help="exact role name in your account")
            c.add_argument("--actor-id")
            c.add_argument("--language")
            c.add_argument("--speed", type=float, help="0.25-4")
            c.add_argument("--model", choices=("expressive", "standard"))
            c.add_argument("--fit", action="store_true", help="re-request lines longer than their slot at a higher speed")
            c.add_argument("--total", type=float, help="pad timeline.wav with silence to this many seconds")
            c.add_argument("--peak", type=float, default=-1.0)
            c.add_argument("--dry-run", action="store_true", help="offline: placeholder tones, no key, no API call")
        c.set_defaults(fn=cmd_check if name == "check" else cmd_build)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
