#!/usr/bin/env python3
"""English listening test audio (英语听力材料): a question-numbered dialogue script -> one audio file per question
(number announcement, two-speaker dialogue played twice, answer pause) plus a full-test audio, transcript and answer key.

  python3 scripts/english_listening.py selftest
  python3 scripts/english_listening.py check LISTENING.txt [--repeat 2 --pause 10]
  python3 scripts/english_listening.py build LISTENING.txt -o OUT --voice-a 角色甲 --voice-b 角色乙 [--voice-n 旁白角色]
                     [--repeat 2] [--pause 10] [--number en|zh|none] [--only 1,3] [--language en] [--speed 1.0] [--dry-run]

Script file (UTF-8): `## Q1` or `## Question 1 Booking a room` starts a question. Lines `A: ...` and `B: ...` are the two
speakers (voice A and voice B). A line without a speaker label is narration (voice N). `Q: ...` is the question stem and
`Key: B` (or `Answer: B`, `答案：B`) is the answer; both are written to the answer key and are NOT read unless
--read-questions is given (stems are then read by the narrator before the dialogue). `#` lines are comments.
Outputs: OUT/items/Q01.wav ..., OUT/listening.wav, OUT/listening.srt, OUT/transcript.txt, OUT/answer_key.txt, OUT/items.csv,
cache/ (every sentence is generated once and reused).
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
HEAD_RE = re.compile(r"^\s*##\s*(?:questions?|q|题|第)?\s*([0-9]+)?\s*(?:题)?\s*[.、:：\-]?\s*(.*)$", re.I)
SPK_RE = re.compile(r"^\s*([AaBb])\s*[:：]\s*(.+)$")
Q_RE = re.compile(r"^\s*(?:Q|问题|题目)\s*[:：]\s*(.+)$", re.I)
KEY_RE = re.compile(r"^\s*(?:Key|Answer|答案)\s*[:：]\s*(.+)$", re.I)
EN_NUM = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten", "eleven", "twelve",
          "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen", "twenty"]


def parse(path):
    raw = open(path, encoding="utf-8-sig").read().replace("\r", "")
    title, items, cur = "", [], None
    for line in raw.split("\n"):
        if not line.strip():
            continue
        if line.lstrip().startswith("##"):
            m = HEAD_RE.match(line)
            cur = {"no": int(m.group(1)) if m.group(1) else len(items) + 1, "name": m.group(2).strip(),
                   "turns": [], "stem": "", "key": ""}
            items.append(cur)
            continue
        if line.lstrip().startswith("#"):
            if not title:
                title = line.lstrip("# ").strip()
            continue
        if cur is None:
            raise K.KitError("第一行内容之前要先写 ## Q1 开一道题")
        m = KEY_RE.match(line)
        if m:
            cur["key"] = m.group(1).strip()
            continue
        m = Q_RE.match(line)
        if m:
            cur["stem"] = m.group(1).strip()
            continue
        m = SPK_RE.match(line)
        if m:
            cur["turns"].append((m.group(1).upper(), m.group(2).strip()))
        else:
            cur["turns"].append(("N", line.strip()))
    items = [x for x in items if x["turns"]]
    if not items:
        raise K.KitError("没有可朗读的内容：用 ## Q1 开一道题，下面写 A: 和 B: 的对话")
    seen = set()
    for x in items:
        if x["no"] in seen:
            raise K.KitError("题号重复：%d，每道题题号要唯一" % x["no"])
        seen.add(x["no"])
    return title, items


def number_text(n, mode):
    if mode == "none":
        return ""
    if mode == "zh":
        return "第%d题。" % n
    return "Question %s." % (EN_NUM[n] if n < len(EN_NUM) else n)


def item_seconds(x, repeat, pause, speed, gap=0.6):
    one = sum(K.estimate_seconds(t) for _, t in x["turns"]) / (speed or 1.0) + gap * len(x["turns"])
    return one * repeat + pause + 1.0


def fname(x):
    return "Q%02d.wav" % x["no"]


def cmd_check(a):
    _, items = parse(a.script)
    total, warn = 0.0, 0
    for x in items:
        spk = sorted({s for s, _ in x["turns"] if s in "AB"})
        s = item_seconds(x, a.repeat, a.pause, a.speed)
        total += s
        flag = ""
        if not x["key"]:
            flag += "  缺答案 Key"
            warn += 1
        if len(spk) < 2 and any(s2 in "AB" for s2, _ in x["turns"]):
            flag += "  只有一位说话人"
        print("Q%02d  %d 句  说话人 %s  约 %.0f 秒%s" % (x["no"], len(x["turns"]), "/".join(spk) or "旁白", s, flag))
    print("共 %d 题，全卷约 %.1f 分钟（粗估），%d 题缺答案" % (len(items), total / 60, warn))
    return 0


def cmd_build(a):
    K.check_speed(a.speed)
    title, items = parse(a.script)
    only = None
    if a.only:
        try:
            only = {int(v) for v in a.only.split(",") if v.strip()}
        except ValueError:
            raise K.KitError("--only 要写成题号，例如 --only 1,3")
        if not only & {x["no"] for x in items}:
            raise K.KitError("--only 里的题号在脚本里都不存在")
    K.require_key(a.dry_run)
    if a.dry_run:
        va = vb = vn = ["--dry-run"]
    else:
        va = K.voice_args(a.voice_a or a.voice, a.actor_id_a)
        vb = K.voice_args(a.voice_b or a.voice, a.actor_id_b)
        vn = K.voice_args(a.voice_n or a.voice_a or a.voice, a.actor_id_n or a.actor_id_a)
    vmap = {"A": va, "B": vb, "N": vn}
    cache = os.path.join(a.output, "cache")
    os.makedirs(os.path.join(a.output, "items"), exist_ok=True)

    def say(text, who, x):
        seg = None
        for sent in K.sentences(text):
            w = K.generate(sent, vmap[who], cache, a.dry_run, model=a.model, speed=a.speed, language=a.language,
                           label="Q%02d %s" % (x["no"], who))
            seg = w if seg is None else seg + K.silence(0.25) + w
        return seg

    full, cues, rows, trans = K.silence(0.5), [], [], []
    if a.intro:
        full = full + say(a.intro, "N", items[0]) + K.silence(2.0)
    for x in items:
        if only and x["no"] not in only:
            continue
        item = K.silence(0.6)
        n = number_text(x["no"], a.number)
        if n:
            item = item + say(n, "N", x) + K.silence(1.0)
        if a.read_questions and x["stem"]:
            item = item + say(x["stem"], "N", x) + K.silence(2.0)
        start_dialogue = K.duration(item)
        dialogue = None
        for who, text in x["turns"]:
            w = say(text, who, x)
            dialogue = w if dialogue is None else dialogue + K.silence(a.turn_gap) + w
        for r in range(a.repeat):
            if r:
                item = item + K.silence(2.0)
                if a.again:
                    item = item + say(a.again, "N", x) + K.silence(1.0)
            item = item + dialogue
        item = item + K.silence(a.pause) + K.silence(1.0)
        K.write_wav(os.path.join(a.output, "items", fname(x)), K.normalize(item, a.peak))
        t0 = K.duration(full)
        cues.append((t0, t0 + K.duration(item), "Q%02d %s" % (x["no"], x["name"] or "")))
        full = full + item + K.silence(a.item_gap)
        rows.append((x["no"], x["name"], fname(x), round(K.duration(item), 1), x["key"]))
        trans.append("Q%d %s" % (x["no"], x["name"]) + "\n" + (("Question: " + x["stem"] + "\n") if x["stem"] else "") +
                     "\n".join("%s: %s" % ("Narrator" if w == "N" else w, t) for w, t in x["turns"]) + "\n")
    if a.outro:
        full = full + say(a.outro, "N", items[0])
    K.write_wav(os.path.join(a.output, "listening.wav"), K.normalize(full, a.peak))
    K.write_srt(os.path.join(a.output, "listening.srt"), cues)
    open(os.path.join(a.output, "transcript.txt"), "w", encoding="utf-8").write((title + "\n\n" if title else "") + "\n".join(trans))
    open(os.path.join(a.output, "answer_key.txt"), "w", encoding="utf-8").write(
        "\n".join("%d. %s" % (r[0], r[4] or "(未填写)") for r in rows) + "\n")
    with open(os.path.join(a.output, "items.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["no", "name", "file", "seconds", "key"])
        w.writerows(rows)
    print("%d 道题 → %s/（items/ 每题一个音频 / listening.wav / listening.srt / transcript.txt / answer_key.txt / items.csv）全卷约 %.1f 分钟%s" % (
        len(rows), a.output, K.duration(full) / 60, "  [dry-run：占位音频，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "l.txt")
    open(p, "w", encoding="utf-8").write("# T\n## Q1 Room\nA: Hello.\nB: Hi there.\nQ: Where are they?\nKey: B\n## Question 2\nA: Bye.\n")
    t, its = parse(p)
    assert t == "T" and [x["no"] for x in its] == [1, 2] and its[0]["key"] == "B" and its[0]["name"] == "Room", its
    assert number_text(3, "en") == "Question three."
    class A: pass
    x = A(); x.script = p; x.output = d + "/o"; x.only = x.model = x.language = None
    x.voice = x.voice_a = x.voice_b = x.voice_n = x.actor_id_a = x.actor_id_b = x.actor_id_n = None
    x.intro = x.outro = None; x.again = "Again."; x.number = "en"; x.read_questions = False
    x.speed, x.repeat, x.pause, x.turn_gap, x.item_gap, x.peak, x.dry_run = 1.0, 2, 3.0, 0.6, 2.0, -1.0, True
    cmd_build(x)
    for f in ("listening.wav", "listening.srt", "transcript.txt", "answer_key.txt", "items.csv", "items/Q01.wav", "items/Q02.wav"):
        assert os.path.exists(d + "/o/" + f), f
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="english_listening.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    for name in ("check", "build"):
        c = s.add_parser(name)
        c.add_argument("script")
        c.add_argument("--speed", type=float, default=1.0)
        c.add_argument("--repeat", type=int, default=2, help="每道题对话播放遍数（默认 2）")
        c.add_argument("--pause", type=float, default=10.0, help="每道题播完后留给答题的秒数（默认 10）")
        if name == "build":
            c.add_argument("-o", "--output", default="listening_out")
            c.add_argument("--voice", help="三个角色共用的角色名称")
            c.add_argument("--voice-a", help="说话人 A 的账号角色名称")
            c.add_argument("--voice-b", help="说话人 B 的账号角色名称")
            c.add_argument("--voice-n", help="旁白（报题号）的账号角色名称，默认同 A")
            c.add_argument("--actor-id-a"); c.add_argument("--actor-id-b"); c.add_argument("--actor-id-n")
            c.add_argument("--only", help="只重做这些题号，例如 1,3")
            c.add_argument("--number", choices=("en", "zh", "none"), default="en", help="题号报法")
            c.add_argument("--intro", help="全卷开头旁白")
            c.add_argument("--outro", help="全卷结尾旁白")
            c.add_argument("--again", default="Listen again.", help="第二遍之前的旁白，设为空字符串则不读")
            c.add_argument("--read-questions", action="store_true", help="把 Q: 题干由旁白读一遍")
            c.add_argument("--language", default="en", help="语言提示，默认 en")
            c.add_argument("--model", choices=("expressive", "standard"))
            c.add_argument("--turn-gap", type=float, default=0.6)
            c.add_argument("--item-gap", type=float, default=2.0)
            c.add_argument("--peak", type=float, default=-1.0)
            c.add_argument("--dry-run", action="store_true")
        c.set_defaults(fn={"check": cmd_check, "build": cmd_build}[name])
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
