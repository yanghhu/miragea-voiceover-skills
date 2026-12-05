#!/usr/bin/env python3
"""Meeting recording -> transcript -> minutes draft with candidate decisions and to-dos -> checked minutes -> spoken recap.

  python3 scripts/meeting_minutes.py selftest
  python3 scripts/meeting_minutes.py transcribe RECORDING -o OUT [--dry-run]
  python3 scripts/meeting_minutes.py draft OUT/transcript.srt -o OUT [--gap 8] [--max-seg 90] [--title 标题]
  python3 scripts/meeting_minutes.py check MINUTES.md
  python3 scripts/meeting_minutes.py readback MINUTES.md -o OUT --voice 角色 [--speed 1.0] [--dry-run]

transcribe calls the official client's `recognize` (srt + txt). draft groups the timed lines into segments and marks
lines that look like decisions, to-dos, dates or numbers by plain keyword rules; it does not summarise or decide
anything: you (or your Agent) write the final minutes. check verifies the finished minutes: every to-do needs an owner
and a deadline, every deadline must be a real date. readback voices the decisions and to-dos aloud.
The speech recognition does not tell speakers apart. Python 3.9+ standard library only. MIT licence.

Finished minutes format (UTF-8):
  # 会议标题            first line
  @日期 2026-12-05      optional
  ## 决议               one line per decision, starting with "- "
  ## 待办               "- 事项 | 负责人 | 截止 2026-12-12"
"""
import argparse, datetime, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE = [(0, 4, "好，我们开始，今天主要讨论年底上线的事。"),
          (5, 9, "前端这边十二月二十号之前能提测。"),
          (10, 15, "那就决定十二月二十五号正式上线，大家有没有意见？"),
          (16, 20, "没有意见。测试需要小王负责，下周三之前给出回归报告。"),
          (36, 41, "预算这块还要再确认一下，上次说的是八万，对不对？"),
          (42, 47, "对，八万以内，超了要找财务审批。"),
          (48, 53, "运营那边要在十二月二十三号前准备好公告，小李跟进。")]
KEYS = {
    "决议": ["决定", "确定", "通过", "同意", "定下来", "拍板", "就这么办", "一致"],
    "待办": ["负责", "跟进", "需要", "要在", "之前", "前提交", "前完成", "安排", "落实", "提测", "准备好"],
    "日期": [r"\d{1,2}月\d{1,2}[日号]", r"[一二三四五六七八九十]+月[一二三四五六七八九十]+[日号]", "下周[一二三四五六日天]?", "本周[一二三四五六日天]?", "明天", "后天", "月底", "年底"],
    "数字": [r"\d+(?:\.\d+)?", r"[一二三四五六七八九十百千万]+(?:万|千|百|元|个|人|%|个点)"],
    "待确认": ["对不对", "是不是", "还要再确认", "待确认", "再确认", "不确定", "再看看", "回头"],
}


def parse_ts(s):
    m = re.match(r"(\d+):(\d+):(\d+)[,.](\d+)", s.strip())
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4).ljust(3, "0")[:3]) / 1000.0


def read_srt(path):
    txt = open(path, encoding="utf-8").read().replace("\r", "")
    out = []
    for blk in re.split(r"\n\s*\n", txt.strip()):
        ls = [l for l in blk.split("\n") if l.strip()]
        for i, l in enumerate(ls):
            if "-->" in l:
                a, b = l.split("-->")
                out.append((parse_ts(a), parse_ts(b), " ".join(ls[i + 1:]).strip()))
                break
    if not out:
        raise K.KitError("没有读到带时间轴的字幕，请先运行 transcribe，或检查文件是否为 SRT 格式")
    return out


def mmss(sec):
    h, r = divmod(int(sec), 3600)
    m, s = divmod(r, 60)
    return "%d:%02d:%02d" % (h, m, s) if h else "%02d:%02d" % (m, s)


def tags_of(text):
    got = []
    for tag, pats in KEYS.items():
        if any(re.search(p, text) for p in pats):
            got.append(tag)
    return got


def segments(cues, gap, max_seg):
    segs, cur = [], []
    for c in cues:
        if cur and (c[0] - cur[-1][1] > gap or c[1] - cur[0][0] > max_seg):
            segs.append(cur)
            cur = []
        cur.append(c)
    if cur:
        segs.append(cur)
    return segs


def cmd_draft(a):
    cues = read_srt(a.srt)
    segs = segments(cues, a.gap, a.max_seg)
    os.makedirs(a.output, exist_ok=True)
    L = ["# " + (a.title or "会议纪要（初稿）"), "", "@日期 ____-__-__", "", "> 本稿由规则标注生成：标签只表示这一句“可能”是决议、待办、日期、数字或待确认，不代表结论。"
         "请对照录音核对后，自己写出最终的决议和待办。", "", "## 逐段记录"]
    cand = {k: [] for k in KEYS}
    for i, seg in enumerate(segs, 1):
        L += ["", "### 第%d段 %s–%s" % (i, mmss(seg[0][0]), mmss(seg[-1][1]))]
        for st, en, tx in seg:
            tg = tags_of(tx)
            L.append("- [%s] %s%s" % (mmss(st), tx, ("  〔" + "、".join(tg) + "〕") if tg else ""))
            for t in tg:
                cand[t].append((st, tx))
    for tag, title in (("决议", "候选决议"), ("待办", "候选待办"), ("日期", "涉及日期"), ("数字", "涉及数字"), ("待确认", "待确认的问题")):
        L += ["", "## " + title + "（%d 句）" % len(cand[tag])]
        L += ["- [%s] %s" % (mmss(s), t) for s, t in cand[tag]] or ["- （没有）"]
    L += ["", "## 决议", "- ", "", "## 待办", "- 事项 | 负责人 | 截止 ____-__-__"]
    p = os.path.join(a.output, "minutes_draft.md")
    open(p, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("wrote %s（%d 句，%d 段；候选决议 %d、候选待办 %d、涉及日期 %d、待确认 %d）" % (
        p, len(cues), len(segs), len(cand["决议"]), len(cand["待办"]), len(cand["日期"]), len(cand["待确认"])))
    return 0


def run_recognize(media, out, fmt):
    p = os.path.join(out, "transcript." + fmt)
    if os.path.exists(p):
        os.remove(p)
    r = subprocess.run([sys.executable, K.CLIENT, "recognize", "--file", media, "--wait", "--subtitle-format", fmt, "--output", p],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write((r.stdout + r.stderr)[-600:] + "\n")
        raise SystemExit(r.returncode or 1)
    return p


def cmd_transcribe(a):
    os.makedirs(a.output, exist_ok=True)
    if a.dry_run:
        srt = "".join("%d\n%s --> %s\n%s\n\n" % (i, K.ts(s), K.ts(e), t) for i, (s, e, t) in enumerate(SAMPLE, 1))
        open(os.path.join(a.output, "transcript.srt"), "w", encoding="utf-8").write(srt)
        open(os.path.join(a.output, "transcript.txt"), "w", encoding="utf-8").write("\n".join(t for _, _, t in SAMPLE) + "\n")
        print("wrote %s/transcript.srt, transcript.txt (%d 句)  [dry-run：示例会议，未调用接口]" % (a.output, len(SAMPLE)))
        return 0
    K.require_key(False)
    if not a.recording or not os.path.isfile(a.recording):
        raise K.KitError("找不到录音文件：%s" % a.recording)
    run_recognize(a.recording, a.output, "srt")
    run_recognize(a.recording, a.output, "txt")
    print("wrote %s/transcript.srt, transcript.txt" % a.output)
    return 0


def parse_minutes(path):
    title, date, sec, dec, todo, issues = "", "", "", [], [], []
    for n, raw in enumerate(open(path, encoding="utf-8").read().replace("\r", "").split("\n"), 1):
        ln = raw.strip()
        if not ln or ln.startswith(">"):
            continue
        m = re.match(r"^@\s*日期\s*[:：]?\s*(.*)$", ln)
        if m:
            date = m.group(1).strip()
            continue
        if ln.startswith("# ") and not title:
            title = ln[2:].strip()
            continue
        if ln.startswith("## "):
            sec = ln[3:].strip()
            continue
        if ln.startswith("- ") and sec.startswith("决议"):
            dec.append((n, ln[2:].strip()))
        elif ln.startswith("- ") and sec.startswith("待办"):
            todo.append((n, ln[2:].strip()))
    return title, date, dec, todo


def valid_date(s):
    m = re.search(r"(\d{4})[-/年](\d{1,2})[-/月](\d{1,2})", s)
    if not m:
        return None
    try:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def split_todo(t):
    parts = [x.strip() for x in t.split("|")]
    return parts + [""] * (3 - len(parts)) if len(parts) < 3 else parts


def cmd_check(a):
    title, date, dec, todo = parse_minutes(a.minutes)
    warns = []
    if not title or title.startswith("会议纪要（初稿）"):
        warns.append("标题还是初稿标题，请改成这次会议的名字")
    if "_" in date or not valid_date(date):
        warns.append("@日期 没有填成 2026-12-05 这样的真实日期")
    if not [d for d in dec if d[1]]:
        warns.append("“## 决议”下面没有写任何决议")
    if not todo:
        warns.append("“## 待办”下面没有待办")
    for n, t in todo:
        what, who, due = split_todo(t)
        if not what or what == "事项" or "_" in t:
            warns.append("第 %d 行待办还是占位或有未填项：%s" % (n, t[:20]))
            continue
        if not who:
            warns.append("第 %d 行待办没有负责人：%s" % (n, what[:16]))
        d = valid_date(due)
        if not d:
            warns.append("第 %d 行待办没有有效截止日期（写成 截止 2026-12-12）：%s" % (n, what[:16]))
        elif valid_date(date) and d < valid_date(date):
            warns.append("第 %d 行待办截止日早于会议日期：%s" % (n, what[:16]))
    print("决议 %d 条，待办 %d 条" % (len([d for d in dec if d[1]]), len(todo)))
    for w in warns:
        print("提醒：" + w)
    print("纪要检查：%s" % ("无提醒" if not warns else "%d 条提醒" % len(warns)))
    return 1 if warns and a.strict else 0


def recap_lines(title, date, dec, todo):
    out = ["会议纪要：" + (title or "未命名会议") + "。"]
    ds = [d[1] for d in dec if d[1]]
    if ds:
        out.append("本次共有%d条决议。" % len(ds))
        out += [("第%d条，" % i) + d.rstrip("。") + "。" for i, d in enumerate(ds, 1)]
    if todo:
        out.append("接下来是%d项待办。" % len(todo))
        for i, (_, t) in enumerate(todo, 1):
            what, who, due = split_todo(t)
            dd = valid_date(due)
            when = "，截止%d月%d日" % (dd.month, dd.day) if dd else ""
            out.append("第%d项，%s，负责人%s%s。" % (i, what.rstrip("。"), who or "待定", when))
    return out


def cmd_readback(a):
    K.check_speed(a.speed)
    title, date, dec, todo = parse_minutes(a.minutes)
    lines = recap_lines(title, date, dec, todo)
    if len(lines) <= 1:
        raise K.KitError("纪要里没有决议和待办，没有可播报的内容")
    K.require_key(a.dry_run)
    vargs = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    os.makedirs(a.output, exist_ok=True)
    cache = os.path.join(a.output, "cache")
    out, cues = K.silence(0.0), []
    for ln in lines:
        w = K.generate(ln, vargs, cache, a.dry_run, model=a.model, speed=a.speed, language=a.language, label=ln[:16])
        s0 = len(out) / float(K.RATE)
        cues.append((s0, s0 + K.duration(w), ln))
        out = out + w + K.silence(0.5)
    out = K.normalize(out, -1.0)
    K.write_wav(os.path.join(a.output, "recap.wav"), out)
    K.write_srt(os.path.join(a.output, "recap.srt"), cues)
    open(os.path.join(a.output, "recap.txt"), "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("%d 句 → %s/recap.wav（%.1f 秒）+ recap.srt + recap.txt%s" % (len(lines), a.output, K.duration(out), "  [dry-run：占位音频，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    assert mmss(65) == "01:05" and mmss(3700) == "1:01:40"
    assert "决议" in tags_of("那就决定二十五号上线") and "日期" in tags_of("十二月二十号之前") and "待确认" in tags_of("对不对")
    assert valid_date("截止 2026-12-12") and not valid_date("截止 2026-13-40") and not valid_date("____-__-__")
    import contextlib, io
    d = tempfile.mkdtemp()
    x = argparse.Namespace(recording=None, output=d, dry_run=True)
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_transcribe(x)
    cues = read_srt(d + "/transcript.srt")
    assert len(cues) == 7 and len(segments(cues, 8, 90)) == 2
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_draft(argparse.Namespace(srt=d + "/transcript.srt", output=d, gap=8, max_seg=90, title=None))
    assert "候选决议" in open(d + "/minutes_draft.md", encoding="utf-8").read()
    p = d + "/m.md"
    open(p, "w", encoding="utf-8").write("# 上线会\n@日期 2026-12-05\n## 决议\n- 十二月二十五日上线\n## 待办\n- 回归报告 | 小王 | 截止 2026-12-10\n")
    t, dt, dec, todo = parse_minutes(p)
    assert t == "上线会" and len(dec) == 1 and len(todo) == 1 and recap_lines(t, dt, dec, todo)[-1].startswith("第1项")
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="meeting_minutes.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("transcribe")
    t.add_argument("recording", nargs="?")
    t.add_argument("-o", "--output", default="meeting_out")
    t.add_argument("--dry-run", action="store_true")
    t.set_defaults(fn=cmd_transcribe)
    d = s.add_parser("draft")
    d.add_argument("srt")
    d.add_argument("-o", "--output", default="meeting_out")
    d.add_argument("--gap", type=float, default=8.0, help="两句间隔超过这么多秒就另起一段")
    d.add_argument("--max-seg", type=float, default=90.0, help="一段最长秒数")
    d.add_argument("--title")
    d.set_defaults(fn=cmd_draft)
    c = s.add_parser("check")
    c.add_argument("minutes")
    c.add_argument("--strict", action="store_true", help="有提醒时返回非零退出码")
    c.set_defaults(fn=cmd_check)
    r = s.add_parser("readback")
    r.add_argument("minutes")
    r.add_argument("-o", "--output", default="meeting_out")
    r.add_argument("--voice"); r.add_argument("--actor-id")
    r.add_argument("--speed", type=float, default=1.0)
    r.add_argument("--language"); r.add_argument("--model", choices=("expressive", "standard"))
    r.add_argument("--dry-run", action="store_true")
    r.set_defaults(fn=cmd_readback)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
