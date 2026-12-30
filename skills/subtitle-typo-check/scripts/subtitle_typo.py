#!/usr/bin/env python3
"""Subtitle typo checker (字幕错别字检查): speech-to-text and hand typing leave a few well-known wrong characters in Chinese subtitles
(以前把“一如既往”写成“一如继往”, “已经”写成“己经”) and mix up 的/地/得. This tool does two things only:
  1. rewrites phrases found in a built-in table of unambiguous wrong spellings (idioms and a few common words) to the standard spelling;
  2. FLAGS (never edits) likely 的/地/得 slips, doubled 的, and words with two accepted forms (做为, 登陆, 帐号).
It is NOT a full proofreader: anything outside the table is left alone. Timing never changes and the input file is never modified.

  python3 scripts/subtitle_typo.py selftest
  python3 scripts/subtitle_typo.py transcribe MEDIA -o OUT [--dry-run]   # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_typo.py demo -o DIR                            # DIR/raw.srt (fictional), no key, no network
  python3 scripts/subtitle_typo.py scan SRT -o OUT                        # report only: changes.csv, flags.csv, report.md
  python3 scripts/subtitle_typo.py fix SRT -o OUT                         # also writes OUT/fixed.srt
  python3 scripts/subtitle_typo.py verify SRT -o OUT                      # fixed.srt matches a fresh fix, all times unchanged

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
FIX = {
    "一如继往": "一如既往", "迫不急待": "迫不及待", "变本加利": "变本加厉", "谈笑风声": "谈笑风生", "自抱自弃": "自暴自弃",
    "一愁莫展": "一筹莫展", "走头无路": "走投无路", "默守成规": "墨守成规", "世外桃园": "世外桃源", "悬梁刺骨": "悬梁刺股",
    "防不甚防": "防不胜防", "名符其实": "名副其实", "不径而走": "不胫而走", "在接再厉": "再接再厉", "趋之若骛": "趋之若鹜",
    "美仑美奂": "美轮美奂", "滥芋充数": "滥竽充数", "按步就班": "按部就班", "出奇不意": "出其不意", "不可思意": "不可思议",
    "振耳欲聋": "震耳欲聋", "甘败下风": "甘拜下风", "惊慌失错": "惊慌失措", "谈何容宜": "谈何容易", "蛛丝蚂迹": "蛛丝马迹",
    "好高鹜远": "好高骛远", "一诺千斤": "一诺千金", "提心掉胆": "提心吊胆", "鬼计多端": "诡计多端", "事必恭亲": "事必躬亲",
    "己经": "已经", "即然": "既然", "既使": "即使", "必竟": "毕竟", "按装": "安装",
}
TWO_FORMS = {"做为": "作为", "登陆": "登录", "帐号": "账号"}
ADV = "认真|慢慢|仔细|快速|努力|高兴|开心|轻轻|静静|默默|大声|小心|悄悄|迅速|突然"
VERB = "说|走|看|做|写|跑|讲|想|听|等|问|笑|哭|唱|拿|放|打|开|关|学|练|改"
V2 = "说|做|写|跑|看|听|吃|玩|唱|讲|睡|画|学|练|跳|走|想|干|打"
DE_ADJ = "很|太|非常|特别|真|好|快|慢|不|十分|更|最|清楚|明白|漂亮|熟"
P_DI = re.compile(r"(?:%s)的(?=(?:%s))" % (ADV, VERB))
P_DE = re.compile(r"(?:%s)的(?=(?:%s))" % (V2, DE_ADJ))
P_DD = re.compile(r"的的(?!确)")
SAMPLE = [
    (0.0, 2.8, "这个习惯他一如继往地坚持"),
    (2.9, 5.6, "己经做完的部分先发给大家"),
    (5.7, 8.8, "大家都在认真的听讲"),
    (8.9, 12.0, "他讲的非常清楚"),
    (12.1, 15.0, "现场声音振耳欲聋，美仑美奂"),
    (15.1, 18.0, "请先登陆帐号再提交"),
    (18.1, 21.0, "这个视屏也已经检查过"),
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


def load_extra(path):
    """optional --table file: one 错写=正写 per line, # comments."""
    extra = {}
    if path:
        if not os.path.isfile(path):
            raise Err("找不到自备对照表：%s" % path)
        for line in open(path, encoding="utf-8-sig").read().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                if k.strip() and v.strip() and k.strip() != v.strip():
                    extra[k.strip()] = v.strip()
    return extra


def analyse(cues, table=None):
    """returns (fixed cues, changes, flags). Only table phrases are rewritten; 的地得 and two-form words are flagged."""
    fix = dict(FIX)
    fix.update(load_extra(table))
    pat = re.compile("|".join(re.escape(k) for k in sorted(fix, key=len, reverse=True)))
    out, changes, flags = [], [], []
    for i, (a, b, t) in enumerate(cues, 1):
        hits = []

        def rep(m):
            hits.append("%s→%s" % (m.group(0), fix[m.group(0)]))
            return fix[m.group(0)]
        new = pat.sub(rep, t)
        for m in P_DI.finditer(new):
            flags.append((i, m.group(0) + new[m.end():m.end() + 1], "疑似“的”应为“地”（形容词或副词修饰动词），请人工确认"))
        for m in P_DE.finditer(new):
            flags.append((i, m.group(0) + new[m.end():m.end() + 2], "疑似“的”应为“得”（动词后面的补充说明），请人工确认"))
        for m in P_DD.finditer(new):
            flags.append((i, new[max(0, m.start() - 2):m.end() + 2], "连续两个“的”，多半是识别重复，请人工确认"))
        for k, v in TWO_FORMS.items():
            if k in new:
                flags.append((i, k, "“%s”有两种用法，规范写法常用“%s”，按你的稿件规范决定" % (k, v)))
        if hits:
            changes.append((i, "改正错字", t, new, "；".join(hits)[:60]))
        out.append((a, b, new))
    return out, changes, flags


def md_safe(s):
    return s.replace("|", "/").replace("`", "'")


def csv_safe(x):
    x = str(x)
    return "'" + x if x[:1] in "=+-@" else x


def write_report(a, cues, changes, flags):
    os.makedirs(a.output, exist_ok=True)
    for name, head, rows in (("changes.csv", ["cue", "action", "before", "after", "reason"], changes),
                             ("flags.csv", ["cue", "text", "note"], flags)):
        with open(os.path.join(a.output, name), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(head)
            w.writerows([[csv_safe(c) for c in r] for r in rows])
    md = ["# 字幕错别字检查报告", "", "字幕 %d 条；改正错字 %d 条；标记 %d 处待人工确认。" % (len(cues), len(changes), len(flags)), ""]
    for c, act, b, n, why in changes[:15]:
        md.append("- 第 %d 条：%s → %s" % (c, md_safe(b), md_safe(n)))
    for c, w, note in flags[:12]:
        md.append("- 第 %d 条 标记“%s”：%s" % (c, md_safe(w), note))
    md += ["", "只改内置对照表和你提供的对照表里的错写，不是完整校对；的地得只标记不改。字幕时间不变，原字幕没有被修改。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_scan(a):
    cues = read_subs(a.srt)
    out, changes, flags = analyse(cues, a.table)
    write_report(a, cues, changes, flags)
    print("字幕 %d 条，可改正错字 %d 条，另有 %d 处只标记" % (len(cues), len(changes), len(flags)))
    for c, act, b, n, why in changes[:8]:
        print("  第 %d 条：%s → %s" % (c, b, n))
    for c, w, note in flags[:8]:
        print("  标记 第 %d 条：%s" % (c, note))
    print("明细见 %s/changes.csv、flags.csv" % a.output)
    return 0


def cmd_fix(a):
    cmd_scan(a)
    out = analyse(read_subs(a.srt), a.table)[0]
    K.write_srt(os.path.join(a.output, "fixed.srt"), out)
    print("已写出 %s/fixed.srt（%d 条）；原文件未改动" % (a.output, len(out)))
    return 0


def cmd_verify(a):
    cues = read_subs(a.srt)
    out = analyse(cues, a.table)[0]
    p = os.path.join(a.output, "fixed.srt")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 fix" % p)
    got = read_subs(p)
    if len(got) != len(cues):
        print("条数不一致：原 %d 条，fixed.srt %d 条" % (len(cues), len(got)))
        return 1
    r = lambda L: [(round(x, 2), round(y, 2), t) for x, y, t in L]
    if r(out) != r(got):
        print("不一致：fixed.srt 与重新检查的结果不同（原字幕可能改过，请重新 fix）")
        return 1
    if any(round(x[0], 2) != round(y[0], 2) or round(x[1], 2) != round(y[1], 2) for x, y in zip(cues, got)):
        print("时间轴被改动：有起点或终点与原字幕不同")
        return 1
    left = len(analyse(got, a.table)[1])
    if left:
        print("仍有 %d 条对照表内的错写没有改正" % left)
        return 1
    print("核对通过：fixed.srt 共 %d 条，与重新检查一致，所有起止时间不变，对照表内的错写已改正" % len(got))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "raw.srt"), SAMPLE)
    open(os.path.join(a.output, "table.txt"), "w", encoding="utf-8").write("# 你自己的对照表，每行 错写=正写\n视屏=视频\n")
    print("已写出示例：%s/raw.srt、table.txt（虚构字幕，含常见错字）" % a.output)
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
    out, ch, fl = analyse([(0, 1, "他一如继往地来"), (1, 2, "己经好了"), (2, 3, "认真的听讲"), (3, 4, "他讲的非常清楚"), (4, 5, "请登陆"), (5, 6, "的的确确")])
    assert out[0][2] == "他一如既往地来" and out[1][2] == "已经好了" and len(ch) == 2
    assert out[2][2] == "认真的听讲" and out[3][2] == "他讲的非常清楚"
    kinds = [f[2][:6] for f in fl]
    assert len(fl) == 3, fl
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/raw.srt", output=d + "/o", table=d + "/table.txt")
    assert cmd_fix(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_typo.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="ty_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="ty_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("scan", cmd_scan), ("fix", cmd_fix), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="ty_out"); x.add_argument("--table", default=None); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
