#!/usr/bin/env python3
"""Voice-over muxing (配音合成进视频): put a voice-over WAV onto a video with ffmpeg, either keeping the original sound
underneath (it dips while the voice speaks) or replacing it, then check the result.

  python3 scripts/voice_mux.py selftest
  python3 scripts/voice_mux.py demo -o OUT                         # writes demo_video.mp4 and voice.wav (test tones, needs ffmpeg)
  python3 scripts/voice_mux.py voice SCRIPT.txt -o OUT --voice 角色名 [--dry-run]     # script -> OUT/voice.wav, one request per sentence
  python3 scripts/voice_mux.py probe VIDEO [--voice VOICE.wav]
  python3 scripts/voice_mux.py check VIDEO VOICE.wav [--start 0] [--mode keep|replace]
  python3 scripts/voice_mux.py build VIDEO VOICE.wav -o OUT [--mode keep|replace] [--start 0] [--orig-db -6] [--ratio 8] [--run]
  python3 scripts/voice_mux.py verify RESULT.mp4 --video VIDEO

probe reads the video with ffprobe: duration, whether it has video and audio streams, and the voice file's length and peak.
check compares them: the voice must end before the video does (start + voice length), keep mode needs an audio stream in the
video, and a voice peak at full scale is reported as clipping. build writes mux.sh (the ffmpeg command, readable and editable)
and, with --run, runs it and writes OUT/result.mp4. keep mode: the original audio is lowered by --orig-db decibels and
compressed against the voice with sidechaincompress (--ratio), then mixed with the voice; replace mode: the original audio is
dropped and only the voice remains. The video stream is copied, not re-encoded; audio is AAC. verify re-reads the result
with ffprobe and ffmpeg volumedetect: streams present, duration within 0.3 s of the source video, peak level.
voice calls the official client's generate once per sentence (needs a key; with --dry-run it writes quiet placeholder tones).
It does not choose music, change the picture, translate, or lip-sync. Needs ffmpeg and ffprobe for demo, probe, build --run
and verify; selftest, check and build without --run need only Python 3.9+. MIT licence.
"""
import argparse, json, os, re, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SAMPLE_SCRIPT = "这一段是配音示例。\n原声会在我说话的时候自动压低。\n说完以后，原声又回来了。\n"


def need_ffmpeg(*tools):
    for t in tools or ("ffmpeg", "ffprobe"):
        if not shutil.which(t):
            raise K.KitError("没有找到 %s：请先安装 ffmpeg（macOS 用 brew install ffmpeg，Ubuntu 用 apt install ffmpeg），装好后重试。" % t)


def probe(path):
    need_ffmpeg("ffprobe")
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type", "-of", "json", path],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise K.KitError("ffprobe 读不了 %s：%s" % (path, (r.stderr.strip().splitlines() or ["未知错误"])[-1]))
    j = json.loads(r.stdout or "{}")
    kinds = [s.get("codec_type") for s in j.get("streams", [])]
    dur = float(j.get("format", {}).get("duration") or 0)
    return dict(duration=dur, video="video" in kinds, audio="audio" in kinds)


def wav_info(path):
    s = K.read_wav_file(path)
    pk = K.peak(s)
    db = 20 * __import__("math").log10(pk / 32767.0) if pk else -99.0
    return dict(duration=K.duration(s), peak_db=db, clipping=pk >= 32700)


def volume_of(path):
    need_ffmpeg("ffmpeg")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vn", "-af", "volumedetect", "-f", "null", "-"],
                       capture_output=True, text=True)
    mean = re.search(r"mean_volume:\s*(-?[\d.]+|-inf) dB", r.stderr)
    mx = re.search(r"max_volume:\s*(-?[\d.]+|-inf) dB", r.stderr)
    f = lambda m: float(m.group(1)) if m and m.group(1) != "-inf" else None
    return f(mean), f(mx)


def filter_graph(mode, start, orig_db, ratio, has_audio):
    ms = int(round(start * 1000))
    delay = "adelay=%d:all=1,apad" % ms
    if mode == "keep" and has_audio:
        return ("[1:a]%s,asplit=2[vo][sc];[0:a]volume=%gdB[o];"
                "[o][sc]sidechaincompress=threshold=0.02:ratio=%g:attack=30:release=500[d];"
                "[d][vo]amix=inputs=2:duration=first:normalize=0[a]" % (delay, orig_db, ratio))
    return "[1:a]%s[a]" % delay


def build_command(video, voice, out, mode, start, orig_db, ratio, has_audio, dur):
    g = filter_graph(mode, start, orig_db, ratio, has_audio)
    return ('ffmpeg -y -i "%s" -i "%s" -filter_complex "%s" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -t %.3f "%s"'
            % (video, voice, g, dur, out))


def cmd_demo(a):
    need_ffmpeg("ffmpeg")
    os.makedirs(a.output, exist_ok=True)
    v = os.path.join(a.output, "demo_video.mp4")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc=size=320x180:rate=15:duration=8",
                        "-f", "lavfi", "-i", "sine=frequency=220:duration=8", "-c:v", "mpeg4", "-c:a", "aac", "-shortest", v],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise K.KitError("ffmpeg 生成示例视频失败：%s" % r.stderr.strip()[-200:])
    track = K.silence(0.5)
    for _ in range(2):
        track = track + K.tone(660, 1.6, level=0.5) + K.silence(0.6)
    w = os.path.join(a.output, "voice.wav")
    K.write_wav(w, track)
    print("wrote %s（8 秒，测试图像加 220Hz 原声）" % v)
    print("wrote %s（%.1f 秒，测试提示音代替配音）" % (w, K.duration(track)))
    return 0


def cmd_voice(a):
    K.require_key(a.dry_run)
    text = open(a.script, encoding="utf-8").read() if a.script else SAMPLE_SCRIPT
    sents = K.sentences(text)
    if not sents:
        raise K.KitError("文稿是空的。")
    v = ["--dry-run"] if a.dry_run else K.voice_args(a.voice, a.actor_id)
    cache = os.path.join(a.output, "cache")
    track = K.silence(0.0)
    for n, s in enumerate(sents, 1):
        track = track + K.generate(s, v, cache, a.dry_run, model=a.model, speed=K.check_speed(a.speed), language=a.language,
                                   label="%02d %s" % (n, s[:16])) + K.silence(a.gap)
    p = os.path.join(a.output, "voice.wav")
    K.write_wav(p, track)
    print("wrote %s（%d 句，%.1f 秒）%s" % (p, len(sents), K.duration(track), "  [dry-run：占位提示音，未调用接口]" if a.dry_run else ""))
    return 0


def cmd_probe(a):
    p = probe(a.video)
    print("视频：时长 %.2f 秒，画面%s，原声%s" % (p["duration"], "有" if p["video"] else "无", "有" if p["audio"] else "无"))
    if a.voice:
        w = wav_info(a.voice)
        print("配音：时长 %.2f 秒，峰值 %.1f dBFS%s" % (w["duration"], w["peak_db"], "（已削波）" if w["clipping"] else ""))
    return 0


def check_all(video, voice, start, mode):
    p = probe(video)
    w = wav_info(voice)
    rows = []
    if not p["video"]:
        rows.append(("错误", "输入文件没有画面流，不是视频"))
    end = start + w["duration"]
    if end > p["duration"] + 0.05:
        rows.append(("超长", "配音 %.2f 秒结束，视频只有 %.2f 秒，多出 %.2f 秒会被截掉" % (end, p["duration"], end - p["duration"])))
    if mode == "keep" and not p["audio"]:
        rows.append(("无原声", "视频没有音频流，keep 模式会自动退成 replace（只有配音）"))
    if w["clipping"]:
        rows.append(("削波", "配音峰值接近满幅，建议先降低音量或重新生成"))
    if w["peak_db"] < -30:
        rows.append(("太小声", "配音峰值只有 %.1f dBFS，合成后可能听不清" % w["peak_db"]))
    return p, w, rows


def cmd_check(a):
    p, w, rows = check_all(a.video, a.voice, a.start, a.mode)
    print("视频 %.2f 秒；配音 %.2f 秒，从 %.2f 秒开始，到 %.2f 秒结束" % (p["duration"], w["duration"], a.start, a.start + w["duration"]))
    for k, t in rows:
        print("  %s：%s" % (k, t))
    print("发现 %d 处需要留意" % len(rows) if rows else "没有发现问题")
    return 0


def cmd_build(a):
    p, w, rows = check_all(a.video, a.voice, a.start, a.mode)
    for k, t in rows:
        print("  %s：%s" % (k, t))
    if any(k == "错误" for k, _ in rows):
        raise K.KitError("输入不是视频，没有生成命令。")
    mode = a.mode
    if mode == "keep" and not p["audio"]:
        mode = "replace"
    os.makedirs(a.output, exist_ok=True)
    out = os.path.join(a.output, "result.mp4")
    cmd = build_command(os.path.abspath(a.video), os.path.abspath(a.voice), os.path.abspath(out), mode, a.start, a.orig_db, a.ratio,
                        p["audio"], p["duration"])
    sh = os.path.join(a.output, "mux.sh")
    open(sh, "w", encoding="utf-8").write("#!/bin/sh\n# 模式 %s；画面流直接复制，音频编码为 AAC\n%s\n" % (mode, cmd))
    os.chmod(sh, 0o755)
    print("wrote %s（模式 %s）" % (sh, mode))
    if not a.run:
        print("没有加 --run，只写了命令；确认后运行 sh %s，或重新加 --run。" % sh)
        return 0
    need_ffmpeg("ffmpeg")
    r = subprocess.run(["sh", sh], capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-800:] + "\n")
        raise K.KitError("ffmpeg 合成失败，完整命令在 %s，可手动调整后重试。" % sh)
    print("wrote %s" % out)
    return 0


def cmd_verify(a):
    p = probe(a.result)
    src = probe(a.video)
    mean, mx = volume_of(a.result)
    ok = p["video"] and p["audio"] and abs(p["duration"] - src["duration"]) <= 0.3
    print("结果：时长 %.2f 秒（原片 %.2f 秒），画面%s，声音%s" % (p["duration"], src["duration"], "有" if p["video"] else "无", "有" if p["audio"] else "无"))
    if mean is not None:
        print("响度：平均 %.1f dB，峰值 %.1f dB%s" % (mean, mx, "（接近削波）" if mx is not None and mx >= -0.1 else ""))
    print("核对%s" % ("通过" if ok else "未通过：时长相差超过 0.3 秒或缺少画面或声音"))
    if not ok:
        raise K.KitError("结果文件与原片不一致，请查看 mux.sh 后重试。")
    return 0


def cmd_selftest(a):
    g = filter_graph("keep", 1.25, -6, 8, True)
    assert "adelay=1250:all=1,apad" in g and "sidechaincompress" in g and "volume=-6dB" in g and "normalize=0" in g
    assert filter_graph("replace", 0, -6, 8, True) == "[1:a]adelay=0:all=1,apad[a]"
    assert filter_graph("keep", 0, -6, 8, False) == "[1:a]adelay=0:all=1,apad[a]"
    c = build_command("v.mp4", "a.wav", "o.mp4", "keep", 0, -6, 8, True, 8.0)
    assert c.startswith("ffmpeg -y -i") and "-c:v copy" in c and "-t 8.000" in c
    if shutil.which("ffmpeg") and shutil.which("ffprobe"):
        import tempfile
        d = tempfile.mkdtemp()
        cmd_demo(argparse.Namespace(output=d))
        v, w = os.path.join(d, "demo_video.mp4"), os.path.join(d, "voice.wav")
        pr = probe(v)
        assert pr["video"] and pr["audio"] and 7.5 < pr["duration"] < 8.6, pr
        cmd_build(argparse.Namespace(video=v, voice=w, output=d, mode="keep", start=0.5, orig_db=-6.0, ratio=8.0, run=True))
        assert probe(os.path.join(d, "result.mp4"))["audio"]
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_mux.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo")
    d.add_argument("-o", "--output", default="mux_demo")
    d.set_defaults(fn=cmd_demo)
    v = s.add_parser("voice")
    v.add_argument("script", nargs="?")
    v.add_argument("-o", "--output", default="mux_voice")
    v.add_argument("--voice")
    v.add_argument("--actor-id")
    v.add_argument("--model", choices=["expressive", "standard"])
    v.add_argument("--speed", type=float)
    v.add_argument("--language")
    v.add_argument("--gap", type=float, default=0.3)
    v.add_argument("--dry-run", action="store_true")
    v.set_defaults(fn=cmd_voice)
    pr = s.add_parser("probe")
    pr.add_argument("video")
    pr.add_argument("--voice")
    pr.set_defaults(fn=cmd_probe)
    for name, fn in (("check", cmd_check), ("build", cmd_build)):
        c = s.add_parser(name)
        c.add_argument("video")
        c.add_argument("voice")
        c.add_argument("--mode", choices=["keep", "replace"], default="keep")
        c.add_argument("--start", type=float, default=0.0)
        if name == "build":
            c.add_argument("-o", "--output", default="mux_out")
            c.add_argument("--orig-db", type=float, default=-6.0)
            c.add_argument("--ratio", type=float, default=8.0)
            c.add_argument("--run", action="store_true")
        c.set_defaults(fn=fn)
    f = s.add_parser("verify")
    f.add_argument("result")
    f.add_argument("--video", required=True)
    f.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
