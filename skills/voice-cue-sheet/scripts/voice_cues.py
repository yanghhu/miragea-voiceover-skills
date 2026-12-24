#!/usr/bin/env python3
"""Picture cue sheet (配音画面提示点对照表): turn a timed subtitle file (SRT or WebVTT) plus your list of picture actions
into a cue sheet with the second, the frame number and the timecode of each action, so you can lay out the picture after the voice-over is made.
Reads files only; never rewrites your subtitle text and never calls the service (except `transcribe`).

  python3 scripts/voice_cues.py selftest
  python3 scripts/voice_cues.py transcribe MEDIA -o OUT [--dry-run]       # official client `recognize` -> OUT/recognized.srt
  python3 scripts/voice_cues.py demo -o DIR                               # DIR/subs.srt + DIR/cues.txt (fictional), no key, no network
  python3 scripts/voice_cues.py build SUBS CUES -o OUT [--fps 30] [--lead 0]
                                                                          # OUT/cue_sheet.txt, cues.csv, report.md, ideas.txt
  python3 scripts/voice_cues.py verify SUBS CUES OUT [--fps 30] [--lead 0] [--strict]

CUES is UTF-8 text, one picture action per line: `picture action | words in the subtitle line where it should appear`.
Without the `|` part, the action text itself is searched. List the actions in video order. An action is placed at the start of the first
subtitle line (after the previous action's line, or the same line when --same-line is not needed: lines are searched from the previous hit on)
whose text contains those words (punctuation and spaces ignored). --lead moves every cue earlier by that many seconds (never below 0).
Frame = round(seconds x fps). Cue times are the start of the whole subtitle line, not the exact word.
Checks: words not found, cues out of order, two cues closer than 0.5 s, cue after the last subtitle line ends.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
MIN_LEN = 10
MIN_COUNT = 3
SAMPLE = [
    (0.0, 4.0, "大家好，今天讲怎么清洁家里的空气炸锅。"),
    (4.4, 9.0, "一共四步，每一步都不难。"),
    (9.5, 16.0, "第一步，断电放凉，别带着余热去洗。"),
    (16.5, 30.0, "等机器凉下来，大概要二十分钟，这段时间可以先准备工具。"),
    (30.5, 40.0, "准备软毛刷、中性洗洁精和一块干布。"),
    (40.5, 55.0, "第二步，拆下内锅和炸篮，分开泡水。"),
    (55.5, 61.0, "注意别泡电源线和加热部分。"),
    (61.5, 75.0, "第三步，处理油垢，用软毛刷蘸洗洁精刷。"),
    (75.5, 92.0, "顽固的油渍泡十分钟再刷，别用钢丝球。"),
    (92.5, 98.0, "第四步，擦干装回，晾干再装。"),
]
class Err(Exception):
    pass


def ts_fmt(sec):
    ms = int(round(max(sec, 0) * 1000))
    h, r = divmod(ms, 3600000)
    m, r = divmod(r, 60000)
    s, ms = divmod(r, 1000)
    return "%02d:%02d:%02d,%03d" % (h, m, s, ms)


def ts_parse(s):
    m = re.match(r"\s*(?:(\d+):)?(\d+):(\d+)(?:[,.](\d+))?", s)
    if not m:
        raise Err("时间轴格式不对：%s" % s.strip()[:40])
    frac = m.group(4) or "0"
    return int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(frac) / (10 ** len(frac))


def read_text(path, what):
    if not os.path.isfile(path):
        raise Err("找不到%s：%s" % (what, path))
    try:
        return open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n").replace("\r", "\n")
    except UnicodeDecodeError:
        raise Err("%s不是 UTF-8 编码，请先另存为 UTF-8：%s" % (what, path))


def read_cues(path):
    cues = []
    for block in re.split(r"\n\s*\n", read_text(path, "字幕文件").strip()):
        lines = [x for x in block.split("\n") if x.strip()]
        for i, ln in enumerate(lines):
            if "-->" in ln:
                a, b = ln.split("-->", 1)
                body = [re.sub(r"<[^>]+>", "", x).strip() for x in lines[i + 1:]]
                cues.append((ts_parse(a), ts_parse(b.split()[0]), " ".join(x for x in body if x)))
                break
    if not cues:
        raise Err("没有读到字幕条（支持 SRT 和 WebVTT，UTF-8）：%s" % path)
    return cues


def norm(t):
    return re.sub(r"[\W_]+", "", t.lower())


MIN_GAP = 0.5
SAMPLE_CUES = """标题卡：空气炸锅清洁四步 | 大家好
拔掉电源插头特写 | 断电放凉
工具摆拍：软毛刷、洗洁精、干布 | 准备软毛刷
内锅和炸篮泡水 | 拆下内锅
刷洗油垢近景 | 处理油垢
擦干晾干镜头 | 擦干装回
结尾字卡：收藏备用 | 谢谢观看
"""


def tc(sec, fps):
    fr = int(round(sec * fps))
    f = fr % fps
    s_all = fr // fps
    return "%02d:%02d:%02d:%02d" % (s_all // 3600, s_all % 3600 // 60, s_all % 60, f)


def read_actions(path):
    out = []
    for n, raw in enumerate(read_text(path, "画面提示表").split("\n"), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        act, _, key = line.partition("|")
        act, key = act.strip(), key.strip() or act.strip()
        if not act:
            raise Err("画面提示表第 %d 行没有画面内容。" % n)
        if not norm(key):
            raise Err("画面提示表第 %d 行的查找词里没有文字。" % n)
        out.append((act, key))
    if not out:
        raise Err("画面提示表里没有内容。")
    return out


def locate(cues, actions, lead):
    res, pos = [], 0
    for act, key in actions:
        k = norm(key)
        hit = None
        for i in range(pos, len(cues)):
            if k in norm(cues[i][2]):
                hit = i
                break
        if hit is None:
            res.append(dict(act=act, key=key, idx=None, t=None))
        else:
            res.append(dict(act=act, key=key, idx=hit, t=max(cues[hit][0] - lead, 0.0)))
            pos = hit
    return res


def analyse(res, cues):
    ideas = []
    found = [r for r in res if r["idx"] is not None]
    for r in res:
        if r["idx"] is None:
            ideas.append("画面「%s」：字幕里没有找到「%s」（或它出现在上一条画面之前），没有写进对照表。检查查找词，或按视频顺序排列。" % (r["act"], r["key"]))
    for a, b in zip(found, found[1:]):
        if b["t"] - a["t"] < MIN_GAP:
            ideas.append("画面「%s」和「%s」相隔只有 %.2f 秒（少于 %.1f 秒）：同一条字幕里挤了两个画面，观众看不清，合并或拆到相邻字幕。" % (a["act"], b["act"], b["t"] - a["t"], MIN_GAP))
    end = cues[-1][1]
    for r in found:
        if r["t"] >= end:
            ideas.append("画面「%s」的时间超过了最后一条字幕的结束。" % r["act"])
    return found, ideas


def safe(v):
    return "'" + v if v[:1] in ("=", "+", "-", "@") else v


def cmd_build(a):
    cues = read_cues(a.subs)
    actions = read_actions(a.cues)
    if a.fps <= 0 or a.lead < 0:
        raise Err("--fps 必须大于 0，--lead 不能小于 0。")
    res = locate(cues, actions, a.lead)
    found, ideas = analyse(res, cues)
    if not found:
        raise Err("所有画面的查找词都没有在字幕里找到，请检查画面提示表。")
    os.makedirs(a.output, exist_ok=True)
    fps = int(round(a.fps))
    lines = ["%s  %.2f 秒  第 %d 帧  %s" % (tc(r["t"], fps), r["t"], int(round(r["t"] * fps)), r["act"]) for r in found]
    open(os.path.join(a.output, "cue_sheet.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    with open(os.path.join(a.output, "cues.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "时间码", "秒", "帧", "画面", "字幕条序号", "命中字幕"])
        for n, r in enumerate(found, 1):
            w.writerow([n, tc(r["t"], fps), "%.2f" % r["t"], int(round(r["t"] * fps)), safe(r["act"]), r["idx"] + 1, safe(cues[r["idx"]][2])])
    rep = ["# 画面提示点报告", "",
           "- 字幕 %d 条；画面提示表 %d 行，写进对照表 %d 行" % (len(cues), len(actions), len(found)),
           "- 帧率 %d fps，画面整体提前 %.2f 秒" % (fps, a.lead), "", "## 对照表", ""]
    for r in found:
        rep.append("- %s（%.2f 秒）%s" % (tc(r["t"], fps), r["t"], r["act"].replace("\\", "\\\\")))
    rep += ["", "## 怎么用", "",
            "1. cue_sheet.txt 一行一个画面：时间码、秒、帧、画面内容，按它在剪辑软件里放画面。",
            "2. ideas.txt 列出没找到的画面和挤在一起的画面；改不改由你决定，脚本不改字幕。",
            "3. 时间取整条字幕的开始时间，不是具体某个词；成片剪辑后时间变了，用成片重新识别字幕再运行 build。",
            "", "帧号按你给的帧率四舍五入计算，请与剪辑工程的帧率一致；时间码用整数帧率，不含丢帧时码。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(rep) + "\n")
    open(os.path.join(a.output, "ideas.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(ideas) + "\n" if ideas else "没有需要调整的地方。\n")
    print("字幕 %d 条，画面提示 %d 行，写入 %d 行，提示 %d 条；wrote %s/cue_sheet.txt, cues.csv, report.md, ideas.txt"
          % (len(cues), len(actions), len(found), len(ideas), a.output))
    return 0


def cmd_verify(a):
    cues = read_cues(a.subs)
    actions = read_actions(a.cues)
    res = locate(cues, actions, a.lead)
    found = [r for r in res if r["idx"] is not None]
    fps = int(round(a.fps))
    try:
        got = [l for l in open(os.path.join(a.output, "cue_sheet.txt"), encoding="utf-8").read().split("\n") if l.strip()]
    except OSError:
        raise Err("找不到 %s/cue_sheet.txt，请先运行 build。" % a.output)
    problems = []
    if len(got) != len(found):
        problems.append("对照表有 %d 行，按字幕应有 %d 行" % (len(got), len(found)))
    for line, r in zip(got, found):
        m = re.match(r"^(\d\d:\d\d:\d\d:\d\d)  ([\d.]+) 秒  第 (\d+) 帧  (.+)$", line)
        if not m:
            problems.append("格式不对：%s" % line[:40])
            continue
        if m.group(1) != tc(r["t"], fps):
            problems.append("「%s」的时间码 %s 与字幕不一致" % (r["act"], m.group(1)))
        if int(m.group(3)) != int(round(r["t"] * fps)):
            problems.append("「%s」的帧号与时间不一致" % r["act"])
        if m.group(4) != r["act"]:
            problems.append("画面「%s」与提示表不一致" % m.group(4))
    print("对照表 %d 行，字幕里找到 %d 个画面" % (len(got), len(found)))
    if problems:
        print("不通过：" + "；".join(problems))
        return 1
    print("verify ok：时间码和帧号与字幕条的开始时间一致")
    _, ideas = analyse(res, cues)
    if ideas:
        print("提示 %d 条（见 ideas.txt）" % len(ideas))
        if a.strict:
            return 1
    else:
        print("没有未找到或挤在一起的画面")
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "subs.srt"), "w", encoding="utf-8", newline="\n") as fh:
        for n, (s, e, t) in enumerate(SAMPLE, 1):
            fh.write("%d\n%s --> %s\n%s\n\n" % (n, ts_fmt(s), ts_fmt(e), t))
    open(os.path.join(a.output, "cues.txt"), "w", encoding="utf-8", newline="\n").write(SAMPLE_CUES)
    print("wrote %s/subs.srt, cues.txt（%d 条字幕、%d 个画面提示，虚构的清洁教程）" % (a.output, len(SAMPLE), len(SAMPLE_CUES.strip().split("\n"))))
    return 0


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "recognized.srt")
    if a.dry_run:
        with open(p, "w", encoding="utf-8", newline="\n") as fh:
            for n, (s, e, t) in enumerate(SAMPLE, 1):
                fh.write("%d\n%s --> %s\n%s\n\n" % (n, ts_fmt(s), ts_fmt(e), t))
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
    import tempfile
    assert tc(2.5, 30) == "00:00:02:15" and tc(3725, 25) == "01:02:05:00"
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(subs=d + "/subs.srt", cues=d + "/cues.txt", output=d + "/o", fps=30.0, lead=0.0, strict=False)
    assert cmd_build(ns) == 0 and cmd_verify(ns) == 0
    ideas = open(d + "/o/ideas.txt", encoding="utf-8").read()
    assert "谢谢观看" in ideas
    assert open(d + "/o/cue_sheet.txt", encoding="utf-8").read().startswith("00:00:00:00  0.00 秒  第 0 帧  标题卡")
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_cues.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("transcribe"); t.add_argument("media", nargs="?"); t.add_argument("-o", "--output", default="cue_in")
    t.add_argument("--dry-run", action="store_true"); t.set_defaults(fn=cmd_transcribe)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="cue_demo"); d.set_defaults(fn=cmd_demo)
    for name, fn in (("build", cmd_build), ("verify", cmd_verify)):
        c = s.add_parser(name); c.add_argument("subs"); c.add_argument("cues")
        if name == "build":
            c.add_argument("-o", "--output", default="cue_out")
        else:
            c.add_argument("output"); c.add_argument("--strict", action="store_true")
        c.add_argument("--fps", type=float, default=30.0); c.add_argument("--lead", type=float, default=0.0); c.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except (Err, K.KitError) as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
