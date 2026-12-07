#!/usr/bin/env python3
"""Article to video narration (文章转视频配音): split an article into shots (分镜), voice every shot with one account role,
and write a shot list with start/end seconds so a video can be cut to the narration.

  python3 scripts/article_shots.py selftest
  python3 scripts/article_shots.py template -o article
  python3 scripts/article_shots.py check ARTICLE [--max-chars 60] [--max-seconds 12]
  python3 scripts/article_shots.py build ARTICLE -o OUT --voice ROLE [--max-chars 60] [--min-seconds 0] [--dry-run]

ARTICLE (UTF-8): paragraphs separated by blank lines; `## 标题` starts a chapter; a line beginning with `画面：` right
below a paragraph is your own picture note for that paragraph's first shot; lines starting with # (one #) or // are comments.
Sentences are merged into one shot until it would pass --max-chars (own default, not a standard). check estimates every shot
from its character count (reference only) and flags shots that are very short or long. build voices each sentence (cached, so a
re-run only generates changed sentences), pads a shot with silence up to --min-seconds when you ask for it, and writes
OUT/narration.wav, shots/NN.wav, shotlist.csv, shotlist.md, subtitles.srt (one cue per sentence) and info.json.
It does not pick pictures, cut video or rewrite the article. Python 3.9+ stdlib only. MIT licence.
"""
import argparse, array, csv, json, os, re, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = """# 示例：空行分段，## 写章节，“画面：”写你自己的画面备注
## 为什么早起难
很多人早起失败，不是因为意志力差。而是晚上睡得太晚，睡眠时间被压缩了。
画面：闹钟响起，手伸出被子去按
## 一个小办法
先把起床时间固定下来，每天只提前十分钟。连续几天之后，再往前挪一点。
画面：手机日历里的起床提醒
## 最后
慢慢来，比一下子改变更容易坚持。
"""


def parse_article(path, max_chars):
    if not os.path.exists(path):
        raise K.KitError("找不到文章文件：%s" % path)
    chapter, paras, errors = "", [], []
    for no, raw in enumerate(open(path, encoding="utf-8-sig").read().replace("\r", "").split("\n"), 1):
        ln = raw.strip()
        if not ln or ln.startswith("//") or (ln.startswith("#") and not ln.startswith("##")):
            continue
        if ln.startswith("##"):
            chapter = ln.lstrip("#").strip()
            if not chapter:
                errors.append("第 %d 行 ## 后面要写章节标题" % no)
            continue
        m = re.match(r"^画面[：:]\s*(.*)$", ln)
        if m:
            if not paras:
                errors.append("第 %d 行 画面： 要写在一段旁白的下面" % no)
            elif not m.group(1):
                errors.append("第 %d 行 画面： 后面没有内容" % no)
            else:
                paras[-1]["hint"] = m.group(1)
            continue
        paras.append({"chapter": chapter, "text": ln, "hint": ""})
    if errors:
        raise K.KitError("文章有问题：\n  " + "\n  ".join(errors))
    if not paras:
        raise K.KitError("文章是空的：每段写一行，段与段之间可空行，章节用 `## 标题`")
    shots = []
    for p in paras:
        cur, first = [], True
        for s in K.sentences(p["text"]):
            if cur and len("".join(cur)) + len(s) > max_chars:
                shots.append({"chapter": p["chapter"], "sents": cur, "hint": p["hint"] if first else ""})
                cur, first = [], False
            cur.append(s)
        if cur:
            shots.append({"chapter": p["chapter"], "sents": cur, "hint": p["hint"] if first else ""})
    for n, s in enumerate(shots, 1):
        s["no"] = n
        s["text"] = "".join(s["sents"])
        s["chars"] = len(re.findall(r"[\u4e00-\u9fffA-Za-z0-9]", s["text"]))
        s["est"] = sum(K.estimate_seconds(x) for x in s["sents"])
    return shots


def mmss(sec):
    m, s = divmod(sec, 60)
    return "%d:%04.1f" % (int(m), s)


def shot_notes(s, max_seconds):
    notes = []
    if s["est"] < 2.0:
        notes.append("偏短（估算 %.1f 秒），画面可能一闪而过，可合并或用 --min-seconds 留够" % s["est"])
    if s["est"] > max_seconds:
        notes.append("偏长（估算 %.1f 秒），建议拆成两镜或多放几个画面" % s["est"])
    return notes


def cmd_template(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "article.txt"), "w", encoding="utf-8").write(SAMPLE)
    print("已写入 %s/article.txt：换成你自己的文章" % a.output)
    return 0


def cmd_check(a):
    shots = parse_article(a.article, a.max_chars)
    total = sum(s["est"] for s in shots)
    print("%d 个分镜，共 %d 字，估算总长 %s（按字数估算，参考值）" % (len(shots), sum(s["chars"] for s in shots), mmss(total)))
    flagged = 0
    for s in shots:
        nt = shot_notes(s, a.max_seconds)
        flagged += bool(nt)
        print("  镜%02d  %d 字  估算 %.1f 秒%s" % (s["no"], s["chars"], s["est"], "  ← " + "；".join(nt) if nt else ""))
    print("检查完成：%d 个分镜有提示" % flagged if flagged else "检查完成：没有发现需要处理的地方（估算值，以 build 后的 shotlist.csv 为准）")
    return 0


def cmd_build(a):
    shots = parse_article(a.article, a.max_chars)
    K.require_key(a.dry_run)
    vargs = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    speed = K.check_speed(a.speed)
    cache = os.path.join(a.output, "cache")
    shot_dir = os.path.join(a.output, "shots")
    os.makedirs(shot_dir, exist_ok=True)
    track, cursor, rows, cues = array.array("h"), 0.0, [], []
    for s in shots:
        part, t0 = array.array("h"), cursor
        for t in s["sents"]:
            seg = K.generate(t, vargs, cache, a.dry_run, model=a.model, speed=speed, language=a.language,
                             label="镜%02d：%s" % (s["no"], t[:14]))
            cues.append((cursor + K.duration(part), cursor + K.duration(part) + K.duration(seg), t))
            part.extend(seg)
            part.extend(K.silence(a.gap))
        if a.min_seconds and K.duration(part) < a.min_seconds:
            part.extend(K.silence(a.min_seconds - K.duration(part)))
        K.write_wav(os.path.join(shot_dir, "%02d.wav" % s["no"]), K.normalize(part, a.peak))
        dur = K.duration(part)
        track.extend(part)
        cursor += dur
        rows.append((s, t0, cursor, dur))
    K.write_wav(os.path.join(a.output, "narration.wav"), K.normalize(track, a.peak))
    K.write_srt(os.path.join(a.output, "subtitles.srt"), cues)
    with open(os.path.join(a.output, "shotlist.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["镜号", "章节", "开始秒", "结束秒", "时长秒", "字数", "旁白", "画面提示", "素材文件"])
        for s, st, en, dur in rows:
            w.writerow([s["no"], s["chapter"], "%.2f" % st, "%.2f" % en, "%.2f" % dur, s["chars"], s["text"], s["hint"], ""])
    total = K.duration(track)
    md = ["# 分镜时间表", "", "全长 %s，共 %d 镜%s" % (mmss(total), len(shots), "，每镜至少 %.1f 秒" % a.min_seconds if a.min_seconds else ""), "",
          "| 镜 | 开始 | 结束 | 时长 | 旁白 | 画面提示 |", "|---|---|---|---|---|---|"]
    for s, st, en, dur in rows:
        md.append("| %02d | %s | %s | %.1f | %s | %s |" % (s["no"], mmss(st), mmss(en), dur, s["text"][:24] + ("……" if len(s["text"]) > 24 else ""), s["hint"] or "-"))
    longs = [s["no"] for s, _, _, dur in rows if dur > a.max_seconds]
    if longs:
        md += ["", "超过 %.0f 秒的镜头：%s，画面建议多放几个。" % (a.max_seconds, "、".join("%02d" % n for n in longs))]
    if a.dry_run:
        md += ["", "dry-run：占位提示音，时长只是占位，不代表真实配音。"]
    open(os.path.join(a.output, "shotlist.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    json.dump({"shots": len(shots), "total_seconds": round(total, 2), "min_seconds": a.min_seconds, "dry_run": a.dry_run},
              open(os.path.join(a.output, "info.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d 个分镜 → %s/narration.wav（全长 %s）+ shots/ + shotlist.csv + subtitles.srt%s" % (
        len(shots), a.output, mmss(total), "  [dry-run：占位提示音，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    d = tempfile.mkdtemp()
    open(d + "/a.txt", "w", encoding="utf-8").write(SAMPLE)
    shots = parse_article(d + "/a.txt", 60)
    assert len(shots) >= 3 and shots[0]["chapter"] == "为什么早起难" and shots[0]["hint"].startswith("闹钟")
    assert all(len(s["sents"]) >= 1 for s in shots)
    assert len(parse_article(d + "/a.txt", 10)) > len(shots)

    class A:
        pass
    x = A()
    x.article, x.output, x.model, x.language, x.voice, x.actor_id = d + "/a.txt", d + "/o", None, None, None, None
    x.dry_run, x.speed, x.gap, x.peak, x.max_chars, x.max_seconds, x.min_seconds = True, None, 0.3, -1.0, 60, 12.0, 3.0
    cmd_build(x)
    info = json.load(open(d + "/o/info.json"))
    assert info["shots"] == len(shots) and os.path.exists(d + "/o/narration.wav")
    rows = list(csv.reader(open(d + "/o/shotlist.csv", encoding="utf-8-sig")))
    assert rows[0][0] == "镜号" and len(rows) == len(shots) + 1
    assert all(float(r[4]) >= 3.0 for r in rows[1:])
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="article_shots.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    t = s.add_parser("template"); t.add_argument("-o", "--output", default="article"); t.set_defaults(fn=cmd_template)
    for name in ("check", "build"):
        c = s.add_parser(name)
        c.add_argument("article")
        c.add_argument("--max-chars", type=int, default=60, help="merge sentences into one shot up to this many characters")
        c.add_argument("--max-seconds", type=float, default=12.0, help="flag shots longer than this")
        if name == "build":
            c.add_argument("-o", "--output", default="shots_out")
            c.add_argument("--voice", help="账号里的角色名称")
            c.add_argument("--actor-id")
            c.add_argument("--speed", type=float)
            c.add_argument("--min-seconds", type=float, default=0.0, help="pad short shots with silence up to this length")
            c.add_argument("--gap", type=float, default=0.3, help="seconds of silence between sentences")
            c.add_argument("--language")
            c.add_argument("--model", choices=("expressive", "standard"))
            c.add_argument("--peak", type=float, default=-1.0)
            c.add_argument("--dry-run", action="store_true", help="offline: placeholder tones, no key, no API call")
        c.set_defaults(fn=cmd_check if name == "check" else cmd_build)
    a = p.parse_args()
    if getattr(a, "max_chars", 60) < 10:
        raise K.KitError("--max-chars 至少 10")
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
