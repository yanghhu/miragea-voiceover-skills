#!/usr/bin/env python3
"""IVR prompts (电话语音提示 / IVR语音导航 / 热线话术音频): a prompt script becomes one telephone-ready WAV per prompt.

Script file (UTF-8), one prompt per line:   提示编号 | 要播报的话术      (# starts a comment line)
Before voicing, the wording is checked (long prompts, too many menu keys, keys out of order, no way to a human agent)
and written out for speech: "按1" -> "按一", hotline and phone numbers digit by digit (1 -> 幺), clock times and ranges.
Each prompt becomes OUT/prompts/<提示编号>.wav at the telephone sample rate you choose (default 8000 Hz, mono, 16-bit),
plus OUT/manifest.csv and OUT/spoken_text.txt. Nothing is translated or rewritten.

  python3 scripts/ivr_prompts.py selftest
  python3 scripts/ivr_prompts.py check SCRIPT.txt [--max-seconds 20] [--max-options 5]
  python3 scripts/ivr_prompts.py preview SCRIPT.txt
  python3 scripts/ivr_prompts.py build SCRIPT.txt -o OUT --voice 角色名称 [--rate 8000] [--only welcome,main_menu]
        [--ai-notice] [--tail 0.6] [--speed 1.0] [--dry-run]

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
D = "零一二三四五六七八九"
ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,47}$")
KEY_RE = re.compile(r"按\s*([0-9*#＊＃])")
HUMAN_RE = re.compile(r"人工|坐席|客服专员|话务员")
AI_NOTICE = "本服务由智能语音提供。"


def cn_int(n):
    n = int(n)
    if n == 0:
        return "零"
    out, zero = "", False
    for i, ch in enumerate(str(n).zfill(4)[-4:]):
        d = int(ch)
        if d == 0:
            zero = True
            continue
        if zero and out:
            out += "零"
        zero = False
        out += D[d] + ["千", "百", "十", ""][i]
    if n >= 10000:
        hi = cn_int(n // 10000)
        lo = n % 10000
        return hi + "万" + ("" if lo == 0 else ("零" if lo < 1000 else "") + cn_int(lo))
    return out[1:] if out.startswith("一十") else out


def phone_digits(s):
    return "".join("幺" if c == "1" else D[int(c)] for c in s if c.isdigit())


def parse(path):
    prompts, seen, errors = [], {}, []
    for no, raw in enumerate(open(path, encoding="utf-8-sig").read().replace("\r", "").split("\n"), 1):
        ln = raw.strip()
        if not ln or ln.startswith("#"):
            continue
        if "|" not in ln:
            errors.append("第 %d 行没有竖线分隔（应写成 编号 | 话术）：%s" % (no, ln[:30]))
            continue
        pid, text = [x.strip() for x in ln.split("|", 1)]
        if not ID_RE.match(pid):
            errors.append("第 %d 行编号 %r 不合法（只用字母、数字、下划线、短横线，≤48 位）" % (no, pid))
            continue
        if pid in seen:
            errors.append("第 %d 行编号 %s 与第 %d 行重复" % (no, pid, seen[pid]))
            continue
        if not text:
            errors.append("第 %d 行 %s 没有话术内容" % (no, pid))
            continue
        seen[pid] = no
        prompts.append({"id": pid, "text": text, "line": no})
    if errors:
        raise K.KitError("；".join(errors[:5]) + ("（共 %d 处）" % len(errors) if len(errors) > 5 else ""))
    if not prompts:
        raise K.KitError("脚本里没有提示：每行写成 编号 | 话术")
    return prompts


def normalize(text, st=None):
    st = st if st is not None else {}
    def hit(k):
        st[k] = st.get(k, 0) + 1
    t = text
    def key(m):
        hit("按键")
        k = m.group(1)
        return "按" + {"*": "星号键", "＊": "星号键", "#": "井号键", "＃": "井号键"}.get(k, D[int(k)] if k.isdigit() else k)
    t = KEY_RE.sub(key, t)
    def rng(m):
        hit("时间")
        return cn_int(m.group(1)) + "点" + ("" if m.group(2) == "00" else cn_int(m.group(2)) + "分") + "到" + cn_int(m.group(3)) + "点" + ("" if m.group(4) == "00" else cn_int(m.group(4)) + "分")
    t = re.sub(r"(?<!\d)(\d{1,2}):(\d{2})\s*[-~～至到—–]\s*(\d{1,2}):(\d{2})(?!\d)", rng, t)
    def clock(m):
        hit("时间")
        return cn_int(m.group(1)) + "点" + ("整" if m.group(2) == "00" else ("零" if m.group(2)[0] == "0" else "") + cn_int(m.group(2)) + "分")
    t = re.sub(r"(?<!\d)(\d{1,2}):(\d{2})(?!\d)", clock, t)
    def ph(m):
        hit("号码")
        return phone_digits(m.group(0))
    t = re.sub(r"(?<![\d-])(?:\d{3,4}-\d{3,4}-\d{3,4}|\d{3,4}-\d{7,8}|\d{3}-\d{4,5}|1[3-9]\d{9}|\d{5,12})(?![\d-])", ph, t)
    t = re.sub(r"7\s*[×xX*]\s*24", lambda m: (hit("其他") or "七乘二十四"), t)
    t = re.sub(r"(\d+(?:\.\d+)?)\s*%", lambda m: (hit("百分比") or "百分之" + (cn_int(m.group(1).split(".")[0]) + ("点" + "".join(D[int(c)] for c in m.group(1).split(".")[1]) if "." in m.group(1) else ""))), t)
    t = re.sub(r"(?<![\d.])(\d{1,4})\s*[~～]\s*(\d{1,4})(?![\d.])", lambda m: (hit("范围") or cn_int(m.group(1)) + "到" + cn_int(m.group(2))), t)
    t = re.sub(r"(?<![\d.])\d{1,8}(?![\d.])", lambda m: (hit("整数") or cn_int(m.group(0))), t)
    return t


def est(text, speed=1.0):
    sents = K.sentences(text)
    return sum(K.estimate_seconds(s) / (speed or 1.0) + 0.25 for s in sents)


def lint(prompts, max_seconds, max_options, speed=1.0):
    warns = []
    any_human = False
    for p in prompts:
        sec = est(normalize(p["text"]), speed)
        if sec > max_seconds:
            warns.append("%s 约 %.0f 秒，超过 %.0f 秒：来电者容易走神，建议拆成两条或删去次要信息" % (p["id"], sec, max_seconds))
        keys = [k for k in KEY_RE.findall(p["text"])]
        if keys:
            if len(keys) > max_options:
                warns.append("%s 一次报了 %d 个按键，超过 %d 个：来电者记不住，建议分层或合并选项" % (p["id"], len(keys), max_options))
            if len(set(keys)) != len(keys):
                warns.append("%s 按键重复：%s" % (p["id"], "".join(keys)))
            nums = [k for k in keys if k.isdigit()]
            if nums != sorted(nums, key=int) and len(nums) > 1 and nums[-1] != "0":
                warns.append("%s 按键顺序不是由小到大：%s（转人工的 0 放最后除外）" % (p["id"], "".join(keys)))
            if not re.search(r"(请|可)?按\s*[0-9*#＊＃]\s*[，。,.]?$|[，。,]", p["text"]):
                pass
        if HUMAN_RE.search(p["text"]):
            any_human = True
        if re.search(r"请按\s*[0-9*#]\s*[^，。,.；;！!？?\s]{2,}", p["text"]):
            warns.append("%s 写成了“按键在前、功能在后”：先说功能再说按键，来电者才知道该不该按" % p["id"])
    if any(KEY_RE.search(p["text"]) for p in prompts) and not any_human:
        warns.append("整份脚本没有出现“转人工”选项：菜单里应给来电者一条能找到人工服务的路")
    return warns


def cmd_check(a):
    prompts = parse(a.script)
    total = 0.0
    for p in prompts:
        sp = normalize(p["text"])
        sec = est(sp, a.speed)
        total += sec
        print("%-14s %3d 字  约 %4.1f 秒  %s" % (p["id"], len(p["text"]), sec, "含按键 %s" % "".join(KEY_RE.findall(p["text"])) if KEY_RE.search(p["text"]) else ""))
    print("共 %d 条提示，合计约 %.0f 秒（粗估，以 build 实际结果为准）" % (len(prompts), total))
    w = lint(prompts, a.max_seconds, a.max_options, a.speed)
    for x in w:
        print("提醒：" + x)
    print("话术检查：%s" % ("无提醒" if not w else "%d 条提醒（只是建议，不影响 build）" % len(w)))
    return 0


def cmd_preview(a):
    prompts = parse(a.script)
    st = {}
    for p in prompts:
        print("== %s\n%s\n" % (p["id"], normalize(p["text"], st)))
    print("读法改动：" + ("、".join("%s %d 处" % kv for kv in st.items()) if st else "无"))
    return 0


def resample(s, src, dst):
    if src == dst:
        return s
    import array
    ratio = src / float(dst)
    w = max(1, int(round(ratio)))
    if w > 1:  # crude low-pass (moving average) against aliasing before downsampling
        acc, sm = 0, array.array("h", bytes(2 * len(s)))
        for i, v in enumerate(s):
            acc += v
            if i >= w:
                acc -= s[i - w]
            sm[i] = int(acc / min(w, i + 1))
        s = sm
    m = int(len(s) / ratio)
    out, last = array.array("h", bytes(2 * m)), len(s) - 1
    for i in range(m):
        x = i * ratio
        j = int(x)
        k = j + 1 if j < last else last
        out[i] = int(s[j] + (s[k] - s[j]) * (x - j))
    return out


def trim(s, rate, thr=300):
    lo = next((i for i, v in enumerate(s) if abs(v) > thr), 0)
    hi = next((i for i in range(len(s) - 1, -1, -1) if abs(s[i]) > thr), len(s) - 1)
    pad = int(0.05 * rate)
    return s[max(0, lo - pad): hi + 1 + pad]


def cmd_build(a):
    K.check_speed(a.speed)
    if a.rate not in (8000, 16000, 24000):
        raise K.KitError("--rate 只支持 8000、16000、24000（电话线路通常用 8000）")
    prompts = parse(a.script)
    if a.ai_notice and not any(p["id"] == "ai_notice" for p in prompts):
        prompts.append({"id": "ai_notice", "text": AI_NOTICE, "line": 0})
    if a.only:
        want = {x.strip() for x in a.only.split(",") if x.strip()}
        miss = want - {p["id"] for p in prompts}
        if miss:
            raise K.KitError("--only 里的编号不存在：%s" % "、".join(sorted(miss)))
        prompts = [p for p in prompts if p["id"] in want]
    K.require_key(a.dry_run)
    vargs = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    cache = os.path.join(a.output, "cache")
    os.makedirs(os.path.join(a.output, "prompts"), exist_ok=True)
    st, rows, spoken_all = {}, [], []
    for p in prompts:
        spoken = normalize(p["text"], st)
        w = K.silence(0.0)
        for sent in K.sentences(spoken):
            w = w + K.generate(sent, vargs, cache, a.dry_run, model=a.model, speed=a.speed, language=a.language,
                               label="%s  %s" % (p["id"], sent[:16])) + K.silence(0.25)
        w = resample(K.normalize(w, a.peak), K.RATE, a.rate)
        w = trim(w, a.rate)
        w = w + K.silence(a.tail, a.rate)
        fn = p["id"] + ".wav"
        K.write_wav(os.path.join(a.output, "prompts", fn), w, a.rate)
        rows.append((p["id"], fn, round(K.duration(w, a.rate), 1), spoken))
        spoken_all.append("== %s\n%s\n" % (p["id"], spoken))
    with open(os.path.join(a.output, "manifest.csv"), "w", encoding="utf-8", newline="") as f:
        wr = csv.writer(f)
        wr.writerow(["id", "file", "seconds", "spoken_text"])
        wr.writerows(rows)
    open(os.path.join(a.output, "spoken_text.txt"), "w", encoding="utf-8").write("\n".join(spoken_all))
    print("%d 条提示 → %s/prompts/（每条一个 %d Hz 单声道 WAV）+ manifest.csv + spoken_text.txt，读法改动 %d 处%s" % (
        len(rows), a.output, a.rate, sum(st.values()), "  [dry-run：占位音频，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    n = normalize
    assert n("查询订单请按1，转人工请按0") == "查询订单请按一，转人工请按零", n("查询订单请按1，转人工请按0")
    assert n("返回上一级请按#") == "返回上一级请按井号键"
    assert n("热线400-800-1234") == "热线四零零八零零幺二三四", n("热线400-800-1234")
    assert n("工作时间9:00-18:00") == "工作时间九点到十八点", n("工作时间9:00-18:00")
    assert n("周一至周五8:30开始") == "周一至周五八点三十分开始", n("周一至周五8:30开始")
    assert n("共12位") == "共十二位" and n("等待约3~5分钟") == "等待约三到五分钟", n("等待约3~5分钟")
    ps = [{"id": "a", "text": "查询请按1，退款请按2，转人工请按0。"}]
    assert lint(ps, 20, 5) == [], lint(ps, 20, 5)
    assert lint([{"id": "b", "text": "查询请按1，办理请按2，投诉请按3，咨询请按4，其他请按5，更多请按6。"}], 20, 5)
    assert lint([{"id": "c", "text": "请按1查询订单。"}], 20, 5)
    assert resample(K.silence(1, 24000), 24000, 8000).__len__() == 8000
    d = tempfile.mkdtemp()
    p = os.path.join(d, "s.txt")
    open(p, "w", encoding="utf-8").write("# demo\nwelcome | 您好，欢迎致电。\nmenu | 查询订单请按1，转人工请按0。\n")
    class A: pass
    x = A(); x.script = p; x.output = d + "/o"; x.only = x.model = x.language = x.voice = x.actor_id = None
    x.speed, x.rate, x.peak, x.tail, x.ai_notice, x.dry_run = 1.0, 8000, -3.0, 0.5, True, True
    cmd_build(x)
    import wave
    for f in ("welcome", "menu", "ai_notice"):
        with wave.open(d + "/o/prompts/%s.wav" % f) as w:
            assert w.getframerate() == 8000 and w.getnchannels() == 1 and w.getsampwidth() == 2
    assert os.path.exists(d + "/o/manifest.csv")
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="ivr_prompts.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    for name in ("check", "preview", "build"):
        c = s.add_parser(name)
        c.add_argument("script")
        c.add_argument("--speed", type=float, default=1.0)
        if name == "check":
            c.add_argument("--max-seconds", type=float, default=20.0, help="单条提示的时长提醒线，默认 20 秒，可按需要调整")
            c.add_argument("--max-options", type=int, default=5, help="一条菜单提示里按键数量的提醒线，默认 5")
        if name == "build":
            c.add_argument("-o", "--output", default="ivr_out")
            c.add_argument("--voice", help="账号里的角色名称")
            c.add_argument("--actor-id")
            c.add_argument("--rate", type=int, default=8000, help="输出采样率：8000（电话）/16000/24000")
            c.add_argument("--only", help="只重做这些编号，逗号分隔")
            c.add_argument("--ai-notice", action="store_true", help="额外输出 ai_notice.wav：“本服务由智能语音提供。”")
            c.add_argument("--tail", type=float, default=0.6, help="每条结尾留白秒数")
            c.add_argument("--language"); c.add_argument("--model", choices=("expressive", "standard"))
            c.add_argument("--peak", type=float, default=-3.0)
            c.add_argument("--dry-run", action="store_true")
        c.set_defaults(fn={"check": cmd_check, "preview": cmd_preview, "build": cmd_build}[name])
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
