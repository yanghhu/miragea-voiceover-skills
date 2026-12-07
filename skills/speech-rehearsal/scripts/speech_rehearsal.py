#!/usr/bin/env python3
"""Speech rehearsal audio (演讲稿试讲 / 述职讲稿朗读): turn a speech script into a listen-through recording with a time card,
so you can hear the pace, the pauses and the total length before you stand up.

  python3 scripts/speech_rehearsal.py selftest
  python3 scripts/speech_rehearsal.py template -o speech
  python3 scripts/speech_rehearsal.py check SPEECH [--minutes 5]
  python3 scripts/speech_rehearsal.py build SPEECH -o OUT --voice ROLE [--minutes 5] [--speed 1.0] [--pause 1.2] [--dry-run]

SPEECH (UTF-8): `## 小节标题` starts a section, every non-empty line below it is one paragraph; lines starting with # (one #)
or // are comments. check estimates each section from its character count (a reference value, not a measurement), flags
very long sentences, long digit strings and English abbreviations, and with --minutes suggests the speed that would fit the
target. build voices every sentence with ONE account role (--voice name or --actor-id), puts a pause between sections and
writes OUT/rehearsal.wav, sections/NN_标题.wav, cue_card.md (start/end time and characters per minute of every section) and
info.json. Without --speed but with --minutes the speed is fitted once from the estimate, limited to 0.8-1.4 (own default
limits, not a standard); the real length is in cue_card.md. It does not judge content, coach delivery or change anyone's voice.
Python 3.9+ stdlib only. MIT licence.
"""
import argparse, array, json, os, re, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
LONG_SENT = 50
SAMPLE = """# 讲稿示例：## 开头写小节标题，下面每行一段
## 开场
各位同事，大家好。今天用三分钟汇报本月工作。
## 进展
本月完成了两件事：回访流程改成每周一次，自助问答新增了五百多个问题。
## 结尾
我的汇报到这里，谢谢大家。
"""


def parse_speech(path):
    secs, cur, errors = [], None, []
    for no, raw in enumerate(open(path, encoding="utf-8-sig").read().replace("\r", "").split("\n"), 1):
        ln = raw.strip()
        if not ln or ln.startswith("//") or (ln.startswith("#") and not ln.startswith("##")):
            continue
        if ln.startswith("##"):
            title = ln.lstrip("#").strip()
            if not title:
                errors.append("第 %d 行 ## 后面要写小节标题" % no)
                continue
            cur = {"title": title, "paras": []}
            secs.append(cur)
            continue
        if cur is None:
            cur = {"title": "正文", "paras": []}
            secs.append(cur)
        cur["paras"].append(ln)
    if errors:
        raise K.KitError("讲稿有问题：\n  " + "\n  ".join(errors))
    secs = [s for s in secs if s["paras"]]
    if not secs:
        raise K.KitError("讲稿是空的：用 `## 小节标题` 开头，下面每行写一段")
    for s in secs:
        s["sents"] = K.sentences("\n".join(s["paras"]))
        s["chars"] = len(re.findall(r"[\u4e00-\u9fffA-Za-z0-9]", "".join(s["paras"])))
        s["est"] = sum(K.estimate_seconds(x) for x in s["sents"])
    return secs


def mmss(sec):
    sec = int(round(sec))
    return "%d:%02d" % (sec // 60, sec % 60)


def section_notes(sec):
    notes = []
    for s in sec["sents"]:
        if len(s) > LONG_SENT:
            notes.append("有一句 %d 字，建议拆短：%s……" % (len(s), s[:12]))
    for m in set(re.findall(r"\d{5,}", "".join(sec["paras"]))):
        notes.append("长数字 %s，现场怎么读先想好" % m)
    abbr = sorted(set(re.findall(r"\b[A-Z]{2,}\b", "".join(sec["paras"]))))
    if abbr:
        notes.append("英文缩写 %s，确认读法" % "、".join(abbr))
    return notes


def fitted_speed(total_est, minutes):
    raw = total_est / (minutes * 60.0)
    return raw, max(0.8, min(1.4, round(raw, 2)))


def cmd_template(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "speech.txt"), "w", encoding="utf-8").write(SAMPLE)
    print("已写入 %s/speech.txt：把小节和段落换成你自己的讲稿" % a.output)
    return 0


def cmd_check(a):
    secs = parse_speech(a.speech)
    total = sum(s["est"] for s in secs)
    print("%d 个小节，共 %d 字，估算总长 %s（按字数估算，参考值）" % (len(secs), sum(s["chars"] for s in secs), mmss(total)))
    flagged = 0
    for n, s in enumerate(secs, 1):
        nt = section_notes(s)
        flagged += bool(nt)
        print("  %02d %s  %d 字  估算 %s%s" % (n, s["title"], s["chars"], mmss(s["est"]), "  ← " + "；".join(nt) if nt else ""))
    if a.minutes:
        raw, sp = fitted_speed(total, a.minutes)
        print("目标 %.1f 分钟：估算需要语速约 %.2f 倍；build 会取 %.2f（限制在 0.8–1.4，自定默认值）" % (a.minutes, raw, sp))
        if raw > 1.4:
            print("  提示：比目标长很多，加速也放不下，先删减讲稿")
        elif raw < 0.8:
            print("  提示：比目标短很多，可以补充内容，不建议放慢到不自然")
    print("检查完成：%d 个小节有提示" % flagged if flagged else "检查完成：没有发现需要处理的地方（估算值，以 build 后的 cue_card.md 为准）")
    return 0


def cmd_build(a):
    secs = parse_speech(a.speech)
    K.require_key(a.dry_run)
    vargs = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    total_est = sum(s["est"] for s in secs)
    speed = K.check_speed(a.speed)
    if speed is None and a.minutes:
        speed = fitted_speed(total_est, a.minutes)[1]
    cache = os.path.join(a.output, "cache")
    sec_dir = os.path.join(a.output, "sections")
    os.makedirs(sec_dir, exist_ok=True)
    track, cursor, rows = array.array("h"), 0.0, []
    for n, s in enumerate(secs, 1):
        part = array.array("h")
        for t in s["sents"]:
            part.extend(K.generate(t, vargs, cache, a.dry_run, model=a.model, speed=speed, language=a.language,
                                   label="%02d %s：%s" % (n, s["title"], t[:14])))
            part.extend(K.silence(a.gap))
        name = "%02d_%s.wav" % (n, re.sub(r"[^\w\u4e00-\u9fff-]+", "_", s["title"])[:12])
        K.write_wav(os.path.join(sec_dir, name), K.normalize(part, a.peak))
        dur = K.duration(part)
        track.extend(part)
        rows.append((n, s["title"], cursor, cursor + dur, s["chars"], dur))
        cursor += dur
        if n < len(secs):
            track.extend(K.silence(a.pause))
            cursor += a.pause
    K.write_wav(os.path.join(a.output, "rehearsal.wav"), K.normalize(track, a.peak))
    total = K.duration(track)
    lines = ["# 试讲时间卡", "", "全长 %s（含小节间停顿 %.1f 秒）%s" % (mmss(total), a.pause, "，目标 %.1f 分钟" % a.minutes if a.minutes else ""), "",
             "| 小节 | 开始 | 结束 | 字数 | 每分钟字数 |", "|---|---|---|---|---|"]
    for n, title, st, en, ch, dur in rows:
        lines.append("| %02d %s | %s | %s | %d | %d |" % (n, title, mmss(st), mmss(en), ch, round(ch / (dur / 60.0)) if dur else 0))
    if a.dry_run:
        lines += ["", "dry-run：占位提示音，时长只是占位，不代表真实配音。"]
    open(os.path.join(a.output, "cue_card.md"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    json.dump({"sections": len(secs), "total_seconds": round(total, 2), "speed": speed, "dry_run": a.dry_run},
              open(os.path.join(a.output, "info.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d 个小节 → %s/rehearsal.wav（全长 %s）+ sections/ + cue_card.md%s" % (
        len(secs), a.output, mmss(total), "  [dry-run：占位提示音，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    d = tempfile.mkdtemp()
    open(d + "/s.txt", "w", encoding="utf-8").write(SAMPLE + "## 数字\n编号 1234567 和 API 都要确认。\n")
    secs = parse_speech(d + "/s.txt")
    assert len(secs) == 4 and secs[0]["title"] == "开场" and secs[3]["title"] == "数字"
    assert len(section_notes(secs[3])) == 2
    assert fitted_speed(100, 1)[1] == 1.4 and fitted_speed(60, 1)[1] == 1.0

    class A:
        pass
    x = A()
    x.speech, x.output, x.model, x.language, x.voice, x.actor_id = d + "/s.txt", d + "/o", None, None, None, None
    x.dry_run, x.minutes, x.speed, x.pause, x.gap, x.peak = True, 1.0, None, 1.2, 0.25, -1.0
    cmd_build(x)
    assert json.load(open(d + "/o/info.json"))["sections"] == 4 and os.path.exists(d + "/o/rehearsal.wav")
    assert "试讲时间卡" in open(d + "/o/cue_card.md", encoding="utf-8").read()
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="speech_rehearsal.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("template"); t.add_argument("-o", "--output", default="speech"); t.set_defaults(fn=cmd_template)
    for name in ("check", "build"):
        c = s.add_parser(name)
        c.add_argument("speech")
        c.add_argument("--minutes", type=float, help="target length in minutes")
        if name == "build":
            c.add_argument("-o", "--output", default="rehearsal_out")
            c.add_argument("--voice", help="账号里的角色名称")
            c.add_argument("--actor-id")
            c.add_argument("--speed", type=float)
            c.add_argument("--pause", type=float, default=1.2, help="seconds of silence between sections")
            c.add_argument("--gap", type=float, default=0.25, help="seconds of silence between sentences")
            c.add_argument("--language")
            c.add_argument("--model", choices=("expressive", "standard"))
            c.add_argument("--peak", type=float, default=-1.0)
            c.add_argument("--dry-run", action="store_true", help="offline: placeholder tones, no key, no API call")
        c.set_defaults(fn=cmd_check if name == "check" else cmd_build)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
