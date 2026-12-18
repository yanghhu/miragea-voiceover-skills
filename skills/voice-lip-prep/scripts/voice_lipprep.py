#!/usr/bin/env python3
"""Lip-sync prep check (口型同步前素材核对): before a video and its new dubbed audio track go into a lip-sync tool, check that the two
are the same length, how much silence sits at the head and tail of the audio, whether it is clipped, its format, and (optional) your own
limits for file size and length. Nothing is changed; the result is a report.

  python3 scripts/voice_lipprep.py selftest
  python3 scripts/voice_lipprep.py demo -o DIR            # a header-only placeholder scene.mp4 and two sample WAV files, no key, no network
  python3 scripts/voice_lipprep.py check VIDEO.mp4 AUDIO.wav -o OUT [--tolerance 0.10] [--max-minutes N] [--max-gb N] [--min-rate 16000]
  python3 scripts/voice_lipprep.py verify VIDEO.mp4 AUDIO.wav OUT [same options]

The video length is read from the movie header of an MP4 / MOV / M4V file (no decoding, no ffmpeg). The audio must be a PCM WAV (8/16/24/32
bit). Checks: length difference (audio minus video; within --tolerance seconds is 等长), silence before the first and after the last voiced
10 ms frame (threshold --threshold dBFS, default -45), clipping (share of samples at full scale), sample rate (--min-rate), channel count,
and, only when you pass them, --max-minutes and --max-gb, which are the limits of whatever lip-sync tool you use: this script does not know
any tool's limits. check writes OUT/prep_report.csv and OUT/report.md; verify recomputes and compares. Exit code 0 unless --strict is given
and a problem was found. Python 3.9+ standard library only. MIT licence.
"""
import argparse, array, csv, math, os, struct, sys, wave

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
FRAME = 0.01
HEAD = ["检查项", "结果", "状态", "说明"]
CONTAINERS = (b"ftyp",)


def box_iter(f, start, end):
    pos = start
    while pos + 8 <= end:
        f.seek(pos)
        hdr = f.read(8)
        if len(hdr) < 8:
            return
        size, typ = struct.unpack(">I4s", hdr)
        hlen = 8
        if size == 1:
            size = struct.unpack(">Q", f.read(8))[0]
            hlen = 16
        elif size == 0:
            size = end - pos
        if size < hlen:
            return
        yield typ, pos + hlen, min(pos + size, end)
        pos += size


def video_seconds(path):
    try:
        f = open(path, "rb")
    except OSError:
        raise K.KitError("找不到视频文件：%s" % path)
    with f:
        total = os.fstat(f.fileno()).st_size
        seen = []
        for typ, s, e in box_iter(f, 0, total):
            seen.append(typ)
            if typ != b"moov":
                continue
            for t2, s2, e2 in box_iter(f, s, e):
                if t2 != b"mvhd":
                    continue
                f.seek(s2)
                ver = f.read(1)[0]
                f.read(3)
                if ver == 1:
                    f.read(16)
                    ts, dur = struct.unpack(">IQ", f.read(12))
                else:
                    f.read(8)
                    ts, dur = struct.unpack(">II", f.read(8))
                if ts <= 0:
                    raise K.KitError("%s 的时间刻度是 0，读不出时长。" % path)
                return dur / float(ts), total
    raise K.KitError("%s 里没有找到影片头信息（需要 MP4 / MOV / M4V；webm、mkv、avi 请先用 ffmpeg 转成 mp4）。" % path)


def read_wav(path):
    try:
        w = wave.open(path, "rb")
    except OSError:
        raise K.KitError("找不到音频文件：%s" % path)
    except (wave.Error, EOFError):
        raise K.KitError("%s 不是标准库能读取的 PCM WAV 文件（支持 8/16/24/32 位整数 PCM）。" % path)
    with w:
        ch, sw, rate, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        raw = w.readframes(n)
    if sw == 1:
        vals = [(b - 128) / 128.0 for b in raw]
    elif sw == 2:
        vals = [v / 32768.0 for v in array.array("h", raw)]
    elif sw == 3:
        vals = [int.from_bytes(raw[i:i + 3], "little", signed=True) / 8388608.0 for i in range(0, len(raw) - 2, 3)]
    elif sw == 4:
        vals = [v / 2147483648.0 for v in array.array("i", raw)]
    else:
        raise K.KitError("%s 的位深不支持。" % path)
    if ch > 1:
        vals = [sum(vals[i:i + ch]) / ch for i in range(0, len(vals) - ch + 1, ch)]
    return vals, rate, ch, sw * 8


def voiced_edges(x, rate, threshold_db):
    n = max(1, int(round(FRAME * rate)))
    lim = 10 ** (threshold_db / 20.0)
    idx = []
    for k in range(0, len(x) - n + 1, n):
        seg = x[k:k + n]
        if math.sqrt(sum(v * v for v in seg) / n) > lim:
            idx.append(k // n)
    total = len(x) / float(rate)
    if not idx:
        return None
    return idx[0] * FRAME, max(0.0, total - (idx[-1] + 1) * FRAME)


def analyse(video, audio, a):
    vsec, vbytes = video_seconds(video)
    x, rate, ch, bits = read_wav(audio)
    asec = len(x) / float(rate)
    diff = asec - vsec
    rows = []
    if abs(diff) <= a.tolerance:
        st, tip = "合适", "音轨和视频等长（容差 %.2f 秒）" % a.tolerance
    elif diff > 0:
        st, tip = "音轨偏长", "多出 %.2f 秒，需要裁掉或把偏长的句子重配" % diff
    else:
        st, tip = "音轨偏短", "少了 %.2f 秒，末尾需要补静音或补配" % -diff
    rows.append(["时长差（音轨减视频）", "视频 %.2f 秒，音轨 %.2f 秒，差 %+.2f 秒" % (vsec, asec, diff), st, tip])
    edges = voiced_edges(x, rate, a.threshold)
    if edges is None:
        rows.append(["开头与结尾静音", "整条音轨没有超过阈值的声音", "需处理", "音轨可能是空的，或阈值过高"])
    else:
        head, tail = edges
        rows.append(["开头静音", "%.2f 秒" % head, "合适" if head <= 1.0 else "提示", "第一句声音出现前的空白，应与原片第一句开口时间一致"])
        rows.append(["结尾静音", "%.2f 秒" % tail, "合适" if tail <= 1.0 else "提示", "最后一句之后的空白，超过 1 秒请确认是不是原片就留白"])
    clipped = sum(1 for v in x if abs(v) >= 0.999)
    share = clipped / float(max(1, len(x)))
    rows.append(["削波", "%d 个满刻度样本（%.3f%%）" % (clipped, share * 100), "合适" if share < 0.0005 else "需处理", "占比偏高说明音量被削平，请降低增益后重新导出"])
    rows.append(["采样率", "%d Hz" % rate, "合适" if rate >= a.min_rate else "提示", "低于 --min-rate（%d）时，请换更高采样率导出" % a.min_rate])
    rows.append(["声道与位深", "%d 声道，%d 位" % (ch, bits), "合适", "只记录，不判断；多数口型同步工具只需要单声道人声"])
    rows.append(["文件大小", "视频 %.1f MB，音频 %.1f MB" % (vbytes / 1048576.0, os.path.getsize(audio) / 1048576.0), "合适", "只记录"])
    if a.max_minutes:
        ok = vsec / 60.0 <= a.max_minutes
        rows.append(["视频长度上限", "%.2f 分钟，你设的上限 %g 分钟" % (vsec / 60.0, a.max_minutes), "合适" if ok else "需处理", "上限来自你使用的工具，本脚本不知道任何工具的限制"])
    if a.max_gb:
        ok = vbytes / 1073741824.0 <= a.max_gb
        rows.append(["视频文件上限", "%.3f GB，你设的上限 %g GB" % (vbytes / 1073741824.0, a.max_gb), "合适" if ok else "需处理", "上限来自你使用的工具，本脚本不知道任何工具的限制"])
    return rows


def write_csv(path, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(HEAD)
        w.writerows(rows)


def read_csv(path):
    try:
        with open(path, encoding="utf-8-sig", newline="") as f:
            return list(csv.reader(f))[1:]
    except OSError:
        raise K.KitError("找不到：%s" % path)


def cmd_check(a):
    rows = analyse(a.video, a.audio, a)
    os.makedirs(a.output, exist_ok=True)
    write_csv(os.path.join(a.output, "prep_report.csv"), rows)
    bad = [r for r in rows if r[2] in ("音轨偏长", "音轨偏短", "需处理")]
    notes = [r for r in rows if r[2] == "提示"]
    md = ["# 口型同步前素材核对报告", "", "视频 %s，音轨 %s。" % (a.video, a.audio), "", "| 检查项 | 结果 | 状态 |", "|---|---|---|"]
    md += ["| %s | %s | %s |" % (r[0], r[1], r[2]) for r in rows]
    md += ["", "## 需要处理", ""] + (["- %s：%s（%s）" % (r[0], r[1], r[3]) for r in bad] or ["- 没有。"])
    md += ["", "## 提示", ""] + (["- %s：%s（%s）" % (r[0], r[1], r[3]) for r in notes] or ["- 没有。"])
    md += ["", "说明：只读取视频的影片头时长和音轨的采样，不解码视频、不改任何文件；上限只按你传入的值判断。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")
    for r in rows:
        print("%s：%s → %s" % (r[0], r[1], r[2]))
    print("需处理 %d 项，提示 %d 项" % (len(bad), len(notes)))
    print("输出：%s/prep_report.csv、report.md" % a.output)
    return 1 if (a.strict and bad) else 0


def cmd_verify(a):
    rows = analyse(a.video, a.audio, a)
    old = read_csv(os.path.join(a.output, "prep_report.csv"))
    ok = [list(map(str, r)) for r in rows] == old
    print("检查 %d 项，报告 %d 行" % (len(rows), len(old)))
    print("核对通过：重新测量的结果与报告一致" if ok else "核对失败：重新测量的结果与报告不一致（阈值、容差或文件不同？）")
    return 0 if ok else 1


def box(typ, payload):
    return struct.pack(">I4s", 8 + len(payload), typ) + payload


def fake_mp4(path, seconds):
    ts = 1000
    mvhd = box(b"mvhd", struct.pack(">B3xIIII", 0, 0, 0, ts, int(round(seconds * ts))) + b"\x00" * 80)
    data = box(b"ftyp", b"isom\x00\x00\x02\x00isomiso2") + box(b"moov", mvhd) + box(b"free", b"placeholder, not playable")
    with open(path, "wb") as f:
        f.write(data)


def speechlike(seconds, rate, seed=1, level=0.3):
    out = []
    for i in range(int(seconds * rate)):
        t = i / float(rate)
        syl = max(0.0, math.sin(2 * math.pi * 3.2 * t + seed)) ** 0.5
        s = sum(math.sin(2 * math.pi * 140 * k * t + k) / k for k in (1, 2, 3, 4, 5)) / 2.3
        out.append(level * syl * s)
    return out


def save(path, x, rate):
    K.write_wav(path, array.array("h", [int(round(max(-1, min(1, v)) * 32767)) for v in x]), rate)


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    rate = 24000
    fake_mp4(os.path.join(a.output, "scene.mp4"), 20.0)
    z = lambda s: [0.0] * int(s * rate)
    save(os.path.join(a.output, "dub_ok.wav"), z(0.4) + speechlike(19.2, rate, 1) + z(0.4), rate)
    save(os.path.join(a.output, "dub_long.wav"), z(0.3) + speechlike(20.0, rate, 2, 1.8) + z(1.5), rate)
    print("wrote %s（scene.mp4 只有影片头、时长 20 秒、不能播放；dub_ok.wav 20.0 秒；dub_long.wav 21.8 秒且音量过大有削波）" % a.output)
    return 0


def ns(**kw):
    d = dict(tolerance=0.10, threshold=-45.0, min_rate=16000, max_minutes=None, max_gb=None, strict=False)
    d.update(kw)
    return argparse.Namespace(**d)


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ok = analyse(d + "/scene.mp4", d + "/dub_ok.wav", ns())
    assert ok[0][2] == "合适" and all(r[2] != "需处理" for r in ok), ok
    lg = analyse(d + "/scene.mp4", d + "/dub_long.wav", ns(max_minutes=0.1))
    assert lg[0][2] == "音轨偏长" and any(r[0] == "视频长度上限" and r[2] == "需处理" for r in lg), lg
    assert abs(video_seconds(d + "/scene.mp4")[0] - 20.0) < 1e-6
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_lipprep.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="lip_demo"); d.set_defaults(fn=cmd_demo)
    for name, fn in (("check", cmd_check), ("verify", cmd_verify)):
        c = s.add_parser(name); c.add_argument("video"); c.add_argument("audio")
        if name == "check":
            c.add_argument("-o", "--output", default="prep_out"); c.add_argument("--strict", action="store_true")
        else:
            c.add_argument("output")
        c.add_argument("--tolerance", type=float, default=0.10); c.add_argument("--threshold", type=float, default=-45.0)
        c.add_argument("--min-rate", type=int, default=16000); c.add_argument("--max-minutes", type=float); c.add_argument("--max-gb", type=float)
        c.set_defaults(fn=fn)
    a = p.parse_args()
    if hasattr(a, "threshold") and not -80 <= a.threshold <= -10:
        raise K.KitError("--threshold 请写在 -80 到 -10 之间（单位 dBFS），例如 -45。")
    if hasattr(a, "tolerance") and not 0 <= a.tolerance <= 5:
        raise K.KitError("--tolerance 请写在 0 到 5 秒之间，例如 0.10。")
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
