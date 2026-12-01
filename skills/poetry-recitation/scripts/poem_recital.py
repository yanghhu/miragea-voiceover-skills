#!/usr/bin/env python3
"""Poetry recitation audio (诗歌朗诵 / 配乐朗诵): a poem script -> one audio per poem (title announcement, line and
stanza pauses, lead voice + chorus voice) plus a full recital audio, subtitles, lyrics-style LRC and transcript.
Optional music bed: your own WAV, looped, faded and ducked under the voice (no music is generated).

  python3 scripts/poem_recital.py selftest
  python3 scripts/poem_recital.py check POEMS.txt [--line-gap 0.8 --stanza-gap 2.0]
  python3 scripts/poem_recital.py build POEMS.txt -o OUT --voice-lead 领诵角色 [--voice-chorus 齐诵角色]
        [--line-gap 0.8] [--stanza-gap 2.0] [--no-title] [--bgm music.wav] [--only 1,3] [--speed 0.9] [--dry-run]
  python3 scripts/poem_recital.py demo-bgm OUT.wav [--seconds 20]
  python3 scripts/poem_recital.py mix VOICE.wav --bgm music.wav -o MIX.wav [--duck 10]

Script file (UTF-8): a line `# 静夜思 | 李白` starts a poem (title, optional author after `|`). Each following line is one
poem line. `领：` or `领诵：` marks the lead voice, `合：` `齐：` or `合诵：` the chorus voice; a line with no label uses the
lead voice. A blank line ends a stanza (longer pause). `[停顿 1.5]` on its own line adds a pause of that many seconds.
Outputs: OUT/poems/01_<title>.wav, OUT/recital.wav, OUT/recital.srt, OUT/recital.lrc, OUT/transcript.txt, OUT/items.csv, cache/.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, array, csv, math, os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
RATE = K.RATE
HEAD_RE = re.compile(r"^\s*#\s*(.+?)\s*(?:[|｜]\s*(.*))?$")
LEAD_RE = re.compile(r"^\s*(?:领诵|领)\s*[:：]\s*(.+)$")
CHOR_RE = re.compile(r"^\s*(?:合诵|齐诵|合|齐)\s*[:：]\s*(.+)$")
PAUSE_RE = re.compile(r"^\s*\[\s*停顿\s*([0-9.]+)\s*\]\s*$")


def parse(path):
    raw = open(path, encoding="utf-8-sig").read().replace("\r", "")
    poems, cur = [], None
    for line in raw.split("\n"):
        if line.lstrip().startswith("#"):
            m = HEAD_RE.match(line)
            cur = {"no": len(poems) + 1, "title": m.group(1).strip(), "author": (m.group(2) or "").strip(), "items": []}
            poems.append(cur)
            continue
        if cur is None:
            if line.strip():
                raise K.KitError("第一行内容之前要先写 # 标题 | 作者")
            continue
        if not line.strip():
            if cur["items"] and cur["items"][-1][0] != "stanza":
                cur["items"].append(("stanza", 0))
            continue
        m = PAUSE_RE.match(line)
        if m:
            cur["items"].append(("pause", float(m.group(1))))
            continue
        m = CHOR_RE.match(line)
        if m:
            cur["items"].append(("C", m.group(1).strip()))
            continue
        m = LEAD_RE.match(line)
        cur["items"].append(("L", (m.group(1) if m else line).strip()))
    for p in poems:
        while p["items"] and p["items"][-1][0] == "stanza":
            p["items"].pop()
    poems = [p for p in poems if any(k in "LC" for k, _ in p["items"])]
    if not poems:
        raise K.KitError("没有可朗诵的内容：用 # 标题 | 作者 开一首诗，下面一行写一句诗")
    for i, p in enumerate(poems, 1):
        p["no"] = i
    return poems


def safe(name):
    s = re.sub(r"[\\/:*?\"<>|\s]+", "_", name).strip("_")
    return s[:24] or "poem"


def fname(p):
    return "%02d_%s.wav" % (p["no"], safe(p["title"]))


def poem_seconds(p, line_gap, stanza_gap, speed, title=True):
    t = K.estimate_seconds(p["title"] + p["author"]) + 1.5 if title else 0.0
    for k, v in p["items"]:
        if k in "LC":
            t += K.estimate_seconds(v) / (speed or 1.0) + line_gap
        elif k == "stanza":
            t += stanza_gap
        else:
            t += v
    return t


def cmd_check(a):
    poems = parse(a.script)
    total = 0.0
    for p in poems:
        lines = [v for k, v in p["items"] if k in "LC"]
        chorus = sum(1 for k, _ in p["items"] if k == "C")
        stanzas = 1 + sum(1 for k, _ in p["items"] if k == "stanza")
        s = poem_seconds(p, a.line_gap, a.stanza_gap, a.speed)
        total += s
        print("%02d  《%s》%s  %d 行  %d 节  合诵 %d 行  约 %.0f 秒" % (p["no"], p["title"], ("  " + p["author"]) if p["author"] else "", len(lines), stanzas, chorus, s))
    print("共 %d 首，全场约 %.1f 分钟（粗估，以 build 实际结果为准）" % (len(poems), total / 60))
    return 0


# ---- music bed (user's own file; nothing is generated except the offline demo pad)

def envelope_gain(voice, duck_db, threshold_db=-40.0, attack=0.08, release=0.35, win=0.02):
    n = max(1, int(win * RATE))
    thr = 32767 * 10 ** (threshold_db / 20.0)
    low = 10 ** (-duck_db / 20.0)
    target = []
    for i in range(0, len(voice), n):
        seg = voice[i:i + n]
        rms = math.sqrt(sum(v * v for v in seg) / len(seg)) if seg else 0
        target.append(low if rms > thr else 1.0)
    ahead = max(1, int(attack / win))
    tgt = [min(target[i:i + ahead + 1]) for i in range(len(target))]
    out, g = [], 1.0
    ra, rr = win / attack, win / release
    for t in tgt:
        g += (t - g) * (ra if t < g else rr)
        out.append(g)
    return out, n


def mix(voice, music, duck_db=10.0, bgm_db=-14.0, fade_in=1.0, fade_out=2.0):
    L = len(voice)
    if not len(music):
        raise K.KitError("背景音乐文件是空的。")
    music = K.normalize(music, -1.0)
    gains, n = envelope_gain(voice, duck_db)
    base = 10 ** (bgm_db / 20.0)
    fi, fo = max(1, int(fade_in * RATE)), max(1, int(fade_out * RATE))
    out = array.array("h", bytes(2 * L))
    for i in range(L):
        g = base * gains[min(i // n, len(gains) - 1)]
        if i < fi:
            g *= i / fi
        if i > L - fo:
            g *= max(0.0, (L - i) / fo)
        v = voice[i] + music[i % len(music)] * g
        out[i] = 32767 if v > 32767 else (-32768 if v < -32768 else int(v))
    return K.normalize(out, -1.0)


def demo_bed(seconds):
    chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66), (164.81, 196.0, 246.94)]
    bar = 4.0
    out = array.array("h")
    k = 0
    while len(out) < seconds * RATE:
        c = chords[k % len(chords)]
        n = int(bar * RATE)
        seg = array.array("h", bytes(2 * n))
        for i in range(n):
            x = i / RATE
            env = min(1.0, x / 0.8, (bar - x) / 0.8)
            seg[i] = int(32767 * 0.3 * env * sum(math.sin(2 * math.pi * f * x) for f in c) / 3)
        out += seg
        k += 1
    return out[: int(seconds * RATE)]


def cmd_build(a):
    K.check_speed(a.speed)
    poems = parse(a.script)
    only = None
    if a.only:
        try:
            only = {int(v) for v in a.only.split(",") if v.strip()}
        except ValueError:
            raise K.KitError("--only 要写成序号，例如 --only 1,3")
        if not only & {p["no"] for p in poems}:
            raise K.KitError("--only 里的序号在脚本里都不存在")
    K.require_key(a.dry_run)
    if a.bgm and not os.path.exists(a.bgm):
        raise K.KitError("找不到背景音乐文件：%s（请用你自己有权使用的 WAV 文件）" % a.bgm)
    needs_chorus = any(k == "C" for p in poems for k, _ in p["items"])
    if a.dry_run:
        vl = vc = ["--dry-run"]
    else:
        vl = K.voice_args(a.voice_lead or a.voice, a.actor_id_lead)
        if needs_chorus:
            vc = K.voice_args(a.voice_chorus or a.voice_lead or a.voice, a.actor_id_chorus or a.actor_id_lead)
        else:
            vc = vl
    vmap = {"L": vl, "C": vc}
    cache = os.path.join(a.output, "cache")
    os.makedirs(os.path.join(a.output, "poems"), exist_ok=True)
    music = K.read_wav_file(a.bgm) if a.bgm else None

    def say(text, who, p):
        seg = None
        for sent in K.sentences(text):
            w = K.generate(sent, vmap[who], cache, a.dry_run, model=a.model, speed=a.speed, language=a.language,
                           label="%02d %s" % (p["no"], "领诵" if who == "L" else "合诵"))
            seg = w if seg is None else seg + K.silence(0.2) + w
        return seg if seg is not None else K.silence(0.0)

    full, cues, rows, trans = K.silence(0.5), [], [], []
    for p in poems:
        if only and p["no"] not in only:
            continue
        item = K.silence(1.0)
        if not a.no_title:
            head = "《%s》" % p["title"] + ("，%s。" % p["author"] if p["author"] else "。")
            item = item + say(head, "L", p) + K.silence(a.title_gap)
        t_body = K.duration(item)
        lrc = []
        lines_txt = []
        for kind, v in p["items"]:
            if kind in ("L", "C"):
                lrc.append((K.duration(item), v))
                item = item + say(v, kind, p) + K.silence(a.line_gap)
                lines_txt.append(("合" if kind == "C" else "领") + "：" + v)
            elif kind == "stanza":
                item = item + K.silence(a.stanza_gap)
                lines_txt.append("")
            else:
                item = item + K.silence(v)
        item = item + K.silence(1.5)
        if music is not None:
            item = mix(item, music, a.duck, a.bgm_gain, a.fade_in, a.fade_out)
        else:
            item = K.normalize(item, a.peak)
        K.write_wav(os.path.join(a.output, "poems", fname(p)), item)
        t0 = K.duration(full)
        cues.append((t0, t0 + K.duration(item), "《%s》%s" % (p["title"], p["author"])))
        for ts_, txt in lrc:
            cues.append((t0 + ts_, t0 + ts_ + 1.0, txt))
        full = full + item + K.silence(a.poem_gap)
        rows.append((p["no"], p["title"], p["author"], fname(p), round(K.duration(item), 1)))
        trans.append("%d. 《%s》%s\n%s\n" % (p["no"], p["title"], ("  " + p["author"]) if p["author"] else "", "\n".join(lines_txt)))
    K.write_wav(os.path.join(a.output, "recital.wav"), K.normalize(full, a.peak))
    cues.sort(key=lambda c: c[0])
    K.write_srt(os.path.join(a.output, "recital.srt"), cues)
    K.write_lrc(os.path.join(a.output, "recital.lrc"), cues)
    open(os.path.join(a.output, "transcript.txt"), "w", encoding="utf-8").write("\n".join(trans))
    with open(os.path.join(a.output, "items.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["no", "title", "author", "file", "seconds"])
        w.writerows(rows)
    print("%d 首 → %s/（poems/ 每首一个音频 / recital.wav / recital.srt / recital.lrc / transcript.txt / items.csv）全场约 %.1f 分钟%s%s" % (
        len(rows), a.output, K.duration(full) / 60, "，已垫配乐" if music is not None else "",
        "  [dry-run：占位音频，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_demo(a):
    K.write_wav(a.out, demo_bed(a.seconds))
    print("已生成测试用配乐 %s（%.0f 秒，脚本合成的和弦铺底，仅用于试跑混音）" % (a.out, a.seconds))
    return 0


def cmd_mix(a):
    voice = K.read_wav_file(a.voice_wav)
    out = mix(voice, K.read_wav_file(a.bgm), a.duck, a.bgm_gain, a.fade_in, a.fade_out)
    K.write_wav(a.output, out)
    print("已混音 → %s（%.2f 秒，配乐 %+.0f dB，人声处再压低 %.0f dB）" % (a.output, K.duration(out), a.bgm_gain, a.duck))
    return 0


def cmd_selftest(a):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "p.txt")
    open(p, "w", encoding="utf-8").write("# 静夜思 | 李白\n床前明月光，\n疑是地上霜。\n\n合：举头望明月，\n[停顿 1]\n低头思故乡。\n# 无名\n领诵：只一句。\n")
    ps = parse(p)
    assert [x["title"] for x in ps] == ["静夜思", "无名"] and ps[0]["author"] == "李白", ps
    assert [k for k, _ in ps[0]["items"]] == ["L", "L", "stanza", "C", "pause", "L"], ps[0]["items"]
    class A: pass
    x = A(); x.script = p; x.output = d + "/o"; x.only = x.model = x.language = x.bgm = None
    x.voice = x.voice_lead = x.voice_chorus = x.actor_id_lead = x.actor_id_chorus = None
    x.speed, x.line_gap, x.stanza_gap, x.title_gap, x.poem_gap, x.no_title = 1.0, 0.8, 2.0, 1.2, 3.0, False
    x.peak, x.duck, x.bgm_gain, x.fade_in, x.fade_out, x.dry_run = -1.0, 10.0, -14.0, 1.0, 2.0, True
    cmd_build(x)
    for f in ("recital.wav", "recital.srt", "recital.lrc", "transcript.txt", "items.csv", "poems/01_静夜思.wav", "poems/02_无名.wav"):
        assert os.path.exists(d + "/o/" + f), f
    m = mix(K.silence(1) + K.tone(300, 1, level=0.5) + K.silence(1), demo_bed(3), 12, -6)
    assert len(m) == 3 * RATE
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="poem_recital.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo-bgm"); d.add_argument("out"); d.add_argument("--seconds", type=float, default=20.0); d.set_defaults(fn=cmd_demo)
    m = s.add_parser("mix"); m.add_argument("voice_wav"); m.add_argument("--bgm", required=True); m.add_argument("-o", "--output", default="mix.wav")
    m.add_argument("--duck", type=float, default=10.0); m.add_argument("--bgm-gain", type=float, default=-14.0)
    m.add_argument("--fade-in", type=float, default=1.0); m.add_argument("--fade-out", type=float, default=2.0); m.set_defaults(fn=cmd_mix)
    for name in ("check", "build"):
        c = s.add_parser(name)
        c.add_argument("script")
        c.add_argument("--speed", type=float, default=1.0)
        c.add_argument("--line-gap", type=float, default=0.8, help="行与行之间停顿秒数")
        c.add_argument("--stanza-gap", type=float, default=2.0, help="节与节之间额外停顿秒数")
        if name == "build":
            c.add_argument("-o", "--output", default="recital_out")
            c.add_argument("--voice", help="领诵和合诵共用的角色名称")
            c.add_argument("--voice-lead", help="领诵的账号角色名称")
            c.add_argument("--voice-chorus", help="合诵的账号角色名称，默认同领诵")
            c.add_argument("--actor-id-lead"); c.add_argument("--actor-id-chorus")
            c.add_argument("--only", help="只重做这些序号，例如 1,3")
            c.add_argument("--no-title", action="store_true", help="不报诗名和作者")
            c.add_argument("--title-gap", type=float, default=1.2)
            c.add_argument("--poem-gap", type=float, default=3.0)
            c.add_argument("--bgm", help="你自己有权使用的 WAV 配乐，循环、渐入渐出，人声处自动压低")
            c.add_argument("--duck", type=float, default=10.0); c.add_argument("--bgm-gain", type=float, default=-14.0)
            c.add_argument("--fade-in", type=float, default=1.0); c.add_argument("--fade-out", type=float, default=2.0)
            c.add_argument("--language"); c.add_argument("--model", choices=("expressive", "standard"))
            c.add_argument("--peak", type=float, default=-1.0)
            c.add_argument("--dry-run", action="store_true")
        c.set_defaults(fn={"check": cmd_check, "build": cmd_build}[name])
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
