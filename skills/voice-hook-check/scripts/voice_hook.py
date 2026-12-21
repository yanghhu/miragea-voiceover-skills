#!/usr/bin/env python3
"""Opening hook checker (口播开头钩子检查): before generating voiceover, look at the first lines of a script and check
the opening for filler greetings and self-introductions, estimate whether the first sentence can be spoken inside a
target number of seconds, and label the hook style (question / number / contrast / scene / result-first).
Local and rule based: nothing is rewritten, nothing is generated, no network, no audio. The script text is never changed.

  python3 scripts/voice_hook.py selftest
  python3 scripts/voice_hook.py demo -o DIR                          # sample scripts; no key, no network
  python3 scripts/voice_hook.py check SCRIPT.txt -o OUT [--seconds 3] [--cpm 220] [--lines 2]
  python3 scripts/voice_hook.py verify SCRIPT.txt -o OUT [--seconds 3] [--cpm 220] [--lines 2]

Outputs: hook.csv (one row per checked opening line), report.md, ideas.txt (hook styles to try, for you to write by hand).
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"
FILLER = ["大家好", "各位朋友", "哈喽", "hello", "欢迎来到", "欢迎收看", "今天我们来聊", "今天我来聊", "今天给大家", "今天跟大家", "今天分享", "随着", "我是", "我叫", "相信大家", "很多人都", "话不多说"]
SKIP = re.compile(r"[\s，,、；;：:。.！!？?…—\-“”\"'‘’（）()《》【】]")
SPLIT = re.compile(r"^\s*([^：:\s]{1,12})[：:]\s*(.+)$")
SENT = re.compile(r"[。.！!？?；;]")
STYLES = [
    ("question", re.compile(r"[？?]|吗|是不是|为什么|怎么|怎样|多少|哪个|难道")),
    ("number", re.compile(r"[0-9０-９]|[一二三四五六七八九十百千万两]+(个|种|步|天|分钟|秒|元|块|年|倍|次)")),
    ("contrast", re.compile(r"其实|反而|却|不是.{1,10}而是|别再|千万别|越.{1,6}越|居然")),
    ("scene", re.compile(r"昨天|上周|刚刚|今早|有一次|每天|每次|是不是也|你有没有|有人")),
    ("result_first", re.compile(r"这样|只要|一步|直接|马上|立刻|省下|少掉|变成|搞定")),
]
IDEAS = {
    "question": "提问型：把观众正在纠结的一个具体问题放在第一句",
    "number": "数字型：第一句里放一个具体数字或时长",
    "contrast": "反常识型：先说一个和直觉相反的判断",
    "scene": "场景型：描述观众正在经历的一个具体场景",
    "result_first": "结果先说型：第一句就说做完之后的结果",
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


def first_sentence(body):
    m = SENT.search(body)
    return (body[:m.end()] if m else body).strip() or body


def analyse(rows, seconds, cpm, nlines):
    out = []
    budget = int(seconds * cpm / 60.0)
    for i, (who, body) in enumerate(rows[:nlines], 1):
        s = first_sentence(body)
        n = len(SKIP.sub("", s))
        est = n * 60.0 / cpm
        fill = [w for w in FILLER if w in body[:30].lower()]
        styles = [k for k, rx in STYLES if rx.search(s)]
        flags = []
        if fill:
            flags.append("filler:" + "/".join(fill))
        if n > budget:
            flags.append("too_long")
        if not styles:
            flags.append("no_hook_style")
        out.append((i, n, round(est, 1), budget, ";".join(styles) or "-", ";".join(flags) or "ok", s))
    return out


def write_all(a, rows, res):
    os.makedirs(a.output, exist_ok=True)
    with open(os.path.join(a.output, "hook.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["line", "chars", "est_seconds", "budget_chars", "hook_styles", "flags", "first_sentence"])
        for r in res:
            w.writerow([r[0], r[1], r[2], r[3], r[4], r[5], safe(r[6])])
    used = {s for r in res for s in r[4].split(";") if s != "-"}
    with open(os.path.join(a.output, "ideas.txt"), "w", encoding="utf-8", newline="\n") as f:
        for k, v in IDEAS.items():
            f.write(("已用 " if k in used else "可试 ") + v + "\n")
    md = ["# 口播开头钩子检查报告", "", "共检查开头 %d 行，目标 %s 秒内说完第一句（按每分钟 %d 字，约 %d 字）：" % (len(res), a.seconds, a.cpm, res[0][3] if res else 0), ""]
    for r in res:
        md.append("- 第 %d 行：%d 字，约 %s 秒，钩子类型 %s，提示 %s：%s" % (r[0], r[1], r[2], r[4], r[5], md_safe(r[6][:30])))
    md += ["", "这是按规则和字数估算的提示，不是实测，也没有改动你的台词。实际时长以生成的音频为准。"]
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
    print("检查开头 %d 行，其中 %d 行有提示" % (len(res), len(bad)))
    print("明细见 %s/hook.csv；可尝试的钩子类型见 %s/ideas.txt" % (a.output, a.output))
    return 0


def cmd_verify(a):
    rows = load(a)
    p = os.path.join(a.output, "hook.csv")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 check" % p)
    got = list(csv.DictReader(open(p, encoding="utf-8", newline="")))
    fresh = analyse(rows, a.seconds, a.cpm, a.lines)
    if len(got) != len(fresh):
        print("不一致：hook.csv 有 %d 行，重新检查是 %d 行（参数不同或台词本改过）" % (len(got), len(fresh)))
        return 1
    for g, r in zip(got, fresh):
        if g["first_sentence"].lstrip("'") != r[6] or g["flags"] != r[5]:
            print("不一致：hook.csv 第 %s 行与台词本不同（台词本可能改过，请重新 check）" % g["line"])
            return 1
    print("核对通过：%d 行开头与台词本原文一致，提示与重新检查一致" % len(got))
    return 0


DEMO_A = """# 虚构的口播稿 A：典型开头
主播：大家好，今天我们来聊一聊，关于新手账号怎样把内容做得更吸引人的几个方法。
主播：第一个方法是确定选题。
"""
DEMO_B = """# 虚构的口播稿 B：改过的开头
主播：口播开头总被划走？
主播：第一句压短到八个字。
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
    ns = argparse.Namespace(script=d + "/script_a.txt", output=d + "/o", seconds=3.0, cpm=220, lines=2)
    rows = load(ns)
    res = analyse(rows, 3.0, 220, 2)
    assert "filler" in res[0][5] and "too_long" in res[0][5], res
    write_all(ns, rows, res)
    assert cmd_verify(ns) == 0
    nb = argparse.Namespace(script=d + "/script_b.txt", output=d + "/ob", seconds=3.0, cpm=220, lines=1)
    rb = analyse(load(nb), 3.0, 220, 1)
    assert rb[0][5] == "ok" and "question" in rb[0][4], rb
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_hook.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="hook_demo"); x.set_defaults(fn=cmd_demo)
    for nm, fn in (("check", cmd_check), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("script"); x.add_argument("-o", "--output", default="hook_out")
        x.add_argument("--seconds", type=float, default=3.0, help="第一句目标时长（秒）")
        x.add_argument("--cpm", type=int, default=220, help="估算语速，每分钟字数")
        x.add_argument("--lines", type=int, default=2, help="检查开头几行"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
