#!/usr/bin/env python3
"""Pet short-drama dubbing (宠物配音 / 萌宠短剧对白): each pet gets its own account role and speed, every line may carry the
length of its video shot, and the lines are voiced in order onto one track with a shot list.

  python3 scripts/pet_dub.py selftest
  python3 scripts/pet_dub.py template -o pets
  python3 scripts/pet_dub.py check SCRIPT --cast CAST [--max-speed 1.3]
  python3 scripts/pet_dub.py build SCRIPT --cast CAST -o OUT [--gap 0.35] [--fit] [--max-speed 1.3]
        [--model expressive|standard] [--language zh] [--dry-run]

CAST (UTF-8): one pet per line: `宠物名 = 角色名称 | 语速`  (语速 optional, 0.25-4; or `宠物名 = id:ACTOR_ID | 语速`).
Lines starting with # or // are comments. SCRIPT: one line per sentence: `宠物名：台词 | 镜头秒数`  (镜头秒数 optional,
the length of the video shot that line sits in). check estimates each line from its character count (a reference value,
not a measurement) and flags unknown pets and lines that probably do not fit their shot. build voices every line with that
pet's role, starts each line after the previous shot ends and writes OUT/pets_mix.wav, clips/NN_宠物.wav, shots.csv and
info.json. With --fit a line longer than its shot is requested again at a higher speed (never above --max-speed, default 1.3 =
own default, not a standard). It does not touch video, make mouths move or change anyone's voice. Python 3.9+ stdlib only. MIT licence.
"""
import argparse, array, csv, json, os, re, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
CAST_SAMPLE = ("# 宠物名 = 角色名称（账号里已有的角色）| 语速（可选）\n"
               "# 角色名称先用 python3 scripts/miragea_audio.py actors 查看，名称要完全一致；也可以写 id:角色ID\n"
               "旺财 = 我的声音A | 1.1\n"
               "团子 = 我的声音B | 0.9\n")
SCRIPT_SAMPLE = ("# 宠物名：台词 | 镜头秒数（可选，写这一句所在镜头的长度）\n"
                 "旺财：主人回来了！快看快看，我一直坐在门口！ | 4\n"
                 "团子：哦，是吗。我可没有等你。 | 3\n"
                 "旺财：那个是你的碗，我只是帮你检查一下。 | 4\n"
                 "团子：检查完了就放下，那是我的晚饭。 | 3.5\n"
                 "旺财：好吧。可是你为什么一直盯着我？\n"
                 "团子：因为你站在我的碗边上。\n")


def parse_cast(path):
    cast, errors = {}, []
    for no, raw in enumerate(open(path, encoding="utf-8-sig").read().replace("\r", "").split("\n"), 1):
        ln = raw.strip()
        if not ln or ln.startswith("#") or ln.startswith("//"):
            continue
        m = re.match(r"^([^=＝]{1,20})[=＝]\s*([^|｜]+?)\s*(?:[|｜]\s*([\d.]+))?\s*$", ln)
        if not m:
            errors.append("演员表第 %d 行应写成 宠物名 = 角色名称 | 语速：%s" % (no, ln[:30]))
            continue
        name, who, sp = m.group(1).strip(), m.group(2).strip(), m.group(3)
        if name in cast:
            errors.append("演员表里宠物名重复：%s" % name)
            continue
        speed = None
        if sp:
            try:
                speed = K.check_speed(float(sp))
            except ValueError:
                errors.append("演员表第 %d 行语速不是数字：%s" % (no, sp))
                continue
        by_id = who.lower().startswith("id:")
        cast[name] = {"who": who[3:].strip() if by_id else who, "by_id": by_id, "speed": speed}
    if errors:
        raise K.KitError("演员表有问题：\n  " + "\n  ".join(errors))
    if not cast:
        raise K.KitError("演员表是空的：每行写成 `宠物名 = 角色名称 | 语速`")
    return cast


def parse_script(path):
    lines, errors = [], []
    for no, raw in enumerate(open(path, encoding="utf-8-sig").read().replace("\r", "").split("\n"), 1):
        ln = raw.strip()
        if not ln or ln.startswith("#") or ln.startswith("//"):
            continue
        m = re.match(r"^([^：:]{1,20})[：:]\s*(.+?)\s*(?:[|｜]\s*([\d.]+)\s*)?$", ln)
        if not m:
            errors.append("台词第 %d 行应写成 宠物名：台词 | 镜头秒数：%s" % (no, ln[:30]))
            continue
        shot = float(m.group(3)) if m.group(3) else None
        if shot is not None and shot <= 0:
            errors.append("台词第 %d 行镜头秒数要大于 0" % no)
            continue
        lines.append({"line": no, "pet": m.group(1).strip(), "text": m.group(2).strip(), "shot": shot})
    if errors:
        raise K.KitError("台词表有问题：\n  " + "\n  ".join(errors))
    if not lines:
        raise K.KitError("台词表是空的：每行写成 `宠物名：台词 | 镜头秒数`")
    return lines


def notes_for(lines, cast, max_speed):
    out = []
    for c in lines:
        notes = []
        if c["pet"] not in cast:
            notes.append("演员表里没有这只宠物：%s" % c["pet"])
        est = K.estimate_seconds(c["text"])
        sp = (cast.get(c["pet"]) or {}).get("speed") or 1.0
        est = est / sp
        if c["shot"]:
            if est > c["shot"] * max_speed:
                notes.append("估算约 %.1f 秒，镜头只有 %.1f 秒，加速到 %.1f 倍也放不下，建议精简台词或把镜头拉长" % (est, c["shot"], max_speed))
            elif est > c["shot"]:
                notes.append("估算约 %.1f 秒，镜头 %.1f 秒，需要 --fit 加速约 %.2f 倍" % (est, c["shot"], est / c["shot"]))
        out.append((est, notes))
    return out


def cmd_template(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "cast.txt"), "w", encoding="utf-8").write(CAST_SAMPLE)
    open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8").write(SCRIPT_SAMPLE)
    print("已写入 %s/cast.txt 和 %s/script.txt：把演员表里的角色名称换成账号里已有的角色，台词换成你自己的" % (a.output, a.output))
    return 0


def cmd_check(a):
    cast, lines = parse_cast(a.cast), parse_script(a.script)
    res = notes_for(lines, cast, a.max_speed)
    bad = 0
    print("%d 只宠物，%d 句台词，最大加速倍数 %.2f（--max-speed，自定默认值，不是行业标准）" % (len(cast), len(lines), a.max_speed))
    for n, (c, (est, notes)) in enumerate(zip(lines, res), 1):
        bad += bool(notes)
        shot = ("镜头 %.1f 秒  " % c["shot"]) if c["shot"] else ""
        print("  %02d %s  %s估算 %.1f 秒  %d 字%s" % (n, c["pet"], shot, est, len(c["text"]), "  ← " + "；".join(notes) if notes else ""))
    used = {c["pet"] for c in lines}
    for p in cast:
        if p not in used:
            print("  提示：演员表里的 %s 没有台词" % p)
    print("检查完成：%d 句需要处理" % bad if bad else "检查完成：每句都应放得下（估算值，以 build 后的 shots.csv 为准）")
    return 0


def vargs(spec):
    return ["--actor-id", spec["who"]] if spec["by_id"] else ["--actor-name", spec["who"]]


def cmd_build(a):
    if not 1.0 <= a.max_speed <= 4:
        raise K.KitError("--max-speed 取 1–4")
    cast, lines = parse_cast(a.cast), parse_script(a.script)
    missing = sorted({c["pet"] for c in lines if c["pet"] not in cast})
    if missing:
        raise K.KitError("演员表里没有：%s（先运行 check）" % "、".join(missing))
    K.require_key(a.dry_run)
    cache = os.path.join(a.output, "cache")
    clips_dir = os.path.join(a.output, "clips")
    os.makedirs(clips_dir, exist_ok=True)
    track, rows, cursor, over = array.array("h"), [], 0.0, 0
    for n, c in enumerate(lines, 1):
        spec = cast[c["pet"]]
        v = ["--dry-run"] if a.dry_run else vargs(spec)
        speed = spec["speed"]
        audio = K.generate(c["text"], v, cache, a.dry_run, model=a.model, speed=speed,
                           language=a.language, label="%02d %s：%s" % (n, c["pet"], c["text"][:14]))
        used = speed or 1.0
        if a.fit and c["shot"] and K.duration(audio) > c["shot"] and used < a.max_speed:
            used = min(a.max_speed, round(used * K.duration(audio) / c["shot"] * 1.02, 2))
            audio = K.generate(c["text"], v, cache, a.dry_run, model=a.model, speed=used, language=a.language,
                               label="%02d 加速重生成 %.2f" % (n, used))
        dur = K.duration(audio)
        slot = c["shot"] or dur
        status = "超出镜头" if c["shot"] and dur > c["shot"] + 0.05 else "放得下"
        over += status != "放得下"
        K.write_wav(os.path.join(clips_dir, "%02d_%s.wav" % (n, re.sub(r"[^\w\u4e00-\u9fff-]+", "_", c["pet"])[:10])), K.normalize(audio, a.peak))
        off = int(round(cursor * K.RATE))
        if len(track) < off + len(audio):
            track.extend(array.array("h", bytes(2 * (off + len(audio) - len(track)))))
        for j, s in enumerate(audio):
            track[off + j] = max(-32768, min(32767, track[off + j] + s))
        rows.append([n, c["pet"], round(cursor, 2), round(cursor + slot, 2), c["shot"] or "", round(dur, 2), used, status, c["text"]])
        cursor += max(slot, dur) + a.gap
    K.write_wav(os.path.join(a.output, "pets_mix.wav"), K.normalize(track, a.peak))
    with open(os.path.join(a.output, "shots.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["编号", "宠物", "开始秒", "镜头结束秒", "镜头秒数", "实际秒", "语速倍数", "状态", "台词"])
        w.writerows(rows)
    json.dump({"lines": len(lines), "pets": len(cast), "overrun": over, "total_seconds": round(K.duration(track), 2), "dry_run": a.dry_run},
              open(os.path.join(a.output, "info.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d 句台词 → %s/pets_mix.wav（全长 %.1f 秒）+ clips/ + shots.csv；%d 句超出镜头%s" % (
        len(lines), a.output, K.duration(track), over, "  [dry-run：占位提示音，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    d = tempfile.mkdtemp()
    open(d + "/c.txt", "w", encoding="utf-8").write(CAST_SAMPLE + "id:x = id:ACT1 | 1.2\n")
    cs = parse_cast(d + "/c.txt")
    assert cs["旺财"]["speed"] == 1.1 and cs["id:x"]["who"] == "ACT1" and cs["id:x"]["by_id"] is True
    assert parse_cast(d + "/c.txt")["团子"]["who"] == "我的声音B"
    open(d + "/s.txt", "w", encoding="utf-8").write(SCRIPT_SAMPLE)
    ls = parse_script(d + "/s.txt")
    assert len(ls) == 6 and ls[0]["shot"] == 4 and ls[4]["shot"] is None and ls[1]["pet"] == "团子"
    open(d + "/c2.txt", "w", encoding="utf-8").write(CAST_SAMPLE)

    class A:
        pass
    x = A()
    x.script, x.cast, x.output, x.model, x.language = d + "/s.txt", d + "/c2.txt", d + "/o", None, None
    x.dry_run, x.fit, x.max_speed, x.peak, x.gap = True, True, 1.3, -1.0, 0.35
    cmd_build(x)
    assert json.load(open(d + "/o/info.json"))["lines"] == 6 and os.path.exists(d + "/o/pets_mix.wav")
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="pet_dub.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("template"); t.add_argument("-o", "--output", default="pets"); t.set_defaults(fn=cmd_template)
    for name in ("check", "build"):
        c = s.add_parser(name)
        c.add_argument("script")
        c.add_argument("--cast", required=True)
        c.add_argument("--max-speed", type=float, default=1.3, help="highest speed multiple --fit may use (own default, not a standard)")
        if name == "build":
            c.add_argument("-o", "--output", default="pets_out")
            c.add_argument("--gap", type=float, default=0.35, help="seconds of silence between lines")
            c.add_argument("--language")
            c.add_argument("--model", choices=("expressive", "standard"))
            c.add_argument("--fit", action="store_true")
            c.add_argument("--peak", type=float, default=-1.0)
            c.add_argument("--dry-run", action="store_true", help="offline: placeholder tones, no key, no API call")
        c.set_defaults(fn=cmd_check if name == "check" else cmd_build)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
