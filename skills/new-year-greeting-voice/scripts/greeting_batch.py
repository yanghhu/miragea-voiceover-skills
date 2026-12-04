#!/usr/bin/env python3
"""New-year greeting voice (新年祝福语音 / 批量拜年语音): one personal voice message per person, filled from a CSV and a
template file, checked before anything is generated, then voiced with your own account role.

  python3 scripts/greeting_batch.py selftest
  python3 scripts/greeting_batch.py check CONTACTS.csv --templates TEMPLATES.txt [--sign 落款] [--max-seconds 30]
  python3 scripts/greeting_batch.py preview CONTACTS.csv --templates TEMPLATES.txt [--sign 落款]
  python3 scripts/greeting_batch.py build CONTACTS.csv --templates TEMPLATES.txt -o OUT --voice 角色名
        [--sign 落款] [--only 称呼[,称呼]] [--speed 0.95] [--model expressive|standard] [--dry-run]

CONTACTS.csv (UTF-8, first line is the header): columns 称呼 (required), 关系 (optional), 事 (optional, one concrete thing).
TEMPLATES.txt: one template per line as  关系 | 模板 ; {称呼} is replaced by the name, {事} by the concrete thing (when the cell
is empty the slot and the punctuation right after it are dropped). A person whose 关系 has no template uses the 默认 line.
Each person gets their own WAV (one request per sentence, cached); the script never writes the greeting for you and never
calls anything except the official client. Python 3.9+ standard library only. MIT licence (see LICENSE.txt).
"""
import argparse
import csv
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAFE_RE = re.compile(r"[^\w\u4e00-\u9fff-]+")
SLOT_RE = re.compile(r"\{事\}[。，,.！!；;]?")
PHONE_RE = re.compile(r"\d{7,}")
TAIL_PUNCT = "。.！!，, "


def load_templates(path):
    try:
        raw = open(path, encoding="utf-8-sig").read()
    except OSError:
        raise K.KitError("找不到模板文件：%s" % path)
    out = {}
    for ln in raw.replace("\r", "").split("\n"):
        s = ln.strip()
        if not s or s.startswith("#"):
            continue
        if "|" not in s:
            raise K.KitError("模板每行写成 关系 | 模板 ，这一行缺少竖线：%s" % s[:30])
        k, v = s.split("|", 1)
        k, v = k.strip(), v.strip()
        if not k or not v:
            raise K.KitError("模板的关系和内容都不能为空：%s" % s[:30])
        out[k] = v
    if "默认" not in out:
        raise K.KitError("模板文件里需要有一行 默认 | 模板，给没有对应模板的关系用")
    return out


def load_contacts(path):
    try:
        raw = open(path, encoding="utf-8-sig", newline="").read()
    except OSError:
        raise K.KitError("找不到名单文件：%s" % path)
    rd = csv.DictReader(raw.splitlines())
    if not rd.fieldnames or "称呼" not in [h.strip() for h in rd.fieldnames]:
        raise K.KitError("名单第一行要有表头，至少包含 称呼 这一列（可选列：关系、事）")
    rows = []
    for i, r in enumerate(rd, 1):
        r = {(k or "").strip(): (v or "").strip() for k, v in r.items()}
        if not r.get("称呼"):
            continue
        rows.append({"n": len(rows) + 1, "name": r["称呼"], "rel": r.get("关系", ""), "thing": r.get("事", "")})
    if not rows:
        raise K.KitError("名单里没有任何人：每行一个人，称呼写在第一列")
    return rows


def render(row, templates, sign=""):
    tpl = templates.get(row["rel"]) or templates["默认"]
    used = row["rel"] if row["rel"] in templates else "默认"
    thing = row["thing"].strip().rstrip(TAIL_PUNCT)
    text = SLOT_RE.sub((thing + "。") if thing else "", tpl) if "{事}" in tpl else tpl
    text = text.replace("{称呼}", row["name"]).strip()
    if sign:
        text = text.rstrip()
        text += ("" if text[-1] in "。！？!?.…" else "。") + sign.strip()
    left = re.findall(r"\{[^{}]*\}", text)
    return text, used, left


def cmd_preview(a):
    rows, tpls = load_contacts(a.contacts), load_templates(a.templates)
    for r in rows:
        text, used, _ = render(r, tpls, a.sign)
        print("%d. %s（%s）：%s" % (r["n"], r["name"], used, text))
    return 0


def cmd_check(a):
    rows, tpls = load_contacts(a.contacts), load_templates(a.templates)
    names, problems, total = {}, 0, 0.0
    print("共 %d 人，%d 个模板（%s）" % (len(rows), len(tpls), "、".join(sorted(tpls))))
    for r in rows:
        text, used, left = render(r, tpls, a.sign)
        sec = sum(K.estimate_seconds(s) for s in K.sentences(text))
        total += sec
        names.setdefault(r["name"], []).append(r["n"])
        notes = []
        if r["rel"] and r["rel"] not in tpls:
            notes.append("关系“%s”没有模板，改用默认" % r["rel"])
        if left:
            notes.append("还有没替换的占位符 %s" % "、".join(left)); problems += 1
        if PHONE_RE.search(text):
            notes.append("正文里有一串长数字（像电话或号码），请确认要不要念出来")
        if a.max_seconds and sec > a.max_seconds:
            notes.append("粗估 %.0f 秒，超过 --max-seconds %.0f" % (sec, a.max_seconds)); problems += 1
        print("%d. %s｜模板：%s｜%d 字｜粗估 %.0f 秒%s" % (r["n"], r["name"], used, len(text), sec, "｜" + "；".join(notes) if notes else ""))
    dup = {k: v for k, v in names.items() if len(v) > 1}
    for k, v in dup.items():
        print("提示：称呼“%s”出现在第 %s 行，输出文件名会自动加序号区分" % (k, "、".join(map(str, v))))
    print("合计粗估 %.0f 秒｜%s" % (total, "有 %d 处需要处理" % problems if problems else "检查通过，可以 build"))
    return 1 if problems else 0


def cmd_build(a):
    K.check_speed(a.speed)
    rows, tpls = load_contacts(a.contacts), load_templates(a.templates)
    if a.only:
        want = [x.strip() for x in a.only.split(",") if x.strip()]
        miss = [w for w in want if w not in [r["name"] for r in rows]]
        if miss:
            raise K.KitError("名单里没有这些称呼：%s" % "、".join(miss))
        rows = [r for r in rows if r["name"] in want]
    todo = []
    for r in rows:
        text, used, left = render(r, tpls, a.sign)
        if left:
            raise K.KitError("第 %d 行（%s）还有没替换的占位符 %s，先运行 check" % (r["n"], r["name"], "、".join(left)))
        todo.append((r, text, used))
    K.require_key(a.dry_run)
    v = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    os.makedirs(os.path.join(a.output, "audio"), exist_ok=True)
    cache = os.path.join(a.output, "cache")
    man = []
    for r, text, used in todo:
        parts = [K.generate(s, v, cache, a.dry_run, model=a.model, speed=a.speed, language=a.language,
                            label="%d/%d %s" % (r["n"], len(todo), r["name"])) for s in K.sentences(text)]
        pcm = parts[0]
        for p in parts[1:]:
            pcm += K.silence(a.gap) + p
        fn = "%02d_%s.wav" % (r["n"], SAFE_RE.sub("_", r["name"]))
        K.write_wav(os.path.join(a.output, "audio", fn), K.normalize(pcm, a.peak))
        man.append([r["n"], r["name"], used, fn, round(K.duration(pcm), 2), text])
    with open(os.path.join(a.output, "manifest.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["编号", "称呼", "用的模板", "文件", "时长秒", "正文"])
        w.writerows(man)
    print("%d 人 → %s/audio/、manifest.csv%s" % (len(man), a.output, "  [dry-run：占位提示音，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    d = tempfile.mkdtemp()
    c, t = os.path.join(d, "c.csv"), os.path.join(d, "t.txt")
    open(c, "w", encoding="utf-8").write("称呼,关系,事\n王总,客户,配合很顺\n阿姨,,\n")
    open(t, "w", encoding="utf-8").write("客户 | {称呼}好。{事}。谢谢。\n默认 | {称呼}好。{事}谢谢。\n")
    rows, tp = load_contacts(c), load_templates(t)
    assert render(rows[0], tp)[0] == "王总好。配合很顺。谢谢。", render(rows[0], tp)
    assert render(rows[1], tp)[0] == "阿姨好。谢谢。", render(rows[1], tp)
    assert render(rows[1], tp, "——小李")[0].endswith("——小李")
    x = argparse.Namespace(contacts=c, templates=t, output=d + "/o", voice=None, actor_id=None, sign="", only=None, speed=None,
                           model=None, language=None, gap=0.3, peak=-1.0, dry_run=True)
    cmd_build(x)
    assert os.path.exists(d + "/o/manifest.csv") and len(os.listdir(d + "/o/audio")) == 2
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="greeting_batch.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)

    def base(x):
        x.add_argument("contacts")
        x.add_argument("--templates", required=True)
        x.add_argument("--sign", default="", help="text appended to every greeting, e.g. 落款")

    c = s.add_parser("check")
    base(c)
    c.add_argument("--max-seconds", type=float, default=0, help="warn when a greeting is estimated longer than this")
    c.set_defaults(fn=cmd_check)
    pv = s.add_parser("preview")
    base(pv)
    pv.set_defaults(fn=cmd_preview)
    b = s.add_parser("build")
    base(b)
    b.add_argument("-o", "--output", default="greeting_out")
    b.add_argument("--only", help="comma separated 称呼 to build")
    b.add_argument("--voice", help="exact role name in your account")
    b.add_argument("--actor-id")
    b.add_argument("--language")
    b.add_argument("--speed", type=float, help="0.25-4")
    b.add_argument("--model", choices=("expressive", "standard"))
    b.add_argument("--gap", type=float, default=0.3, help="pause between sentences, seconds")
    b.add_argument("--peak", type=float, default=-1.0)
    b.add_argument("--dry-run", action="store_true", help="offline: placeholder tones, no key, no API call")
    b.set_defaults(fn=cmd_build)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
