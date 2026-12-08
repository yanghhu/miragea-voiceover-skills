#!/usr/bin/env python3
"""Voiceover length budget (口播字数计算): work out how many characters a video slot can hold, measure your own
voice's real speaking rate once, check a script against the time limits, then voice it and compare real seconds with the limit.

  python3 scripts/voice_budget.py selftest
  python3 scripts/voice_budget.py template -o DIR
  python3 scripts/voice_budget.py budget --seconds 45 [--rate 4.2] [--calibration calibration.json]
  python3 scripts/voice_budget.py calibrate -o calibration.json --voice ROLE [--speed 1.0] [--dry-run]
  python3 scripts/voice_budget.py check SCRIPT [--seconds TOTAL] [--per-shot SEC] [--calibration calibration.json] [--speed 1.0]
  python3 scripts/voice_budget.py build SCRIPT -o OUT --voice ROLE [--seconds TOTAL] [--per-shot SEC] [--speed 1.0] [--dry-run]

SCRIPT (UTF-8): one shot per paragraph (blank line between); a line `限时：8` inside a paragraph sets that shot's limit in seconds;
lines starting with # or // are comments. Limits: the shot's own `限时`, else --per-shot, else (with --seconds) the total is shared
by character count. Characters are counted as Chinese characters + digits + Latin letters (punctuation not counted).
Without a calibration file the rate is the kit's rough default (about 4.2 characters per second, reference only); calibrate
voices a fixed sample with your role and stores the measured rate. build voices each shot, writes shots/NN.wav and
budget_report.csv/.md with real seconds against the limit and the speed that would fit. Python 3.9+ stdlib only. MIT licence.
"""
import argparse, array, csv, json, os, re, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
CAL_TEXT = ["今天我们来聊一件小事，怎么把一段话说得刚刚好。",
            "先想好这段视频有多长，再决定每一句话要说多少字。",
            "说得太满，画面还没切完声音就被截断；说得太少，镜头后半段只剩安静。",
            "所以动笔之前，先量一量自己的声音一秒钟能说几个字。"]
SAMPLE = """# 示例：一段一镜，空行分隔；“限时：秒数”写这一镜的时间上限
大家好，今天用一分钟讲清楚三个存钱的小习惯。
限时：5

第一，发工资当天先转出一笔固定的钱，剩下的才是能花的钱。第二，每个月留一天专门对账，看钱花到哪里去了。
限时：9

第三，大额消费等二十四小时再决定。冲动是留不住的，但想清楚的东西不会后悔。
限时：8

先从这三条里选一条，这个月试试看。
限时：6
"""


def count_chars(text):
    return len(re.findall(r"[\u4e00-\u9fffA-Za-z0-9]", text))


def parse_script(path):
    if not os.path.exists(path):
        raise K.KitError("找不到口播稿文件：%s" % path)
    shots, cur, limit, errors = [], [], None, []
    def flush():
        nonlocal cur, limit
        if cur:
            shots.append({"text": "".join(cur), "limit": limit})
        cur, limit = [], None
    for no, raw in enumerate(open(path, encoding="utf-8-sig").read().replace("\r", "").split("\n"), 1):
        ln = raw.strip()
        if not ln:
            flush(); continue
        if ln.startswith("//") or ln.startswith("#"):
            continue
        m = re.match(r"^限时[：:]\s*([0-9]+(?:\.[0-9]+)?)\s*(?:秒)?$", ln)
        if m:
            limit = float(m.group(1))
            if limit <= 0:
                errors.append("第 %d 行 限时要大于 0" % no)
            continue
        if ln.startswith("限时"):
            errors.append("第 %d 行 限时 要写成 `限时：8`（单位秒）" % no)
            continue
        cur.append(ln)
    flush()
    if errors:
        raise K.KitError("口播稿有问题：\n  " + "\n  ".join(errors))
    if not shots:
        raise K.KitError("口播稿是空的：每镜写一段，镜与镜之间空一行")
    for n, s in enumerate(shots, 1):
        s["no"] = n
        s["chars"] = count_chars(s["text"])
        s["sents"] = K.sentences(s["text"])
    return shots


def load_rate(cal_path, speed):
    """-> (chars per second at the requested speed, source text)"""
    if cal_path:
        if not os.path.exists(cal_path):
            raise K.KitError("找不到校准文件：%s（先运行 calibrate）" % cal_path)
        c = json.load(open(cal_path, encoding="utf-8"))
        base = c["chars_per_second"] / (c.get("speed") or 1.0)
        return base * (speed or 1.0), "实测校准（%s，%s）" % (cal_path, "占位音，仅演示" if c.get("dry_run") else "角色 %s" % c.get("voice", ""))
    return K.CHARS_PER_SEC * (speed or 1.0), "默认估算 %.1f 字/秒（参考值，未校准）" % (K.CHARS_PER_SEC * (speed or 1.0))


def seconds_for(chars, nsent, rate, gap):
    return chars / rate + max(0, nsent - 1) * gap


def assign_limits(shots, total, per_shot):
    for s in shots:
        if s["limit"] is None and per_shot:
            s["limit"] = per_shot
    if total:
        free = [s for s in shots if s["limit"] is None]
        fixed = sum(s["limit"] for s in shots if s["limit"] is not None)
        if free:
            rest = max(0.0, total - fixed)
            tc = sum(s["chars"] for s in free) or 1
            for s in free:
                s["limit"] = round(rest * s["chars"] / tc, 2)
    return shots


def verdict(est, limit, tol):
    if limit is None:
        return "无限时"
    if est > limit * (1 + tol):
        return "超时"
    if est < limit * (1 - 2 * tol):
        return "偏空"
    return "合适"


def cmd_budget(a):
    rate, src = load_rate(a.calibration, a.speed)
    lo, hi = a.seconds * (1 - a.tolerance), a.seconds
    print("时长 %.1f 秒｜语速依据：%s" % (a.seconds, src))
    print("  字数上限约 %d 字（刚好说满）" % int(hi * rate))
    print("  建议区间 %d–%d 字（留出 %.0f%% 余量给呼吸和停顿）" % (int(lo * rate), int(hi * rate), a.tolerance * 100))
    print("  每多一个句子停顿，约少 %.1f 个字" % (a.gap * rate))
    return 0


def cmd_calibrate(a):
    K.require_key(a.dry_run)
    vargs = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    speed = K.check_speed(a.speed)
    outdir = os.path.dirname(os.path.abspath(a.output))
    os.makedirs(outdir, exist_ok=True)
    chars = secs = 0.0
    for t in CAL_TEXT:
        seg = K.generate(t, vargs, os.path.join(outdir, "cal_cache"), a.dry_run,
                         speed=speed, label="校准：%s" % t[:12])
        chars += count_chars(t); secs += K.duration(seg)
    rate = chars / secs
    json.dump({"chars_per_second": round(rate, 3), "speed": speed or 1.0, "voice": a.voice or a.actor_id or "", "samples": len(CAL_TEXT),
               "dry_run": a.dry_run}, open(a.output, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d 句样本，共 %d 字、%.1f 秒 → %.2f 字/秒（语速 %s）%s" % (len(CAL_TEXT), chars, secs, rate, speed or 1.0,
          "  [dry-run：占位提示音，不代表真实语速]" if a.dry_run else ""))
    print("已写入 %s；之后 check --calibration %s" % (a.output, a.output))
    return 0


def report(shots, rate, gap, tol):
    rows, flagged = [], 0
    for s in shots:
        est = seconds_for(s["chars"], len(s["sents"]), rate, gap)
        v = verdict(est, s["limit"], tol)
        flagged += v in ("超时", "偏空")
        diff = ""
        if s["limit"] is not None:
            if v == "超时":
                diff = "约需删 %d 字" % max(1, int((est - s["limit"]) * rate))
            elif v == "偏空":
                diff = "还可加约 %d 字" % max(1, int((s["limit"] - est) * rate))
        rows.append((s, est, v, diff))
    return rows, flagged


def cmd_check(a):
    shots = assign_limits(parse_script(a.script), a.seconds, a.per_shot)
    rate, src = load_rate(a.calibration, a.speed)
    rows, flagged = report(shots, rate, a.gap, a.tolerance)
    total_est = sum(r[1] for r in rows)
    print("%d 镜，共 %d 字，估算总长 %.1f 秒｜语速依据：%s" % (len(shots), sum(s["chars"] for s in shots), total_est, src))
    if a.seconds:
        print("总时限 %.1f 秒：%s" % (a.seconds, "超出约 %.1f 秒" % (total_est - a.seconds) if total_est > a.seconds else "未超出"))
    for s, est, v, diff in rows:
        print("  镜%02d  %d 字  估算 %.1f 秒  限时 %s  %s%s" % (s["no"], s["chars"], est,
              "%.1f 秒" % s["limit"] if s["limit"] is not None else "-", v, "  ← " + diff if diff else ""))
        if v == "超时":
            longest = max(s["sents"], key=len)
            print("        最长的一句（先考虑删这句）：%s" % longest[:40])
    print("检查完成：%d 镜需要调整" % flagged if flagged else "检查完成：每镜都在限时内（估算值，以 build 的实测为准）")
    return 0


def cmd_build(a):
    shots = assign_limits(parse_script(a.script), a.seconds, a.per_shot)
    K.require_key(a.dry_run)
    vargs = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    speed = K.check_speed(a.speed)
    cache = os.path.join(a.output, "cache")
    os.makedirs(os.path.join(a.output, "shots"), exist_ok=True)
    out, flagged = [], 0
    for s in shots:
        part = array.array("h")
        for i, t in enumerate(s["sents"]):
            part.extend(K.generate(t, vargs, cache, a.dry_run, model=a.model, speed=speed, language=a.language,
                                   label="镜%02d：%s" % (s["no"], t[:14])))
            if i < len(s["sents"]) - 1:
                part.extend(K.silence(a.gap))
        K.write_wav(os.path.join(a.output, "shots", "%02d.wav" % s["no"]), K.normalize(part, a.peak))
        dur = K.duration(part)
        v = verdict(dur, s["limit"], a.tolerance)
        flagged += v in ("超时", "偏空")
        fit = ""
        if s["limit"] is not None and v == "超时":
            fit = "语速约需 %.2f 倍（当前 %s）" % (dur / s["limit"] * (speed or 1.0), speed or 1.0)
        elif s["limit"] is not None and v == "偏空":
            fit = "可放慢到约 %.2f 倍" % max(0.25, dur / s["limit"] * (speed or 1.0))
        out.append((s, dur, v, fit))
    with open(os.path.join(a.output, "budget_report.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["镜号", "字数", "限时秒", "实测秒", "结论", "调整建议", "口播"])
        for s, dur, v, fit in out:
            w.writerow([s["no"], s["chars"], "" if s["limit"] is None else "%.2f" % s["limit"], "%.2f" % dur, v, fit, s["text"]])
    md = ["# 口播时长对照", "", "| 镜 | 字数 | 限时 | 实测 | 结论 | 建议 |", "|---|---|---|---|---|---|"]
    for s, dur, v, fit in out:
        md.append("| %02d | %d | %s | %.1f | %s | %s |" % (s["no"], s["chars"], "%.1f" % s["limit"] if s["limit"] is not None else "-", dur, v, fit or "-"))
    if a.dry_run:
        md += ["", "dry-run：占位提示音，实测秒只是占位，不代表真实配音。"]
    md += ["", "改稿后重新 build：没改的句子直接复用缓存。"]
    open(os.path.join(a.output, "budget_report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("%d 镜 → %s/shots/ + budget_report.csv；%s%s" % (len(shots), a.output,
          "%d 镜超时或偏空" % flagged if flagged else "每镜都在限时内",
          "  [dry-run：占位提示音，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_template(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8").write(SAMPLE)
    print("已写入 %s/script.txt：换成你自己的口播稿" % a.output)
    return 0


def cmd_selftest(a):
    d = tempfile.mkdtemp()
    open(d + "/s.txt", "w", encoding="utf-8").write(SAMPLE)
    shots = parse_script(d + "/s.txt")
    assert len(shots) == 4 and shots[0]["limit"] == 5 and shots[1]["chars"] > 30
    assert count_chars("你好，ab 12！") == 6
    assert verdict(10, 8, 0.1) == "超时" and verdict(5, 8, 0.1) == "偏空" and verdict(7.5, 8, 0.1) == "合适"
    shots = assign_limits([{"chars": 30, "limit": None}, {"chars": 10, "limit": 4}], 20, None)
    assert abs(shots[0]["limit"] - 16) < 0.01
    class A:
        pass
    x = A()
    x.output, x.voice, x.actor_id, x.speed, x.dry_run = d + "/cal.json", None, None, None, True
    cmd_calibrate(x)
    assert json.load(open(d + "/cal.json"))["chars_per_second"] > 0
    y = A()
    y.script, y.output, y.voice, y.actor_id, y.speed, y.dry_run = d + "/s.txt", d + "/o", None, None, None, True
    y.seconds, y.per_shot, y.gap, y.tolerance, y.model, y.language, y.peak = None, None, 0.3, 0.1, None, None, -1.0
    cmd_build(y)
    assert os.path.exists(d + "/o/budget_report.csv") and os.path.exists(d + "/o/shots/01.wav")
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_budget.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("template"); t.add_argument("-o", "--output", default="budget"); t.set_defaults(fn=cmd_template)
    b = s.add_parser("budget")
    b.add_argument("--seconds", type=float, required=True)
    b.add_argument("--calibration"); b.add_argument("--speed", type=float)
    b.add_argument("--gap", type=float, default=0.3); b.add_argument("--tolerance", type=float, default=0.1)
    b.set_defaults(fn=cmd_budget)
    c = s.add_parser("calibrate")
    c.add_argument("-o", "--output", default="calibration.json")
    c.add_argument("--voice"); c.add_argument("--actor-id"); c.add_argument("--speed", type=float)
    c.add_argument("--dry-run", action="store_true")
    c.set_defaults(fn=cmd_calibrate)
    for name in ("check", "build"):
        c = s.add_parser(name)
        c.add_argument("script")
        c.add_argument("--seconds", type=float, help="total time limit shared by shots without their own 限时")
        c.add_argument("--per-shot", type=float, help="default limit for every shot without 限时")
        c.add_argument("--speed", type=float)
        c.add_argument("--gap", type=float, default=0.3, help="seconds of silence between sentences")
        c.add_argument("--tolerance", type=float, default=0.1, help="allowed overrun share (default 0.1)")
        if name == "check":
            c.add_argument("--calibration")
        else:
            c.add_argument("-o", "--output", default="budget_out")
            c.add_argument("--voice"); c.add_argument("--actor-id"); c.add_argument("--language")
            c.add_argument("--model", choices=("expressive", "standard"))
            c.add_argument("--peak", type=float, default=-1.0)
            c.add_argument("--dry-run", action="store_true")
        c.set_defaults(fn=cmd_check if name == "check" else cmd_build)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
