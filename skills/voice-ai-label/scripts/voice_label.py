#!/usr/bin/env python3
"""AI voice label maker (AI配音标识生成): after a voiceover is made, write the label texts that go with it: a spoken notice line for the
start or end of the audio, a caption line for the publishing page, a label.json record and a one-page authorization card. A second
command checks whether a script or caption already carries an AI wording. It writes text files only; it is not legal advice and the
wording is a starting point to compare with the rules of the platform you publish on. Nothing is sent anywhere.

  python3 scripts/voice_label.py selftest
  python3 scripts/voice_label.py demo -o DIR             # writes DIR/info.json and DIR/caption_draft.txt, no key, no network
  python3 scripts/voice_label.py make INFO.json -o OUT   # OUT/voice_notice.txt, caption.txt, label.json, label_card.md
  python3 scripts/voice_label.py check TEXT.txt          # list AI wording found in a script or caption
  python3 scripts/voice_label.py verify INFO.json OUT    # recompute and compare with OUT

INFO.json keys: title, voice_name, voice_source (self | authorized | platform), authorized_by (needed for authorized), ai_parts (list),
producer, platform, date (YYYY-MM-DD). Python 3.9+ standard library only. MIT licence.
"""
import argparse, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audio_kit as K  # noqa: E402

VERSION = "1.0.0"
SOURCES = {"self": "本人录音", "authorized": "已获书面授权的录音", "platform": "服务提供的预置角色"}
PARTS = {"voice": "配音", "subtitle": "字幕", "script": "文稿"}
WORDS = ["AI生成", "AI 生成", "AI配音", "AI 配音", "人工智能生成", "人工智能合成", "合成语音", "合成声音", "AI合成", "AI 合成", "声音由AI", "内容由AI", "含AI生成内容"]
REQUIRED = ["title", "voice_name", "voice_source", "ai_parts", "producer", "platform", "date"]


def load_info(path):
    try:
        raw = open(path, "rb").read().decode("utf-8-sig")
    except OSError:
        raise K.KitError("找不到文件：%s" % path)
    except UnicodeDecodeError:
        raise K.KitError("%s 不是 UTF-8 文本。" % path)
    try:
        info = json.loads(raw)
    except ValueError as e:
        raise K.KitError("%s 不是有效的 JSON：%s" % (path, e))
    miss = [k for k in REQUIRED if not info.get(k)]
    if miss:
        raise K.KitError("info.json 缺少：%s" % "、".join(miss))
    if info["voice_source"] not in SOURCES:
        raise K.KitError("voice_source 只能是 self、authorized、platform 之一")
    if info["voice_source"] == "authorized" and not info.get("authorized_by"):
        raise K.KitError("voice_source 为 authorized 时必须填写 authorized_by（授权人或授权书编号）")
    bad = [p for p in info["ai_parts"] if p not in PARTS]
    if bad or not isinstance(info["ai_parts"], list):
        raise K.KitError("ai_parts 只能包含 voice、subtitle、script")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(info["date"])):
        raise K.KitError("date 格式应为 YYYY-MM-DD")
    return info


def render(info):
    parts = "、".join(PARTS[p] for p in info["ai_parts"])
    notice = "本作品的%s由人工智能生成合成。" % parts
    caption = "【AI生成声明】本作品《%s》的%s由人工智能生成合成，声音来源：%s。" % (info["title"], parts, SOURCES[info["voice_source"]])
    meta = {"title": info["title"], "ai_generated": True, "ai_parts": [PARTS[p] for p in info["ai_parts"]], "voice_name": info["voice_name"],
            "voice_source": SOURCES[info["voice_source"]], "authorized_by": info.get("authorized_by", ""), "producer": info["producer"],
            "platform": info["platform"], "date": str(info["date"]), "notice_text": notice, "caption_text": caption, "label_version": VERSION}
    card = ["# AI 生成内容标识与声音授权记录", "", "- 作品：%s" % info["title"], "- 发布平台：%s" % info["platform"], "- 制作方：%s" % info["producer"],
            "- 日期：%s" % info["date"], "- AI 生成部分：%s" % parts, "- 使用的角色：%s" % info["voice_name"], "- 声音来源：%s" % SOURCES[info["voice_source"]],
            "- 授权人 / 授权书编号：%s" % (info.get("authorized_by") or "（本人或预置角色，无需填写）"), "",
            "## 发布前自查", "", "- [ ] 片头或片尾已加入 voice_notice.txt 里的声明句", "- [ ] 发布页简介已加入 caption.txt 里的文案",
            "- [ ] 已对照所发布平台当前的标识规则核对用词", "- [ ] 授权材料已保存"]
    return notice, caption, meta, "\n".join(card).rstrip("\n")


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text if text.endswith("\n") else text + "\n")


def cmd_make(a):
    info = load_info(a.info)
    notice, caption, meta, card = render(info)
    os.makedirs(a.output, exist_ok=True)
    write(os.path.join(a.output, "voice_notice.txt"), notice)
    write(os.path.join(a.output, "caption.txt"), caption)
    write(os.path.join(a.output, "label.json"), json.dumps(meta, ensure_ascii=False, indent=2, sort_keys=True))
    write(os.path.join(a.output, "label_card.md"), card)
    print("wrote %s/voice_notice.txt, caption.txt, label.json, label_card.md" % a.output)
    print("声明句：%s" % notice)
    return 0


def cmd_check(a):
    try:
        text = open(a.text, "rb").read().decode("utf-8-sig")
    except OSError:
        raise K.KitError("找不到文件：%s" % a.text)
    except UnicodeDecodeError:
        raise K.KitError("%s 不是 UTF-8 文本。" % a.text)
    hits = []
    for i, line in enumerate(text.replace("\r\n", "\n").split("\n"), 1):
        for w in WORDS:
            if w in line:
                hits.append((i, w))
    for i, w in hits:
        print("第%d行 含「%s」" % (i, w))
    if hits:
        print("找到 %d 处 AI 标识用词（仅表示出现过该词，是否合规请对照平台规则）" % len(hits))
    else:
        print("未找到 AI 标识用词：建议用 make 生成声明句和简介文案")
    return 0


def cmd_verify(a):
    info = load_info(a.info)
    notice, caption, meta, card = render(info)
    want = {"voice_notice.txt": notice + "\n", "caption.txt": caption + "\n", "label_card.md": card + "\n",
            "label.json": json.dumps(meta, ensure_ascii=False, indent=2, sort_keys=True) + "\n"}
    bad = []
    for name, text in want.items():
        p = os.path.join(a.output, name)
        try:
            got = open(p, encoding="utf-8").read()
        except OSError:
            raise K.KitError("找不到 %s，请先运行 make。" % p)
        if got != text:
            bad.append(name)
    print("核对 %d 个文件，不一致 %d 个" % (len(want), len(bad)))
    if bad:
        print("不通过：" + "、".join(bad))
        return 1
    print("verify ok：四个文件与 info.json 重新计算的结果一致")
    return 0


DEMO = {"title": "三个睡前小习惯", "voice_name": "我的声音", "voice_source": "self", "authorized_by": "",
        "ai_parts": ["voice", "subtitle"], "producer": "示例工作室", "platform": "短视频平台", "date": "2026-12-17"}


def cmd_demo(a):
    os.makedirs(a.output, exist_ok=True)
    write(os.path.join(a.output, "info.json"), json.dumps(DEMO, ensure_ascii=False, indent=2))
    write(os.path.join(a.output, "caption_draft.txt"), "睡不好的朋友看过来，三个小习惯帮你把觉睡踏实。\n本期配音由我自己的声音生成。")
    print("wrote %s/info.json, caption_draft.txt" % a.output)
    return 0


def cmd_selftest(a):
    n, c, m, card = render(DEMO)
    assert n == "本作品的配音、字幕由人工智能生成合成。"
    assert "本人录音" in c and m["ai_generated"] is True
    for bad in ({"voice_source": "authorized"}, {"date": "2026/12/17"}, {"ai_parts": ["x"]}):
        d = dict(DEMO); d.update(bad)
        p = "/tmp/_vl_selftest.json"
        write(p, json.dumps(d, ensure_ascii=False))
        try:
            load_info(p)
        except K.KitError:
            pass
        else:
            raise AssertionError(bad)
    os.remove("/tmp/_vl_selftest.json")
    print("selftest ok")
    return 0


def main():
    p = argparse.ArgumentParser(prog="voice_label.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--version", action="version", version=VERSION)
    s = p.add_subparsers(dest="cmd", required=True)
    s.add_parser("selftest").set_defaults(fn=cmd_selftest)
    d = s.add_parser("demo"); d.add_argument("-o", "--output", default="label_demo"); d.set_defaults(fn=cmd_demo)
    c = s.add_parser("make"); c.add_argument("info"); c.add_argument("-o", "--output", default="label_out"); c.set_defaults(fn=cmd_make)
    c = s.add_parser("check"); c.add_argument("text"); c.set_defaults(fn=cmd_check)
    c = s.add_parser("verify"); c.add_argument("info"); c.add_argument("output"); c.set_defaults(fn=cmd_verify)
    a = p.parse_args()
    return a.fn(a)


if __name__ == "__main__":
    K.run(main)
