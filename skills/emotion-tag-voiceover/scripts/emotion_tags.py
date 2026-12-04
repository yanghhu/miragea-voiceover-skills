#!/usr/bin/env python3
"""Emotion-tag voiceover (情绪标签配音 / 台词情绪标注): put the tag label in front of each line, check the labels against what
your account offers, audition one line under several tags, then voice the whole script line by line.

  python3 scripts/emotion_tags.py selftest
  python3 scripts/emotion_tags.py check SCRIPT.txt [--tags TAGS.txt | --tags caps.json]
  python3 scripts/emotion_tags.py audition "台词" --labels 耳语,着急 -o OUT --voice 角色名 [--dry-run]
  python3 scripts/emotion_tags.py build SCRIPT.txt -o OUT --voice 角色名 [--cast 旁白=角色A --cast 小满=角色B]
        [--tags TAGS.txt] [--default-label 标签] [--gap 0.4] [--para-gap 0.9] [--model expressive|standard] [--dry-run]

Script format (UTF-8): one line per sentence; optional speaker then a colon (旁白：/小满：); then zero or more labels in square
brackets, [标签] or 【标签】, then the text. Empty line = new paragraph (longer pause); lines starting with # or // are comments.
Each label is sent to the official client as --tag. The labels are defined by the service for the chosen mode: read them from
`miragea_audio.py capabilities` (tags[].label); this script never invents labels. --tags accepts a plain list (one label per line)
or the JSON saved from capabilities, and check then reports labels that are not in it, with the closest match.
Python 3.9+ standard library only. MIT licence (see LICENSE.txt).
"""
import argparse
import csv
import difflib
import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
LABEL_RE = re.compile(r"^\s*(?:\[([^\[\]]{1,20})\]|【([^【】]{1,20})】)")
SPEAKER_RE = re.compile(r"^\s*([^\s:：\[\]【】]{1,12})[:：]\s*")
SAFE_RE = re.compile(r"[^\w\u4e00-\u9fff-]+")


def parse(path):
    """-> list of dict(n, speaker, labels, text, newpara)"""
    try:
        raw = open(path, encoding="utf-8-sig").read()
    except OSError:
        raise K.KitError("找不到文件：%s" % path)
    rows, newpara = [], False
    for ln in raw.replace("\r", "").split("\n"):
        s = ln.strip()
        if not s:
            newpara = bool(rows)
            continue
        if s.startswith("#") or s.startswith("//"):
            continue
        speaker = ""
        m = SPEAKER_RE.match(s)
        if m:
            speaker, s = m.group(1), s[m.end():]
        labels = []
        while True:
            m = LABEL_RE.match(s)
            if not m:
                break
            labels.append((m.group(1) or m.group(2)).strip())
            s = s[m.end():]
        s = s.strip()
        if not s:
            raise K.KitError("第 %d 句只有标签没有台词：%s" % (len(rows) + 1, ln.strip()))
        rows.append({"n": len(rows) + 1, "speaker": speaker, "labels": labels, "text": s, "newpara": newpara})
        newpara = False
    if not rows:
        raise K.KitError("稿子是空的：每行一句，行首方括号写情绪标签，例如 [着急]你怎么才回来？")
    return rows


def find_labels(obj, out):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "tags" and isinstance(v, list):
                for t in v:
                    if isinstance(t, dict) and isinstance(t.get("label"), str):
                        out.append(t["label"])
            find_labels(v, out)
    elif isinstance(obj, list):
        for v in obj:
            find_labels(v, out)
    return out


def load_tags(path):
    if not path:
        return None
    try:
        raw = open(path, encoding="utf-8-sig").read()
    except OSError:
        raise K.KitError("找不到标签文件：%s" % path)
    if raw.lstrip().startswith(("{", "[")):
        try:
            labels = find_labels(json.loads(raw), [])
        except ValueError:
            raise K.KitError("标签文件不是有效的 JSON：%s" % path)
    else:
        labels = [x.strip() for x in raw.splitlines() if x.strip() and not x.lstrip().startswith("#")]
    if not labels:
        raise K.KitError("标签文件里没有找到标签：每行一个，或使用 capabilities 保存的 JSON")
    return sorted(set(labels))


def unknown_labels(rows, allowed):
    bad = []
    for r in rows:
        for lb in r["labels"]:
            if allowed is not None and lb not in allowed and lb not in [b[1] for b in bad]:
                near = difflib.get_close_matches(lb, allowed, n=1, cutoff=0.4)
                bad.append((r["n"], lb, near[0] if near else ""))
    return bad


def cmd_check(a):
    rows = parse(a.script)
    allowed = load_tags(a.tags)
    used = {}
    for r in rows:
        for lb in r["labels"]:
            used[lb] = used.get(lb, 0) + 1
    speakers = sorted(set(r["speaker"] for r in rows if r["speaker"]))
    print("共 %d 句｜说话人：%s｜带标签 %d 句，无标签 %d 句｜粗估时长 %.0f 秒" % (
        len(rows), "、".join(speakers) or "（无）", sum(1 for r in rows if r["labels"]),
        sum(1 for r in rows if not r["labels"]), sum(K.estimate_seconds(r["text"]) for r in rows)))
    for lb, c in sorted(used.items(), key=lambda x: (-x[1], x[0])):
        print("  标签 %s：%d 句" % (lb, c))
    long_ = [r["n"] for r in rows if len(r["text"]) > 120]
    if long_:
        print("提示：第 %s 句超过 120 字，生成时会在标点处自动切开" % "、".join(str(x) for x in long_))
    multi = [r["n"] for r in rows if len(r["labels"]) > 2]
    if multi:
        print("提示：第 %s 句叠了 3 个以上标签，建议一句一个主要情绪，先试听再定" % "、".join(str(x) for x in multi))
    bad = unknown_labels(rows, allowed)
    for n, lb, near in bad:
        print("  不在标签表里：第 %d 句的 %s%s" % (n, lb, "（最接近：%s）" % near if near else ""))
    if allowed is None:
        print("未提供标签表：加 --tags 标签文件，可核对标签是否是账号当前可用的")
    elif not bad:
        print("标签核对通过：稿子里的 %d 个标签都在标签表里（共 %d 个可用）" % (len(used), len(allowed)))
    return 1 if bad else 0


def cmd_audition(a):
    K.check_speed(a.speed)
    labels = [x.strip() for x in a.labels.split(",") if x.strip()]
    if not labels:
        raise K.KitError("--labels 至少写一个标签，用英文逗号隔开")
    allowed = load_tags(a.tags)
    if allowed is not None:
        miss = [x for x in labels if x not in allowed]
        if miss:
            raise K.KitError("这些标签不在标签表里：%s；先用 capabilities 看账号可用的标签" % "、".join(miss))
    K.require_key(a.dry_run)
    v = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    os.makedirs(os.path.join(a.output, "audition"), exist_ok=True)
    cache = os.path.join(a.output, "cache")
    names, track = [], None
    for k, lb in enumerate([""] + labels):
        tags = [lb] if lb else None
        pcm = K.generate(a.text, v, cache, a.dry_run, model=a.model, speed=a.speed, tags=tags, language=a.language,
                         label="试听 %s" % (lb or "无标签"))
        fn = "%02d_%s.wav" % (k, SAFE_RE.sub("_", lb) if lb else "无标签")
        K.write_wav(os.path.join(a.output, "audition", fn), K.normalize(pcm, a.peak))
        names.append((fn, lb or "（无标签）"))
        track = pcm if track is None else track + K.silence(0.8) + pcm
    K.write_wav(os.path.join(a.output, "audition_all.wav"), K.normalize(track, a.peak))
    with open(os.path.join(a.output, "audition.txt"), "w", encoding="utf-8") as f:
        f.write("同一句：%s\n" % a.text)
        for fn, lb in names:
            f.write("audition/%s\t%s\n" % (fn, lb))
    print("试听 %d 个版本（含无标签对照）→ %s/audition_all.wav 和 audition/%s" % (
        len(names), a.output, "  [dry-run：占位提示音，未调用接口]" if a.dry_run else ""))
    return 0


def parse_cast(items):
    m = {}
    for it in items or []:
        if "=" not in it:
            raise K.KitError("--cast 的写法是 说话人=角色名，例如 --cast 旁白=我的声音")
        k, v = it.split("=", 1)
        m[k.strip()] = v.strip()
    return m


def cmd_build(a):
    K.check_speed(a.speed)
    rows = parse(a.script)
    allowed = load_tags(a.tags)
    bad = unknown_labels(rows, allowed)
    if bad:
        raise K.KitError("这些标签不在标签表里：%s；先运行 check 看最接近的写法" % "、".join("第%d句 %s" % (n, lb) for n, lb, _ in bad))
    cast = parse_cast(a.cast)
    K.require_key(a.dry_run)
    vmap = {}
    for r in rows:
        who = r["speaker"]
        if who not in vmap:
            vmap[who] = ["--dry-run"] if a.dry_run else K.voice_args(cast.get(who) or a.voice, None)
    cache = os.path.join(a.output, "cache")
    os.makedirs(os.path.join(a.output, "lines"), exist_ok=True)
    track, cur, man, lrc = K.silence(0), 0.0, [], []
    for r in rows:
        labels = r["labels"] or ([a.default_label] if a.default_label else [])
        parts = [K.generate(s, vmap[r["speaker"]], cache, a.dry_run, model=a.model, speed=a.speed, tags=labels or None,
                            language=a.language, label="%d/%d %s" % (r["n"], len(rows), "+".join(labels) or "无标签"))
                 for s in K.sentences(r["text"])]
        pcm = parts[0]
        for p in parts[1:]:
            pcm += K.silence(0.15) + p
        K.write_wav(os.path.join(a.output, "lines", "%02d.wav" % r["n"]), pcm)
        if r["n"] > 1:
            gap = a.para_gap if r["newpara"] else a.gap
            track += K.silence(gap)
            cur += gap
        man.append([r["n"], r["speaker"], "+".join(labels), round(cur, 2), round(K.duration(pcm), 2), r["text"]])
        lrc.append((cur, cur + K.duration(pcm), ("%s：" % r["speaker"] if r["speaker"] else "") + r["text"]))
        track += pcm
        cur += K.duration(pcm)
    K.write_wav(os.path.join(a.output, "full.wav"), K.normalize(track, a.peak))
    K.write_lrc(os.path.join(a.output, "full.lrc"), lrc, "emotion-tag-voiceover")
    with open(os.path.join(a.output, "manifest.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["编号", "说话人", "标签", "开始秒", "时长秒", "台词"])
        w.writerows(man)
    print("%d 句 → %s/full.wav（全长 %d:%04.1f）、lines/、manifest.csv、full.lrc%s" % (
        len(rows), a.output, int(K.duration(track) // 60), K.duration(track) % 60,
        "  [dry-run：占位提示音，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "s.txt")
    open(p, "w", encoding="utf-8").write("# c\n旁白：[平静]夜深了。\n小满：【着急】[叹气]你来了？\n\n无标签的一句。\n")
    rows = parse(p)
    assert [r["speaker"] for r in rows] == ["旁白", "小满", ""], rows
    assert rows[1]["labels"] == ["着急", "叹气"] and rows[1]["text"] == "你来了？" and rows[2]["newpara"]
    assert unknown_labels(rows, ["平静", "着急", "叹气"]) == []
    assert unknown_labels(rows, ["平静", "着急"])[0][1] == "叹气"
    t = os.path.join(d, "caps.json")
    json.dump({"modes": [{"tags": [{"label": "甲"}, {"label": "乙"}]}]}, open(t, "w", encoding="utf-8"), ensure_ascii=False)
    assert load_tags(t) == ["乙", "甲"] or load_tags(t) == sorted(["甲", "乙"])
    x = argparse.Namespace(script=p, tags=None, output=d + "/o", voice=None, cast=None, default_label=None, gap=0.4, para_gap=0.9,
                           model=None, speed=None, language=None, peak=-1.0, dry_run=True)
    cmd_build(x)
    assert os.path.exists(d + "/o/full.wav") and os.path.exists(d + "/o/manifest.csv")
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="emotion_tags.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    c = s.add_parser("check")
    c.add_argument("script")
    c.add_argument("--tags", help="label list (one per line) or capabilities JSON")
    c.set_defaults(fn=cmd_check)

    def common(x):
        x.add_argument("-o", "--output", default="emotion_out")
        x.add_argument("--tags", help="label list (one per line) or capabilities JSON")
        x.add_argument("--voice", help="exact role name in your account")
        x.add_argument("--actor-id")
        x.add_argument("--language")
        x.add_argument("--speed", type=float, help="0.25-4")
        x.add_argument("--model", choices=("expressive", "standard"))
        x.add_argument("--peak", type=float, default=-1.0)
        x.add_argument("--dry-run", action="store_true", help="offline: placeholder tones, no key, no API call")

    au = s.add_parser("audition")
    au.add_argument("text")
    au.add_argument("--labels", required=True, help="comma separated labels to compare")
    common(au)
    au.set_defaults(fn=cmd_audition)
    b = s.add_parser("build")
    b.add_argument("script")
    b.add_argument("--cast", action="append", help="speaker=role name, repeatable")
    b.add_argument("--default-label", help="label for lines that have none")
    b.add_argument("--gap", type=float, default=0.4, help="pause between lines, seconds")
    b.add_argument("--para-gap", type=float, default=0.9, help="pause at an empty line, seconds")
    common(b)
    b.set_defaults(fn=cmd_build)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
