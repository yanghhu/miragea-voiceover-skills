#!/usr/bin/env python3
"""Closing call-to-action checker (口播结尾行动号召检查): before generating voiceover, look at the last lines of a script and
check how it ends: how many different asks it makes (follow, like, comment, save, share, message, link), whether the final
sentence fits a short spoken budget, whether it ends on a summary phrase, and whether asks are scattered through the middle.
Local and rule based: nothing is rewritten, nothing is generated, no network, no audio. The script text is never changed.

  python3 scripts/voice_cta.py selftest
  python3 scripts/voice_cta.py demo -o DIR                           # sample scripts; no key, no network
  python3 scripts/voice_cta.py check SCRIPT.txt -o OUT [--seconds 5] [--cpm 220] [--lines 2]
  python3 scripts/voice_cta.py verify SCRIPT.txt -o OUT [--seconds 5] [--cpm 220] [--lines 2]

Outputs: cta.csv (one row per checked closing line), report.md, ideas.txt (closing styles to try, for you to write by hand).
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"
ACTIONS = [
    ("follow", re.compile(r"关注")),
    ("like", re.compile(r"点赞|点个赞|双击|三连")),
    ("comment", re.compile(r"评论|留言|扣[一1]|告诉我|说说")),
    ("save", re.compile(r"收藏|存下来|存起来")),
    ("share", re.compile(r"转发|分享给|推荐给")),
    ("message", re.compile(r"私信|加微信|加我|领取")),
    ("link", re.compile(r"链接|置顶|主页")),
]
SUMMARY = re.compile(r"以上就是|综上所述|总之|总的来说|好了，?今天|今天的内容就到这|就讲到这|感谢收看|谢谢观看|谢谢大家")
BEG = re.compile(r"求求|求三连|求关注|求点赞|拜托")
PREVIEW = re.compile(r"下期|下一条|下一期|明天|下次|后面.{0,4}讲|接着讲")
ASKQ = re.compile(r"[？?]|你们|你觉得|你选|站队|评论区")
SKIP = re.compile(r"[\s，,、；;：:。.！!？?…—\-“”\"'‘’（）()《》【】]")
SPLIT = re.compile(r"^\s*([^：:\s]{1,12})[：:]\s*(.+)$")
SENT = re.compile(r"[。.！!？?；;]")
IDEAS = {
    "single_action": "单一动作型：结尾只要一个动作（关注、评论、收藏三选一）",
    "preview": "下期预告型：用一句话讲清下期具体讲什么",
    "ask": "互动提问型：抛一个有分歧、好回答的问题",
    "reason": "动作加理由型：动作后面接一句做了之后能得到什么",
}


class Err(Exception):
    pass


def safe(v):
    v = str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


def md_safe(v):
    return re.sub(r"([\\`*_{}\[\]()#+!|<>~&])", r"\\\1", v)


def parse(text):
    rows = []
    for raw in text.replace("\r\n", "\n").split("\n"):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = SPLIT.match(line)
        rows.append((m.group(1), m.group(2).strip()) if m else ("", line))
    return rows


def last_sentence(body):
    parts = [p for p in re.split(r"(?<=[。.！!？?；;])", body) if SKIP.sub("", p)]
    return (parts[-1] if parts else body).strip() or body


def acts(text):
    return [k for k, rx in ACTIONS if rx.search(text)]


def analyse(rows, seconds, cpm, nlines):
    budget = int(seconds * cpm / 60.0)
    total = len(rows)
    start = max(0, total - nlines)
    out = []
    for idx in range(start, total):
        who, body = rows[idx]
        s = last_sentence(body)
        n = len(SKIP.sub("", s))
        est = n * 60.0 / cpm
        a = acts(body)
        flags = []
        if len(a) >= 3:
            flags.append("too_many_actions")
        elif len(a) == 2:
            flags.append("two_actions")
        if n > budget and idx == total - 1:
            flags.append("last_too_long")
        if idx == total - 1:
            if SUMMARY.search(body):
                flags.append("summary_ending")
            if not SENT.search(body[-1:]) and body[-1:] not in "”\"'）)…":
                flags.append("no_end_punct")
        if BEG.search(body):
            flags.append("begging_phrase")
        out.append([idx + 1, n, round(est, 1), budget, ";".join(a) or "-", "", s, body])
        out[-1][5] = ";".join(flags)
    tail_acts = set()
    for r in out:
        tail_acts.update(x for x in r[4].split(";") if x != "-")
    mid = [i + 1 for i in range(0, start) if acts(rows[i][1])]
    if not tail_acts:
        out[-1][5] = (out[-1][5] + ";no_cta").strip(";")
    if mid:
        out[0][5] = (out[0][5] + ";mid_cta:" + "/".join(str(x) for x in mid[:5])).strip(";")
    for r in out:
        r[5] = r[5] or "ok"
    return out


def styles_used(res, rows):
    tail = " ".join(r[7] for r in res)
    used = set()
    n = len({x for r in res for x in r[4].split(";") if x != "-"})
    if n == 1:
        used.add("single_action")
    if PREVIEW.search(tail):
        used.add("preview")
    if ASKQ.search(tail):
        used.add("ask")
    if re.search(r"(关注|收藏|评论|私信).{0,12}(就能|可以|给你|发你|不迷路|下次|看到|拿到|领)", tail):
        used.add("reason")
    return used


def write_all(a, rows, res):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "cta.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["line", "chars_last_sentence", "est_seconds", "budget_chars", "actions", "flags", "last_sentence"])
        for r in res:
            w.writerow([r[0], r[1], r[2], r[3], r[4], r[5], safe(r[6])])
    used = styles_used(res, rows)
    with open(os.path.join(a.output, "ideas.txt"), "w", encoding="utf-8", newline="\n") as f:
        for k, v in IDEAS.items():
            f.write(("已用 " if k in used else "可试 ") + v + "\n")
    md = ["# 口播结尾行动号召检查报告", "", "共 %d 行台词，检查最后 %d 行；结尾最后一句目标 %s 秒内说完（按每分钟 %d 字，约 %d 字）：" % (len(rows), len(res), a.seconds, a.cpm, res[0][3] if res else 0), ""]
    for r in res:
        md.append("- 第 %d 行：最后一句 %d 字，约 %s 秒，动作 %s，提示 %s：%s" % (r[0], r[1], r[2], r[4], r[5], md_safe(r[6][:30])))
    md += ["", "这是按关键词和字数估算的提示，不是实测，也没有改动你的台词。实际时长以生成的音频为准。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def load(a):
    if not os.path.isfile(a.script):
        raise Err("找不到文件：%s" % a.script)
    rows = parse(open(a.script, encoding="utf-8-sig").read())
    if not rows:
        raise Err("台词本里没有可用的行（空行和 # 开头的行会被跳过）")
    if a.seconds <= 0 or a.cpm < 60 or a.lines < 1:
        raise Err("--seconds 要大于 0，--cpm 至少 60，--lines 至少 1")
    return rows


def cmd_check(a):
    rows = load(a)
    res = analyse(rows, a.seconds, a.cpm, a.lines)
    write_all(a, rows, res)
    bad = [r for r in res if r[5] != "ok"]
    print("检查结尾 %d 行，其中 %d 行有提示" % (len(res), len(bad)))
    print("明细见 %s/cta.csv；可尝试的收口类型见 %s/ideas.txt" % (a.output, a.output))
    return 0


def cmd_verify(a):
    rows = load(a)
    p = os.path.join(a.output, "cta.csv")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 check" % p)
    got = list(csv.DictReader(open(p, encoding="utf-8", newline="")))
    fresh = analyse(rows, a.seconds, a.cpm, a.lines)
    if len(got) != len(fresh):
        print("不一致：cta.csv 有 %d 行，重新检查是 %d 行（参数不同或台词本改过）" % (len(got), len(fresh)))
        return 1
    for g, r in zip(got, fresh):
        if g["last_sentence"].lstrip("'") != r[6] or g["flags"] != r[5] or g["line"] != str(r[0]):
            print("不一致：cta.csv 第 %s 行与台词本不同（台词本可能改过，请重新 check）" % g["line"])
            return 1
    print("核对通过：%d 行结尾与台词本原文一致，提示与重新检查一致" % len(got))
    return 0


DEMO_A = """# 虚构的口播稿 A：典型结尾
主播：很多人做口播，稿子写得很用心，播放却上不去。
主播：关注我，点赞，收藏，评论区留言，转发给朋友，还可以私信我领取资料，求三连。
主播：以上就是今天的全部内容，谢谢大家的观看，我们下期再见
"""
DEMO_B = """# 虚构的口播稿 B：改过的结尾
主播：很多人做口播，稿子写得很用心，播放却上不去。
主播：先把开头压短，再检查结尾。
主播：下一条贴出检查表，想看的点关注。
"""


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "script_a.txt"), "w", encoding="utf-8", newline="\n").write(DEMO_A)
    open(os.path.join(a.output, "script_b.txt"), "w", encoding="utf-8", newline="\n").write(DEMO_B)
    print("已写出示例：%s/script_a.txt、%s/script_b.txt（虚构的口播稿）" % (a.output, a.output))
    return 0


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(script=d + "/script_a.txt", output=d + "/o", seconds=5.0, cpm=220, lines=2)
    rows = load(ns)
    res = analyse(rows, 5.0, 220, 2)
    assert "too_many_actions" in res[0][5] and "begging_phrase" in res[0][5], res
    assert "summary_ending" in res[1][5] and "no_end_punct" in res[1][5], res
    write_all(ns, rows, res)
    assert cmd_verify(ns) == 0
    nb = argparse.Namespace(script=d + "/script_b.txt", output=d + "/ob", seconds=5.0, cpm=220, lines=1)
    rb = analyse(load(nb), 5.0, 220, 1)
    assert rb[0][5] == "ok" and rb[0][4] == "follow", rb
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_cta.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="cta_demo"); x.set_defaults(fn=cmd_demo)
    for nm, fn in (("check", cmd_check), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("script"); x.add_argument("-o", "--output", default="cta_out")
        x.add_argument("--seconds", type=float, default=5.0, help="最后一句目标时长（秒）")
        x.add_argument("--cpm", type=int, default=220, help="估算语速，每分钟字数")
        x.add_argument("--lines", type=int, default=2, help="检查结尾几行"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
