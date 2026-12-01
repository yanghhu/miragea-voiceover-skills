#!/usr/bin/env python3
"""Scenic-spot / museum audio guide voicing (景区讲解·导览音频): a point-numbered commentary text -> one audio file per
point named by its number (01-name.wav), a full-tour audio, a guide.csv point table and a qr_list.csv for QR codes or
guide devices. A point can be re-voiced alone with --only.

  python3 scripts/scenic_guide.py selftest
  python3 scripts/scenic_guide.py check GUIDE.txt [--max-seconds 120]
  python3 scripts/scenic_guide.py plan GUIDE.txt [--speed 1.0]
  python3 scripts/scenic_guide.py build GUIDE.txt -o OUT [--voice 角色名称] [--only 1,3] [--speed 1.0] [--dry-run]

Guide file (UTF-8 text): a line `## 点位01 名称` (or `## 01 名称`, `## stop 1 Name`) starts a point; every other non-empty
line is commentary of that point; a line starting with a single `#` is a note. Outputs: OUT/points/NN-名称.wav,
OUT/tour.wav, OUT/tour.srt, OUT/guide.csv, OUT/qr_list.csv, cache/ (a sentence is generated once).
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
HEAD_RE = re.compile(r"^\s*##\s*(?:点位|景点|展品|站点|stop|point|no\.?)?\s*([0-9]+)?\s*[.、:：\-]?\s*(.*)$", re.I)


def safe(name):
    name = re.sub(r"[\\/:*?\"<>|\s]+", "_", name).strip("_")
    return name[:24] or "point"


def parse(path):
    raw = open(path, encoding="utf-8-sig").read().replace("\r", "")
    points, cur, title = [], None, ""
    for line in raw.split("\n"):
        if not line.strip():
            continue
        if line.lstrip().startswith("##"):
            m = HEAD_RE.match(line)
            cur = {"no": int(m.group(1)) if m.group(1) else len(points) + 1, "name": m.group(2).strip() or "点位", "lines": []}
            points.append(cur)
            continue
        if line.lstrip().startswith("#"):
            if not title:
                title = line.lstrip("# ").strip()
            continue
        if cur is None:
            cur = {"no": 1, "name": "开场", "lines": []}
            points.append(cur)
        cur["lines"].append(line.strip())
    points = [p for p in points if p["lines"]]
    if not points:
        raise K.KitError("没有可朗读的讲解词：用 ## 点位01 大门广场 开一个点位，下面写讲解词")
    seen = set()
    for p in points:
        if p["no"] in seen:
            raise K.KitError("点位编号重复：%d，每个点位编号要唯一" % p["no"])
        seen.add(p["no"])
    return title, points


def point_seconds(p, speed):
    return sum(K.estimate_seconds(t) for t in p["lines"]) / (speed or 1.0) + 0.4 * len(p["lines"])


def fname(p):
    return "%02d-%s.wav" % (p["no"], safe(p["name"]))


def cmd_check(a):
    _, pts = parse(a.guide)
    bad = 0
    for p in pts:
        s = point_seconds(p, a.speed)
        chars = sum(len(t) for t in p["lines"])
        flag = ""
        if s > a.max_seconds:
            flag, bad = "  偏长，建议拆成两个点位", bad + 1
        print("点位%02d  %s  %d 字  约 %.0f 秒%s" % (p["no"], p["name"], chars, s, flag))
    print("共 %d 个点位，%d 个超过 %.0f 秒" % (len(pts), bad, a.max_seconds))
    return 0


def cmd_plan(a):
    _, pts = parse(a.guide)
    t = 0.0
    for p in pts:
        s = point_seconds(p, a.speed)
        print("点位%02d  %s  约 %.0f 秒  文件 %s" % (p["no"], p["name"], s, fname(p)))
        t += s
    print("共 %d 个点位，全程约 %.1f 分钟（粗估，以 build 实测为准）" % (len(pts), t / 60))
    return 0


def parse_only(v):
    if not v:
        return None
    try:
        return {int(x) for x in v.split(",") if x.strip()}
    except ValueError:
        raise K.KitError("--only 要写成点位编号，例如 --only 1,3")


def cmd_build(a):
    K.check_speed(a.speed)
    title, pts = parse(a.guide)
    only = parse_only(a.only)
    if only and not only & {p["no"] for p in pts}:
        raise K.KitError("--only 里的编号在讲解词里都不存在")
    K.require_key(a.dry_run)
    vargs = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    cache = os.path.join(a.output, "cache")
    os.makedirs(os.path.join(a.output, "points"), exist_ok=True)
    tour, cues, rows, qr = K.silence(0.5), [], [], []
    for p in pts:
        if only and p["no"] not in only:
            continue
        seg = None
        for text in p["lines"]:
            for sent in K.sentences(text):
                w = K.generate(sent, vargs, cache, a.dry_run, model=a.model, speed=a.speed, language=a.language,
                               label="点位%02d" % p["no"])
                seg = w if seg is None else seg + K.silence(a.line_gap) + w
        page = K.silence(a.lead) + seg + K.silence(a.tail)
        K.write_wav(os.path.join(a.output, "points", fname(p)), K.normalize(page, a.peak))
        start = K.duration(tour)
        cues.append((start + a.lead, start + a.lead + K.duration(seg), "%02d %s" % (p["no"], p["name"])))
        tour = tour + page + K.silence(a.point_gap)
        rows.append((p["no"], p["name"], fname(p), round(K.duration(page), 1), sum(len(t) for t in p["lines"])))
        qr.append((p["no"], p["name"], a.url_prefix + fname(p)))
    K.write_wav(os.path.join(a.output, "tour.wav"), K.normalize(tour, a.peak))
    K.write_srt(os.path.join(a.output, "tour.srt"), cues)
    with open(os.path.join(a.output, "guide.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["no", "name", "file", "seconds", "chars"])
        w.writerows(rows)
    with open(os.path.join(a.output, "qr_list.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["no", "name", "audio_url_or_path"])
        w.writerows(qr)
    print("%d 个点位 → %s/（points/ 每点一个音频 / tour.wav / tour.srt / guide.csv / qr_list.csv）全程约 %.1f 分钟%s" % (
        len(rows), a.output, K.duration(tour) / 60, "  [dry-run：占位音频，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "g.txt")
    open(p, "w", encoding="utf-8").write("# 测试\n## 点位01 大门\n欢迎来到这里。\n## 点位02 古塔\n这座塔始建于很久以前。\n")
    t, pts = parse(p)
    assert t == "测试" and [x["no"] for x in pts] == [1, 2] and pts[1]["name"] == "古塔", pts
    assert fname(pts[0]) == "01-大门.wav"
    class A: pass
    x = A(); x.guide = p; x.output = d + "/o"; x.voice = x.actor_id = x.model = x.language = x.only = None
    x.speed, x.lead, x.tail, x.peak, x.line_gap, x.point_gap, x.dry_run, x.url_prefix = 1.0, 0.5, 1.0, -1.0, 0.4, 1.0, True, ""
    cmd_build(x)
    for f in ("tour.wav", "tour.srt", "guide.csv", "qr_list.csv", "points/01-大门.wav", "points/02-古塔.wav"):
        assert os.path.exists(d + "/o/" + f), f
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="scenic_guide.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    for name in ("check", "plan", "build"):
        c = s.add_parser(name)
        c.add_argument("guide")
        c.add_argument("--speed", type=float, default=1.0)
        if name == "check":
            c.add_argument("--max-seconds", type=float, default=120.0)
        if name == "build":
            c.add_argument("-o", "--output", default="guide_out")
            c.add_argument("--voice", help="account role name")
            c.add_argument("--actor-id", help="role ID")
            c.add_argument("--only", help="只重配这些点位编号，例如 1,3")
            c.add_argument("--language")
            c.add_argument("--model", choices=("expressive", "standard"))
            c.add_argument("--lead", type=float, default=0.8)
            c.add_argument("--tail", type=float, default=1.2)
            c.add_argument("--line-gap", type=float, default=0.4)
            c.add_argument("--point-gap", type=float, default=2.0)
            c.add_argument("--peak", type=float, default=-1.0)
            c.add_argument("--url-prefix", default="", help="写进 qr_list.csv 的音频地址前缀，如 https://你的域名/audio/")
            c.add_argument("--dry-run", action="store_true")
        c.set_defaults(fn={"check": cmd_check, "plan": cmd_plan, "build": cmd_build}[name])
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
