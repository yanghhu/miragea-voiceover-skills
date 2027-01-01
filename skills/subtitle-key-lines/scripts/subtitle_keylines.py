#!/usr/bin/env python3
"""Subtitle key lines (重点字幕挑选): from a full SRT, pick the cues a viewer must read even with the sound off
(数字金额日期、否定和警告、英文名称和缩写、操作步骤词) and write a key-lines-only SRT plus a pick list and a skip list.
Rule based and read-only: the source subtitle file is never changed. The picked cues keep their original timing.

  python3 scripts/subtitle_keylines.py selftest
  python3 scripts/subtitle_keylines.py transcribe MEDIA -o OUT [--dry-run]     # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_keylines.py demo -o DIR                              # DIR/full.srt (fictional), no key, no network
  python3 scripts/subtitle_keylines.py scan SRT -o OUT                          # scores.csv, report.md
  python3 scripts/subtitle_keylines.py pick SRT -o OUT [--per-minute 6]         # + key.srt, picks.csv, skipped.csv
  python3 scripts/subtitle_keylines.py verify SRT -o OUT [--per-minute 6]       # outputs match a fresh run, input unchanged

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, hashlib, math, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE = [
    (0.0, 3.0, "大家好，今天来一家新开的咖啡馆"),
    (3.1, 6.0, "它在巷子里面，不太好找"),
    (6.1, 9.0, "早上8点开门，周一休息"),
    (9.1, 12.0, "先说一下我是怎么发现它的"),
    (12.1, 15.0, "海盐咖啡每天只卖30杯"),
    (15.1, 18.0, "我觉得环境挺舒服的"),
    (18.1, 21.0, "千万不要带宠物进去"),
    (21.1, 24.0, "可以用 Apple Pay 付款"),
    (24.1, 27.0, "靠窗的位置最好"),
    (27.1, 30.0, "下次还要带朋友来"),
]
NUM = re.compile(r"\d+(?:[.,]\d+)*\s*(?:%|元|块|折|点|号|日|月|年|分钟|小时|秒|天|周|个|人|次|杯|份|台|件|克|千克|公斤|毫升|米|公里|岁|万|亿)?"
                 r"|[零〇一二两三四五六七八九十百千万亿]{2,}(?:元|块|折|点|号|日|月|年|分钟|小时|秒|天|周|个|人|次|杯|份|台|件|克|千克|公斤|毫升|米|公里|岁)"
                 r"|[一二两三四五六七八九十百千万]+(?:元|块|折|分钟|小时|秒|天|周|个|人|次|杯|份|台|件|克|千克|公斤|毫升|米|公里|岁)"
                 r"|百分之[零〇一二两三四五六七八九十百千]+")
NEG = re.compile(r"不要|不能|不可以|不建议|不得|禁止|别|千万|务必|一定要|必须|切记|注意|小心|警告|避免|没有|无法|不会|不行")
STEP = re.compile(r"第[一二三四五六七八九十\d]+步|首先|然后|接着|最后|点击|打开|选择|输入|下载|扫码|登录|关注|领取|报名|预约|地址|电话|网址")
LATIN = re.compile(r"[A-Za-z][A-Za-z0-9+\-.]{1,}")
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


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()[:16]


def csv_safe(x):
    x = re.sub(r"[\x00-\x1f\x7f]", " ", str(x)).lstrip()
    return "'" + x if x[:1] in "=+-@" else x


def md_safe(s):
    s = re.sub(r"[\x00-\x1f\x7f]", " ", str(s))
    for ch, rep in (("&", "＆"), ("<", "＜"), (">", "＞"), ("|", "/"), ("`", "'"), ("*", "＊"), ("_", "＿"), ("[", "（"), ("]", "）")):
        s = s.replace(ch, rep)
    return s


def score(text):
    """Return (score, reasons)."""
    why, sc = [], 0
    if NUM.search(text):
        sc += 2; why.append("数字")
    if NEG.search(text):
        sc += 2; why.append("否定或提醒")
    if STEP.search(text):
        sc += 1; why.append("步骤或行动")
    if LATIN.search(text):
        sc += 1; why.append("英文名称")
    return sc, why


def rows_for(cues):
    return [(i, "%.1f" % a, sc, "、".join(why), t) for i, (a, b, t) in enumerate(cues, 1) for sc, why in [score(t)]]


def choose(cues, per_minute):
    """Pick cues with score >= 2, at most per_minute per started minute, best score first."""
    by_min = {}
    for i, (a, b, t) in enumerate(cues, 1):
        sc, _ = score(t)
        if sc >= 2:
            by_min.setdefault(int(a // 60), []).append((-sc, i))
    picked = set()
    for m, items in by_min.items():
        for _, i in sorted(items)[:per_minute]:
            picked.add(i)
    return picked


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows([[csv_safe(x) for x in r] for r in rows])


def picks_tables(cues, per_minute):
    picked = choose(cues, per_minute)
    pk, sk = [], []
    for i, (a, b, t) in enumerate(cues, 1):
        sc, why = score(t)
        if i in picked:
            pk.append((i, "%.1f" % a, "%.1f" % b, sc, "、".join(why), t))
        else:
            sk.append((i, "%.1f" % a, sc, "分数不够" if sc < 2 else "超过每分钟上限", t))
    return picked, pk, sk


def report(a, cues, extra=None):
    md = ["# 重点字幕挑选报告", "", "字幕 %d 条（输入指纹 %s）。" % (len(cues), sha(a.srt))]
    if extra:
        pk, sk, per = extra
        md.append("每分钟最多 %d 条，挑出 %d 条，略过 %d 条：" % (per, len(pk), len(sk)))
        for i, st, en, sc, why, t in pk[:12]:
            md.append("- 第 %s 条 %ss（%s）%s" % (i, st, md_safe(why), md_safe(t)))
    md += ["", "只按规则挑选，不改原字幕；规则会漏掉没收录的写法、也会多选，听障观众需要完整字幕，最终请人工确认。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_scan(a):
    cues = read_subs(a.srt)
    os.makedirs(a.output, exist_ok=True)
    rows = rows_for(cues)
    write_csv(os.path.join(a.output, "scores.csv"), ["cue", "start_s", "score", "reasons", "text"], rows)
    report(a, cues)
    hot = [r for r in rows if r[2] >= 2]
    print("字幕 %d 条，分数 2 以上 %d 条；清单见 %s/scores.csv" % (len(cues), len(hot), a.output))
    for i, st, sc, why, t in hot[:8]:
        print("  第 %s 条 [%s] %s" % (i, why, t))
    return 0


def cmd_pick(a):
    cues = read_subs(a.srt)
    os.makedirs(a.output, exist_ok=True)
    cmd_scan_quiet(a, cues)
    picked, pk, sk = picks_tables(cues, a.per_minute)
    K.write_srt(os.path.join(a.output, "key.srt"), [(cues[i - 1][0], cues[i - 1][1], cues[i - 1][2]) for i in sorted(picked)])
    write_csv(os.path.join(a.output, "picks.csv"), ["cue", "start_s", "end_s", "score", "reasons", "text"], pk)
    write_csv(os.path.join(a.output, "skipped.csv"), ["cue", "start_s", "score", "why_skipped", "text"], sk)
    report(a, cues, (pk, sk, a.per_minute))
    print("字幕 %d 条，挑出重点 %d 条，略过 %d 条（每分钟最多 %d 条）" % (len(cues), len(pk), len(sk), a.per_minute))
    for i, st, en, sc, why, t in pk:
        print("  第 %s 条 [%s] %s" % (i, why, t))
    print("重点字幕见 %s/key.srt，明细见 picks.csv、skipped.csv" % a.output)
    return 0


def cmd_scan_quiet(a, cues):
    write_csv(os.path.join(a.output, "scores.csv"), ["cue", "start_s", "score", "reasons", "text"], rows_for(cues))


def cmd_verify(a):
    cues = read_subs(a.srt)
    for name in ("scores.csv", "picks.csv", "skipped.csv", "key.srt", "report.md"):
        if not os.path.isfile(os.path.join(a.output, name)):
            raise Err("找不到 %s/%s，先运行 pick" % (a.output, name))
    if "输入指纹 %s" % sha(a.srt) not in open(os.path.join(a.output, "report.md"), encoding="utf-8").read():
        print("不一致：字幕文件与生成报告时不同，请重新运行 pick")
        return 1
    picked, pk, sk = picks_tables(cues, a.per_minute)
    for name, data in (("scores.csv", rows_for(cues)), ("picks.csv", pk), ("skipped.csv", sk)):
        got = list(csv.reader(open(os.path.join(a.output, name), encoding="utf-8", newline="")))[1:]
        if len(got) != len(data):
            print("不一致：%s 行数 %d，重新计算为 %d（每分钟上限是否和 pick 时一致？）" % (name, len(got), len(data)))
            return 1
    key = read_subs(os.path.join(a.output, "key.srt"))
    src = {(round(x, 2), round(y, 2), t) for x, y, t in cues}
    if len(key) != len(pk) or any((round(x, 2), round(y, 2), t) not in src for x, y, t in key):
        print("不一致：key.srt 里有条目不在原字幕里，或条数与 picks.csv 不同")
        return 1
    print("核对通过：字幕 %d 条，重点 %d 条，key.srt 每条都来自原字幕且时间不变，原字幕未被修改（指纹 %s）" % (len(cues), len(key), sha(a.srt)))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "full.srt"), SAMPLE)
    print("已写出示例：%s/full.srt（虚构，10 条探店口播字幕，含开门时间、每天30杯、千万不要带宠物等）" % a.output)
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
    assert score("早上8点开门")[0] >= 2 and score("千万不要带宠物")[0] >= 2
    assert score("我觉得环境挺舒服的")[0] == 0 and score("靠窗的位置最好")[0] == 0
    assert score("可以用 Apple Pay 付款")[0] == 1 and score("原价九十九元")[0] >= 2
    assert csv_safe("  =1+1") == "'=1+1" and "<" not in md_safe("<b>")
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/full.srt", output=d + "/o", per_minute=6)
    assert cmd_pick(ns) == 0 and cmd_verify(ns) == 0
    picked, pk, sk = picks_tables(read_subs(ns.srt), 6)
    assert len(pk) == 3, pk
    assert len(choose(read_subs(ns.srt), 2)) == 2
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_keylines.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="kl_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="kl_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    x = s.add_parser("scan"); x.add_argument("srt"); x.add_argument("-o", "--output", default="kl_out"); x.set_defaults(fn=cmd_scan)
    for nm, fn in (("pick", cmd_pick), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="kl_out"); x.add_argument("--per-minute", type=int, default=6); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
