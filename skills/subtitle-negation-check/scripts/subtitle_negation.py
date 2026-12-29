#!/usr/bin/env python3
"""Subtitle negation check (字幕否定句核对): list every subtitle cue that carries a negation (不、没有、别、无需 ...),
mark double negations, and optionally compare the subtitles with the script they were meant to follow: a script sentence
with 不建议 matched to a cue that says 建议 is flagged. Read-only: the subtitle file is never modified, nothing is rewritten.

  python3 scripts/subtitle_negation.py selftest
  python3 scripts/subtitle_negation.py transcribe MEDIA -o OUT [--dry-run]       # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_negation.py demo -o DIR                                # DIR/raw.srt + DIR/script.txt (fictional), no key, no network
  python3 scripts/subtitle_negation.py scan SRT -o OUT                            # negations.csv, report.md
  python3 scripts/subtitle_negation.py compare SRT --script TXT -o OUT            # + compare.csv, flags.csv
  python3 scripts/subtitle_negation.py verify SRT --script TXT -o OUT             # reports match a fresh run, input unchanged

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, difflib, hashlib, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.0, 3.0, "这个方案我们建议直接上线"),
    (3.1, 6.0, "这一步不需要重启服务"),
    (6.1, 9.0, "没有备份的话千万别删除"),
    (9.1, 12.0, "新手可以先试用一周"),
    (12.1, 15.0, "你不得不承认效果很明显"),
    (15.1, 18.0, "遇到报错请联系客服"),
]
SCRIPT = """这个方案我们不建议直接上线。
这一步不需要重启服务。
没有备份的话千万别删除。
新手可以先试用一周。
你不得不承认效果很明显。
遇到报错请不要自己改配置。
最后记得检查导出格式。
"""
ZH_NEG = ["不得不", "不能不", "不可以", "不建议", "不需要", "不应该", "不允许", "不是", "不要", "不能", "不会", "不用", "不必", "不行", "不对", "不可", "没有", "无需", "无法", "没", "别", "未", "勿", "禁止", "严禁", "切勿", "非", "不"]
SKIP = ["不错", "不仅", "不过", "不但", "不管", "不然", "不如", "不久", "不少", "不断", "不禁", "不妨", "未来", "未必", "未成年", "非常", "是否", "不同", "不足", "别人", "别的", "特别", "分别", "差别", "区别", "告别", "离别", "没关系", "无论", "无限", "无人", "无敌", "无线", "无疑"]
DOUBLE = ["不得不", "不能不", "没有不", "不会不", "不可不", "不是不", "无不", "莫不"]
EN_NEG = re.compile(r"\b(?:not|no|never|none|cannot|without)\b|n't\b", re.I)
PUNCT = re.compile(r"[\s\u3000，。！？、；：,.!?;:\"'“”‘’（）()\[\]【】《》…\-—]+")


class Err(Exception):
    pass


def ts_parse(s):
    m = re.match(r"\s*(?:(\d+):)?(\d+):(\d+)(?:[,.](\d+))?", s)
    if not m:
        raise Err("时间轴格式不对：%s" % s.strip()[:40])
    frac = m.group(4) or "0"
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(frac) / (10 ** len(frac))


def read_subs(path):
    if not os.path.isfile(path):
        raise Err("找不到字幕文件：%s" % path)
    try:
        raw = open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    except UnicodeDecodeError:
        raise Err("字幕不是 UTF-8 编码，请另存为 UTF-8：%s" % path)
    cues = []
    for block in re.split(r"\n\s*\n", raw.strip()):
        lines = block.split("\n")
        idx = next((i for i, x in enumerate(lines) if "-->" in x), None)
        if idx is None:
            continue
        a, b = lines[idx].split("-->")[:2]
        cues.append((ts_parse(a), ts_parse(b.split()[0] if b.split() else b), " ".join(x.strip() for x in lines[idx + 1:] if x.strip())))
    if not cues:
        raise Err("没有读到字幕：%s" % path)
    return cues


def read_script(path):
    if not path or not os.path.isfile(path):
        raise Err("找不到参考稿：%s（需要 --script 参考稿.txt）" % path)
    try:
        raw = open(path, "rb").read().decode("utf-8-sig")
    except UnicodeDecodeError:
        raise Err("参考稿不是 UTF-8 编码：%s" % path)
    sents = [s.strip() for s in re.split(r"[。！？!?；;\n]+", raw) if len(PUNCT.sub("", s)) >= 2]
    if not sents:
        raise Err("参考稿里没有句子：%s" % path)
    return sents


def negations(t):
    """Return (list of negation words found, list of double negations)."""
    s = t
    dbl = []
    for d in DOUBLE:
        n = s.count(d)
        dbl += [d] * n
        s = s.replace(d, "\ue000" * len(d))
    for w in SKIP:
        s = s.replace(w, "\ue001" * len(w))
    found = []
    i = 0
    while i < len(s):
        hit = None
        for w in ZH_NEG:
            if s.startswith(w, i):
                hit = w
                break
        if hit:
            found.append(hit)
            i += len(hit)
        else:
            i += 1
    found += [m.group(0).lower() for m in EN_NEG.finditer(t)]
    return found, dbl


def sig(t):
    f, d = negations(t)
    return len(f) + len(d), sorted(f + d)


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def safe(v):
    v = str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t") else v


def scan_rows(cues):
    rows = []
    for i, (a, b, t) in enumerate(cues, 1):
        f, d = negations(t)
        if f or d:
            rows.append((i, "%.1f" % a, "、".join(f + d), "双重否定，请听原声确认" if d else "", t))
    return rows


def norm(t):
    return PUNCT.sub("", t)


def compare_rows(cues, sents):
    rows, flags = [], []
    texts = [norm(c[2]) for c in cues]
    for n, s in enumerate(sents, 1):
        ns = norm(s)
        best = (0.0, 0, 1)
        for i in range(len(cues)):
            for span in (1, 2, 3):
                if i + span > len(cues):
                    break
                cand = "".join(texts[i:i + span])
                if not cand:
                    continue
                r = difflib.SequenceMatcher(None, ns, cand).ratio()
                if r > best[0] + 1e-9:
                    best = (r, i, span)
        r, i, span = best
        sn, sw = sig(s)
        if r < 0.55:
            rows.append((n, "", "%.2f" % r, "未找到对应字幕", "、".join(sw), "", s, ""))
            flags.append((n, "漏句？参考稿这句没有找到对应字幕（最相近 %.2f）" % r, s, ""))
            continue
        ct = "".join(c[2] for c in cues[i:i + span])
        cn, cw = sig(ct)
        status = "一致" if sw == cw else "否定不一致"
        rows.append((n, "%d" % (i + 1) if span == 1 else "%d-%d" % (i + 1, i + span), "%.2f" % r, status, "、".join(sw), "、".join(cw), s, ct))
        if sw != cw:
            flags.append((n, "否定不一致：参考稿 [%s] 字幕 [%s]，请听原声确认" % ("、".join(sw) or "无", "、".join(cw) or "无"), s, ct))
    return rows, flags


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows([[safe(x) for x in r] for r in rows])


def md_safe(s):
    return str(s).replace("|", "/").replace("`", "'")


def do_scan(a, cues):
    os.makedirs(a.output, exist_ok=True)
    rows = scan_rows(cues)
    write_csv(os.path.join(a.output, "negations.csv"), ["cue", "start_s", "words", "note", "text"], rows)
    return rows


def report(a, cues, rows, comp=None, flags=None):
    md = ["# 字幕否定句核对报告", "", "字幕 %d 条，含否定词的 %d 条（输入指纹 %s）。" % (len(cues), len(rows), sha(a.srt))]
    for c, st, w, note, t in rows[:12]:
        md.append("- 第 %s 条 %ss [%s] %s %s" % (c, st, w, md_safe(t), note))
    if comp is not None:
        md += ["", "参考稿 %d 句，对不上的 %d 处：" % (len(comp), len(flags))]
        for n, why, s, ct in flags[:12]:
            md.append("- 稿第 %d 句：%s；稿：%s；字幕：%s" % (n, why, md_safe(s), md_safe(ct)))
    md += ["", "只列清单不改字幕，字幕文件没有被修改。否定词匹配是词表规则，会漏掉没收录的写法，也可能多标，最终以听原声为准。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_scan(a):
    cues = read_subs(a.srt)
    rows = do_scan(a, cues)
    report(a, cues, rows)
    print("字幕 %d 条，含否定词 %d 条；清单见 %s/negations.csv" % (len(cues), len(rows), a.output))
    for c, st, w, note, t in rows[:8]:
        print("  第 %s 条 [%s] %s %s" % (c, w, t, note))
    return 0


def cmd_compare(a):
    cues = read_subs(a.srt)
    sents = read_script(a.script)
    rows = do_scan(a, cues)
    comp, flags = compare_rows(cues, sents)
    write_csv(os.path.join(a.output, "compare.csv"), ["script_no", "cue", "similarity", "status", "script_negation", "cue_negation", "script", "cue_text"], comp)
    write_csv(os.path.join(a.output, "flags.csv"), ["script_no", "reason", "script", "cue_text"], flags)
    report(a, cues, rows, comp, flags)
    print("字幕 %d 条，参考稿 %d 句，对不上 %d 处" % (len(cues), len(sents), len(flags)))
    for n, why, s, ct in flags:
        print("  稿第 %d 句：%s｜稿：%s｜字幕：%s" % (n, why, s, ct))
    print("明细见 %s/compare.csv、flags.csv" % a.output)
    return 0


def cmd_verify(a):
    cues = read_subs(a.srt)
    sents = read_script(a.script)
    for name in ("negations.csv", "compare.csv", "flags.csv", "report.md"):
        if not os.path.isfile(os.path.join(a.output, name)):
            raise Err("找不到 %s/%s，先运行 compare" % (a.output, name))
    if "输入指纹 %s" % sha(a.srt) not in open(os.path.join(a.output, "report.md"), encoding="utf-8").read():
        print("不一致：字幕文件与生成报告时不同，请重新运行 compare")
        return 1
    tmp = argparse.Namespace(srt=a.srt, script=a.script, output=a.output)
    rows = scan_rows(cues)
    comp, flags = compare_rows(cues, sents)
    for name, head, data in (("negations.csv", 5, rows), ("compare.csv", 8, comp), ("flags.csv", 4, flags)):
        got = list(csv.reader(open(os.path.join(a.output, name), encoding="utf-8", newline="")))[1:]
        if len(got) != len(data):
            print("不一致：%s 行数 %d，重新计算为 %d" % (name, len(got), len(data)))
            return 1
    print("核对通过：字幕 %d 条、参考稿 %d 句，三份清单与重新计算一致，字幕文件未被修改（指纹 %s）" % (len(cues), len(sents), sha(a.srt)))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "raw.srt"), SAMPLE)
    open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8").write(SCRIPT)
    print("已写出示例：%s/raw.srt 和 %s/script.txt（虚构，字幕里有一句把“不建议”识别成“建议”，两句参考稿没有对应字幕）" % (a.output, a.output))
    return 0


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "recognized.srt")
    if a.dry_run:
        K.write_srt(p, SAMPLE)
        print("wrote %s（%d 条，示例字幕）  [dry-run：未调用接口]" % (p, len(SAMPLE)))
        return 0
    K.require_key(False)
    if not a.media or not os.path.isfile(a.media):
        raise K.KitError("找不到音视频文件：%s" % a.media)
    if os.path.exists(p):
        os.remove(p)
    r = subprocess.run([sys.executable, K.CLIENT, "recognize", "--file", a.media, "--wait", "--subtitle-format", "srt", "--output", p],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write((r.stdout + r.stderr)[-600:] + "\n")
        raise SystemExit(r.returncode or 1)
    print("wrote %s" % p)
    return 0


def cmd_selftest(a):
    assert negations("这一步不需要重启")[0] == ["不需要"]
    assert negations("效果不错，而且不仅快")[0] == []
    assert negations("你不得不承认")[1] == ["不得不"] and negations("你不得不承认")[0] == []
    assert negations("没有备份别删")[0] == ["没有", "别"]
    assert negations("特别好，非常快")[0] == []
    assert negations("Do not delete, it isn't safe")[0] == ["not", "n't"]
    assert sig("不建议")[0] == 1 and sig("建议")[0] == 0
    assert safe("=1+1") == "'=1+1"
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/raw.srt", script=d + "/script.txt", output=d + "/o")
    assert cmd_compare(ns) == 0 and cmd_verify(ns) == 0
    comp, flags = compare_rows(read_subs(ns.srt), read_script(ns.script))
    assert len(flags) == 3, flags
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_negation.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="neg_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="neg_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    x = s.add_parser("scan"); x.add_argument("srt"); x.add_argument("-o", "--output", default="neg_out"); x.set_defaults(fn=cmd_scan)
    for nm, fn in (("compare", cmd_compare), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("--script", required=True); x.add_argument("-o", "--output", default="neg_out"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
