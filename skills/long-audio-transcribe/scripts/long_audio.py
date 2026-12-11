#!/usr/bin/env python3
"""Long audio transcription in pieces (长音频分段转写): cut a long recording at silences, recognise each piece, merge one timeline.

  python3 scripts/long_audio.py selftest
  python3 scripts/long_audio.py demo -o demo_in
  python3 scripts/long_audio.py plan AUDIO [-o plan_out] [--max-sec 30] [--min-sec 10] [--min-silence 0.4] [--silence-db -40]
  python3 scripts/long_audio.py split AUDIO --plan plan_out/plan.json -o chunks
  python3 scripts/long_audio.py transcribe --plan plan_out/plan.json --chunks chunks -o srt_parts [--dry-run]
  python3 scripts/long_audio.py merge --plan plan_out/plan.json --parts srt_parts -o merged

AUDIO is a PCM WAV file, or any file ffmpeg can read when ffmpeg is installed (it is converted to 16 kHz mono WAV first).
plan measures the loudness of the recording in 50 ms windows, finds silences at least --min-silence seconds long and chooses
cut points so every piece lasts between --min-sec and --max-sec, cutting in the middle of the longest silence it can find in
that range; when there is no silence at all it cuts hard at --max-sec and marks the piece. split writes the pieces as 16 kHz
mono WAV files. transcribe sends each piece to the official client's `recognize` (resuming: a piece whose subtitle file
already exists is skipped); with --dry-run it writes demo subtitles and needs no key or network. merge shifts every piece's
subtitles by the piece's start time, renumbers them, and writes merged.srt, merged.txt and merge_report.md that lists empty
pieces and hard cuts. Piece length limits of the service come from `capabilities`, read them before choosing --max-sec.
It does not improve recognition quality, does not separate speakers and does not translate. Python 3.9+ standard library
only. MIT licence.
"""
import argparse, array, json, math, os, re, shutil, subprocess, sys, tempfile, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
RATE = 16000
WIN = 0.05
DEMO_TEXT = ["各位听众好，今天我们分段整理一段很长的录音。", "第一步先找到停顿，在停顿的地方切开。", "第二步把每一段交给识别，再合成一份时间轴。",
             "这样即使录音很长，也不用一次交出整个文件。", "最后检查空白片段和硬切的位置。", "这是示例内容，不是真实识别结果。"]


def load_mono16(path, tmp):
    """returns array('h') mono 16-bit at RATE"""
    try:
        with open(path, "rb") as f:
            head = f.read(12)
        if head[:4] == b"RIFF" and head[8:12] == b"WAVE":
            return K.read_wav_file(path, RATE)
    except OSError:
        raise K.KitError("找不到音频文件：%s" % path)
    if not shutil.which("ffmpeg"):
        raise K.KitError("这不是 WAV 文件，且本机没有 ffmpeg。请先把录音转成 WAV，或安装 ffmpeg 后重试。")
    out = os.path.join(tmp, "converted.wav")
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", path, "-ac", "1", "-ar", str(RATE), "-c:a", "pcm_s16le", out], capture_output=True, text=True)
    if r.returncode != 0:
        raise K.KitError("ffmpeg 转换失败：" + r.stderr.strip()[-200:])
    return K.read_wav_file(out, RATE)


def levels(s):
    """dBFS per WIN window"""
    n = int(RATE * WIN)
    out = []
    for i in range(0, len(s) - n + 1, n):
        seg = s[i:i + n]
        rms = math.sqrt(sum(v * v for v in seg) / n)
        out.append(20 * math.log10(rms / 32768.0) if rms > 0 else -120.0)
    return out


def silences(lv, thr_db, min_sil):
    """list of (start_sec, end_sec) where level < thr_db for at least min_sil"""
    out, st = [], None
    for i, v in enumerate(lv + [0.0]):
        if v < thr_db and st is None:
            st = i
        elif v >= thr_db and st is not None:
            if (i - st) * WIN >= min_sil - 1e-9:
                out.append((st * WIN, i * WIN))
            st = None
    return out


def make_plan(total, sils, max_sec, min_sec):
    pieces, t = [], 0.0
    while total - t > max_sec + 1e-9:
        best = None
        for a, b in sils:
            mid = (a + b) / 2
            if t + min_sec <= mid <= t + max_sec and (best is None or (b - a) > (best[1] - best[0])):
                best = (a, b)
        if best:
            cut, hard = (best[0] + best[1]) / 2, False
        else:
            cut, hard = t + max_sec, True
        pieces.append({"start": round(t, 3), "end": round(cut, 3), "hard_cut": hard})
        t = cut
    pieces.append({"start": round(t, 3), "end": round(total, 3), "hard_cut": False})
    for i, p in enumerate(pieces, 1):
        p["index"] = i
        p["file"] = "chunk_%03d.wav" % i
    return pieces


def parse_ts(s):
    m = re.match(r"\s*(\d+):(\d+):(\d+)[,.](\d+)", s)
    if not m:
        raise K.KitError("时间轴格式不对：%s" % s.strip()[:40])
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + int(m.group(3)) + int(m.group(4).ljust(3, "0")[:3]) / 1000.0


def read_srt(path):
    txt = open(path, encoding="utf-8-sig").read().replace("\r", "")
    cues = []
    for blk in re.split(r"\n\s*\n", txt.strip()):
        ls = [l for l in blk.split("\n") if l.strip()]
        for i, l in enumerate(ls):
            if "-->" in l:
                a, b = l.split("-->")
                cues.append((parse_ts(a), parse_ts(b), " ".join(x.strip() for x in ls[i + 1:])))
                break
    return cues


def merge_cues(plan, parts):
    """parts: {index: [(s,e,text)]} -> merged cues shifted by piece start"""
    out = []
    for p in plan:
        for s, e, t in parts.get(p["index"], []):
            out.append((s + p["start"], e + p["start"], t))
    out.sort(key=lambda c: c[0])
    return out


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    s = array.array("h")
    layout = [(9, 0.7), (12, 0.8), (7, 1.2), (11, 0.6), (10, 0.9), (13, 0.5), (8, 0.8), (6, 0.0)]
    for i, (dur, gap) in enumerate(layout):
        s.extend(K.tone(180 + 40 * (i % 4), dur, 0.25, RATE))
        s.extend(K.silence(gap, RATE))
    p = os.path.join(a.output, "long_demo.wav")
    K.write_wav(p, s, RATE)
    print("wrote %s（%.1f 秒，音调加停顿的合成示例，不含人声）" % (p, len(s) / float(RATE)))
    return 0


def load_plan(path):
    try:
        return json.load(open(path, encoding="utf-8"))
    except (OSError, ValueError):
        raise K.KitError("读不到切分计划：%s，请先运行 plan。" % path)


def cmd_plan(a):
    if a.min_sec >= a.max_sec:
        raise K.KitError("--min-sec 必须小于 --max-sec。")
    tmp = tempfile.mkdtemp()
    try:
        s = load_mono16(a.audio, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    total = len(s) / float(RATE)
    sils = silences(levels(s), a.silence_db, a.min_silence)
    plan = make_plan(total, sils, a.max_sec, a.min_sec)
    os.makedirs(a.output, exist_ok=True)
    json.dump({"source": os.path.basename(a.audio), "total_sec": round(total, 3), "pieces": plan}, open(os.path.join(a.output, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    md = ["# 切分计划", "", "录音 %s，总长 %.1f 秒，找到 %d 处停顿，切成 %d 段。" % (os.path.basename(a.audio), total, len(sils), len(plan)), "",
          "| 段 | 开始 | 结束 | 时长秒 | 切法 |", "|---|---|---|---|---|"]
    for p in plan:
        md.append("| %d | %s | %s | %.1f | %s |" % (p["index"], K.ts(p["start"], "."), K.ts(p["end"], "."), p["end"] - p["start"], "硬切（没找到停顿）" if p["hard_cut"] else "停顿处"))
    open(os.path.join(a.output, "plan.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    print("总长 %.1f 秒，找到 %d 处停顿，切成 %d 段，硬切 %d 处" % (total, len(sils), len(plan), sum(1 for p in plan if p["hard_cut"])))
    for p in plan:
        print("  第 %d 段 %s - %s（%.1f 秒）%s" % (p["index"], K.ts(p["start"], "."), K.ts(p["end"], "."), p["end"] - p["start"], " 硬切" if p["hard_cut"] else ""))
    print("已写入 %s/plan.json、plan.md" % a.output)
    return 0


def cmd_split(a):
    plan = load_plan(a.plan)["pieces"]
    tmp = tempfile.mkdtemp()
    try:
        s = load_mono16(a.audio, tmp)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(a.output, exist_ok=True)
    for p in plan:
        K.write_wav(os.path.join(a.output, p["file"]), s[int(p["start"] * RATE):int(p["end"] * RATE)], RATE)
    print("已写出 %d 个片段到 %s/（16 kHz 单声道 WAV）" % (len(plan), a.output))
    return 0


def cmd_transcribe(a):
    plan = load_plan(a.plan)["pieces"]
    os.makedirs(a.output, exist_ok=True)
    if not a.dry_run:
        K.require_key(False)
    done = 0
    for p in plan:
        out = os.path.join(a.output, "chunk_%03d.srt" % p["index"])
        if os.path.exists(out) and os.path.getsize(out) > 0:
            print("跳过第 %d 段（已有 %s）" % (p["index"], os.path.basename(out)))
            continue
        if a.dry_run:
            dur = p["end"] - p["start"]
            cues = [(0.5, min(dur - 0.2, 0.5 + dur * 0.4), DEMO_TEXT[(p["index"] - 1) % len(DEMO_TEXT)])]
            K.write_srt(out, cues)
            done += 1
            continue
        src = os.path.join(a.chunks, p["file"])
        if not os.path.isfile(src):
            raise K.KitError("找不到片段 %s，请先运行 split。" % src)
        r = subprocess.run([sys.executable, K.CLIENT, "recognize", "--file", src, "--wait", "--subtitle-format", "srt", "--output", out], capture_output=True, text=True)
        if r.returncode != 0:
            sys.stderr.write("第 %d 段失败：" % p["index"] + (r.stdout + r.stderr)[-400:] + "\n已完成的段会保留，重新运行同一命令即可续传。\n")
            return r.returncode or 1
        done += 1
    print("本次处理 %d 段，字幕文件在 %s/%s" % (done, a.output, "  [dry-run：示例字幕，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_merge(a):
    plan = load_plan(a.plan)["pieces"]
    parts, empty, missing = {}, [], []
    for p in plan:
        f = os.path.join(a.parts, "chunk_%03d.srt" % p["index"])
        if not os.path.isfile(f):
            missing.append(p["index"])
            continue
        c = read_srt(f)
        parts[p["index"]] = c
        if not c:
            empty.append(p["index"])
    cues = merge_cues(plan, parts)
    if not cues:
        raise K.KitError("没有读到任何字幕，请先运行 transcribe。")
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "merged.srt"), cues)
    open(os.path.join(a.output, "merged.txt"), "w", encoding="utf-8").write("\n".join(t for _, _, t in cues) + "\n")
    hard = [p["index"] for p in plan if p["hard_cut"]]
    rep = ["# 合并报告", "", "- 片段 %d 段，字幕 %d 条，总长 %.1f 秒" % (len(plan), len(cues), plan[-1]["end"]),
           "- 缺少字幕文件的片段：%s" % ("、".join(map(str, missing)) or "没有"),
           "- 识别结果为空的片段：%s" % ("、".join(map(str, empty)) or "没有"),
           "- 硬切的片段（切点后一段开头可能缺字）：%s" % ("、".join("第 %d 段后" % i for i in hard) or "没有")]
    overl = [i for i in range(1, len(cues)) if cues[i][0] < cues[i - 1][1] - 1e-6]
    rep.append("- 时间轴重叠的相邻字幕：%d 处" % len(overl))
    open(os.path.join(a.output, "merge_report.md"), "w", encoding="utf-8").write("\n".join(rep) + "\n")
    print("合并 %d 段 → %d 条字幕；缺文件 %d 段，空结果 %d 段，硬切 %d 处" % (len(plan), len(cues), len(missing), len(empty), len(hard)))
    print("已写入 %s/merged.srt、merged.txt、merge_report.md" % a.output)
    return 0


def cmd_selftest(a):
    lv = [-60.0] * 20 + [-10.0] * 40 + [-60.0] * 10
    assert silences(lv, -40, 0.4) == [(0.0, 1.0), (3.0, 3.5)], silences(lv, -40, 0.4)
    pl = make_plan(70, [(29.0, 30.0), (55.0, 55.6)], 30, 10)
    assert [round(p["start"]) for p in pl] == [0, 30, 55], pl
    assert not pl[0]["hard_cut"]
    pl = make_plan(70, [], 30, 10)
    assert pl[0]["hard_cut"] and len(pl) == 3
    m = merge_cues([{"index": 1, "start": 0.0}, {"index": 2, "start": 30.0}], {1: [(1, 2, "a")], 2: [(1, 2, "b")]})
    assert m == [(1, 2, "a"), (31, 32, "b")], m
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="long_audio.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo")
    d.add_argument("-o", "--output", default="demo_in")
    d.set_defaults(fn=cmd_demo)
    pl = s.add_parser("plan")
    pl.add_argument("audio")
    pl.add_argument("-o", "--output", default="plan_out")
    pl.add_argument("--max-sec", type=float, default=30.0, dest="max_sec")
    pl.add_argument("--min-sec", type=float, default=10.0, dest="min_sec")
    pl.add_argument("--min-silence", type=float, default=0.4, dest="min_silence")
    pl.add_argument("--silence-db", type=float, default=-40.0, dest="silence_db")
    pl.set_defaults(fn=cmd_plan)
    sp = s.add_parser("split")
    sp.add_argument("audio")
    sp.add_argument("--plan", required=True)
    sp.add_argument("-o", "--output", default="chunks")
    sp.set_defaults(fn=cmd_split)
    t = s.add_parser("transcribe")
    t.add_argument("--plan", required=True)
    t.add_argument("--chunks", default="chunks")
    t.add_argument("-o", "--output", default="srt_parts")
    t.add_argument("--dry-run", action="store_true")
    t.set_defaults(fn=cmd_transcribe)
    m = s.add_parser("merge")
    m.add_argument("--plan", required=True)
    m.add_argument("--parts", default="srt_parts")
    m.add_argument("-o", "--output", default="merged")
    m.set_defaults(fn=cmd_merge)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
