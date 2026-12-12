#!/usr/bin/env python3
"""Multi-language subtitle pack (多语言字幕交付包): check every language's SRT against the base language, then pack only the ones that pass.

  python3 scripts/subtitle_pack.py selftest
  python3 scripts/subtitle_pack.py demo -o OUT                    # writes four demo SRT files, no key, no network
  python3 scripts/subtitle_pack.py transcribe MEDIA -o OUT [--lang zh-CN] [--dry-run]
  python3 scripts/subtitle_pack.py check DIR [--base zh-CN] [--tol 0.5] [--max-width 84] [--max-cps 20] [--strict] [-o OUT]
  python3 scripts/subtitle_pack.py pack DIR -o OUT [--base zh-CN] [--allow-warn] [--tol 0.5]

Files in DIR are named NAME.LANG.srt (for example ep01.zh-CN.srt, ep01.en.srt). The language code is the part before .srt.
check compares each language with the base language (--base, default: the first language in alphabetical order):
  FAIL  cue count differs from the base, an empty cue, overlapping cues, or a start time more than --tol seconds from the
        base cue with the same number, or the file is not readable as UTF-8 / GB18030
  WARN  a line wider than --max-width (CJK characters count 2, others 1), or reading speed above --max-cps characters per second
  PASS  none of the above
It writes OUT/pack_report.md and OUT/pack_report.csv (default OUT is pack_check) and exits 0 unless --strict is given and
something FAILs. pack copies the PASS files (and WARN files with --allow-warn) into OUT/subtitles/ as UTF-8 without BOM and
LF line ends, writes manifest.csv with cue counts and SHA256, and zips them to OUT/subtitles_pack.zip.
It does not translate, retime, or judge translation quality; "same cue count and start times" only means the files line up.
transcribe calls the official client's recognize (srt) and needs a key; --dry-run needs neither a key nor a network.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, hashlib, os, re, shutil, subprocess, sys, unicodedata, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
ARROW = re.compile(r"(\d+:\d+:\d+[,.]\d+)\s*-->\s*(\d+:\d+:\d+[,.]\d+)")
LANG = re.compile(r"^[A-Za-z]{2,3}(-[A-Za-z0-9]{2,8})*$")
DEMO = {
    "zh-CN": [(0.0, 3.0, ["大家好，欢迎来到今天的节目。"]), (3.2, 6.5, ["今天我们聊聊字幕交付。"]), (6.8, 10.0, ["每个语言要单独验收。"]),
              (10.4, 13.0, ["合格一个，导出一个。"]), (13.4, 16.5, ["最后打包带走。"]), (17.0, 20.0, ["谢谢收看，下期再见。"])],
    "en": [(0.0, 3.0, ["Hello and welcome to today's show."]), (3.2, 6.5, ["Today we talk about subtitle delivery."]), (6.8, 10.0, ["Each language is checked on its own."]),
           (10.4, 13.0, ["One passes, one is exported."]), (13.4, 16.5, ["Finally, pack them up."]), (17.0, 20.0, ["Thanks for watching, see you next time."])],
    "ja": [(0.0, 3.0, ["皆さん、こんにちは。"]), (3.2, 6.5, ["今日は字幕の納品についてです。"]), (6.8, 10.0, ["言語ごとに確認します。"]),
           (10.4, 13.0, ["合格したものから書き出します。"]), (13.4, 16.5, ["最後にまとめて持ち帰ります。"])],
    "fr": [(0.0, 3.0, ["Bonjour et bienvenue dans l'émission."]), (3.2, 6.5, ["Aujourd'hui, la livraison des sous-titres."]), (7.9, 11.1, ["Chaque langue est vérifiée séparément."]),
           (11.5, 14.1, ["Une langue validée, une langue exportée."]), (14.5, 17.6, ["Pour finir, on emballe tout, ce qui prend un peu de temps à expliquer en détail ici."]), (18.1, 21.1, ["Merci d'avoir regardé, à bientôt."])],
}
SAMPLE = [(a, b, " ".join(t)) for a, b, t in DEMO["zh-CN"]]


def sec(s):
    h, m, r = s.replace(",", ".").split(":")
    return int(h) * 3600 + int(m) * 60 + float(r)


def decode(raw, path):
    for enc in ("utf-8-sig", "gb18030"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    raise K.KitError("%s 既不是 UTF-8 也不是 GB18030，请另存为 UTF-8。" % path)


def parse(txt, path="字幕"):
    lines = txt.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    heads = [i for i, l in enumerate(lines) if ARROW.search(l)]
    if not heads:
        raise K.KitError("没有读到时间轴行（形如 00:00:01,000 --> 00:00:02,000）：%s 不是 SRT 文件。" % path)
    cues = []
    for n, h in enumerate(heads):
        end = heads[n + 1] if n + 1 < len(heads) else len(lines)
        if n + 1 < len(heads) and end - 1 > h and re.fullmatch(r"\s*\d+\s*", lines[end - 1]):
            end -= 1
        m = ARROW.search(lines[h])
        cues.append((sec(m.group(1)), sec(m.group(2)), [l.strip() for l in lines[h + 1:end] if l.strip()]))
    return cues


def width(s):
    return sum(2 if unicodedata.east_asian_width(c) in "WF" else 1 for c in s)


def visible(s):
    return len(re.sub(r"\s", "", s))


def list_langs(folder):
    if not os.path.isdir(folder):
        raise K.KitError("找不到文件夹：%s" % folder)
    out, bad = {}, []
    for f in sorted(os.listdir(folder)):
        if not f.lower().endswith(".srt"):
            continue
        parts = f[:-4].rsplit(".", 1)
        if len(parts) == 2 and LANG.match(parts[1]):
            out[parts[1]] = f
        else:
            bad.append(f)
    return out, bad


def check_one(cues, base, tol, max_width, max_cps):
    fails, warns = [], []
    if base is not None and len(cues) != len(base):
        fails.append("条数 %d，基准语言 %d" % (len(cues), len(base)))
    empty = [i for i, c in enumerate(cues, 1) if not c[2]]
    if empty:
        fails.append("空字幕第 %s 条" % ",".join(map(str, empty[:8])))
    over = [i for i in range(1, len(cues)) if cues[i][0] < cues[i - 1][1] - 1e-6]
    if over:
        fails.append("时间重叠 %d 处（第 %s 条起）" % (len(over), ",".join(str(i + 1) for i in over[:5])))
    if base is not None:
        off = [i + 1 for i in range(min(len(cues), len(base))) if abs(cues[i][0] - base[i][0]) > tol]
        if off:
            fails.append("开始时间与基准相差超过 %.1f 秒：%d 条（第 %s 条起）" % (tol, len(off), ",".join(map(str, off[:5]))))
    wide = [i for i, c in enumerate(cues, 1) if any(width(l) > max_width for l in c[2])]
    if wide:
        warns.append("行宽超过 %d：第 %s 条" % (max_width, ",".join(map(str, wide[:6]))))
    fast = [i for i, c in enumerate(cues, 1) if c[1] > c[0] and visible("".join(c[2])) / (c[1] - c[0]) > max_cps]
    if fast:
        warns.append("读速超过每秒 %g 字：第 %s 条" % (max_cps, ",".join(map(str, fast[:6]))))
    return fails, warns


def run_check(a):
    langs, bad = list_langs(a.folder)
    if not langs:
        raise K.KitError("文件夹里没有形如 名称.语言.srt 的文件（例如 ep01.zh-CN.srt、ep01.en.srt）：%s" % a.folder)
    base_lang = a.base or sorted(langs)[0]
    if base_lang not in langs:
        raise K.KitError("基准语言 %s 不在文件夹里，现有：%s" % (base_lang, "、".join(sorted(langs))))
    data, rows = {}, []
    for lang, f in sorted(langs.items()):
        raw = open(os.path.join(a.folder, f), "rb").read()
        try:
            data[lang] = parse(decode(raw, f), f)
        except K.KitError as e:
            data[lang] = None
            rows.append(dict(lang=lang, file=f, cues=0, status="FAIL", notes=str(e)))
    if data[base_lang] is None:
        raise K.KitError("基准语言文件读不了：%s" % langs[base_lang])
    for lang, f in sorted(langs.items()):
        if data[lang] is None:
            continue
        fails, warns = check_one(data[lang], None if lang == base_lang else data[base_lang], a.tol, a.max_width, a.max_cps)
        st = "FAIL" if fails else ("WARN" if warns else "PASS")
        rows.append(dict(lang=lang, file=f, cues=len(data[lang]), status=st, notes="；".join(fails + warns) or "通过"))
    rows.sort(key=lambda r: r["lang"])
    return base_lang, rows, bad


def write_report(out, folder, base_lang, rows, bad):
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "pack_report.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["lang", "file", "cues", "status", "notes"])
        for r in rows:
            w.writerow([r["lang"], r["file"], r["cues"], r["status"], r["notes"]])
    with open(os.path.join(out, "pack_report.md"), "w", encoding="utf-8") as f:
        f.write("# 多语言字幕验收报告\n\n文件夹：%s；基准语言：%s\n\n| 语言 | 文件 | 条数 | 结果 | 说明 |\n|---|---|---|---|---|\n" % (folder, base_lang))
        for r in rows:
            f.write("| %s | %s | %d | %s | %s |\n" % (r["lang"], r["file"], r["cues"], r["status"], r["notes"]))
        if bad:
            f.write("\n文件名里没有语言代码、已跳过：%s\n" % "、".join(bad))


def show(base_lang, rows, bad):
    print("基准语言 %s，共 %d 个语言" % (base_lang, len(rows)))
    for r in rows:
        print("  %-6s %-4s %3d 条  %s" % (r["lang"], r["status"], r["cues"], r["notes"]))
    if bad:
        print("  跳过（文件名里没有语言代码）：%s" % "、".join(bad))
    n = lambda s: sum(r["status"] == s for r in rows)
    print("通过 %d，提醒 %d，不合格 %d" % (n("PASS"), n("WARN"), n("FAIL")))


def cmd_check(a):
    base_lang, rows, bad = run_check(a)
    show(base_lang, rows, bad)
    write_report(a.output, a.folder, base_lang, rows, bad)
    print("wrote %s、%s" % (os.path.join(a.output, "pack_report.md"), os.path.join(a.output, "pack_report.csv")))
    return 1 if a.strict and any(r["status"] == "FAIL" for r in rows) else 0


def cmd_pack(a):
    base_lang, rows, bad = run_check(a)
    show(base_lang, rows, bad)
    ok = {"PASS", "WARN"} if a.allow_warn else {"PASS"}
    keep = [r for r in rows if r["status"] in ok]
    if not keep:
        raise K.KitError("没有可以打包的语言：先按 check 的说明修好，或对只有提醒的语言加 --allow-warn。")
    sub = os.path.join(a.output, "subtitles")
    shutil.rmtree(sub, ignore_errors=True)
    os.makedirs(sub)
    man = []
    for r in keep:
        txt = decode(open(os.path.join(a.folder, r["file"]), "rb").read(), r["file"]).replace("\r\n", "\n").replace("\r", "\n")
        data = txt.encode("utf-8")
        open(os.path.join(sub, r["file"]), "wb").write(data)
        man.append([r["file"], r["lang"], r["cues"], r["status"], hashlib.sha256(data).hexdigest()])
    with open(os.path.join(a.output, "manifest.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["file", "lang", "cues", "status", "sha256"])
        w.writerows(man)
    write_report(a.output, a.folder, base_lang, rows, bad)
    z = os.path.join(a.output, "subtitles_pack.zip")
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        for m in man:
            zf.write(os.path.join(sub, m[0]), m[0])
        zf.write(os.path.join(a.output, "manifest.csv"), "manifest.csv")
    skipped = [r["lang"] for r in rows if r["status"] not in ok]
    print("已打包 %d 个语言：%s" % (len(keep), "、".join(r["lang"] for r in keep)))
    print("未打包 %d 个语言：%s" % (len(skipped), "、".join(skipped) or "无"))
    print("wrote %s、%s" % (os.path.join(a.output, "manifest.csv"), z))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    for lang, cues in DEMO.items():
        K.write_srt(os.path.join(a.output, "ep01.%s.srt" % lang), [(x, y, "\n".join(t)) for x, y, t in cues])
    print("wrote %s（ep01.zh-CN.srt、ep01.en.srt、ep01.ja.srt、ep01.fr.srt，示例字幕：日语少一条，法语后半段时间偏了）" % a.output)
    return 0


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "transcript.%s.srt" % a.lang)
    if a.dry_run:
        K.write_srt(p, SAMPLE)
        print("wrote %s（%d 条，示例字幕）  [dry-run：未调用接口]" % (p, len(SAMPLE)))
        return 0
    K.require_key(False)
    if not a.media or not os.path.isfile(a.media):
        raise K.KitError("找不到音视频文件：%s" % a.media)
    r = subprocess.run([sys.executable, K.CLIENT, "recognize", "--file", a.media, "--wait", "--subtitle-format", "srt", "--output", p], capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write((r.stdout + r.stderr)[-600:] + "\n")
        return r.returncode or 1
    print("wrote %s" % p)
    return 0


def cmd_selftest(a):
    zh = [(x, y, t) for x, y, t in DEMO["zh-CN"]]
    f, w = check_one(DEMO["en"], zh, 0.5, 84, 20)
    assert not f and not w, (f, w)
    f, w = check_one(DEMO["ja"], zh, 0.5, 84, 20)
    assert any("条数" in x for x in f), f
    f, w = check_one(DEMO["fr"], zh, 0.5, 40, 20)
    assert any("开始时间" in x for x in f) and w, (f, w)
    assert width("你好a") == 5 and visible("a b") == 2
    assert parse("1\n00:00:01,000 --> 00:00:02,000\nhi\n\n2\n00:00:03,000 --> 00:00:04,500\nx\ny\n")[1][2] == ["x", "y"]
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_pack.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo")
    d.add_argument("-o", "--output", default="pack_demo")
    d.set_defaults(fn=cmd_demo)
    t = s.add_parser("transcribe")
    t.add_argument("media", nargs="?")
    t.add_argument("-o", "--output", default="pack_in")
    t.add_argument("--lang", default="zh-CN")
    t.add_argument("--dry-run", action="store_true")
    t.set_defaults(fn=cmd_transcribe)
    for name, fn in (("check", cmd_check), ("pack", cmd_pack)):
        c = s.add_parser(name)
        c.add_argument("folder")
        c.add_argument("-o", "--output", default="pack_check" if name == "check" else "pack_out")
        c.add_argument("--base")
        c.add_argument("--tol", type=float, default=0.5)
        c.add_argument("--max-width", type=int, default=84)
        c.add_argument("--max-cps", type=float, default=20.0)
        if name == "check":
            c.add_argument("--strict", action="store_true")
        else:
            c.add_argument("--allow-warn", action="store_true")
        c.set_defaults(fn=fn)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
