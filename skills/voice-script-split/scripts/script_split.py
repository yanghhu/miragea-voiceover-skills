#!/usr/bin/env python3
"""Voiceover script splitter (配音文案分句): cut a long script into numbered one-line text files that each stay under a length
you choose, so a long article can be voiced sentence by sentence (one generate request per line) and every line can be redone alone.

  python3 scripts/script_split.py selftest
  python3 scripts/script_split.py demo -o DIR                       # a short two-paragraph sample script, no key, no network
  python3 scripts/script_split.py plan FILE [--max 60] [--min 12]   # how many lines, the longest, the hard cuts; writes nothing
  python3 scripts/script_split.py split FILE -o OUT [--max 60] [--min 12] [--actor-name NAME]
  python3 scripts/script_split.py verify FILE OUT                   # joined lines must equal the script (blank space ignored)

FILE is a UTF-8 text file. Paragraphs are separated by line breaks and are never merged with each other. Inside a paragraph the
text is cut after sentence-ending marks (。！？!?…；; and a full stop followed by a space, never the dot in 3.5), closing quotes and
brackets stay with their sentence. Neighbouring sentences are joined while the line stays within --max characters; a sentence
shorter than --min is joined to its neighbour when that fits. A sentence longer than --max is cut at a comma, a pause mark or a
space (and as a last resort at --max, reported as a hard cut). split writes OUT/lines/line001.txt ..., OUT/lines.csv (number,
paragraph, characters, text) and OUT/generate_lines.sh, a list of generate commands that is written but never run. After writing,
every file is read back and the joined text is compared with the script. The script never rewrites, translates or fixes a word, and
does not decide what a good line length is: --max and --min are yours. Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
END = "。！？!?…；;"
CLOSERS = "”’\"')）】》」』"
SOFT = "，,、：: "


def sentences(para):
    """Cut one paragraph after sentence-ending marks; closers stay with their sentence."""
    out, cur, i, n = [], "", 0, len(para)
    while i < n:
        c = para[i]
        cur += c
        end = c in END
        if c == "." and i + 1 < n and para[i + 1] == " " and not (i > 0 and para[i - 1].isdigit()):
            end = True
        if end:
            while i + 1 < n and (para[i + 1] in END or para[i + 1] in CLOSERS):
                i += 1
                cur += para[i]
            out.append(cur.strip())
            cur = ""
        i += 1
    if cur.strip():
        out.append(cur.strip())
    return [s for s in out if s]


def cut_long(s, limit):
    """-> list of (piece, hard) with every piece <= limit characters."""
    res = []
    while len(s) > limit:
        cut = max(s.rfind(c, 0, limit) for c in SOFT)
        if cut >= max(4, limit // 4):
            res.append((s[:cut + 1].strip(), False))
            s = s[cut + 1:].strip()
        else:
            res.append((s[:limit], True))
            s = s[limit:].strip()
    if s:
        res.append((s, False))
    return res


def split_text(text, limit, short):
    """-> list of dict(para, text, hard) in script order."""
    lines, para_no = [], 0
    for para in text.replace("\r", "").split("\n"):
        para = para.strip()
        if not para:
            continue
        para_no += 1
        units = []
        for s in sentences(para):
            units += cut_long(s, limit) if len(s) > limit else [(s, False)]
        cur, cur_hard = "", False
        for u, hard in units:
            glue = " " if (cur and re.match(r"[A-Za-z0-9]", u[:1]) and re.search(r"[A-Za-z0-9.!?,;:]$", cur)) else ""
            if cur and len(cur) + len(glue) + len(u) <= limit and (len(cur) < short or len(u) < short or len(cur) + len(u) <= limit):
                cur, cur_hard = cur + glue + u, cur_hard or hard
            else:
                if cur:
                    lines.append(dict(para=para_no, text=cur, hard=cur_hard))
                cur, cur_hard = u, hard
        if cur:
            lines.append(dict(para=para_no, text=cur, hard=cur_hard))
    return lines


def norm(t):
    return re.sub(r"\s+", "", t)


def read_script(path):
    return open(path, encoding="utf-8-sig").read()


def check_args(a):
    if not 5 <= a.max <= 2000:
        raise K.KitError("--max 请写在 5 到 2000 个字符之间。")
    if not 0 <= a.min < a.max:
        raise K.KitError("--min 请写在 0 和 --max 之间。")


def summary(lines, limit):
    lens = [len(x["text"]) for x in lines]
    hard = sum(1 for x in lines if x["hard"])
    paras = len({x["para"] for x in lines})
    print("共 %d 段、%d 行；每行最短 %d、最长 %d、平均 %.1f 个字符（上限 %d）" % (paras, len(lines), min(lens), max(lens), sum(lens) / float(len(lens)), limit))
    print("硬切 %d 行（句子里找不到逗号或空格，只能按上限切开）" % hard if hard else "没有硬切：每次都停在句末或逗号、空格处")


def cmd_plan(a):
    check_args(a)
    text = read_script(a.file)
    lines = split_text(text, a.max, a.min)
    if not lines:
        raise K.KitError("文件里没有文字。")
    summary(lines, a.max)
    longest = max(lines, key=lambda x: len(x["text"]))
    print("最长的一行（%d 字符）：%s" % (len(longest["text"]), longest["text"][:40] + ("…" if len(longest["text"]) > 40 else "")))
    return 0


def sh_quote(s):
    return "'" + s.replace("'", "'\"'\"'") + "'"


def cmd_split(a):
    check_args(a)
    text = read_script(a.file)
    lines = split_text(text, a.max, a.min)
    if not lines:
        raise K.KitError("文件里没有文字。")
    ld = os.path.join(a.output, "lines")
    os.makedirs(ld, exist_ok=True)
    width = max(3, len(str(len(lines))))
    rows, cmds = [], ["#!/bin/sh", "# 只生成、不运行：确认后再 sh generate_lines.sh；需要 MIRAGEA_API_KEY 和账号里同名角色", "mkdir -p audio"]
    for i, x in enumerate(lines, 1):
        name = "%s%0*d" % (a.prefix, width, i)
        with open(os.path.join(ld, name + ".txt"), "w", encoding="utf-8", newline="\n") as f:
            f.write(x["text"] + "\n")
        rows.append([i, x["para"], len(x["text"]), "硬切" if x["hard"] else "", x["text"]])
        cmds.append("python3 scripts/miragea_audio.py generate --text-file lines/%s.txt --actor-name %s --format wav --wait --output audio/%s.wav"
                    % (name, sh_quote(a.actor_name), name))
    with open(os.path.join(a.output, "lines.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["序号", "段落", "字符数", "备注", "文本"])
        w.writerows(rows)
    with open(os.path.join(a.output, "generate_lines.sh"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(cmds) + "\n")
    summary(lines, a.max)
    bad = verify_dir(text, a.output)
    if bad:
        raise K.KitError("回读核对没通过：" + bad)
    print("回读核对通过：各行拼起来与原文一致（忽略空白）")
    print("输出：%s/lines/（%d 个文件）、lines.csv、generate_lines.sh（只生成，未运行）" % (a.output, len(lines)))
    return 0


def verify_dir(text, out):
    ld = os.path.join(out, "lines")
    if not os.path.isdir(ld):
        return "找不到 %s" % ld
    names = sorted(f for f in os.listdir(ld) if f.endswith(".txt"))
    if not names:
        return "lines/ 里没有 txt 文件"
    joined = "".join(open(os.path.join(ld, n), encoding="utf-8").read() for n in names)
    if norm(joined) != norm(text):
        i = next((k for k, (p, q) in enumerate(zip(norm(joined), norm(text))) if p != q), min(len(norm(joined)), len(norm(text))))
        return "第 %d 个字符起与原文不同（拼接 %d 字符，原文 %d 字符）" % (i + 1, len(norm(joined)), len(norm(text)))
    return ""


def cmd_verify(a):
    text = read_script(a.file)
    bad = verify_dir(text, a.output)
    if bad:
        print("不一致：" + bad)
        return 1
    n = len([f for f in os.listdir(os.path.join(a.output, "lines")) if f.endswith(".txt")])
    print("一致：%d 个行文件拼起来与原文相同（忽略空白）" % n)
    return 0


DEMO = ("欢迎收听本期节目。今天我们聊三件事：第一，睡前一小时放下手机；第二，固定每天起床的时间；第三，卧室保持安静和偏暗，"
        "这样入睡会更容易，也更不容易半夜醒来。\n"
        "“坚持一周，你会感受到变化吗？”主持人问。嘉宾笑着说：“会的，但别急。”\n"
        "Thanks for listening. See you next week! Version 3.5 is out.\n")


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    p = os.path.join(a.output, "demo_script.txt")
    open(p, "w", encoding="utf-8", newline="\n").write(DEMO)
    print("wrote %s（三段示例文案：中文长段、带引号的对话、英文短段）" % p)
    return 0


def cmd_selftest(a):
    t = "第一句。第二句！“第三句？”他说。Version 3.5 ok. Done. 这是一个没有任何标点而且非常非常长的句子需要硬切开来才行"
    ls = split_text(t, 12, 4)
    assert all(len(x["text"]) <= 12 for x in ls), ls
    assert norm("".join(x["text"] for x in ls)) == norm(t)
    assert any(x["hard"] for x in ls)
    two = split_text("甲。\n乙。", 50, 4)
    assert len(two) == 2 and two[0]["para"] == 1 and two[1]["para"] == 2
    assert "3.5" in "".join(x["text"] for x in ls)
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="script_split.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="split_demo"); d.set_defaults(fn=cmd_demo)
    for nm, fn in (("plan", cmd_plan), ("split", cmd_split)):
        x = s.add_parser(nm); x.add_argument("file"); x.add_argument("--max", type=int, default=60); x.add_argument("--min", type=int, default=12)
        if nm == "split":
            x.add_argument("-o", "--output", default="split_out"); x.add_argument("--prefix", default="line")
            x.add_argument("--actor-name", default="我的声音")
        x.set_defaults(fn=fn)
    v = s.add_parser("verify"); v.add_argument("file"); v.add_argument("output"); v.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
