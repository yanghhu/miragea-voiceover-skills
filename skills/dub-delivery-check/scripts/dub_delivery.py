#!/usr/bin/env python3
"""Dub delivery check (配音版本验收): compare every language version of a dub with the source timeline, then pack the versions that pass.

  python3 scripts/dub_delivery.py selftest
  python3 scripts/dub_delivery.py demo -o DEMO_DIR
  python3 scripts/dub_delivery.py check --source source.srt --versions VERSIONS_DIR [-o OUT] [--tolerance 0.10] [--min-fill 0.30]
  python3 scripts/dub_delivery.py pack --versions VERSIONS_DIR --report OUT/accept_report.csv -o DELIVERY [--include watch]

source.srt is the original timeline: line N of every version must fit the time slot of cue N. VERSIONS_DIR holds one folder per
language (en, ja, ...), each with one WAV per line named 001.wav, 002.wav ... in the order of the cues. check runs locally (no network,
no key) and writes accept_report.md, accept_report.csv and fix_list.txt: missing or extra lines, unreadable or silent files, clipped
files, lines longer than the slot (with the speed factor that would fit it) and lines far shorter than the slot. A version is
ok, watch (only short lines) or redo (anything else). pack copies the versions that pass into DELIVERY/<language>/ together with
manifest.csv (file, seconds, SHA256); versions marked redo are never copied. The tolerance and fill limits are your own choices.
It does not translate, does not judge the wording or the sync with the picture, and does not call the service.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, hashlib, io, math, os, re, shutil, sys, wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
HEAD = ["版本", "行号", "槽位秒", "配音秒", "比值", "状态", "说明"]
TIME_RE = re.compile(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)")


def _sec(h, m, s, ms):
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms.ljust(3, "0")[:3]) / 1000.0


def read_srt(path):
    with open(path, encoding="utf-8-sig") as f:
        text = f.read().replace("\r", "")
    cues = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = [x for x in block.split("\n") if x.strip() != ""]
        for i, ln in enumerate(lines):
            m = TIME_RE.search(ln)
            if m:
                g = m.groups()
                cues.append((_sec(*g[:4]), _sec(*g[4:]), " ".join(lines[i + 1:])))
                break
    if not cues:
        raise K.KitError("%s 里没有读到字幕条（需要 SRT 时间行 00:00:01,000 --> 00:00:03,000）。" % path)
    return cues


def wav_info(path):
    with open(path, "rb") as f:
        data = f.read()
    try:
        with wave.open(io.BytesIO(data)) as w:
            sr, n = w.getframerate(), w.getnframes()
    except (wave.Error, EOFError):
        return None
    s = K.to_mono16(data, sr)
    pk = K.peak(s)
    clip = sum(1 for v in s if abs(v) >= 32700)
    return dict(dur=n / float(sr), peak=pk, clip=clip)


def list_lines(folder):
    out = {}
    for fn in sorted(os.listdir(folder)):
        m = re.match(r"^(\d+)\.wav$", fn, re.I)
        if m:
            out[int(m.group(1))] = os.path.join(folder, fn)
    return out


def check_version(cues, folder, tol, min_fill, clip_limit=3):
    files = list_lines(folder)
    rows = []
    for n, (a, b, _) in enumerate(cues, 1):
        slot = b - a
        p = files.get(n)
        if not p:
            rows.append((n, slot, 0.0, 0.0, "redo", "缺少 %03d.wav" % n))
            continue
        info = wav_info(p)
        if info is None:
            rows.append((n, slot, 0.0, 0.0, "redo", "读不出 WAV（需要标准 PCM WAV）"))
            continue
        d = info["dur"]
        ratio = d / slot if slot > 0 else 0.0
        if info["peak"] < 200:
            rows.append((n, slot, d, ratio, "redo", "几乎是静音"))
        elif info["clip"] > clip_limit:
            rows.append((n, slot, d, ratio, "redo", "削波 %d 点" % info["clip"]))
        elif ratio > 1 + tol:
            rows.append((n, slot, d, ratio, "redo", "比槽位长 %.2f 秒，提速到约 %.2f 倍可放进槽位" % (d - slot, ratio)))
        elif ratio < min_fill:
            rows.append((n, slot, d, ratio, "watch", "只占槽位 %d%%，确认是不是漏读" % int(round(ratio * 100))))
        else:
            rows.append((n, slot, d, ratio, "ok", ""))
    extra = sorted(k for k in files if k > len(cues))
    return rows, extra


def verdict(rows, extra):
    if extra or any(r[4] == "redo" for r in rows):
        return "redo"
    return "watch" if any(r[4] == "watch" for r in rows) else "ok"


ZH = {"ok": "合格", "watch": "注意", "redo": "待修"}


def cmd_check(a):
    cues = read_srt(a.source)
    if not os.path.isdir(a.versions):
        raise K.KitError("找不到版本文件夹 %s。" % a.versions)
    langs = sorted(d for d in os.listdir(a.versions) if os.path.isdir(os.path.join(a.versions, d)))
    if not langs:
        raise K.KitError("%s 里没有语言子文件夹（例如 en、ja），每个子文件夹放 001.wav、002.wav ……" % a.versions)
    out = a.output or "accept_out"
    os.makedirs(out, exist_ok=True)
    allrows, summary, fixes = [], [], []
    for lg in langs:
        rows, extra = check_version(cues, os.path.join(a.versions, lg), a.tolerance, a.min_fill)
        v = verdict(rows, extra)
        n_over = sum(1 for r in rows if r[4] == "redo")
        n_watch = sum(1 for r in rows if r[4] == "watch")
        summary.append((lg, v, len(rows), n_over, n_watch, extra))
        print("%-8s %s  共 %d 行，待修 %d 行，注意 %d 行%s" % (lg, ZH[v], len(rows), n_over, n_watch,
                                                       ("，多出 %d 个文件" % len(extra)) if extra else ""))
        for r in rows:
            allrows.append((lg,) + r)
            if r[4] == "redo":
                fixes.append("%s %03d  %s" % (lg, r[0], r[5]))
        for k in extra:
            fixes.append("%s %03d.wav  源字幕只有 %d 行，这个文件多余" % (lg, k, len(cues)))
    with open(os.path.join(out, "accept_report.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEAD)
        for lg, n, slot, d, ratio, st, note in allrows:
            w.writerow([lg, n, "%.2f" % slot, "%.2f" % d, "%.2f" % ratio, ZH[st], note])
    with open(os.path.join(out, "fix_list.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(fixes) + ("\n" if fixes else ""))
    md = ["# 配音版本验收报告", "", "源时间线 %d 行；容差 %d%%；占槽位下限 %d%%。" % (len(cues), int(a.tolerance * 100), int(a.min_fill * 100)), "",
          "| 版本 | 结论 | 行数 | 待修行 | 注意行 | 多出文件 |", "|---|---|---|---|---|---|"]
    for lg, v, n, o, w_, extra in summary:
        md.append("| %s | %s | %d | %d | %d | %d |" % (lg, ZH[v], n, o, w_, len(extra)))
    md += ["", "## 需要处理的行", ""]
    md += ["- " + x for x in fixes] or ["- 没有"]
    open(os.path.join(out, "accept_report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("已写入 %s/accept_report.md、accept_report.csv、fix_list.txt" % out)
    return 0


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def cmd_pack(a):
    with open(a.report, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise K.KitError("%s 是空的，先运行 check。" % a.report)
    by = {}
    for r in rows:
        by.setdefault(r["版本"], []).append(r["状态"])
    allow = {"合格"} | ({"注意"} if a.include == "watch" else set())
    os.makedirs(a.output, exist_ok=True)
    man = []
    for lg, states in sorted(by.items()):
        worst = "待修" if "待修" in states else ("注意" if "注意" in states else "合格")
        if worst not in allow:
            print("%-8s 跳过（%s）" % (lg, worst))
            continue
        src = os.path.join(a.versions, lg)
        files = sorted(list_lines(src).items())
        if len(files) != len(states):
            print("%-8s 跳过（文件数和报告不一致，请重新 check）" % lg)
            continue
        dst = os.path.join(a.output, lg)
        os.makedirs(dst, exist_ok=True)
        for n, p in files:
            q = os.path.join(dst, "%03d.wav" % n)
            shutil.copyfile(p, q)
            man.append((lg, "%03d.wav" % n, "%.2f" % wav_info(q)["dur"], sha(q)))
        print("%-8s 已打包 %d 个文件" % (lg, len(files)))
    with open(os.path.join(a.output, "manifest.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["版本", "文件", "秒", "SHA256"])
        w.writerows(man)
    print("清单 %s/manifest.csv，共 %d 个文件" % (a.output, len(man)))
    return 0


def _line(dur, rate=24000, amp=0.4, seed=1):
    return K.tone(180 + 17 * seed, dur, amp, rate)


def make_demo(out):
    os.makedirs(out, exist_ok=True)
    slots = [(0.5, 3.0), (3.5, 6.0), (6.5, 9.5), (10.0, 12.0)]
    texts = ["Source line one", "Source line two", "Source line three", "Source line four"]
    K.write_srt(os.path.join(out, "source.srt"), [(a, b, t) for (a, b), t in zip(slots, texts)])
    spec = {
        "en": [2.3, 2.4, 2.8, 1.8],      # all fit
        "ja": [2.4, 3.6, 2.9, 1.9],      # line 2 too long
        "de": [2.4, 2.4, 2.9],           # line 4 missing
        "fr": [2.4, 2.4, 2.9, 0.4],      # line 4 very short
    }
    for lg, durs in spec.items():
        for i, d in enumerate(durs, 1):
            K.write_wav(os.path.join(out, "versions", lg, "%03d.wav" % i), _line(d, seed=i))
    return out


def cmd_demo(a):
    make_demo(a.output)
    print("wrote demo source.srt and 4 language versions to %s (stand-in tones, not speech)" % a.output)
    return 0


def cmd_selftest(a):
    import contextlib, tempfile
    d = tempfile.mkdtemp()
    make_demo(d + "/demo")
    cues = read_srt(d + "/demo/source.srt")
    assert len(cues) == 4
    res = {}
    for lg in ("en", "ja", "de", "fr"):
        res[lg] = verdict(*check_version(cues, d + "/demo/versions/" + lg, 0.10, 0.30))
    assert res == {"en": "ok", "ja": "redo", "de": "redo", "fr": "watch"}, res
    with contextlib.redirect_stdout(io.StringIO()):
        cmd_check(argparse.Namespace(source=d + "/demo/source.srt", versions=d + "/demo/versions", output=d + "/o", tolerance=0.10, min_fill=0.30))
        cmd_pack(argparse.Namespace(versions=d + "/demo/versions", report=d + "/o/accept_report.csv", output=d + "/p", include="ok"))
    assert os.path.exists(d + "/p/en/001.wav") and not os.path.exists(d + "/p/ja")
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="dub_delivery.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", required=True); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("check"); c.add_argument("--source", required=True); c.add_argument("--versions", required=True)
    c.add_argument("-o", "--output"); c.add_argument("--tolerance", type=float, default=0.10); c.add_argument("--min-fill", type=float, default=0.30, dest="min_fill")
    c.set_defaults(fn=cmd_check)
    k = s.add_parser("pack"); k.add_argument("--versions", required=True); k.add_argument("--report", required=True)
    k.add_argument("-o", "--output", required=True); k.add_argument("--include", choices=["ok", "watch"], default="ok"); k.set_defaults(fn=cmd_pack)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
