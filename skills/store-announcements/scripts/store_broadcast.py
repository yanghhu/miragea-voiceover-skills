#!/usr/bin/env python3
"""Store announcement audio (门店广播 / 商超循环播报): a list of short announcements -> one audio clip per announcement
plus a loop track with a pause between them, a manifest and a playlist.

  python3 scripts/store_broadcast.py selftest
  python3 scripts/store_broadcast.py check SCRIPT.txt [--set 店名=某某超市 ...] [--only 标签] [--max-seconds 30]
  python3 scripts/store_broadcast.py build SCRIPT.txt -o OUT --voice 角色名 [--set 键=值 ...] [--only 标签] [--gap 6]
        [--chime] [--phone-yao] [--speed 1.0] [--dry-run]

SCRIPT.txt (UTF-8): one announcement per line: `标题 | 文案` or `标题 | 文案 | 标签`. {店名}-style placeholders are filled from
--set 店名=某某超市 (build refuses to run while one is unfilled). A line starting with # or // is a comment.
`--only 闭店` keeps only the announcements with that label. `--phone-yao` reads digit strings of 7+ digits one by one, with 1 as 幺.
Outputs in OUT/: clips/NN-标题.wav, loop.wav (clips joined with --gap seconds of silence), loop.lrc, manifest.csv,
playlist.m3u, info.json, cache/. This tool makes audio files only: it does not schedule or play them, and it adds no music.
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
PH_RE = re.compile(r"\{([^{}]+)\}")
DIGIT_READ = {"0": "零", "1": "幺", "2": "二", "3": "三", "4": "四", "5": "五", "6": "六", "7": "七", "8": "八", "9": "九"}


def parse(path):
    items, errors = [], []
    for no, raw in enumerate(open(path, encoding="utf-8-sig").read().replace("\r", "").split("\n"), 1):
        ln = raw.strip()
        if not ln or ln.startswith("#") or ln.startswith("//"):
            continue
        parts = [p.strip() for p in re.split(r"[|｜]", ln)]
        if len(parts) < 2 or not parts[0] or not parts[1]:
            errors.append("第 %d 行应写成 标题 | 文案 [| 标签]：%s" % (no, ln[:40]))
            continue
        items.append({"line": no, "title": parts[0], "text": parts[1], "label": parts[2] if len(parts) > 2 and parts[2] else ""})
    if errors:
        raise K.KitError("广播稿有问题：\n  " + "\n  ".join(errors))
    if not items:
        raise K.KitError("广播稿是空的：每行写成 `标题 | 文案`")
    return items


def parse_sets(pairs):
    out = {}
    for p in pairs or []:
        if "=" not in p:
            raise K.KitError("--set 要写成 键=值，例如 --set 店名=某某超市：%s" % p)
        k, v = p.split("=", 1)
        out[k.strip()] = v.strip()
    return out


def fill(text, sets):
    return PH_RE.sub(lambda m: sets.get(m.group(1), m.group(0)), text)


def unfilled(text):
    return sorted(set(PH_RE.findall(text)))


def read_digits(text):
    return re.sub(r"\d{7,}", lambda m: "".join(DIGIT_READ[c] for c in m.group(0)), text)


def spoken(item, sets, yao):
    t = fill(item["text"], sets)
    return read_digits(t) if yao else t


def select(items, only):
    if only:
        items = [i for i in items if i["label"] == only]
        if not items:
            raise K.KitError("没有标签为“%s”的广播" % only)
    return items


def fmt(sec):
    return "%d:%02d" % (int(sec) // 60, int(sec) % 60)


def safe(name):
    return re.sub(r"[^\w\u4e00-\u9fff-]+", "_", name).strip("_")[:24] or "clip"


def cmd_check(a):
    sets = parse_sets(a.set)
    items = select(parse(a.script), a.only)
    bad = 0
    print("%d 条广播，上限 %.0f 秒（--max-seconds，自定默认值，不是行业标准）" % (len(items), a.max_seconds))
    for n, it in enumerate(items, 1):
        t = spoken(it, sets, a.phone_yao)
        est = K.estimate_seconds(t)
        notes = []
        if est > a.max_seconds:
            notes.append("偏长，约 %.0f 秒，建议拆成两条" % est)
        miss = unfilled(t)
        if miss:
            notes.append("未填写：" + "、".join("{%s}" % m for m in miss))
        if re.search(r"\d{7,}", t):
            notes.append("含 7 位以上数字串，可加 --phone-yao 逐位读")
        bad += bool(notes)
        print("  %02d %s%s  约 %.0f 秒  %d 字%s" % (n, it["title"], "（" + it["label"] + "）" if it["label"] else "", est, len(t),
                                              "  ← " + "；".join(notes) if notes else ""))
    print("检查完成：%d 条需要处理" % bad if bad else "检查完成：每条都可以生成")
    return 0


def cmd_build(a):
    K.check_speed(a.speed)
    sets = parse_sets(a.set)
    items = select(parse(a.script), a.only)
    for it in items:
        miss = unfilled(fill(it["text"], sets))
        if miss:
            raise K.KitError("“%s”里有没填的占位符：%s。用 --set 键=值 补上，例如 --set %s=某某" % (it["title"], "、".join("{%s}" % m for m in miss), miss[0]))
    K.require_key(a.dry_run)
    v = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    cache = os.path.join(a.output, "cache")
    clips = os.path.join(a.output, "clips")
    os.makedirs(clips, exist_ok=True)
    gap = K.silence(a.gap)
    lead = K.chime() + K.silence(0.3) if a.chime else array.array("h")
    loop, cues, rows, files = array.array("h"), [], [], []
    for n, it in enumerate(items, 1):
        text = spoken(it, sets, a.phone_yao)
        audio = K.generate(text, v, cache, a.dry_run, model=a.model, speed=a.speed, language=a.language, label="%02d %s" % (n, it["title"]))
        clip = lead + audio
        fn = "%02d-%s.wav" % (n, safe(it["title"]))
        K.write_wav(os.path.join(clips, fn), K.normalize(clip, a.peak))
        start = K.duration(loop)
        loop.extend(clip)
        cues.append((start + K.duration(lead), start + K.duration(clip), text))
        loop.extend(gap)
        rows.append([n, it["title"], it["label"], "clips/" + fn, round(K.duration(clip), 2), text])
        files.append("clips/" + fn)
    K.write_wav(os.path.join(a.output, "loop.wav"), K.normalize(loop, a.peak))
    K.write_lrc(os.path.join(a.output, "loop.lrc"), cues, "store-announcements")
    with open(os.path.join(a.output, "manifest.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["编号", "标题", "标签", "文件", "秒数", "播报文字"])
        w.writerows(rows)
    open(os.path.join(a.output, "playlist.m3u"), "w", encoding="utf-8").write("#EXTM3U\n" + "\n".join(files) + "\n")
    json.dump({"clips": len(items), "gap_seconds": a.gap, "loop_seconds": round(K.duration(loop), 2), "chime": a.chime,
               "only": a.only or None, "dry_run": a.dry_run}, open(os.path.join(a.output, "info.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d 条广播 → %s/clips/ + loop.wav（全长 %s，条间停 %.0f 秒）+ manifest.csv + playlist.m3u%s" % (
        len(items), a.output, fmt(K.duration(loop)), a.gap, "  [dry-run：占位提示音，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    assert read_digits("电话 4001234567 请拨") == "电话 四零零幺二三四五六七 请拨" and read_digits("9.9元") == "9.9元"
    assert fill("欢迎光临{店名}，{x}", {"店名": "甲"}) == "欢迎光临甲，{x}" and unfilled("{a}{b}{a}") == ["a", "b"]
    d = tempfile.mkdtemp()
    p = os.path.join(d, "s.txt")
    open(p, "w", encoding="utf-8").write("// c\n开门 | 欢迎光临{店名}。 | 开门\n日间 | 今天有新鲜蔬菜。\n闭店 | 本店即将结束营业。 | 闭店\n")
    it = parse(p)
    assert [i["label"] for i in it] == ["开门", "", "闭店"] and len(select(it, "闭店")) == 1

    class A:
        pass
    x = A()
    x.script, x.output, x.voice, x.actor_id, x.model, x.speed, x.language = p, d + "/o", None, None, None, None, None
    x.dry_run, x.set, x.only, x.gap, x.chime, x.phone_yao, x.peak, x.max_seconds = True, ["店名=甲店"], None, 4.0, True, False, -1.0, 30.0
    cmd_build(x)
    assert json.load(open(d + "/o/info.json"))["clips"] == 3 and os.path.exists(d + "/o/loop.wav")
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="store_broadcast.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    for name in ("check", "build"):
        c = s.add_parser(name)
        c.add_argument("script")
        c.add_argument("--set", action="append", help="fill a placeholder: 店名=某某超市 (repeatable)")
        c.add_argument("--only", help="keep only announcements with this label")
        c.add_argument("--phone-yao", action="store_true", help="read digit strings of 7+ digits one by one, 1 as 幺")
        if name == "check":
            c.add_argument("--max-seconds", type=float, default=30.0, help="warn above this estimated length (own default, not a standard)")
        else:
            c.add_argument("-o", "--output", default="store_out")
            c.add_argument("--voice", help="exact role name in your account")
            c.add_argument("--actor-id")
            c.add_argument("--language")
            c.add_argument("--speed", type=float, help="0.25-4")
            c.add_argument("--model", choices=("expressive", "standard"))
            c.add_argument("--gap", type=float, default=6.0, help="seconds of silence after each announcement in loop.wav")
            c.add_argument("--chime", action="store_true", help="short two-note prompt tone before each announcement")
            c.add_argument("--peak", type=float, default=-1.0)
            c.add_argument("--dry-run", action="store_true", help="offline: placeholder tones, no key, no API call")
        c.set_defaults(fn=cmd_check if name == "check" else cmd_build)
    a = p.parse_args()
    if getattr(a, "gap", 0) < 0 or getattr(a, "gap", 0) > 120:
        raise K.KitError("--gap 取 0–120 秒")
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
