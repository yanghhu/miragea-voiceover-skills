#!/usr/bin/env python3
"""Subtitle script unifier (字幕简繁统一): speech recognition sometimes leaves traditional characters inside a simplified-Chinese subtitle file
(or the other way round). This tool lists the cues that mix scripts, converts only the traditional characters that map one-to-one onto a simplified
character (a built-in table of common characters, so it is NOT a full converter), and FLAGS ambiguous characters, Japanese or Korean cues, and
simplified characters in a traditional file. Timing never changes and the input file is never modified.

  python3 scripts/subtitle_hans.py selftest
  python3 scripts/subtitle_hans.py transcribe MEDIA -o OUT [--dry-run]   # official client `recognize` -> OUT/recognized.srt
  python3 scripts/subtitle_hans.py demo -o DIR                            # DIR/raw.srt (fictional), no key, no network
  python3 scripts/subtitle_hans.py scan SRT -o OUT                        # report only: changes.csv, flags.csv, report.md
  python3 scripts/subtitle_hans.py fix SRT -o OUT                         # also writes OUT/fixed.srt (traditional -> simplified)
  python3 scripts/subtitle_hans.py verify SRT -o OUT                      # fixed.srt matches a fresh fix, all times unchanged

Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
TRAD = (
    "們這個來時學國會說對為從發動體點開關還進過頭話種長機樣現實見電視頻聽語請讓應該議問題與業產經濟營連結構車門馬鳥魚風雲愛麼"
    "書畫買賣讀寫臉間聲樂歡爲團隊錄製歲曆歷號碼線網絡載資訊類總統計劃辦報導護隱務協調講評論證據規範優價項標準檢測顯處員際環節"
    "約遊戲區塊鏈錢銀幣貨幫幾條華專認識謝圖層級檔驗確創內終裝設備軟運轉庫數覽參選擇輸傳輪換態監錯誤頁則異擊刪嚴緊壓縮師權廣東"
    "豐萬歐階緩軌帶紅綠藍黃灣島鄉縣紀蘭雙隻兩圍園圓場覺親當歸燈幹後裡裏麵髮臺儘衝競爭擁較鐘錶閱適達響願顧質樹術獎勵勞聯雜誌諮"
    "詢輯夢藝畢陽陰雖難離")
SIMP = (
    "们这个来时学国会说对为从发动体点开关还进过头话种长机样现实见电视频听语请让应该议问题与业产经济营连结构车门马鸟鱼风云爱么"
    "书画买卖读写脸间声乐欢为团队录制岁历历号码线网络载资讯类总统计划办报导护隐务协调讲评论证据规范优价项标准检测显处员际环节"
    "约游戏区块链钱银币货帮几条华专认识谢图层级档验确创内终装设备软运转库数览参选择输传轮换态监错误页则异击删严紧压缩师权广东"
    "丰万欧阶缓轨带红绿蓝黄湾岛乡县纪兰双只两围园圆场觉亲当归灯干后里里面发台尽冲竞争拥较钟表阅适达响愿顾质树术奖励劳联杂志咨"
    "询辑梦艺毕阳阴虽难离")
M = dict(zip(TRAD, SIMP))
SIMP_ONLY = set(
    "万与专业东两严个丰为么乐乡书买争产亲从们价优会传体兰关内写几击划则创删办务动励劳区华协卖历压县参双号听员咨响团园围国图圆"
    "场块声处备头奖学实对导尽层岁岛币师带帮广库应开异归当录志态总愿戏护报拥择换据数时显术机杂权条来构标树样档梦检欢欧毕测济游"
    "湾灯点爱环现电画监码确离种竞类紧红约级纪线终经结络统绿缓缩网联脸艺节范营蓝虽装见规视览觉计认让议讯讲论设证评识话询该语误"
    "说请读调谢货质资车轨转轮软载较辑输达过运还这进连适选钟钱银链错长门问间阅队阳阴阶际隐难页项顾频题风马验鱼鸟黄")
AMBIG = "乾著徵於"  # one traditional form, several simplified readings: flagged, never converted
KANA = re.compile(r"[\u3040-\u30ff\uac00-\ud7af]")
SAMPLE = [
    (0.0, 2.5, "大家好，欢迎来到今天的教程。"),
    (2.6, 5.5, "這個軟體可以自動產生字幕"),
    (5.6, 8.5, "导出之前请检查时间轴。"),
    (8.6, 12.0, "點擊設定頁面，選擇輸出格式"),
    (12.1, 15.0, "最后保存文件，谢谢大家"),
    (15.1, 18.0, "乾淨的錄音更容易識別"),
    (18.1, 21.0, "这一条只有简体字"),
]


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




def convert(t):
    return "".join(M.get(c, c) for c in t)


def analyse(cues):
    """returns (fixed cues, changes, flags). Only one-to-one traditional characters are converted."""
    out, changes, flags = [], [], []
    for i, (a, b, t) in enumerate(cues, 1):
        if KANA.search(t):
            flags.append((i, t[:24], "含日文假名或韩文，整条不转换，请人工确认"))
            out.append((a, b, t))
            continue
        hits = sorted({c for c in t if c in M})
        amb = sorted({c for c in t if c in AMBIG})
        new = convert(t)
        if amb:
            flags.append((i, t[:24], "含 %s：一个繁体字对应多个简体读法，没有自动转换，请人工确认" % "".join(amb)))
        if hits:
            changes.append((i, "繁转简", t, new, "转换 %d 种繁体字：%s" % (len(hits), "".join(hits)[:12])))
        out.append((a, b, new))
    return out, changes, flags


def script_counts(cues):
    trad = sum(1 for _, _, t in cues if any(c in M for c in t) and not KANA.search(t))
    simp = sum(1 for _, _, t in cues if any(c in SIMP_ONLY for c in t))
    return trad, simp


def md_safe(s):
    return s.replace("|", "/").replace("`", "'")


def csv_safe(x):
    x = str(x)
    return "'" + x if x[:1] in "=+-@" else x


def write_report(a, cues, out, changes, flags):
    os.makedirs(a.output, exist_ok=True)
    for name, head, rows in (("changes.csv", ["cue", "action", "before", "after", "reason"], changes),
                             ("flags.csv", ["cue", "text", "note"], flags)):
        with open(os.path.join(a.output, name), "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(head)
            w.writerows([[csv_safe(c) for c in r] for r in rows])
    trad, simp = script_counts(cues)
    md = ["# 字幕简繁统一报告", "", "字幕 %d 条；含繁体字的 %d 条，含简体专用字的 %d 条；转换 %d 条，另有 %d 处只标记。" % (len(cues), trad, simp, len(changes), len(flags)), ""]
    if trad and simp:
        md.append("这份字幕简繁混用：既有繁体字条目，也有简体专用字条目。")
        md.append("")
    for c, act, b, n, why in changes[:15]:
        md.append("- 第 %d 条 %s：%s → %s" % (c, act, md_safe(b), md_safe(n)))
    for c, w, note in flags[:10]:
        md.append("- 第 %d 条 标记“%s”：%s" % (c, md_safe(w), note))
    md += ["", "只转换内置对照表里一对一的常见繁体字，不是完整的繁简转换器；表外的繁体字不会被转换，一字多读的字、日文和韩文条目只标记。字幕时间不变，原字幕没有被修改。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_scan(a):
    cues = read_subs(a.srt)
    out, changes, flags = analyse(cues)
    write_report(a, cues, out, changes, flags)
    trad, simp = script_counts(cues)
    print("字幕 %d 条，含繁体字 %d 条、含简体专用字 %d 条，可转换 %d 条，另有 %d 处只标记" % (len(cues), trad, simp, len(changes), len(flags)))
    for c, act, b, n, why in changes[:8]:
        print("  第 %d 条 %s：%s → %s" % (c, act, b, n))
    for c, w, note in flags[:8]:
        print("  标记 第 %d 条：%s" % (c, note))
    print("明细见 %s/changes.csv、flags.csv" % a.output)
    return 0


def cmd_fix(a):
    cmd_scan(a)
    out = analyse(read_subs(a.srt))[0]
    K.write_srt(os.path.join(a.output, "fixed.srt"), out)
    print("已写出 %s/fixed.srt（%d 条）；原文件未改动" % (a.output, len(out)))
    return 0


def cmd_verify(a):
    cues = read_subs(a.srt)
    out = analyse(cues)[0]
    p = os.path.join(a.output, "fixed.srt")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 fix" % p)
    got = read_subs(p)
    if len(got) != len(cues):
        print("条数不一致：原 %d 条，fixed.srt %d 条" % (len(cues), len(got)))
        return 1
    r = lambda L: [(round(x, 2), round(y, 2), t) for x, y, t in L]
    if r(out) != r(got):
        print("不一致：fixed.srt 与重新转换的结果不同（原字幕可能改过，请重新 fix）")
        return 1
    if any(round(x[0], 2) != round(y[0], 2) or round(x[1], 2) != round(y[1], 2) for x, y in zip(cues, got)):
        print("时间轴被改动：有起点或终点与原字幕不同")
        return 1
    left = sum(1 for _, _, t in got if any(c in M for c in t) and not KANA.search(t))
    if left:
        print("仍有 %d 条含对照表内的繁体字" % left)
        return 1
    print("核对通过：fixed.srt 共 %d 条，与重新转换一致，所有起止时间不变，表内繁体字已清零" % len(got))
    return 0


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    K.write_srt(os.path.join(a.output, "raw.srt"), SAMPLE)
    print("已写出示例：%s/raw.srt（虚构字幕，简繁混用）" % a.output)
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
    out, ch, fl = analyse([(0, 1, "這個軟體很好"), (1, 2, "已经是简体"), (2, 3, "乾淨"), (3, 4, "これは軟體")])
    assert out[0][2] == "这个软体很好" or out[0][2].startswith("这个软"), out[0]
    assert out[1][2] == "已经是简体" and len(ch) == 1 and len(fl) == 2
    assert out[2][2] == "乾淨" or out[2][2].startswith("乾")
    assert out[3][2] == "これは軟體"
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(srt=d + "/raw.srt", output=d + "/o")
    assert cmd_fix(ns) == 0 and cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="subtitle_hans.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="hs_demo"); x.set_defaults(fn=cmd_demo)
    x = s.add_parser("transcribe"); x.add_argument("media"); x.add_argument("-o", "--output", default="hs_in"); x.add_argument("--dry-run", action="store_true"); x.set_defaults(fn=cmd_transcribe)
    for nm, fn in (("scan", cmd_scan), ("fix", cmd_fix), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("srt"); x.add_argument("-o", "--output", default="hs_out"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    K.run(main)
