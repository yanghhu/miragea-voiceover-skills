#!/usr/bin/env python3
"""Stage-note splitter (配音台词与舞台提示分离): before generating voiceover, find direction notes written in brackets inside a
script, such as （颤抖，带哭腔）、（停顿一下）、【音乐起】, and split the script into two files: speak.txt, the words that
will actually be sent to text-to-speech, and notes.csv, the notes kept for you. Brackets that look like part of the sentence
(an abbreviation, a year, a unit) are never removed; they are listed in review.csv for you to decide.
Local and rule based: no network, no audio, no key. The original script is never changed.

  python3 scripts/voice_notes.py selftest
  python3 scripts/voice_notes.py demo -o DIR                  # a fictional script; no key, no network
  python3 scripts/voice_notes.py scan SCRIPT.txt -o OUT       # writes speak.txt, notes.csv, review.csv, lines.csv, report.md
  python3 scripts/voice_notes.py verify SCRIPT.txt -o OUT     # re-split and compare with the files in OUT

A line looks like `角色：台词（提示）` or just `台词（提示）`; empty lines and lines starting with # are skipped.
A line that is only a direction (for example 【音乐起】) is moved to notes.csv and left out of speak.txt; lines.csv maps
each original line number to its line number in speak.txt.
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, os, re, sys

VERSION = "1.0.0"
BR = re.compile(r"（([^（）]{1,40})）|\(([^()]{1,40})\)|【([^【】]{1,40})】|\[([^\[\]]{1,40})\]")
DIRECTION = re.compile(r"颤抖|哭腔|哽咽|叹气|叹息|深吸|吸气|呼气|喘|笑|冷笑|苦笑|轻声|低声|小声|压低|大声|喊|加重|重音|强调|语气|语速|"
                       r"停顿|停一|顿一|沉默|犹豫|慢速|放慢|加快|快速|拖长|升调|降调|兴奋|激动|平静|严肃|温柔|冷淡|生气|愤怒|害怕|紧张|"
                       r"得意|无奈|撒娇|音乐|音效|配乐|画外|画面|镜头|切到|淡入|淡出|BGM|旁白|\bpause\b|\bsigh\b|\bwhisper\b|\blaugh\b")
KEEP_HINT = re.compile(r"^[\dA-Za-z\s\-./:%·]+$|^(简称|即|又称|英文|拼音|全称)")
SPLIT = re.compile(r"^\s*([^：:\s（(【\[]{1,12})[：:]\s*(.*)$")
PUNCT = "，,、；;：:。.！!？?…"


class Err(Exception):
    pass


def safe(v):
    v = str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


def md_safe(v):
    return re.sub(r"([\\`*_{}\[\]()#+!|<>~&])", r"\\\1", v)


def parse(text):
    rows = []
    for no, raw in enumerate(text.replace("\r\n", "\n").split("\n"), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = SPLIT.match(line)
        rows.append((no, m.group(1), m.group(2).strip()) if m else (no, "", line))
    return rows


def tidy(s):
    s = re.sub(r"\s{2,}", " ", s).strip()
    for p in PUNCT:
        s = re.sub(re.escape(p) + r"\s*" + re.escape(p) + r"+", p, s)
    s = re.sub(r"([，,、；;：:])\s*([。.！!？?…])", r"\2", s)
    s = re.sub(r"^[，,、；;：:]+", "", s).strip()
    return s


def split_line(body):
    notes, kept = [], []
    out, last = [], 0
    for m in BR.finditer(body):
        inner = next(g for g in m.groups() if g is not None).strip()
        if DIRECTION.search(inner) and not KEEP_HINT.match(inner):
            notes.append((m.start(), inner, m.group(0)))
            out.append(body[last:m.start()])
            last = m.end()
        else:
            kept.append((m.start(), inner, m.group(0)))
    out.append(body[last:])
    return tidy("".join(out)), notes, kept


def analyse(rows):
    speak, notes, review, lines = [], [], [], []
    for no, who, body in rows:
        clean, ns, ks = split_line(body)
        for pos, inner, raw in ns:
            notes.append((no, who, inner, "pure_note" if not clean else "inline", pos))
        for pos, inner, raw in ks:
            review.append((no, who, raw, pos))
        if clean:
            speak.append((who + "：" if who else "") + clean)
            lines.append((no, len(speak)))
        else:
            lines.append((no, 0))
    return speak, notes, review, lines


def load(a):
    if not os.path.isfile(a.script):
        raise Err("找不到文件：%s" % a.script)
    rows = parse(open(a.script, encoding="utf-8-sig").read())
    if not rows:
        raise Err("台词本里没有可用的行（空行和 # 开头的行会被跳过）")
    return rows


def write_all(a, rows, res):
    speak, notes, review, lines = res
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "speak.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(speak) + "\n")
    with open(os.path.join(a.output, "notes.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["line", "speaker", "note", "kind", "position"])
        for r in notes:
            w.writerow([r[0], safe(r[1]), safe(r[2]), r[3], r[4]])
    with open(os.path.join(a.output, "review.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["line", "speaker", "bracket_kept", "position"])
        for r in review:
            w.writerow([r[0], safe(r[1]), safe(r[2]), r[3]])
    with open(os.path.join(a.output, "lines.csv"), "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["original_line", "speak_line"])
        for r in lines:
            w.writerow([r[0], r[1] or "-"])
    pure = sum(1 for n in notes if n[3] == "pure_note")
    md = ["# 配音台词与舞台提示分离报告", "",
          "原稿 %d 行，其中 %d 行只有提示（已移出，不会被念）；共分离出 %d 条提示；括号保留待你判断 %d 处。" % (len(rows), pure, len(notes), len(review)), ""]
    for n in notes[:20]:
        md.append("- 第 %d 行%s：%s" % (n[0], "（%s）" % md_safe(n[1]) if n[1] else "", md_safe(n[2])))
    md += ["", "这是按关键词判断的结果，不是实测：像“简称”“年份”“单位”这类括号会保留，其余关键词没覆盖到的提示请在 review.csv 里自己看。"
           "speak.txt 才是送去配音的文字，提示请对照 notes.csv 自己用语速、语气标签等参数表达。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8").write("\n".join(md) + "\n")


def cmd_scan(a):
    rows = load(a)
    res = analyse(rows)
    write_all(a, rows, res)
    print("原稿 %d 行，分离出提示 %d 条，括号保留待判断 %d 处，输出台词 %d 行" % (len(rows), len(res[1]), len(res[2]), len(res[0])))
    print("送去配音的文字见 %s/speak.txt；提示见 %s/notes.csv；保留的括号见 %s/review.csv" % (a.output, a.output, a.output))
    return 0


def cmd_verify(a):
    rows = load(a)
    speak, notes, review, lines = analyse(rows)
    p = os.path.join(a.output, "speak.txt")
    if not os.path.isfile(p):
        raise Err("找不到 %s，先运行 scan" % p)
    got = [x for x in open(p, encoding="utf-8").read().split("\n") if x]
    if got != speak:
        print("不一致：speak.txt 与重新分离的结果不同（台词本可能改过，请重新 scan）")
        return 1
    for i, s in enumerate(got, 1):
        for m in BR.finditer(s):
            inner = next(g for g in m.groups() if g is not None)
            if DIRECTION.search(inner) and not KEEP_HINT.match(inner):
                print("仍有提示括号留在 speak.txt 第 %d 行：%s" % (i, m.group(0)))
                return 1
    nrows = list(csv.DictReader(open(os.path.join(a.output, "notes.csv"), encoding="utf-8", newline="")))
    if len(nrows) != len(notes):
        print("不一致：notes.csv 有 %d 条，重新分离是 %d 条" % (len(nrows), len(notes)))
        return 1
    print("核对通过：speak.txt %d 行与原稿一致，提示 %d 条都在 notes.csv，speak.txt 里没有提示括号" % (len(got), len(notes)))
    return 0


DEMO = """# 虚构的短片独白：括号里是写给自己看的提示
【音乐起，很轻】
女儿：妈，别等了。（轻声，带一点哭腔）
女儿：看见咱家厨房的灯了。（停顿一下）我到了。
妈妈：（叹气）你呀，路上慢一点。
旁白：世界卫生组织（简称WHO）在2025年（全年）发布了报告。
女儿：（笑）这次真的到了。
"""


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8", newline="\n").write(DEMO)
    print("已写出示例：%s/script.txt（虚构的短片独白）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    ns = argparse.Namespace(script=d + "/script.txt", output=d + "/o")
    rows = load(ns)
    speak, notes, review, lines = analyse(rows)
    assert speak[0] == "女儿：妈，别等了。", speak
    assert speak[1] == "女儿：看见咱家厨房的灯了。我到了。", speak
    assert speak[2] == "妈妈：你呀，路上慢一点。", speak
    assert "（简称WHO）" in speak[3] and "（全年）" in speak[3], speak[3]
    assert sum(1 for n in notes if n[3] == "pure_note") == 1, notes
    write_all(ns, rows, (speak, notes, review, lines))
    assert cmd_verify(ns) == 0
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_notes.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    x = s.add_parser("demo"); x.add_argument("-o", "--output", default="notes_demo"); x.set_defaults(fn=cmd_demo)
    for nm, fn in (("scan", cmd_scan), ("verify", cmd_verify)):
        x = s.add_parser(nm); x.add_argument("script"); x.add_argument("-o", "--output", default="notes_out"); x.set_defaults(fn=fn)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
