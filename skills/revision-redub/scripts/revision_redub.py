#!/usr/bin/env python3
"""Revision redub (口播改稿补录 / 局部重配): after a voiceover script is edited, only the changed lines are voiced again;
unchanged lines come back from the cache, and the whole track is joined again with matched loudness.

  python3 scripts/revision_redub.py selftest
  python3 scripts/revision_redub.py diff OLD.txt NEW.txt
  python3 scripts/revision_redub.py build NEW.txt -o OUT --voice 角色名 [--old OLD.txt] [--gap 0.35] [--para-gap 0.8]
        [--no-match] [--model expressive|standard] [--speed 1.0] [--language zh] [--dry-run]

Script format (UTF-8): one sentence per line; an empty line starts a new paragraph (longer pause); a line starting with # or //
is a comment. diff compares two versions line by line and says which lines are kept, changed, added or removed.
build voices every line (a line already in OUT/cache with the same text, role and options is reused, not requested again),
trims leading and trailing silence, matches loudness line to line (within 6 dB of the median), joins with a short fade and
writes OUT/full.wav, OUT/lines/NN.wav, report.csv (status 复用 or 新生成), changes.txt, full.lrc, info.json.
Run build again in the same OUT after editing the script: only the edited lines are requested. Python 3.9+ standard library only.
MIT licence (see LICENSE.txt).
"""
import argparse
import array
import csv
import difflib
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"


def load(path):
    """-> list of (text, new_paragraph_before)"""
    items, newpara = [], False
    try:
        raw = open(path, encoding="utf-8-sig").read()
    except OSError:
        raise K.KitError("找不到文件：%s" % path)
    for ln in raw.replace("\r", "").split("\n"):
        s = ln.strip()
        if not s:
            newpara = bool(items)
            continue
        if s.startswith("#") or s.startswith("//"):
            continue
        items.append((s, newpara))
        newpara = False
    if not items:
        raise K.KitError("稿子是空的：每行写一句，空行分段，#开头是注释")
    return items


def compare(old, new):
    """-> per new line: 'same' | 'changed' | 'added'; and list of removed old lines. old/new are lists of text."""
    sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
    status, removed = ["added"] * len(new), []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            for j in range(j1, j2):
                status[j] = "same"
        elif tag == "replace":
            for j in range(j1, j2):
                status[j] = "changed"
            removed += [(i + 1, old[i]) for i in range(i1 + (j2 - j1), i2)] if i2 - i1 > j2 - j1 else []
            if j2 - j1 > i2 - i1:
                for j in range(j1 + (i2 - i1), j2):
                    status[j] = "added"
        elif tag == "delete":
            removed += [(i + 1, old[i]) for i in range(i1, i2)]
        elif tag == "insert":
            for j in range(j1, j2):
                status[j] = "added"
    return status, removed


LABEL = {"same": "保留", "changed": "改动", "added": "新增"}


def cmd_diff(a):
    old = [t for t, _ in load(a.old)]
    new = [t for t, _ in load(a.new)]
    status, removed = compare(old, new)
    for n, (t, st) in enumerate(zip(new, status), 1):
        if st != "same":
            print("  %02d %s：%s" % (n, LABEL[st], t))
    for i, t in removed:
        print("  旧稿第 %d 行已删除：%s" % (i, t))
    c = {k: status.count(k) for k in LABEL}
    print("对比完成：保留 %d 句，改动 %d 句，新增 %d 句，删除 %d 句；重配只需要请求改动和新增的 %d 句"
          % (c["same"], c["changed"], c["added"], len(removed), c["changed"] + c["added"]))
    return 0


def rms(s):
    if not len(s):
        return 0.0
    return (sum(v * v for v in s) / float(len(s))) ** 0.5


def trim(s, keep=0.03):
    p = K.peak(s)
    if not p:
        return s
    th = max(40, int(p * 0.02))
    i, j = 0, len(s)
    while i < j and abs(s[i]) < th:
        i += 1
    while j > i and abs(s[j - 1]) < th:
        j -= 1
    k = int(K.RATE * keep)
    return s[max(0, i - k):min(len(s), j + k)]


def fade(s, sec=0.015):
    n = min(int(K.RATE * sec), len(s) // 2)
    out = array.array("h", s)
    for i in range(n):
        f = i / float(n)
        out[i] = int(out[i] * f)
        out[len(out) - 1 - i] = int(out[len(out) - 1 - i] * f)
    return out


def cmd_build(a):
    K.check_speed(a.speed)
    items = load(a.script)
    texts = [t for t, _ in items]
    old_status = None
    if a.old:
        old_status, removed = compare([t for t, _ in load(a.old)], texts)
    K.require_key(a.dry_run)
    v = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    cache = os.path.join(a.output, "cache")
    opts = {"model": a.model, "speed": a.speed, "tags": [], "language": a.language}
    raw, states = [], []
    for n, t in enumerate(texts, 1):
        if a.dry_run:
            hit = bool(old_status) and old_status[n - 1] == "same"
        else:
            hit = os.path.exists(os.path.join(cache, K.line_key(t, v, opts)[:24] + ".wav"))
        states.append("复用" if hit else "新生成")
        raw.append(trim(K.generate(t, v, cache, a.dry_run, model=a.model, speed=a.speed, language=a.language,
                                   label="%02d 新生成 %s" % (n, t[:16]))))
    levels = sorted(r for r in (rms(s) for s in raw) if r > 0)
    med = levels[len(levels) // 2] if levels else 0
    track, rows, lrc, cur = array.array("h"), [], [], 0.0
    os.makedirs(os.path.join(a.output, "lines"), exist_ok=True)
    for n, ((t, newpara), s, st) in enumerate(zip(items, raw, states), 1):
        if not a.no_match and med and rms(s):
            db = max(-6.0, min(6.0, 20 * __import__("math").log10(med / rms(s))))
            s = K.gain(s, db)
        s = fade(s)
        K.write_wav(os.path.join(a.output, "lines", "%02d.wav" % n), s)
        if n > 1:
            gap = a.para_gap if newpara else a.gap
            track.extend(K.silence(gap))
            cur += gap
        start = cur
        track.extend(s)
        cur += K.duration(s)
        rows.append([n, st, round(start, 2), round(K.duration(s), 2), t])
        lrc.append((start, cur, t))
    K.write_wav(os.path.join(a.output, "full.wav"), K.normalize(track, a.peak))
    K.write_lrc(os.path.join(a.output, "full.lrc"), lrc, "revision-redub")
    with open(os.path.join(a.output, "report.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["编号", "状态", "开始秒", "时长秒", "台词"])
        w.writerows(rows)
    fresh = states.count("新生成")
    with open(os.path.join(a.output, "changes.txt"), "w", encoding="utf-8") as f:
        for r in rows:
            if r[1] == "新生成":
                f.write("第 %d 句（%s 处）：%s\n" % (r[0], "%d:%04.1f" % divmod(r[2], 60), r[4]))
        if not fresh:
            f.write("没有需要重新生成的句子\n")
    json.dump({"lines": len(texts), "reused": len(texts) - fresh, "generated": fresh, "total_seconds": round(K.duration(track), 2),
               "dry_run": a.dry_run}, open(os.path.join(a.output, "info.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%d 句 → %s/full.wav（全长 %d:%04.1f）；复用 %d 句，新生成 %d 句%s" % (
        len(texts), a.output, int(K.duration(track) // 60), K.duration(track) % 60, len(texts) - fresh, fresh,
        "  [dry-run：占位提示音，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_selftest(a):
    st, rem = compare(["甲。", "乙。", "丙。", "丁。"], ["甲。", "乙改。", "丙。", "新增。", "丁。"])
    assert st == ["same", "changed", "same", "added", "same"] and rem == [], (st, rem)
    st, rem = compare(["甲。", "乙。", "丙。"], ["甲。", "丙。"])
    assert st == ["same", "same"] and rem == [(2, "乙。")], (st, rem)
    d = tempfile.mkdtemp()
    p = os.path.join(d, "n.txt")
    open(p, "w", encoding="utf-8").write("# c\n第一句。\n第二句话。\n\n第三段第一句。\n")
    it = load(p)
    assert len(it) == 3 and it[2][1] and not it[1][1]
    x = argparse.Namespace(script=p, old=None, output=d + "/o", voice=None, actor_id=None, model=None, speed=None, language=None,
                           gap=0.35, para_gap=0.8, no_match=False, peak=-1.0, dry_run=True)
    cmd_build(x)
    assert json.load(open(d + "/o/info.json"))["lines"] == 3 and os.path.exists(d + "/o/full.wav")
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="revision_redub.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("diff")
    d.add_argument("old")
    d.add_argument("new")
    d.set_defaults(fn=cmd_diff)
    b = s.add_parser("build")
    b.add_argument("script")
    b.add_argument("-o", "--output", default="redub_out")
    b.add_argument("--old", help="previous version of the script (marks kept lines in --dry-run)")
    b.add_argument("--voice", help="exact role name in your account")
    b.add_argument("--actor-id")
    b.add_argument("--language")
    b.add_argument("--speed", type=float, help="0.25-4")
    b.add_argument("--model", choices=("expressive", "standard"))
    b.add_argument("--gap", type=float, default=0.35, help="pause between lines, seconds")
    b.add_argument("--para-gap", type=float, default=0.8, help="pause at an empty line, seconds")
    b.add_argument("--no-match", action="store_true", help="do not match loudness between lines")
    b.add_argument("--peak", type=float, default=-1.0)
    b.add_argument("--dry-run", action="store_true", help="offline: placeholder tones, no key, no API call")
    b.set_defaults(fn=cmd_build)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
