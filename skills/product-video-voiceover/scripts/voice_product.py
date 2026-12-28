#!/usr/bin/env python3
"""Product video voice script (商品主图视频配音): turn a small product sheet (opening, selling points, price, promotion, call to action)
into a numbered voice script that fits a target length (e.g. 15 seconds), say which selling points were left out, and after a
price or promotion change list only the lines that need to be voiced again. Reads files only; never rewrites your wording,
never calls the service.

  python3 scripts/voice_product.py selftest
  python3 scripts/voice_product.py demo -o DIR                  # DIR/product.txt and DIR/product_v2.txt (fictional), no key, no network
  python3 scripts/voice_product.py build PRODUCT.txt -o OUT [--seconds 15] [--rate 4]
                                                                # OUT/script.txt, lines.csv, report.md, ideas.txt
  python3 scripts/voice_product.py verify PRODUCT.txt OUT       # every script line is your own text, fixed lines present
  python3 scripts/voice_product.py diff OLD_OUT NEW_OUT -o DIR  # DIR/redo.txt (lines to voice again), keep.txt, report.md

PRODUCT.txt: UTF-8, one `key: value` per line. Keys: 开场, 卖点 (repeat, most important first), 价格, 促销, 行动. `#` starts a comment line.
A unit = one Chinese character, one digit or one Latin word. Estimated seconds = units / rate (default 4 per second; use your own measured rate).
Python 3.9+ standard library only. MIT licence.
"""
import argparse, csv, hashlib, os, re, sys

VERSION = "1.0.0"
HEAD = ["编号", "类型", "台词", "单位数", "估算秒", "指纹"]
CJK = re.compile(r"[\u3400-\u9fff]")
LAT = re.compile(r"[A-Za-z]+(?:['’-][A-Za-z]+)*")
DIG = re.compile(r"[0-9０-９]")
KEYS = ["开场", "卖点", "价格", "促销", "行动"]
FIXED = ["开场", "价格", "促销", "行动"]
ABS = ["最", "第一", "唯一", "顶级", "国家级", "万能", "绝对", "100%", "百分百"]
FILL = 0.9


class Err(Exception):
    pass


def units(t):
    return len(CJK.findall(t)) + len(DIG.findall(t)) + len(LAT.findall(t))


def fp(t):
    return hashlib.md5(t.encode("utf-8")).hexdigest()[:8]


def safe(v):
    v = str(v)
    return "'" + v if v[:1] in ("=", "+", "-", "@", "\t", "\r") else v


def esc(t):
    return re.sub(r"([\\`*_{}\[\]()#+!|<>~&])", r"\\\1", t)


def read_product(path):
    try:
        raw = open(path, "rb").read().decode("utf-8-sig").replace("\r\n", "\n")
    except OSError:
        raise Err("找不到文件：%s" % path)
    except UnicodeDecodeError:
        raise Err("%s 不是 UTF-8 文本，请先另存为 UTF-8。" % path)
    items = []
    for n, line in enumerate(raw.split("\n"), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"\s*([^:：]+)[:：]\s*(.*)$", line)
        if not m or m.group(1).strip() not in KEYS:
            raise Err("第 %d 行不认识：每行写成 开场/卖点/价格/促销/行动 加冒号加内容。" % n)
        v = m.group(2).strip()
        if v:
            items.append((m.group(1).strip(), v))
    if not items:
        raise Err("%s 里没有内容。" % path)
    if not any(k == "卖点" for k, _ in items):
        raise Err("至少要写一条 卖点。")
    for k in ("开场", "价格", "促销", "行动"):
        if sum(1 for a, _ in items if a == k) > 1:
            raise Err("%s 只能写一条。" % k)
    return items


def write_csv(path, head, rows):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(head)
        w.writerows(rows)


def cmd_build(a):
    items = read_product(a.product)
    if a.rate <= 0 or a.seconds <= 0:
        raise Err("--rate 和 --seconds 必须大于 0。")
    budget = a.seconds * a.rate * FILL
    fixed = {k: v for k, v in items if k in FIXED}
    used = sum(units(v) for v in fixed.values())
    ideas, kept, dropped = [], [], []
    for k, v in items:
        if k != "卖点":
            continue
        u = units(v)
        if used + u <= budget:
            kept.append(v)
            used += u
        else:
            dropped.append(v)
    if not kept:
        ideas.append("一条卖点都放不下：开场、价格、促销、行动本身已经占满 %d 秒，先缩短这几句，或把目标秒数加长。" % a.seconds)
    for v in dropped:
        ideas.append("卖点“%s”放不进 %d 秒，已不进台词本：换成更短的写法，或放到下一条视频。" % (v, a.seconds))
    order = []
    if "开场" in fixed:
        order.append(("开场", fixed["开场"]))
    order += [("卖点", v) for v in kept]
    for k in ("价格", "促销", "行动"):
        if k in fixed:
            order.append((k, fixed[k]))
    for k in ("开场", "价格", "促销", "行动"):
        if k not in fixed:
            ideas.append("没有写 %s：这一句不会进台词本，确认是有意省略。" % k)
    rows, script, total = [], [], 0.0
    for i, (k, v) in enumerate(order, 1):
        u = units(v)
        est = u / a.rate
        total += est
        rows.append(["P-%02d" % i, k, safe(v), u, "%.1f" % est, fp(v)])
        script.append(v)
        hit = [w for w in ABS if w in v]
        if hit:
            ideas.append("P-%02d 含“%s”这类绝对化说法：发布前请对照平台的广告用语规则自查，脚本不判断对错。" % (i, "、".join(hit)))
        if DIG.search(v):
            ideas.append("P-%02d 含阿拉伯数字：配音前想一下怎么读（39.9 元读“三十九点九元”还是“三十九块九”），必要时改写成口语。" % i)
    if total > a.seconds:
        ideas.append("台词合计约 %.1f 秒，超过目标 %d 秒：固定的几句太长，先缩短。" % (total, a.seconds))
    os.makedirs(a.output, exist_ok=True)
    rep = ["# 商品主图视频配音稿", "",
           "- 目标 %g 秒，按每秒 %g 个单位估算，台词本约 %.1f 秒（留 10%% 余量后的预算是 %.0f 个单位）；这是估算，不是音频实际时长" % (a.seconds, a.rate, total, budget),
           "- 台词 %d 句，其中卖点 %d 条放进来、%d 条放不下" % (len(order), len(kept), len(dropped)), "",
           "## 台词清单", ""]
    for r in rows:
        rep.append("- %s %s（%s 个单位，约 %s 秒）：%s" % (r[0], r[1], r[3], r[4], esc(r[2].lstrip("'"))))
    rep += ["", "## 怎么用", "",
            "1. script.txt 一行一句，可直接作为台词本逐句配音；音频文件用 lines.csv 里的编号命名。",
            "2. ideas.txt 是提示：放不下的卖点、绝对化说法、含数字的句子。改不改由你决定，脚本不改文字。",
            "3. 改价或换促销后，再 build 一次，用 diff 命令只列出要重配的句子。",
            "", "只按文字统计，不听音频；估算秒受语速和停顿影响。"]
    write_csv(os.path.join(a.output, "lines.csv"), HEAD, rows)
    open(os.path.join(a.output, "script.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(script) + "\n")
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(rep) + "\n")
    open(os.path.join(a.output, "ideas.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(ideas) + "\n" if ideas else "没有需要调整的地方。\n")
    print("台词 %d 句（卖点放进 %d、放不下 %d），约 %.1f 秒（目标 %g 秒），提示 %d 条；wrote %s/script.txt, lines.csv, report.md, ideas.txt"
          % (len(order), len(kept), len(dropped), total, a.seconds, len(ideas), a.output))
    return 0


def read_lines(out):
    try:
        with open(os.path.join(out, "lines.csv"), encoding="utf-8-sig", newline="") as f:
            return list(csv.DictReader(f))
    except OSError:
        raise Err("找不到 %s/lines.csv，请先运行 build。" % out)


def cmd_verify(a):
    items = read_product(a.product)
    own = {v for _, v in items}
    fixed = [v for k, v in items if k in FIXED]
    try:
        script = open(os.path.join(a.output, "script.txt"), encoding="utf-8").read().rstrip("\n").split("\n")
    except OSError:
        raise Err("找不到 %s/script.txt，请先运行 build。" % a.output)
    table = read_lines(a.output)
    problems = []
    for s in script:
        if s not in own:
            problems.append("台词“%s”不是你写的原文" % s[:20])
    for v in fixed:
        if v not in script:
            problems.append("固定句“%s”不在台词本里" % v[:20])
    if len(table) != len(script):
        problems.append("lines.csv 有 %d 行，script.txt 有 %d 行" % (len(table), len(script)))
    for row, s in zip(table, script):
        if row["台词"].lstrip("'") != s or row["指纹"] != fp(s):
            problems.append("%s 与台词本不一致" % row["编号"])
    print("商品表 %d 条，台词本 %d 行，lines.csv %d 行" % (len(items), len(script), len(table)))
    if problems:
        print("不通过：" + "；".join(problems))
        return 1
    print("verify ok：台词本每一句都是你写的原文，固定句都在")
    return 0


def cmd_diff(a):
    old, new = read_lines(a.old), read_lines(a.new)
    oldfp = {r["指纹"]: r for r in old}
    newfp = {r["指纹"] for r in new}
    redo = [r for r in new if r["指纹"] not in oldfp]
    keep = [r for r in new if r["指纹"] in oldfp]
    gone = [r for r in old if r["指纹"] not in newfp]
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "redo.txt"), "w", encoding="utf-8", newline="\n").write(
        "\n".join("%s\t%s" % (r["编号"], r["台词"].lstrip("'")) for r in redo) + "\n" if redo else "没有需要重配的句子。\n")
    open(os.path.join(a.output, "keep.txt"), "w", encoding="utf-8", newline="\n").write(
        "\n".join("%s\t%s（沿用旧音频 %s）" % (r["编号"], r["台词"].lstrip("'"), oldfp[r["指纹"]]["编号"]) for r in keep) + "\n" if keep else "没有可沿用的句子。\n")
    rep = ["# 改稿后要重配的句子", "",
           "- 新稿 %d 句：重配 %d 句，沿用旧音频 %d 句；旧稿有 %d 句不再使用" % (len(new), len(redo), len(keep), len(gone)), ""]
    for r in redo:
        rep.append("- 重配 %s %s：%s" % (r["编号"], r["类型"], esc(r["台词"].lstrip("'"))))
    for r in gone:
        rep.append("- 不再使用旧 %s %s：%s" % (r["编号"], r["类型"], esc(r["台词"].lstrip("'"))))
    rep += ["", "按台词文字比对（指纹相同即沿用），不听音频；沿用的句子请确认音频文件还在。"]
    open(os.path.join(a.output, "report.md"), "w", encoding="utf-8", newline="\n").write("\n".join(rep) + "\n")
    print("新稿 %d 句：重配 %d、沿用 %d、旧稿不再使用 %d；wrote %s/redo.txt, keep.txt, report.md" % (len(new), len(redo), len(keep), len(gone), a.output))
    return 0


DEMO1 = """# 虚构商品：折叠收纳袋，目标 15 秒
开场: 洗漱用品又混在一起了？
卖点: 分区设计，瓶罐各放一边
卖点: 防水面料，湿干分开
卖点: 带挂钩，酒店直接挂
卖点: 折起来只有手掌大，塞进行李箱不占地方
价格: 今天三十九块九
促销: 今晚八点前下单送旅行小包
行动: 点下方链接下单
"""
DEMO2 = DEMO1.replace("今天三十九块九", "今天三十四块九").replace("今晚八点前下单送旅行小包", "前一百单送旅行小包")


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    open(os.path.join(a.output, "product.txt"), "w", encoding="utf-8", newline="\n").write(DEMO1)
    open(os.path.join(a.output, "product_v2.txt"), "w", encoding="utf-8", newline="\n").write(DEMO2)
    print("wrote %s/product.txt 和 product_v2.txt（虚构，v2 改了价格和促销）" % a.output)
    return 0


def cmd_selftest(a):
    import tempfile
    assert units("今天39.9元 ok") == 7
    d = tempfile.mkdtemp()
    cmd_demo(argparse.Namespace(output=d))
    for n, f in (("o1", "product.txt"), ("o2", "product_v2.txt")):
        ns = argparse.Namespace(product=d + "/" + f, output=d + "/" + n, seconds=15.0, rate=4.0)
        assert cmd_build(ns) == 0 and cmd_verify(ns) == 0
    ideas = open(d + "/o1/ideas.txt", encoding="utf-8").read()
    assert "折起来只有手掌大" in ideas
    assert cmd_diff(argparse.Namespace(old=d + "/o1", new=d + "/o2", output=d + "/df")) == 0
    redo = open(d + "/df/redo.txt", encoding="utf-8").read()
    assert redo.count("\n") == 2 and "三十四块九" in redo
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_product.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="product_demo"); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("build"); c.add_argument("product"); c.add_argument("-o", "--output", default="product_out")
    c.add_argument("--seconds", type=float, default=15.0); c.add_argument("--rate", type=float, default=4.0); c.set_defaults(fn=cmd_build)
    c = s.add_parser("verify"); c.add_argument("product"); c.add_argument("output"); c.set_defaults(fn=cmd_verify)
    c = s.add_parser("diff"); c.add_argument("old"); c.add_argument("new"); c.add_argument("-o", "--output", default="product_diff"); c.set_defaults(fn=cmd_diff)
    a = p.parse_args()
    try:
        return a.fn(a)
    except Err as e:
        print("错误：%s" % e, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
