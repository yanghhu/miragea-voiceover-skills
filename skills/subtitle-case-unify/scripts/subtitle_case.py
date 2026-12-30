#!/usr/bin/env python3
"""Subtitle English-case unifier (字幕英文大小写统一): speech recognition writes brand names and acronyms in inconsistent case (chatgpt, Github, IPHONE, mp4).
This tool rewrites only terms found in a built-in list (plus an optional terms file) to one canonical spelling, and FLAGS all-caps shouting lines.
It is NOT a spell checker: terms outside the list are left alone. Timing never changes and the input file is never modified.

  python3 scripts/subtitle_case.py selftest
  python3 scripts/subtitle_case.py transcribe MEDIA -o OUT [--dry-run]   # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_case.py demo -o DIR                            # DIR/raw.srt (fictional), no key, no network
  python3 scripts/subtitle_case.py scan SRT -o OUT                        # report only: changes.csv, flags.csv, report.md
  python3 scripts/subtitle_case.py fix SRT -o OUT                         # also writes OUT/fixed.srt (canonical case)
  python3 scripts/subtitle_case.py verify SRT -o OUT                      # fixed.srt matches a fresh fix, all times unchanged

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
CANON = ["ChatGPT", "OpenAI", "GitHub", "YouTube", "TikTok", "iPhone", "iPad", "iOS", "macOS", "WeChat", "LinkedIn", "PowerPoint", "JavaScript",
         "TypeScript", "PDF", "API", "SRT", "MP3", "MP4", "WAV", "URL", "HTML", "CSS", "GPU", "CPU", "USB", "Wi-Fi"]
ALIAS = {"wifi": "Wi-Fi", "chat gpt": "ChatGPT", "you tube": "YouTube", "tik tok": "TikTok", "power point": "PowerPoint"}
SAMPLE = [
    (0.0, 2.5, "今天用 chatgpt 帮忙写口播稿"),
    (2.6, 5.5, "素材放在 github 上，下载 Github 仓库"),
    (5.6, 8.5, "手机用 IPHONE 和 ipad 都可以"),
    (8.6, 12.0, "导出 mp4 和 Srt 两个文件"),
    (12.1, 15.0, "家里的 wifi 比较慢"),
    (15.1, 18.0, "SUBSCRIBE NOW AND SHARE"),
    (18.1, 21.0, "已经是规范的 ChatGPT 写法"),
]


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


def load_terms(path):
    terms = list(CANON)
    if path:
        if not os.path.isfile(path):
            raise Err("找不到术语表：%s" % path)
        for line in open(path, encoding="utf-8-sig").read().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and line not in terms:
                terms.append(line)
    table = {t.lower(): t for t in terms}
    table.update(ALIAS)
    keys = sorted(table, key=len, reverse=True)
    pat = re.compile(r"(?<![A-Za-z0-9])(" + "|".join(re.escape(k).replace(r"\ ", r"\s+") for k in keys) + r")(?![A-Za-z0-9])", re.I)
    return table, pat


def analyse(cues, terms=None):
    """returns (fixed cues, changes, flags, styles). Only terms in the table are rewritten."""
    table, pat = load_terms(terms)
    out, changes, flags, styles = [], [], [], {}
    for i, (a, b, t) in enumerate(cues, 1):
        hits = []

        def rep(m):
            raw = m.group(1)
            canon = table.get(re.sub(r"\s+", " ", raw.lower()))
            styles.setdefault(canon, {}).setdefault(raw, 0)
            styles[canon][raw] += 1
            if canon and canon != raw:
                hits.append("%s→%s" % (raw, canon))
                return canon
            return raw
        new = pat.sub(rep, t)
        words = re.findall(r"[A-Za-z]{2,}", t)
        if len(words) >= 3 and all(w.isupper() for w in words) and not re.search(r"[\u4e00-\u9fff]", t):
            flags.append((i, t[:24], "整句英文全大写，像是识别出的喊话或标题，是否改成正常大小写请人工确认"))
        if hits:
            changes.append((i, "统一写法", t, new, "；".join(hits)[:60]))
        out.append((a, b, new))
    return out, changes, flags, styles


def md_safe(s):
    return s.replace("|", "/").replace("`", "'")


def csv_safe(x):
    x = str(x)
    return "'" + x if x[:1] in "=+-@" else x


def write_report(a, cues, changes, flags, styles):
    os.makedirs(a.output, exist_ok=True)
    srows = []
    for canon, d in sorted(styles.items()):
        srows.append((canon, " / ".join("%s×%d" % (k, v) for k, v in sorted(d.items())), "写法不一致" if len(d) > 1 or canon not in d else "一致"))
    for name, head, rows in (("changes.csv", ["cue", "action", "before", "after", "reason"], changes),
                             ("flags.csv", ["cue", "text", "note"], flags),
                             ("styles.csv", ["term", "forms_found", "status"], srows)):
        with open(os.path.join(a.output, name), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(head)
            w.writerows([[csv_safe(c) for c in r] for r in rows])
    md = ["# 字幕英文大小写统一报告", "", "字幕 %d 条；统一写法 %d 条；标记 %d 处；词表内出现 %d 个词。" % (len(cues), len(changes), len(flags), len(styles)), ""]
    for c, act, b, n, why in changes[:15]:
        md.append("- 第 %d 条：%s → %s" % (c, md_safe(b), md_safe(n)))
    for c, w, note in flags[:10]:
        md.append("- 第 %d 条 标记“%s”：%s" % (c, md_safe(w), note))
    md += ["", "只改内置词表和你提供的术语表里的词，不是拼写检查，表外的词不会被改。字幕时间不变，原字幕没有被修改。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_scan(a):
    cues = read_subs(a.srt)
    out, changes, flags, styles = analyse(cues, a.terms)
    write_report(a, cues, changes, flags, styles)
    print("字幕 %d 条，可统一写法 %d 条，另有 %d 处只标记" % (len(cues), len(changes), len(flags)))
    for c, act, b, n, why in changes[:8]:
        print("  第 %d 条：%s → %s" % (c, b, n))
    for c, w, note in flags[:8]:
        print("  标记 第 %d 条：%s" % (c, note))
    print("明细见 %s/changes.csv、flags.csv、styles.csv" % a.output)
    return 0


def cmd_fix(a):
    cmd_scan(a)
    out = analyse(read_subs(a.srt), a.terms)[0]
    K.write_srt(os.path.join(a.output, "fixed.srt"), out)
    print("已写出 %s/fixed.srt（%d 条）；原文件未改动" % (a.output, len(out)))
    return 0


def cmd_verify(a):
    cues = read_subs(a.srt)
    out = analyse(cues, a.terms)[0]
    p = os.path.join(a.output, "fixed.srt")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 fix" % p)
    got = read_subs(p)
    if len(got) != len(cues):
        print("条数不一致：原 %d 条，fixed.srt %d 条" % (len(cues), len(got)))
        return 1
    r = lambda L: [(round(x, 2), round(y, 2), t) for x, y, t in L]
    if r(out) != r(got):
        print("不一致：fixed.srt 与重新统一的结果不同（原字幕可能改过，请重新 fix）")
        return 1
    if any(round(x[0], 2) != round(y[0], 2) or round(x[1], 2) != round(y[1], 2) for x, y in zip(cues, got)):
        print("时间轴被改动：有起点或终点与原字幕不同")
        return 1
    left = len(analyse(got, a.terms)[1])
    if left:
        print("仍有 %d 条词表内的词写法不规范" % left)
        return 1
    print("核对通过：fixed.srt 共 %d 条，与重新统一一致，所有起止时间不变，词表内的词写法已规范" % len(got))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "raw.srt"), SAMPLE)
    open(os.path.join(a.output, "terms.txt"), "w", encoding="utf-8").write("# 你自己的术语，每行一个规范写法\nCapCut\nWhisper\n")
    print("已写出示例：%s/raw.srt、terms.txt（虚构字幕，英文大小写不统一）" % a.output)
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
    out, ch, fl, st = analyse([(0, 1, "用 chatgpt 和 Github"), (1, 2, "已经是 ChatGPT"), (2, 3, "HELLO WORLD EVERYONE"), (3, 4, "我的iphone很好")])
    assert out[0][2] == "用 ChatGPT 和 GitHub", out[0]
    assert out[1][2] == "已经是 ChatGPT" and len(ch) == 2 and len(fl) == 1
    assert out[3][2] == "我的iPhone很好"
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/raw.srt", output=d + "/o", terms=d + "/terms.txt")
    assert cmd_fix(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_case.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="cs_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="cs_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("scan", cmd_scan), ("fix", cmd_fix), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="cs_out"); x.add_argument("--terms", default=None); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
