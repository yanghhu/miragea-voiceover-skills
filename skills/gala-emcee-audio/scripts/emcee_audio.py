#!/usr/bin/env python3
"""Gala emcee audio (年会主持串词 / 报幕词配音): a host script becomes one audio file per segment (two hosts taking turns),
a cue card with timings, and optional countdown audio for lucky draws and the New Year.

Script file (UTF-8): `# 编号 | 环节名` starts a segment (编号 only letters, digits, _ or -; an id that starts with spare is a
backup segment). Following lines are the host's lines. `男：` `甲：` `A：` use host A; `女：` `乙：` `B：` use host B; a line
with no label uses host A. A line starting with // is a comment. `[停顿 1.5]` on its own line adds a pause. Nothing is rewritten or translated.

  python3 scripts/emcee_audio.py selftest
  python3 scripts/emcee_audio.py check SCRIPT.txt [--max-seconds 40] [--max-chars 40]
  python3 scripts/emcee_audio.py build SCRIPT.txt -o OUT --voice-a 男主持角色 [--voice-b 女主持角色] [--only open,lottery1]
        [--gap 0.3] [--tail 0.8] [--speed 1.0] [--dry-run]
  python3 scripts/emcee_audio.py countdown -o OUT.wav --from 10 --voice 角色 [--end-text 新年快乐！] [--dry-run]

Outputs: OUT/segments/<编号>.wav, OUT/cuecard.md, OUT/items.csv, OUT/transcript.txt, cache/.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$")
HEAD_RE = re.compile(r"^\s*#\s*([^|｜]+?)\s*[|｜]\s*(.+?)\s*$")
A_RE = re.compile(r"^\s*(?:主持人A|主持A|男主持|男|甲|A)\s*[:：]\s*(.+)$")
B_RE = re.compile(r"^\s*(?:主持人B|主持B|女主持|女|乙|B)\s*[:：]\s*(.+)$")
PAUSE_RE = re.compile(r"^\s*\[\s*停顿\s*([0-9.]+)\s*\]\s*$")
CLICHES = ["让我们用热烈的掌声", "岁月如歌", "流年似水"]
D = "零一二三四五六七八九"
NUM = {10: "十"}


def parse(path):
    segs, cur, seen, errors = [], None, {}, []
    for no, raw in enumerate(open(path, encoding="utf-8-sig").read().replace("\r", "").split("\n"), 1):
        ln = raw.strip()
        if not ln or ln.startswith("//"):
            continue
        if ln.startswith("#"):
            m = HEAD_RE.match(ln)
            if not m or not ID_RE.match(m.group(1)):
                errors.append("第 %d 行标题应写成 # 编号 | 环节名（编号只用字母、数字、下划线、短横线）" % no)
                cur = None
                continue
            if m.group(1) in seen:
                errors.append("第 %d 行编号 %s 与第 %d 行重复" % (no, m.group(1), seen[m.group(1)]))
                cur = None
                continue
            seen[m.group(1)] = no
            cur = {"id": m.group(1), "name": m.group(2), "items": [], "spare": m.group(1).lower().startswith("spare")}
            segs.append(cur)
            continue
        if cur is None:
            errors.append("第 %d 行在环节标题之前：先写 # 编号 | 环节名" % no)
            continue
        m = PAUSE_RE.match(ln)
        if m:
            cur["items"].append(("pause", float(m.group(1))))
            continue
        m = B_RE.match(ln)
        if m:
            cur["items"].append(("B", m.group(1).strip()))
            continue
        m = A_RE.match(ln)
        cur["items"].append(("A", (m.group(1) if m else ln).strip()))
    if errors:
        raise K.KitError("；".join(errors[:5]))
    segs = [s for s in segs if any(k in "AB" for k, _ in s["items"])]
    if not segs:
        raise K.KitError("没有可配音的内容：用 # 编号 | 环节名 开一个环节，下面每行写一句主持词")
    return segs


def speak(text):
    """Year numbers are read digit by digit (2026年 -> 二零二六年); everything else is left to the voice."""
    return re.sub(r"(?<!\d)(\d{4})(?=\s*年)", lambda m: "".join(D[int(c)] for c in m.group(1)), text)


def seg_seconds(s, gap, speed):
    t = 0.0
    for k, v in s["items"]:
        t += (K.estimate_seconds(speak(v)) / (speed or 1.0) + gap) if k in "AB" else v
    return t


def cmd_check(a):
    segs = parse(a.script)
    main_t = spare_t = 0.0
    warns, has_open, has_close = [], False, False
    for s in segs:
        sec = seg_seconds(s, a.gap, a.speed)
        chars = sum(len(v) for k, v in s["items"] if k in "AB")
        if s["spare"]:
            spare_t += sec
        else:
            main_t += sec
        print("%-12s %-10s %3d 字  约 %4.0f 秒  %s" % (s["id"], s["name"][:8], chars, sec, "备用" if s["spare"] else ""))
        if sec > a.max_seconds and not s["spare"]:
            warns.append("%s 约 %.0f 秒，超过 %.0f 秒：串场太长，观众等着看节目，建议删减或拆开" % (s["id"], sec, a.max_seconds))
        for k, v in s["items"]:
            if k in "AB":
                if len(v) > a.max_chars:
                    warns.append("%s 有一句 %d 字，超过 %d 字：口播换气困难，建议拆成短句：%s……" % (s["id"], len(v), a.max_chars, v[:12]))
                for c in CLICHES:
                    if c in v:
                        warns.append("%s 用了套话“%s”：换成与你们公司今年相关的具体内容更有现场感" % (s["id"], c))
        if re.search(r"开场|欢迎|open", s["id"] + s["name"], re.I):
            has_open = True
        if re.search(r"结束|闭幕|谢幕|致谢|close|end", s["id"] + s["name"], re.I):
            has_close = True
    n_main = sum(1 for s in segs if not s["spare"])
    print("共 %d 个环节（备用 %d 段），串词合计约 %.1f 分钟；按 1.2 倍留机动余量约 %.1f 分钟（粗估，颁奖、合影、上下台等流程时间另算）" % (
        len(segs), len(segs) - n_main, main_t / 60, main_t * 1.2 / 60))
    if not has_open:
        warns.append("没有找到开场环节（编号或名称里带“开场”或“欢迎”）")
    if not has_close:
        warns.append("没有找到结束环节（编号或名称里带“结束”“闭幕”或“致谢”）")
    for w in warns:
        print("提醒：" + w)
    print("串词检查：%s" % ("无提醒" if not warns else "%d 条提醒（只是建议，不影响 build）" % len(warns)))
    return 0


def vmap_for(a):
    if a.dry_run:
        return ["--dry-run"], ["--dry-run"]
    va = K.voice_args(a.voice_a or a.voice, a.actor_id_a)
    need_b = True
    vb = K.voice_args(a.voice_b or a.voice_a or a.voice, a.actor_id_b or a.actor_id_a)
    return va, vb


def cmd_build(a):
    K.check_speed(a.speed)
    segs = parse(a.script)
    if a.only:
        want = {x.strip() for x in a.only.split(",") if x.strip()}
        miss = want - {s["id"] for s in segs}
        if miss:
            raise K.KitError("--only 里的编号不存在：%s" % "、".join(sorted(miss)))
        segs = [s for s in segs if s["id"] in want]
    K.require_key(a.dry_run)
    va, vb = vmap_for(a)
    vm = {"A": va, "B": vb}
    cache = os.path.join(a.output, "cache")
    os.makedirs(os.path.join(a.output, "segments"), exist_ok=True)
    rows, card, trans = [], ["# 主持手卡\n", "| 编号 | 环节 | 时长(秒) | 主持词 |", "|---|---|---|---|"], []
    for s in segs:
        w = K.silence(0.0)
        lines = []
        for k, v in s["items"]:
            if k == "pause":
                w = w + K.silence(v)
                continue
            sp = speak(v)
            part = K.silence(0.0)
            for sent in K.sentences(sp):
                piece = K.generate(sent, vm[k], cache, a.dry_run, model=a.model, speed=a.speed, language=a.language,
                                   label="%s %s" % (s["id"], "主持A" if k == "A" else "主持B"))
                part = piece if not len(part) else part + K.silence(0.2) + piece
            w = w + part + K.silence(a.gap)
            lines.append(("男" if k == "A" else "女") + "：" + v)
        w = K.normalize(w, a.peak) + K.silence(a.tail)
        fn = s["id"] + ".wav"
        K.write_wav(os.path.join(a.output, "segments", fn), w)
        sec = round(K.duration(w), 1)
        rows.append((s["id"], s["name"], "备用" if s["spare"] else "正式", fn, sec))
        card.append("| %s | %s%s | %.1f | %s |" % (s["id"], s["name"], "（备用）" if s["spare"] else "", sec, " ".join(lines).replace("|", "/")))
        trans.append("== %s %s\n%s\n" % (s["id"], s["name"], "\n".join(lines)))
    main_total = sum(r[4] for r in rows if r[2] == "正式")
    card.append("\n正式环节串词合计约 %.1f 分钟；按 1.2 倍留余量约 %.1f 分钟。颁奖、合影、上下台时间另算。" % (main_total / 60, main_total * 1.2 / 60))
    open(os.path.join(a.output, "cuecard.md"), "w", encoding="utf-8").write("\n".join(card) + "\n")
    open(os.path.join(a.output, "transcript.txt"), "w", encoding="utf-8").write("\n".join(trans))
    with open(os.path.join(a.output, "items.csv"), "w", encoding="utf-8", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["id", "name", "kind", "file", "seconds"])
        wr.writerows(rows)
    print("%d 个环节 → %s/segments/（每个环节一个 WAV）+ cuecard.md + items.csv + transcript.txt%s" % (
        len(rows), a.output, "  [dry-run：占位音频，未调用接口]" if a.dry_run else ""))
    return 0


def cn_small(n):
    return "十" if n == 10 else (D[n] if n < 10 else "十" + (D[n - 10] if n > 10 else ""))


def cmd_countdown(a):
    K.check_speed(a.speed)
    if not 1 <= a.start <= 60:
        raise K.KitError("--from 只支持 1–60")
    K.require_key(a.dry_run)
    vargs = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    cache = os.path.join(os.path.dirname(os.path.abspath(a.output)), "cache")
    out = K.silence(0.0)
    for n in range(a.start, 0, -1):
        w = K.generate(cn_small(n) if n <= 20 else str(n), vargs, cache, a.dry_run, model=a.model, speed=a.speed, language=a.language, label="倒计时 %d" % n)
        slot = K.silence(a.interval)
        take = w[: len(slot)]
        out = out + take + slot[len(take):]
    if a.end_text:
        out = out + K.generate(a.end_text, vargs, cache, a.dry_run, model=a.model, speed=a.speed, language=a.language, label="结束语")
    K.write_wav(a.output, K.normalize(out, a.peak))
    print("倒计时 %d 到 1，每个数占 %.1f 秒%s → %s（%.1f 秒）%s" % (a.start, a.interval, "，结尾：" + a.end_text if a.end_text else "", a.output, K.duration(out), "  [dry-run：占位音频，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    assert speak("2026年会") == "二零二六年会" and speak("共12位") == "共12位"
    assert cn_small(10) == "十" and cn_small(9) == "九" and cn_small(15) == "十五"
    d = tempfile.mkdtemp()
    p = os.path.join(d, "s.txt")
    open(p, "w", encoding="utf-8").write("# open | 开场\n男：各位晚上好。\n女：欢迎来到2026年年会。\n[停顿 1]\n# spare_1 | 备用\n没有标签的行。\n")
    ss = parse(p)
    assert [s["id"] for s in ss] == ["open", "spare_1"] and ss[1]["spare"] and [k for k, _ in ss[0]["items"]] == ["A", "B", "pause"]
    class A: pass
    x = A(); x.script = p; x.output = d + "/o"; x.only = x.model = x.language = x.voice = x.voice_a = x.voice_b = x.actor_id_a = x.actor_id_b = None
    x.speed, x.gap, x.tail, x.peak, x.dry_run = 1.0, 0.3, 0.8, -1.0, True
    cmd_build(x)
    for f in ("segments/open.wav", "segments/spare_1.wav", "cuecard.md", "items.csv", "transcript.txt"):
        assert os.path.exists(d + "/o/" + f), f
    y = A(); y.output = d + "/c.wav"; y.start = 3; y.end_text = "新年快乐！"; y.voice = y.actor_id = y.model = y.language = None
    y.speed, y.interval, y.peak, y.dry_run = 1.0, 1.0, -1.0, True
    cmd_countdown(y)
    assert K.duration(K.read_wav_file(d + "/c.wav")) >= 3.0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="emcee_audio.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    for name in ("check", "build"):
        c = s.add_parser(name)
        c.add_argument("script")
        c.add_argument("--speed", type=float, default=1.0)
        c.add_argument("--gap", type=float, default=0.3, help="句与句之间停顿秒数")
        if name == "check":
            c.add_argument("--max-seconds", type=float, default=40.0, help="单个正式环节的时长提醒线，默认 40 秒，可调整")
            c.add_argument("--max-chars", type=int, default=40, help="单句字数提醒线，默认 40，可调整")
        else:
            c.add_argument("-o", "--output", default="emcee_out")
            c.add_argument("--voice", help="两位主持共用的角色名称")
            c.add_argument("--voice-a", help="主持A（男/甲/A）的账号角色名称")
            c.add_argument("--voice-b", help="主持B（女/乙/B）的账号角色名称，默认同主持A")
            c.add_argument("--actor-id-a"); c.add_argument("--actor-id-b")
            c.add_argument("--only", help="只重做这些编号，逗号分隔")
            c.add_argument("--tail", type=float, default=0.8, help="每个环节结尾留白秒数")
            c.add_argument("--language"); c.add_argument("--model", choices=("expressive", "standard"))
            c.add_argument("--peak", type=float, default=-1.0)
            c.add_argument("--dry-run", action="store_true")
        c.set_defaults(fn={"check": cmd_check, "build": cmd_build}[name])
    c = s.add_parser("countdown")
    c.add_argument("-o", "--output", default="countdown.wav")
    c.add_argument("--from", dest="start", type=int, default=10)
    c.add_argument("--interval", type=float, default=1.0, help="每个数占的秒数")
    c.add_argument("--end-text", help="倒数结束后的一句话，例如 新年快乐！")
    c.add_argument("--voice"); c.add_argument("--actor-id")
    c.add_argument("--speed", type=float, default=1.0); c.add_argument("--language"); c.add_argument("--model", choices=("expressive", "standard"))
    c.add_argument("--peak", type=float, default=-1.0); c.add_argument("--dry-run", action="store_true")
    c.set_defaults(fn=cmd_countdown)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
