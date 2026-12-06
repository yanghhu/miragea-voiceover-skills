#!/usr/bin/env python3
"""Voice casting audition (选角试音): the same test line voiced by several candidate roles, then lock the cast.

  python3 scripts/casting_audition.py selftest
  python3 scripts/casting_audition.py check ROLES.txt --voices 声音A,声音B,声音C
  python3 scripts/casting_audition.py audition ROLES.txt --voices 声音A,声音B=ACTOR_ID,声音C -o OUT
        [--model expressive|standard] [--speed 1.0] [--gap 0.8] [--dry-run]
  python3 scripts/casting_audition.py lock OUT/audition_sheet.csv -o OUT/cast.txt [--best]

ROLES.txt: one role per line, "角色：试音台词" (full-width or ASCII colon). Lines starting with # or // are comments.
--voices: candidate roles that already exist in your account. "名称" is matched by exact name; "标签=ACTOR_ID" uses the ID.
audition: for every role and every candidate one request to the official client (cached). Outputs clips/, one compare
WAV per role (a short beep count marks the candidate: one beep = candidate 1, two beeps = candidate 2 ...),
audition_sheet.csv (score and pick columns left empty for you) and audition.md. lock: reads the sheet back, takes the
row marked in the 选中 column of each role (or the highest 打分 with --best) and writes cast.txt plus the ready-to-paste
--cast / --cast-id arguments of dialogue_stems.py. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, json, os, re, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
MAX_CANDIDATES = 6
SAMPLE = "# 示例：角色：试音台词\n旁白：夜里十一点，办公室只剩一盏灯。\n小满：这个版本明天就要上线，你怎么才告诉我？\n"
MARKS = ("1", "是", "x", "X", "✓", "√", "选", "y", "Y", "yes")
HEAD = ["角色", "候选", "音色", "文件", "秒数", "打分1-5", "选中", "备注"]


def parse_roles(raw):
    roles = []
    for ln in raw.replace("\r", "").split("\n"):
        s = ln.strip()
        if not s or s.startswith("#") or s.startswith("//"):
            continue
        m = re.match(r"^([^：:]{1,20})[：:]\s*(.+)$", s)
        if not m:
            raise K.KitError("这一行没有“角色：台词”的格式：%s" % s[:20])
        if any(r["role"] == m.group(1).strip() for r in roles):
            raise K.KitError("角色重复：%s（每个角色写一行试音台词）" % m.group(1).strip())
        roles.append({"role": m.group(1).strip(), "text": m.group(2).strip()})
    if not roles:
        raise K.KitError("角色表里没有可用的行")
    return roles


def read_roles(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到角色表：%s（示例在 examples/roles.txt）" % path)
    return parse_roles(open(path, encoding="utf-8-sig").read())


def parse_voices(spec):
    """'声音A,声音B=ID' -> [{'label','by','value'}]"""
    out = []
    for part in (spec or "").split(","):
        part = part.strip()
        if not part:
            continue
        if "=" in part:
            label, ident = [x.strip() for x in part.split("=", 1)]
            out.append({"label": label, "by": "id", "value": ident})
        else:
            out.append({"label": part, "by": "name", "value": part})
    labels = [v["label"] for v in out]
    if len(set(labels)) != len(labels):
        raise K.KitError("候选音色名称重复")
    if not out:
        raise K.KitError("没有候选音色：用 --voices 声音A,声音B,声音C 指定（账号里已有的角色，python3 scripts/miragea_audio.py actors 查看）")
    if len(out) > MAX_CANDIDATES:
        raise K.KitError("候选音色最多 %d 个，请分批试听" % MAX_CANDIDATES)
    return out


def vargs_of(v):
    return K.voice_args(v["value"] if v["by"] == "name" else None, v["value"] if v["by"] == "id" else None)


def safe(s):
    return re.sub(r"[^\w\u4e00-\u9fff-]+", "_", s).strip("_")[:16] or "x"


def cmd_check(a):
    roles = read_roles(a.roles)
    voices = parse_voices(a.voices)
    n = len(roles) * len(voices)
    sec = sum(K.estimate_seconds(r["text"]) for r in roles) * len(voices)
    print("%d 个角色 × %d 个候选音色 = %d 条试听，按阅读速度估算共约 %.0f 秒音频" % (len(roles), len(voices), n, sec))
    for r in roles:
        print("  %s：%d 字" % (r["role"], len(r["text"])))
    if any(len(r["text"]) < 8 for r in roles):
        print("提示：试音台词太短听不出差别，建议每个角色至少一整句话。")
    return 0


def cmd_audition(a):
    K.check_speed(a.speed)
    roles = read_roles(a.roles)
    voices = parse_voices(a.voices)
    K.require_key(a.dry_run)
    out = a.output
    os.makedirs(out + "/clips", exist_ok=True)
    os.makedirs(out + "/compare", exist_ok=True)
    rows = []
    for ri, r in enumerate(roles, 1):
        parts = []
        for vi, v in enumerate(voices, 1):
            vargs = ["--dry-run"] if a.dry_run else vargs_of(v)
            w = K.generate(r["text"], vargs, out + "/cache", a.dry_run, model=a.model, speed=a.speed,
                           label="%s / %s" % (r["role"], v["label"]))
            w = K.normalize(w, -3.0)
            fn = "clips/R%02d_%s_V%d_%s.wav" % (ri, safe(r["role"]), vi, safe(v["label"]))
            K.write_wav(out + "/" + fn, w)
            beeps = K.silence(0)
            for _ in range(vi):
                beeps = beeps + K.tone(880, 0.12, level=0.3) + K.silence(0.1)
            parts += [beeps, K.silence(0.35), w, K.silence(a.gap)]
            rows.append([r["role"], vi, v["label"], fn, "%.1f" % K.duration(w), "", "", ""])
        track = K.silence(0)
        for p in parts:
            track = track + p
        K.write_wav(out + "/compare/R%02d_%s.wav" % (ri, safe(r["role"])), track)
    with open(out + "/audition_sheet.csv", "w", encoding="utf-8-sig", newline="") as f:
        cw = csv.writer(f)
        cw.writerow(HEAD)
        cw.writerows(rows)
    md = ["# 选角试听表", "", "| 角色 | 候选 | 音色 | 文件 | 秒数 |", "|---|---|---|---|---|"]
    md += ["| %s | %s | %s | %s | %s |" % tuple(r[:5]) for r in rows]
    md += ["", "试听 compare/ 里每个角色的对比音频（一声提示=候选1，两声=候选2……），在 audition_sheet.csv 的“选中”列填 1，再运行 lock。"]
    open(out + "/audition.md", "w", encoding="utf-8").write("\n".join(md) + "\n")
    json.dump({"version": VERSION, "dry_run": bool(a.dry_run), "roles": [r["role"] for r in roles],
               "candidates": [v["label"] for v in voices]}, open(out + "/audition.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d 个角色 × %d 个候选 = %d 条试听 → %s/（clips/，compare/，audition_sheet.csv，audition.md）%s"
          % (len(roles), len(voices), len(rows), out, "  [dry-run：占位音频，未调用接口]" if a.dry_run else ""))
    for ri, r in enumerate(roles, 1):
        print("  R%02d %s：compare/R%02d_%s.wav" % (ri, r["role"], ri, safe(r["role"])))
    return 0


def read_sheet(path):
    if not os.path.isfile(path):
        raise K.KitError("找不到试听表：%s（先运行 audition）" % path)
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows or "角色" not in rows[0] or "音色" not in rows[0]:
        raise K.KitError("试听表格式不对，需要 audition 生成的 audition_sheet.csv")
    return rows


def score_of(row):
    try:
        return float((row.get("打分1-5") or "").strip())
    except ValueError:
        return None


def pick(rows, best):
    roles = []
    for r in rows:
        if r["角色"] not in roles:
            roles.append(r["角色"])
    chosen, problems = {}, []
    for role in roles:
        mine = [r for r in rows if r["角色"] == role]
        marked = [r for r in mine if (r.get("选中") or "").strip() in MARKS]
        if len(marked) == 1:
            chosen[role] = marked[0]
        elif len(marked) > 1:
            problems.append("角色“%s”选中了 %d 个候选，只能留一个" % (role, len(marked)))
        elif best:
            scored = [r for r in mine if score_of(r) is not None]
            if scored:
                chosen[role] = max(scored, key=score_of)
            else:
                problems.append("角色“%s”没有选中也没有打分" % role)
        else:
            problems.append("角色“%s”还没有选中候选（在“选中”列填 1，或加 --best 取最高分）" % role)
    return roles, chosen, problems


def cmd_lock(a):
    rows = read_sheet(a.sheet)
    roles, chosen, problems = pick(rows, a.best)
    if problems:
        for p in problems:
            print("  - " + p)
        print("没有生成 cast.txt：%d 个问题" % len(problems), file=sys.stderr)
        return 1
    os.makedirs(os.path.dirname(os.path.abspath(a.output)), exist_ok=True)
    lines, args = [], []
    for role in roles:
        label = chosen[role]["音色"]
        lines.append("%s=%s" % (role, label))
        args.append("--cast %s=%s" % (role, label))
    open(a.output, "w", encoding="utf-8").write("\n".join(lines) + "\n")
    print("已定稿 %d 个角色 → %s" % (len(roles), a.output))
    for l in lines:
        print("  " + l)
    print("可粘贴到 dialogue_stems.py build 后面：" + " ".join(args))
    print("（候选写成 标签=ACTOR_ID 的，请把对应参数改成 --cast-id 角色=ACTOR_ID）")
    return 0


def cmd_selftest(a):
    roles = parse_roles(SAMPLE)
    assert [r["role"] for r in roles] == ["旁白", "小满"]
    v = parse_voices("声音A,声音B=ID123")
    assert v[1]["by"] == "id" and v[1]["value"] == "ID123"
    for bad in ("", "没有冒号的行"):
        try:
            parse_roles(bad)
            assert False
        except K.KitError:
            pass
    try:
        parse_voices("")
        assert False
    except K.KitError:
        pass
    d = tempfile.mkdtemp()
    open(d + "/r.txt", "w", encoding="utf-8").write(SAMPLE)
    import contextlib, io
    ns = argparse.Namespace(roles=d + "/r.txt", voices="声音A,声音B", output=d + "/o", model=None, speed=None, gap=0.8, dry_run=True)
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_audition(ns)
    rows = read_sheet(d + "/o/audition_sheet.csv")
    assert len(rows) == 4
    rows[1]["选中"] = "1"
    rows[2]["打分1-5"] = "4"
    _, chosen, problems = pick(rows, True)
    assert not problems and chosen["旁白"]["音色"] == "声音B" and chosen["小满"]["音色"] == "声音A"
    _, _, problems = pick(rows, False)
    assert len(problems) == 1
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="casting_audition.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    c = s.add_parser("check"); c.add_argument("roles"); c.add_argument("--voices", required=True); c.set_defaults(fn=cmd_check)
    u = s.add_parser("audition"); u.add_argument("roles"); u.add_argument("--voices", required=True)
    u.add_argument("-o", "--output", default="casting_out"); u.add_argument("--model", choices=("expressive", "standard"))
    u.add_argument("--speed", type=float); u.add_argument("--gap", type=float, default=0.8)
    u.add_argument("--dry-run", action="store_true"); u.set_defaults(fn=cmd_audition)
    l = s.add_parser("lock"); l.add_argument("sheet"); l.add_argument("-o", "--output", default="cast.txt")
    l.add_argument("--best", action="store_true"); l.set_defaults(fn=cmd_lock)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
