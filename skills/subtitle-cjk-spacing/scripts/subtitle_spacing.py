#!/usr/bin/env python3
"""Subtitle CJK spacing (字幕中英文数字空格统一): in an SRT/WebVTT file make the gap between Chinese characters and
English words / numbers consistent: either "spaced" (add one space: 用 Premiere 剪 3 个视频) or "tight" (remove it).
Stray spaces between two Chinese characters are removed, spaces beside full-width punctuation are removed, double spaces collapse.
URLs, e-mail addresses and file names are protected. Writes a fixed copy; timestamps are kept and the input is never modified.

  python3 scripts/subtitle_spacing.py selftest
  python3 scripts/subtitle_spacing.py transcribe MEDIA -o OUT [--dry-run]    # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_spacing.py demo -o DIR                             # DIR/raw.srt (fictional), no key, no network
  python3 scripts/subtitle_spacing.py scan SRT -o OUT [--style spaced|tight]  # report only: styles.csv, changes.csv, flags.csv, report.md
  python3 scripts/subtitle_spacing.py fix SRT -o OUT [--style spaced|tight]   # also writes OUT/fixed.srt
  python3 scripts/subtitle_spacing.py verify SRT -o OUT [--style spaced|tight]  # fixed.srt matches a fresh fix, timestamps equal

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.0, 3.0, "今天用Premiere剪辑 3个视频"),
    (3.1, 6.0, "导出成MP4格式，分辨率1080p"),
    (6.1, 9.0, "访问 www.example.com 下载素材"),
    (9.1, 12.0, "版本v2.1 更新了 30% 的速度"),
    (12.1, 15.0, "你 好，欢迎来到 课堂"),
    (15.1, 18.0, "联系 test@example.com 获取模板"),
    (18.1, 22.0, "第3步 点击 Export 按钮，保存为intro.wav"),
]
HAN = r"\u4e00-\u9fff"
FWP = "，。！？、；：）」』》】…（「『《【"
URL = re.compile(r"https?://[^\s\u4e00-\u9fff，。！？、；：）」』》】（「『《【]+|www\.[A-Za-z0-9.\-/_?=&%#]+|[A-Za-z0-9._%+\-]+@[A-Za-z0-9\-]+(?:\.[A-Za-z0-9\-]+)+")
LAT = r"(?:[$\u00a5\u20ac\u00a3#@]?[A-Za-z0-9\ue000-\ue0ff]+(?:[.,:/'\-][A-Za-z0-9\ue000-\ue0ff]+)*[%\u00b0]?|\u2103)"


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



def mask(t):
    keep = []
    def sub(m):
        keep.append(m.group(0))
        return chr(0xE000 + len(keep) - 1)
    return URL.sub(sub, t), keep


def unmask(t, keep):
    for i, v in enumerate(keep):
        t = t.replace(chr(0xE000 + i), v)
    return t


def fix_text(t, style="spaced"):
    done = []
    t, keep = mask(t)
    n = len(re.findall(r"(?<=[%s])[ \t\u3000]+(?=[%s])" % (HAN, HAN), t))
    if n:
        t = re.sub(r"(?<=[%s])[ \t\u3000]+(?=[%s])" % (HAN, HAN), "", t)
        done.append("汉字之间多余空格去掉 %d 处" % n)
    n = len(re.findall(r"[ \t\u3000]+(?=[%s])|(?<=[（「『《【])[ \t\u3000]+" % re.escape(FWP), t))
    if n:
        t = re.sub(r"[ \t\u3000]+(?=[%s])|(?<=[（「『《【])[ \t\u3000]+" % re.escape(FWP), "", t)
        done.append("全角标点旁空格去掉 %d 处" % n)
    if style == "spaced":
        t, n1 = re.subn(r"([%s])(%s)" % (HAN, LAT), r"\1 \2", t)
        t, n2 = re.subn(r"(%s)(?=[%s])" % (LAT, HAN), r"\1 ", t)
        if n1 + n2:
            done.append("汉字与英文数字之间补空格 %d 处" % (n1 + n2))
    else:
        t, n1 = re.subn(r"([%s])[ \t]+(%s)" % (HAN, LAT), r"\1\2", t)
        t, n2 = re.subn(r"(%s)[ \t]+(?=[%s])" % (LAT, HAN), r"\1", t)
        if n1 + n2:
            done.append("汉字与英文数字之间空格去掉 %d 处" % (n1 + n2))
    n = len(re.findall(r"[ \t]{2,}", t))
    if n:
        t = re.sub(r"[ \t]{2,}", " ", t)
        done.append("连续空格合并 %d 处" % n)
    t = unmask(t.strip(), keep)
    return t, done


def styles(t):
    t, _ = mask(t)
    sp = len(re.findall(r"[%s] (?:%s)" % (HAN, LAT), t)) + len(re.findall(r"(?:%s) (?=[%s])" % (LAT, HAN), t))
    ti = len(re.findall(r"[%s](?:%s)" % (HAN, LAT), t)) + len(re.findall(r"(?:%s)(?=[%s])" % (LAT, HAN), t))
    return {"汉字与英文数字之间有空格": sp, "汉字与英文数字紧贴": ti,
            "汉字之间多余空格": len(re.findall(r"(?<=[%s])[ \t\u3000]+(?=[%s])" % (HAN, HAN), t))}


def safe(v):
    v = str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t") else v


def analyse(cues, style):
    out, changes, flags, tot = [], [], [], {}
    for i, (a, b, t) in enumerate(cues, 1):
        for k, v in styles(t).items():
            tot[k] = tot.get(k, 0) + v
        new, done = fix_text(t, style)
        if done:
            changes.append((i, "；".join(done), t, new))
        for m in URL.finditer(t):
            e = t[m.end():m.end() + 1]
            if re.match("[%s]" % HAN, e) or (m.start() and re.match("[%s]" % HAN, t[m.start() - 1])):
                flags.append((i, m.group(0), "网址或邮箱紧贴汉字，只标记不改，请确认边界"))
        out.append((a, b, new))
    return out, changes, flags, tot


def md_safe(s):
    return s.replace("|", "/").replace("`", "'")


def write_report(a, cues, out, changes, flags, tot):
    os.makedirs(a.output, exist_ok=True)
    for name, head, rows in (("styles.csv", ["style", "count"], [(k, v) for k, v in sorted(tot.items())]),
                             ("changes.csv", ["cue", "action", "before", "after"], [(c, safe(x), safe(b), safe(n)) for c, x, b, n in changes]),
                             ("flags.csv", ["cue", "text", "note"], [(c, safe(x), n) for c, x, n in flags])):
        with open(os.path.join(a.output, name), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(head)
            w.writerows(rows)
    sp, ti = tot.get("汉字与英文数字之间有空格", 0), tot.get("汉字与英文数字紧贴", 0)
    mixed = "混用" if sp and ti else ("全部有空格" if sp else ("全部紧贴" if ti else "没有中英数字相邻处"))
    md = ["# 字幕中英文数字空格统一报告", "",
          "字幕 %d 条；中英数字相邻处 有空格 %d 处、紧贴 %d 处，当前写法：%s；汉字之间多余空格 %d 处。" % (len(cues), sp, ti, mixed, tot.get("汉字之间多余空格", 0)),
          "按“%s”统一，会改 %d 条，另有 %d 处只标记。" % ("补空格" if a.style == "spaced" else "去空格", len(changes), len(flags)), ""]
    for c, act, b, n in changes[:15]:
        md.append("- 第 %d 条 %s：%s → %s" % (c, act, md_safe(b), md_safe(n)))
    for c, w, note in flags[:10]:
        md.append("- 第 %d 条 标记“%s”：%s" % (c, md_safe(w), note))
    md += ["", "只调整空格，不改文字；网址、邮箱受保护。有空格还是紧贴没有统一标准，按你的平台或版式选择 --style。原字幕没有被修改，时间轴原样保留。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_scan(a):
    cues = read_subs(a.srt)
    out, changes, flags, tot = analyse(cues, a.style)
    write_report(a, cues, out, changes, flags, tot)
    print("字幕 %d 条，会调整 %d 条，另有 %d 处只标记（风格：%s）" % (len(cues), len(changes), len(flags), a.style))
    for c, act, b, n in changes[:8]:
        print("  第 %d 条 %s：%s → %s" % (c, act, b, n))
    print("明细见 %s/styles.csv、changes.csv、flags.csv" % a.output)
    return 0


def cmd_fix(a):
    cmd_scan(a)
    out = analyse(read_subs(a.srt), a.style)[0]
    K.write_srt(os.path.join(a.output, "fixed.srt"), out)
    print("已写出 %s/fixed.srt（%d 条）；原文件未改动" % (a.output, len(out)))
    return 0


def cmd_verify(a):
    cues = read_subs(a.srt)
    out = analyse(cues, a.style)[0]
    p = os.path.join(a.output, "fixed.srt")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 fix" % p)
    got = read_subs(p)
    if [(round(x, 2), round(y, 2), t) for x, y, t in out] != [(round(x, 2), round(y, 2), t) for x, y, t in got]:
        print("不一致：fixed.srt 与重新统一的结果不同（原字幕或 --style 可能变了，请重新 fix）")
        return 1
    if [(round(c[0], 2), round(c[1], 2)) for c in cues] != [(round(c[0], 2), round(c[1], 2)) for c in got]:
        print("时间轴被改动")
        return 1
    print("核对通过：fixed.srt 共 %d 条，与重新统一一致，每条起止时间与原字幕相同" % len(got))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "raw.srt"), SAMPLE)
    print("已写出示例：%s/raw.srt（虚构字幕，中英文数字间空格写法混乱）" % a.output)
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
    assert fix_text("今天用Premiere剪辑 3个视频")[0] == "今天用 Premiere 剪辑 3 个视频"
    assert fix_text("版本v2.1 更新了 30% 的速度")[0] == "版本 v2.1 更新了 30% 的速度"
    assert fix_text("你 好，欢迎来到 课堂")[0] == "你好，欢迎来到课堂"
    assert fix_text("访问www.example.com下载素材")[0] == "访问 www.example.com 下载素材"
    assert fix_text("访问 www.example.com 下载", "tight")[0] == "访问www.example.com下载"
    assert fix_text("联系test@example.com获取", "spaced")[0] == "联系 test@example.com 获取"
    assert fix_text("用 Premiere 剪 3 个视频", "tight")[0] == "用Premiere剪3个视频"
    assert fix_text("保存为intro.wav，好")[0] == "保存为 intro.wav，好"
    assert fix_text("Hello world")[0] == "Hello world"
    assert safe("=1+1") == "'=1+1"
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/raw.srt", output=d + "/o", style="spaced")
    assert cmd_fix(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_spacing.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="sp_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="sp_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("scan", cmd_scan), ("fix", cmd_fix), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="sp_out")
        x.add_argument("--style", choices=["spaced", "tight"], default="spaced"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
