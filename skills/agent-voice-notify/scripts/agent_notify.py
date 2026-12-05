#!/usr/bin/env python3
"""Spoken notifications for coding agents: a phrase file -> a pack of short WAV files -> played from an agent hook.

  python3 scripts/agent_notify.py selftest
  python3 scripts/agent_notify.py check PHRASES
  python3 scripts/agent_notify.py pack PHRASES -o PACK --voice 角色 [--dry-run]
  python3 scripts/agent_notify.py say "测试通过" -o PACK --voice 角色 [--play] [--dry-run]
  python3 scripts/agent_notify.py play KEY --pack PACK [--dry-run]
  python3 scripts/agent_notify.py hook --pack PACK [--map MAP] [--cooldown 5] [--live] [--dry-run]   (reads the hook JSON on stdin)
  python3 scripts/agent_notify.py hooks-example --pack PACK

pack voices every phrase once with your own account role and writes PACK/KEY.wav plus manifest.json; playing a pack
file needs no network and no key. hook reads the JSON an agent passes to its hook command, looks the event name up
in a small map (default: Stop -> done, Notification -> need-input, SubagentStop -> sub-done) and plays that file.
With --live the hook voices the message text of a Notification once (cached) and falls back to the pack file when
that fails. Python 3.9+ standard library only. MIT licence.

Phrase file (UTF-8, one per line, # starts a comment):   key: text to speak
Map file (optional):                                      EventName = key
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
MAX_CHARS = 40
KEY_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,31}$")
DEFAULT_MAP = {"Stop": "done", "Notification": "need-input", "SubagentStop": "sub-done"}
SAMPLE = "# 示例短语\ndone: 任务完成了，可以来看看。\nneed-input: 我需要你确认一下。\nfailed: 出错了，请查看终端。\nsub-done: 一个子任务完成了。\n"


def read_phrases_text(text):
    out, seen = [], set()
    for n, raw in enumerate(text.replace("\r", "").split("\n"), 1):
        ln = raw.strip()
        if not ln or ln.startswith("#"):
            continue
        m = re.match(r"^([^:：]+)[:：]\s*(.+)$", ln)
        if not m:
            raise K.KitError("第 %d 行不是「名称: 文字」格式：%s" % (n, ln[:30]))
        key, say = m.group(1).strip(), m.group(2).strip()
        if not KEY_RE.match(key):
            raise K.KitError("第 %d 行名称 %r 不合规：只能用小写字母、数字、- 和 _，最长 32 个字符" % (n, key))
        if key in seen:
            raise K.KitError("第 %d 行名称 %s 重复" % (n, key))
        seen.add(key)
        out.append((key, say))
    if not out:
        raise K.KitError("短语文件里没有可用的行")
    return out


def read_phrases(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到短语文件：%s（示例在 examples/phrases.txt）" % path)
    return read_phrases_text(open(path, encoding="utf-8").read())


def read_map(path):
    if not path:
        return dict(DEFAULT_MAP)
    if not os.path.isfile(path):
        raise K.KitError("找不到映射文件：%s" % path)
    out = {}
    for raw in open(path, encoding="utf-8").read().replace("\r", "").split("\n"):
        ln = raw.strip()
        if ln and not ln.startswith("#") and "=" in ln:
            a, b = ln.split("=", 1)
            out[a.strip()] = b.strip()
    return out


def player_cmd(path):
    """-> argv list for a local player, or None."""
    if sys.platform == "darwin" and shutil.which("afplay"):
        return ["afplay", path]
    if sys.platform.startswith("win") and shutil.which("powershell"):
        return ["powershell", "-NoProfile", "-Command", "(New-Object Media.SoundPlayer '%s').PlaySync()" % path]
    for name, args in (("paplay", []), ("aplay", ["-q"]), ("ffplay", ["-nodisp", "-autoexit", "-loglevel", "quiet"])):
        if shutil.which(name):
            return [name] + args + [path]
    return None


def play_file(path, wait=False):
    cmd = player_cmd(path)
    if not cmd:
        print("没有找到本机播放器（macOS afplay、Linux paplay/aplay/ffplay、Windows powershell），文件在：%s" % path)
        return 0
    p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    if wait:
        p.wait()
    return 0


def load_manifest(pack):
    p = os.path.join(pack, "manifest.json")
    if not os.path.isfile(p):
        raise K.KitError("找不到 %s，请先运行 pack 生成语音包" % p)
    return json.load(open(p, encoding="utf-8"))


def cmd_check(a):
    items = read_phrases(a.phrases)
    warn = 0
    for key, say in items:
        notes = []
        if len(say) > MAX_CHARS:
            notes.append("超过 %d 字，提醒音建议更短" % MAX_CHARS)
        if re.search(r"[A-Za-z]{2,}[0-9]|[0-9]{4,}", say):
            notes.append("含较长数字或字母数字串，读法可能不稳，先试听")
        if re.search(r"[/\\]|https?:", say):
            notes.append("含路径或网址，不适合念出来")
        warn += bool(notes)
        print("%-12s %2d 字  %s%s" % (key, len(say), say, ("  ← " + "；".join(notes)) if notes else ""))
    print("%d 条短语，%d 条需要留意" % (len(items), warn))
    return 0


def voice_one(say, a, cache):
    vargs = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    return K.generate(say, vargs, cache, a.dry_run, model=a.model, speed=a.speed, language=a.language, label=say[:16])


def cmd_pack(a):
    K.check_speed(a.speed)
    items = read_phrases(a.phrases)
    K.require_key(a.dry_run)
    os.makedirs(a.output, exist_ok=True)
    cache = os.path.join(a.output, "cache")
    man = {}
    for key, say in items:
        w = voice_one(say, a, cache)
        w = K.normalize(w, -3.0)
        K.write_wav(os.path.join(a.output, key + ".wav"), w)
        man[key] = {"text": say, "file": key + ".wav", "seconds": round(K.duration(w), 1)}
    json.dump({"version": VERSION, "dry_run": bool(a.dry_run), "phrases": man}, open(os.path.join(a.output, "manifest.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d 条 → %s/（KEY.wav + manifest.json）%s" % (len(man), a.output, "  [dry-run：占位音频，未调用接口]" if a.dry_run else ""))
    for k, v in man.items():
        print("  %-12s %.1f 秒  %s" % (k, v["seconds"], v["text"]))
    return 0


def cmd_say(a):
    K.check_speed(a.speed)
    if len(a.text) > 120:
        raise K.KitError("单条文字超过 120 字，提醒音请写短一些")
    K.require_key(a.dry_run)
    os.makedirs(a.output, exist_ok=True)
    w = K.normalize(voice_one(a.text, a, os.path.join(a.output, "cache")), -3.0)
    path = os.path.join(a.output, "say.wav")
    K.write_wav(path, w)
    print("→ %s（%.1f 秒）%s" % (path, K.duration(w), "  [dry-run：占位音频，未调用接口]" if a.dry_run else ""))
    if a.play and not a.dry_run:
        play_file(path, wait=True)
    return 0


def cmd_play(a):
    man = load_manifest(a.pack)["phrases"]
    if a.key not in man:
        raise K.KitError("语音包里没有 %s，现有：%s" % (a.key, "、".join(man)))
    path = os.path.join(a.pack, man[a.key]["file"])
    if a.dry_run:
        print("[dry-run] 将播放 %s：%s" % (path, man[a.key]["text"]))
        return 0
    print("播放 %s：%s" % (a.key, man[a.key]["text"]))
    return play_file(path, wait=a.wait)


def cmd_hook(a):
    man = load_manifest(a.pack)["phrases"]
    raw = sys.stdin.read() if not sys.stdin.isatty() else ""
    try:
        data = json.loads(raw) if raw.strip() else {}
    except ValueError:
        data = {}
    event = str(data.get("hook_event_name") or a.event or "")
    mp = read_map(a.map)
    key = mp.get(event)
    if not key or key not in man:
        print("事件 %r 没有对应的短语，不播放（映射：%s）" % (event, ", ".join("%s=%s" % kv for kv in mp.items())))
        return 0
    stamp = os.path.join(a.pack, ".last-%s" % key)
    now = time.time()
    if a.cooldown > 0 and os.path.exists(stamp) and now - os.path.getmtime(stamp) < a.cooldown and not a.dry_run:
        print("距上次播放 %s 不足 %g 秒，跳过" % (key, a.cooldown))
        return 0
    path = os.path.join(a.pack, man[key]["file"])
    text = man[key]["text"]
    msg = data.get("message")
    if a.live and event == "Notification" and isinstance(msg, str) and 0 < len(msg.strip()) <= MAX_CHARS and not a.dry_run:
        try:
            if os.environ.get("MIRAGEA_API_KEY"):
                w = K.normalize(voice_one(msg.strip(), a, os.path.join(a.pack, "cache")), -3.0)
                path = os.path.join(a.pack, "live.wav")
                K.write_wav(path, w)
                text = msg.strip()
        except K.KitError:
            pass
    if a.dry_run:
        print("[dry-run] 事件 %s → %s，将播放 %s：%s" % (event, key, path, text))
        return 0
    open(stamp, "w").close()
    print("事件 %s → %s：%s" % (event, key, text))
    return play_file(path, wait=a.wait)


def cmd_hooks_example(a):
    exe = "python3 %s/agent_notify.py hook --pack %s" % (os.path.dirname(os.path.abspath(__file__)), os.path.abspath(a.pack))
    cfg = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": exe}]}],
                     "Notification": [{"hooks": [{"type": "command", "command": exe}]}]}}
    print(json.dumps(cfg, ensure_ascii=False, indent=2))
    return 0


def cmd_selftest(a):
    items = read_phrases_text(SAMPLE)
    assert [k for k, _ in items] == ["done", "need-input", "failed", "sub-done"], items
    for bad in ("Done: x", "a: ", "x"):
        try:
            read_phrases_text(bad)
            assert False, bad
        except K.KitError:
            pass
    d = tempfile.mkdtemp()
    open(d + "/p.txt", "w", encoding="utf-8").write(SAMPLE)
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_pack(argparse.Namespace(phrases=d + "/p.txt", output=d + "/pk", voice=None, actor_id=None, speed=None, language=None, model=None, dry_run=True))
    assert set(load_manifest(d + "/pk")["phrases"]) == {"done", "need-input", "failed", "sub-done"}
    assert os.path.getsize(d + "/pk/done.wav") > 1000
    print("selftest ok")
    return 0


def voice_opts(p):
    p.add_argument("--voice"); p.add_argument("--actor-id")
    p.add_argument("--speed", type=float); p.add_argument("--language")
    p.add_argument("--model", choices=("expressive", "standard"))


def main():
    p = argparse.ArgumentParser(prog="agent_notify.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    c = s.add_parser("check"); c.add_argument("phrases"); c.set_defaults(fn=cmd_check)
    k = s.add_parser("pack"); k.add_argument("phrases"); k.add_argument("-o", "--output", default="notify_pack"); voice_opts(k)
    k.add_argument("--dry-run", action="store_true"); k.set_defaults(fn=cmd_pack)
    y = s.add_parser("say"); y.add_argument("text"); y.add_argument("-o", "--output", default="notify_pack"); voice_opts(y)
    y.add_argument("--play", action="store_true"); y.add_argument("--dry-run", action="store_true"); y.set_defaults(fn=cmd_say)
    l = s.add_parser("play"); l.add_argument("key"); l.add_argument("--pack", default="notify_pack")
    l.add_argument("--wait", action="store_true"); l.add_argument("--dry-run", action="store_true"); l.set_defaults(fn=cmd_play)
    h = s.add_parser("hook"); h.add_argument("--pack", default="notify_pack"); h.add_argument("--map"); h.add_argument("--event")
    h.add_argument("--cooldown", type=float, default=5.0); h.add_argument("--live", action="store_true"); h.add_argument("--wait", action="store_true")
    voice_opts(h); h.add_argument("--dry-run", action="store_true"); h.set_defaults(fn=cmd_hook)
    e = s.add_parser("hooks-example"); e.add_argument("--pack", default="notify_pack"); e.set_defaults(fn=cmd_hooks_example)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
