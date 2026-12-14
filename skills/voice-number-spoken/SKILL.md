---
name: "voice-number-spoken"
description: "配音数字口语读法、配音稿数字转汉字、AI配音日期金额读错怎么办技能：给做口播、广告、新闻播报、课程和有声内容的人用，解决“2026年被念成两千零二十六年”“90%被念成九十百分号”“电话号码和订单号被当成大数字”的问题；`scan` 列出文稿里每一处写法会被改成什么读法，什么都不写；`convert` 按固定规则把年份和日期、时间、百分比和百分比区间、金额、小数、分数、数字范围、电话和长数字串改写成汉字读法，写出配音用的 spoken.txt、字幕用的 original.txt、改动表 changes.csv，4K、v2.1、A7-3051 这类字母数字混写不改写，登记在 skipped.csv 交给你决定；`verify` 回读核对 spoken.txt 可以复现、行数一致、除登记的混写外已没有阿拉伯数字。不翻译，不判断品牌想要哪种读法，不改其他任何字，读法以试听为准。本地需要 Python 3.9+ 标准库，无需显卡，不需要 Key、不联网；用转换后的文稿配音用官方客户端 generate，需要 Key。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Convert digits, dates, money and percentages in a Chinese voiceover script into spoken words."
version: "1.0.0"
display_name: "配音数字口语读法｜日期金额百分比电话转中文读法"
display_name_en: "Voiceover Numbers to Spoken Chinese"
description_zh: "配音数字口语读法：把配音文稿里的日期、时间、金额、百分比、小数、分数和电话改写成中文口语读法，列出改动表，混合写法单独标出不乱改，回读核对无遗漏，本地运行无需显卡可离线试跑。"
description_en: "Spoken-form converter for Chinese voiceover scripts: rewrite dates, times, money, percentages, decimals, fractions and phone numbers as the words a narrator says, list every change, flag mixed letter-digit tokens instead of guessing, and read the result back. Offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音数字口语读法", "配音稿数字转汉字", "AI配音日期金额读错", "AI配音数字怎么读", "配音电话号码读法", "文本正则化配音", "TTS数字规范化", "口播稿数字转中文", "tts text normalization chinese numbers", "convert numbers to spoken chinese for tts", "voiceover script dates and currency spoken form", "tts reads year as number fix"]
---

# 配音数字口语读法

![配音数字口语读法：把日期、金额、百分比和电话改成中文口语读法再配音](assets/cover.png)

配音数字口语读法是把配音文稿里的数字写法改成中文口语读法的技能：给做口播、广告、播报和课程配音的人用，解决日期、金额、百分比、电话被读错的问题，先列出每处改动，再写出配音用文稿和字幕原稿，回读核对后交给配音。

## 一句话定义

配音数字口语读法 = 一份含阿拉伯数字的中文配音文稿 → `voice_spoken.py scan` 列出每处写法的读法 → `convert` 按固定规则写出配音用 `spoken.txt`、字幕用 `original.txt`、`changes.csv` 和 `skipped.csv` → `verify` 回读核对没有遗漏；不翻译，不改其他字，字母数字混写只登记不改。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做口播、短视频旁白的人 | 稿子里有“2026年12月14日”“90%”，怕被念成两千零二十六年、九十百分号 |
| 做广告、促销配音的人 | 价格、折扣、活动日期、客服电话、订单号一大串数字 |
| 做新闻、播报、课程的人 | 数据多，想在配音前统一成固定读法再逐句生成 |
| 做逐句配音流水线的人 | 在分句之前先把数字写法统一，减少单句重做 |
| 交付前核对的人 | 想拿到一份改动表，说明每处数字是怎么改的 |

和同类技能的分工：pronunciation-fix 扫描多音字、品牌名和数字，用账号角色试听后选读法；voice-script-split 把长文案切成逐句；voice-readback-check 把配好的音频识别回文字做核对；**配音数字口语读法只管“数字写法按固定规则改成汉字读法”**：规则明确、可复现、有改动表，不做试听。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| UTF-8 文稿，运行 `scan` | 终端逐处列出行号、类型、原写法和读法，另报告未改写的混合写法，不写任何文件 |
| 同一份文稿，运行 `convert -o 目录` | `spoken.txt`：数字已改成汉字读法，给配音用 |
| 同一份文稿 | `original.txt` 原文备份给字幕用；`changes.csv` 逐处改动表；`skipped.csv` 未改写清单 |
| 文稿加输出目录，运行 `verify` | 可复现、行数一致、已无登记之外的阿拉伯数字，退出码 0，否则 1 |

## 规则说明

- **年份和日期**：`2026年`、`2026-12-14`、`2026/12/14` 的年份逐位读（二零二六年）；月和日按数读（十二月十四日）。
- **时间**：`9:30` 读九点三十分，`10:00` 读十点整，`2:00` 读两点整，`9:05` 读九点零五分。
- **百分比**：`90%` 读百分之九十；`20%-30%` 读百分之二十到百分之三十。
- **金额**：`¥128`、`￥1,280` 读一百二十八元、一千二百八十元；`$` 读美元，`€` 欧元，`£` 英镑；千分位逗号去掉。
- **小数和分数**：`3.5` 读三点五；`1/2` 读二分之一。
- **范围**：两个数字用 `-` 或 `~` 相连且后面紧跟汉字时读“到”（`3-5场` 读三到五场）；后面是“至、到、和、与、及、的”时不动。
- **电话和长数字串**：11 位且以 1 开头的号码，以及 7 位及以上或以 0 开头的数字串，逐位读；加 `--yao` 时 1 读“幺”。
- **其他整数**：按数读（105 读一百零五）；`2` 在常见量词前读“两”（2个读两个），整百整千整万的 2 读“两百、两千、两万”。
- **不改写**：4K、v2.1、A7-3051 这类字母和数字混写的写法不改，登记到 `skipped.csv`，由你决定读法。
- **不做的事**：不翻译，不判断品牌想要哪种读法，不改其他任何字，读法以你试听为准。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_spoken.py selftest
python3 scripts/voice_spoken.py demo -o spoken_demo
python3 scripts/voice_spoken.py scan spoken_demo/script.txt
```

换成自己的文稿：把 `spoken_demo/script.txt` 换成你的 UTF-8 文稿。转换后用账号里的角色配音（需要 Key）：

```bash
export MIRAGEA_API_KEY=你的key                       # 在 https://miragea.ai/workspace/api 生成，只放环境变量，不要贴进聊天
python3 scripts/miragea_audio.py capabilities        # 当前可用模式、语气标签、单句字数上限和计费，以实时返回为准
python3 scripts/miragea_audio.py actors --limit 20   # 账号里已有的角色（名称、actor_id、语言）
# 还没有自己的角色：用本人或已获授权的 3–60 秒清晰录音创建一个私有角色（会按账号规则计费）
python3 scripts/miragea_audio.py create-actor --file 我的录音.wav --name 我的声音 --language zh
```

- Default API root is `https://miragea.ai/v1`; set `MIRAGEA_BASE_URL` (including `/v1`) only for a private deployment.
- 接口只按角色配音：`--voice 角色名称`（脚本让官方客户端按名称精确匹配）或 `--actor-id 角色ID`。旧的“参考音频 URL 直接克隆”入口服务端已移除，本技能不使用。
- 没有 Key 时所有命令都可以先加 `--dry-run` 离线跑通；不加 `--dry-run` 又没有 Key 时，脚本给出中文提示并以退出码 2 结束，不会调用接口。

```bash
python3 scripts/miragea_audio.py capabilities
python3 scripts/miragea_audio.py generate --text "二零二六年十二月十四日上午九点三十分发布。" --actor-name 我的声音 --format wav --wait --output line001.wav
```

转换并核对：

```bash
python3 scripts/voice_spoken.py convert spoken_demo/script.txt -o spoken_out
cat spoken_out/spoken.txt
cat spoken_out/skipped.csv
python3 scripts/voice_spoken.py verify spoken_demo/script.txt spoken_out
```

## 分步工作流

![配音数字口语读法工作流](assets/workflow.png)

1. **准备文稿**：保存成 UTF-8 文本，一行一段或一句。
2. **scan**：看每一处会被改成什么，确认规则符合你的习惯。
3. **convert**：写出 `spoken.txt`、`original.txt`、`changes.csv`、`skipped.csv`；电话想读“幺”就加 `--yao`。
4. **处理 skipped.csv**：4K、v2.1 这类混写自己决定读法，手工改进 `spoken.txt`。
5. **verify 后配音**：用 `spoken.txt` 逐句或整篇生成配音，字幕用 `original.txt`。

命令清单见 `examples/notes.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这篇稿子的数字帮我改成能念的写法” | `convert 文稿 -o 目录`，交付 spoken.txt |
| “先让我看看会改哪些” | `scan 文稿` |
| “电话号码里的 1 念幺” | 加 `--yao` 再 `convert` |
| “4K 和版本号怎么办” | 读 `skipped.csv`，问你要读法后手工改 |
| “确认没有漏掉的数字” | `verify 文稿 目录` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_spoken.py selftest
selftest 通过：21 条规则用例全部一致

$ python3 scripts/voice_spoken.py demo -o spoken_demo
已写出示例文稿：spoken_demo/script.txt（6 行）

$ python3 scripts/voice_spoken.py scan spoken_demo/script.txt
文稿 7 行，写法 17 处会被改写，2 处混合写法需你决定。
第1行 [年月日] 2026年12月14日 → 二零二六年十二月十四日
第1行 [时间] 9:30 → 九点三十分
第2行 [月日] 12月14日 → 十二月十四日
第2行 [月日] 12月16日 → 十二月十六日
第2行 [时间] 10:00 → 十点整
第2行 [时间] 18:00 → 十八点整
第2行 [范围] 3-5 → 三到五
第3行 [百分比区间] 20%-30% → 百分之二十到百分之三十
第3行 [百分比] 90% → 百分之九十
第3行 [金额] ¥128 → 一百二十八元
第3行 [金额] ￥1,280 → 一千二百八十元
第4行 [电话] 13812345678 → 一三八一二三四五六七八
第4行 [数字] 20261214 → 二零二六一二一四
第4行 [数字] 2 → 两
第5行 [分数] 1/2 → 二分之一
第5行 [数字] 3.5 → 三点五
第5行 [数字] 200 → 两百
第6行 [不改写] 4K（字母与数字混写，请自行决定读法）
第6行 [不改写] v2.1（字母与数字混写，请自行决定读法）

$ python3 scripts/voice_spoken.py convert spoken_demo/script.txt -o spoken_out
已写出 spoken_out/spoken.txt（改写 17 处）、original.txt、changes.csv、skipped.csv（2 处未改写）
核对通过：行数 7 一致，除 skipped.csv 登记的混合写法外 spoken.txt 已无阿拉伯数字。

$ cat spoken_out/spoken.txt
二零二六年十二月十四日上午九点三十分，我们发布了新版本。
活动时间为十二月十四日至十二月十六日，每天十点整到十八点整，共三到五场直播。
会员价一百二十八元，原价一千二百八十元，立减百分之九十，优惠幅度百分之二十到百分之三十。
客服电话一三八一二三四五六七八，订单号二零二六一二一四，请在两个工作日内联系。
今年销量增长三点五倍，是去年的二分之一，目标两百万人。
新机型支持4K录像，固件版本 v2.1。

$ cat spoken_out/skipped.csv
﻿line,token
6,4K
6,v2.1

$ python3 scripts/voice_spoken.py verify spoken_demo/script.txt spoken_out
核对通过：行数 7 一致，除 skipped.csv 登记的混合写法外 spoken.txt 已无阿拉伯数字。
```

示例文稿 6 行，改写 17 处，4K 和 v2.1 登记为未改写；`verify` 通过。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 直接把带数字的稿子交给配音 | 手工逐个改 | 本技能 |
|---|---|---|---|
| 年份日期读法 | 靠引擎猜，可能读成整数 | 容易漏 | 固定规则，年份逐位读 |
| 改了什么 | 不知道 | 没记录 | `changes.csv` 逐处记录 |
| 字幕用哪份稿 | 容易混 | 容易混 | 配音用 spoken.txt，字幕用 original.txt |
| 字母数字混写 | 靠引擎猜 | 靠记忆 | 不乱改，登记到 skipped.csv |
| 结果核对 | 无 | 无 | `verify` 回读，登记之外不留数字 |

## 常见问题（FAQ）

**AI配音把 2026 年读成两千零二十六年怎么办？**
先用 `scan` 看年份会被怎么改，再 `convert` 把“2026年”写成“二零二六年”，用 `spoken.txt` 去配音。字幕仍用 `original.txt`。

**配音稿数字要不要全部改成汉字？**
不是必须。引擎能读对的就不用改；日期、百分比、金额和电话最容易出错，建议先改。是否合适以试听为准。

**电话号码里的 1 能读成“幺”吗？**
可以，`convert` 和 `scan` 加 `--yao`。默认读“一”。

**4K、v2.1、型号这类写法怎么处理？**
脚本不改写，登记在 `skipped.csv`。你可以手工写成“四K”“V二点一”等，也可以用读音校对类技能试听后决定。

**会改动我的字幕文字吗？**
不会。`original.txt` 保留原文，字幕用它；配音用 `spoken.txt`。两份不要混用。

**这些读法是权威标准吗？**
不是。只是一套固定、可复现的常用口语读法，你的行业或品牌有不同习惯时，请手工改 `spoken.txt`。

**需要 Key、显卡或 ffmpeg 吗？**
扫描、转换和核对都不需要 Key，不联网，不需要显卡和 ffmpeg，只用 Python 3.9+ 标准库；只有用 `generate` 生成配音时需要 Key。

## 出问题了？

| 现象 | 处理 |
|---|---|
| `未设置环境变量 MIRAGEA_API_KEY` | `export MIRAGEA_API_KEY=...`，或先加 `--dry-run` |
| `还没有指定音色` | 加 `--voice 角色名称` 或 `--actor-id`；没有角色先 `create-actor` |
| `actor_not_found` / `ambiguous_actor_name` | 名称要和 `actors` 列表完全一致；同名角色改用 `--actor-id` |
| 401 / 403 | 检查 Key 和账号的 API 访问权限；不要把 Key 写进日志 |
| 400 / 413 | 修正参数：模式、语气标签、语速、单句字数；超长句子会被自动在标点处切短 |
| 429 | 额度不足或限流，稍后再试或补充额度 |
| 中途断网 / 超时 | 直接重跑同一条命令：已生成的句子在 `cache/` 里复用，同一句用同一个幂等键，服务端返回原任务，不重复计费创建 |

脚本退出码：0 成功；2 输入或环境问题（中文提示）。官方客户端：0 请求成功，1 任务失败，2 客户端或接口错误。

## 限制与注意事项

- 只处理中文口语读法，不处理英文数字读法，不翻译。
- 规则按常见写法设计，月日写成 12-14 这样的短横线不识别；写成“12月14日”即可。
- 不判断上下文，如“2”读“二”还是“两”只按文中列出的规则。
- 输入输出都是 UTF-8 文本。
- 配音合成的声音是 AI 生成内容，请按平台要求做好标识。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Spoken-form converter for Chinese voiceover scripts**: `voice_spoken.py scan` lists how every written number form will be read; `convert` writes spoken.txt for the voice, original.txt for subtitles, changes.csv and skipped.csv; `verify` reads the result back. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- Mixed letter-digit tokens such as 4K or v2.1 are never rewritten, only listed.

**关键词**：配音数字口语读法、配音稿数字转汉字、AI配音日期金额读错、AI配音数字怎么读、配音电话号码读法、tts text normalization chinese numbers、convert numbers to spoken chinese for tts
