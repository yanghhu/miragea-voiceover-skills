#!/usr/bin/env python3
"""Dialogue stems (台词分轨导出): one voiced WAV per line, one same-length stem per role, a cue sheet and a review mix.

  python3 scripts/dialogue_stems.py selftest
  python3 scripts/dialogue_stems.py check SCRIPT.txt [--cast 旁白=角色A --cast 小满=角色B]
  python3 scripts/dialogue_stems.py build SCRIPT.txt -o OUT --voice 默认角色 [--cast 小满=角色B --cast-id 老周=ACTOR_ID]
        [--gap 0.5] [--para-gap 1.0] [--take 1] [--model expressive|standard] [--dry-run]
  python3 scripts/dialogue_stems.py verify OUT

Script format (UTF-8): one line per sentence, `角色：[语气标签] 台词`. Labels in square brackets (or 【】) are sent to the
official client as --tag and must be labels your account offers (see `miragea_audio.py capabilities`); this script never
invents labels. Empty line = new paragraph (longer pause); lines starting with # or // are comments.
Output in OUT/: vo/SPK01_L001_标签_t1.wav (one file per line), stems/SPK01_角色.wav (every role gets a stem of the
same length and the same start, silent where the role does not speak), cue_sheet.csv (line, role, start, end, label,
text, file), mix_review.wav (all stems summed, peak normalised). Roles share one timeline, lines play one after another.
Python 3.9+ standard library only. MIT licence (see LICENSE.txt).
"""
import argparse, array, csv, json, os, re, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
LABEL_RE = re.compile(r"^\s*(?:\[([^\[\]]{1,20})\]|【([^【】]{1,20})】)")
SPEAKER_RE = re.compile(r"^\s*([^\s:：\[\]【】]{1,12})[:：]\s*")
SAFE_RE = re.compile(r"[^\w\u4e00-\u9fff-]+")
SAMPLE = "旁白：夜里十一点。\n小满：[着急] 明天就要上线。\n老周：[叹气] 先回滚。\n\n旁白：两个人沉默了一会儿。\n"


def parse_text(raw):
    rows, newpara = [], False
    for ln in raw.replace("\r", "").split("\n"):
        s = ln.strip()
        if not s:
            newpara = bool(rows)
            continue
        if s.startswith("#") or s.startswith("//"):
            continue
        m = SPEAKER_RE.match(s)
        if not m:
            raise K.KitError("第 %d 条没有「角色：」开头：%s" % (len(rows) + 1, s[:24]))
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
            raise K.KitError("第 %d 条只有角色和标签，没有台词" % (len(rows) + 1))
        rows.append(dict(n=len(rows) + 1, speaker=speaker, labels=labels, text=s, newpara=newpara))
        newpara = False
    if not rows:
        raise K.KitError("台词本里没有可用的行")
    return rows


def parse(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到台词本：%s（示例在 examples/dialogue.txt）" % path)
    return parse_text(open(path, encoding="utf-8-sig").read())


def roles_of(rows):
    out = []
    for r in rows:
        if r["speaker"] not in out:
            out.append(r["speaker"])
    return out


def parse_pairs(items, what):
    out = {}
    for it in items or []:
        if "=" not in it:
            raise K.KitError("%s 要写成 角色=值：%s" % (what, it))
        a, b = it.split("=", 1)
        out[a.strip()] = b.strip()
    return out


def voice_for(role, a, cast, cast_id):
    if a.dry_run:
        return ["--dry-run"]
    return K.voice_args(cast.get(role) or a.voice, cast_id.get(role) or a.actor_id)


def cmd_check(a):
    rows = parse(a.script)
    roles = roles_of(rows)
    cast = parse_pairs(a.cast, "--cast")
    total = 0.0
    print("%d 条台词，%d 个角色：%s" % (len(rows), len(roles), "、".join(roles)))
    for i, role in enumerate(roles, 1):
        mine = [r for r in rows if r["speaker"] == role]
        sec = sum(K.estimate_seconds(r["text"]) for r in mine)
        total += sec
        print("  SPK%02d %-6s %2d 条  约 %.0f 秒  音色：%s" % (i, role, len(mine), sec, cast.get(role, "（默认 --voice）")))
    unknown = [k for k in cast if k not in roles]
    if unknown:
        print("提示：--cast 里的 %s 不在台词本角色中" % "、".join(unknown))
    print("按阅读速度估算总长约 %.0f 秒（不含停顿），实际以生成结果为准" % total)
    return 0


def build_stems(rows, wavs, gap, para_gap):
    """-> (stems {role: array}, cues [(row, start, end)], total_seconds). Lines run one after another."""
    roles = roles_of(rows)
    t, cues, spans = 0.0, [], []
    for r, w in zip(rows, wavs):
        if r["newpara"] and cues:
            t += para_gap
        start = t
        spans.append((r, start, w))
        t += K.duration(w)
        cues.append((r, start, t))
        t += gap
    total = max(0.0, t - gap)
    n = int(round(total * K.RATE)) + 1
    stems = {role: array.array("h", bytes(2 * n)) for role in roles}
    for r, start, w in spans:
        s = stems[r["speaker"]]
        i = int(round(start * K.RATE))
        s[i:i + len(w)] = w[:max(0, len(s) - i)]
    return stems, cues, total


def cmd_build(a):
    K.check_speed(a.speed)
    rows = parse(a.script)
    roles = roles_of(rows)
    cast = parse_pairs(a.cast, "--cast")
    cast_id = parse_pairs(a.cast_id, "--cast-id")
    K.require_key(a.dry_run)
    if not a.dry_run:
        for role in roles:
            voice_for(role, a, cast, cast_id)
    out = a.output
    os.makedirs(out + "/vo", exist_ok=True)
    os.makedirs(out + "/stems", exist_ok=True)
    cache = out + "/cache"
    wavs = []
    for r in rows:
        spk = "SPK%02d" % (roles.index(r["speaker"]) + 1)
        w = K.generate(r["text"], voice_for(r["speaker"], a, cast, cast_id), cache, a.dry_run, model=a.model,
                       speed=a.speed, tags=r["labels"], label="%d/%d %s" % (r["n"], len(rows), r["text"][:14]))
        w = K.normalize(w, -3.0)
        wavs.append(w)
        r["file"] = "vo/%s_L%03d_%s_t%d.wav" % (spk, r["n"], SAFE_RE.sub("", "+".join(r["labels"])) or "none", a.take)
        K.write_wav(out + "/" + r["file"], w)
    stems, cues, total = build_stems(rows, wavs, a.gap, a.para_gap)
    mix = array.array("h", bytes(2 * len(next(iter(stems.values())))))
    stem_files = {}
    for i, role in enumerate(roles, 1):
        name = "stems/SPK%02d_%s.wav" % (i, SAFE_RE.sub("", role) or "role")
        K.write_wav(out + "/" + name, stems[role])
        stem_files[role] = name
        for j, v in enumerate(stems[role]):
            if v:
                mix[j] = max(-32768, min(32767, mix[j] + v))
    K.write_wav(out + "/mix_review.wav", K.normalize(mix, -3.0))
    with open(out + "/cue_sheet.csv", "w", encoding="utf-8-sig", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(["line", "role", "start", "end", "label", "text", "file"])
        for r, s, e in cues:
            cw.writerow([r["n"], r["speaker"], "%.2f" % s, "%.2f" % e, "+".join(r["labels"]), r["text"], r["file"]])
    json.dump({"version": VERSION, "dry_run": bool(a.dry_run), "rate": K.RATE, "seconds": round(total, 2), "stems": stem_files,
               "lines": len(rows)}, open(out + "/stems.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d 条台词、%d 个角色、总长 %.1f 秒 → %s/（vo/ 逐句干声，stems/ 每角色一轨，cue_sheet.csv，mix_review.wav）%s"
          % (len(rows), len(roles), total, out, "  [dry-run：占位音频，未调用接口]" if a.dry_run else ""))
    for r, s, e in cues:
        print("  L%03d %-4s %6.2f-%6.2f  %s" % (r["n"], r["speaker"], s, e, r["file"]))
    return 0


def cmd_verify(a):
    p = a.output + "/stems.json"
    if not os.path.isfile(p):
        raise K.KitError("找不到 %s，请先运行 build" % p)
    man = json.load(open(p, encoding="utf-8"))
    lens = {}
    for role, name in man["stems"].items():
        lens[role] = len(K.read_wav_file(a.output + "/" + name))
    ok = len(set(lens.values())) == 1
    for role, n in lens.items():
        print("  %-6s %.2f 秒" % (role, n / float(K.RATE)))
    rows = list(csv.DictReader(open(a.output + "/cue_sheet.csv", encoding="utf-8-sig")))
    missing = [r["file"] for r in rows if not os.path.isfile(a.output + "/" + r["file"])]
    if missing:
        print("缺少单句文件：%s" % "、".join(missing[:5]))
    ok = ok and not missing
    print("%d 条台词，%d 条分轨，%s" % (len(rows), len(lens), "所有分轨长度一致，单句文件齐全" if ok else "有问题，见上"))
    return 0 if ok else 1


def cmd_selftest(a):
    rows = parse_text(SAMPLE)
    assert [r["speaker"] for r in rows] == ["旁白", "小满", "老周", "旁白"] and rows[1]["labels"] == ["着急"] and rows[3]["newpara"]
    assert roles_of(rows) == ["旁白", "小满", "老周"]
    for bad in ("没有角色", "旁白：", "旁白：[着急]"):
        try:
            parse_text(bad)
            assert False, bad
        except K.KitError:
            pass
    d = tempfile.mkdtemp()
    open(d + "/s.txt", "w", encoding="utf-8").write(SAMPLE)
    import contextlib, io
    ns = argparse.Namespace(script=d + "/s.txt", output=d + "/o", voice=None, actor_id=None, cast=None, cast_id=None, gap=0.5,
                            para_gap=1.0, take=1, model=None, speed=None, dry_run=True)
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_build(ns)
        assert cmd_verify(argparse.Namespace(output=d + "/o")) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="dialogue_stems.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    c = s.add_parser("check"); c.add_argument("script"); c.add_argument("--cast", action="append"); c.set_defaults(fn=cmd_check)
    b = s.add_parser("build"); b.add_argument("script"); b.add_argument("-o", "--output", default="stems_out")
    b.add_argument("--voice", help="默认角色名称（账号里已有的角色）"); b.add_argument("--actor-id")
    b.add_argument("--cast", action="append", help="角色=账号角色名称，可重复，例如 小满=我的声音")
    b.add_argument("--cast-id", action="append", help="角色=账号角色ID，可重复")
    b.add_argument("--gap", type=float, default=0.5); b.add_argument("--para-gap", type=float, default=1.0)
    b.add_argument("--take", type=int, default=1, help="写进文件名的版本号 t1、t2……")
    b.add_argument("--speed", type=float); b.add_argument("--model", choices=("expressive", "standard"))
    b.add_argument("--dry-run", action="store_true"); b.set_defaults(fn=cmd_build)
    v = s.add_parser("verify"); v.add_argument("output"); v.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
