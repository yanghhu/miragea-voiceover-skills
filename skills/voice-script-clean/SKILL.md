---
name: "voice-script-clean"
description: "配音稿清理、配音稿去表情去网址、Markdown转配音稿技能：给要把网页、笔记、公众号或 Markdown 文档里的文字交给 AI 配音的人用，解决表情符号、网址、#话题标签#、@提及、**加粗**、标题井号被读出来或被卡住的问题；`convert` 清掉表情、链接、话题标签、@提及、Markdown 标记和不可见字符，把连续的感叹号和省略号收成一个，括号里的内容只登记在 review.csv，不乱删；输出 clean.txt、original.txt、changes.csv、review.csv 和 report.md，`verify` 重新计算并核对。只改文字，不改写、不翻译、不调用接口；配音用官方客户端，需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Clean emoji, links, hashtags and Markdown marks from a script before TTS."
version: "1.0.0"
display_name: "配音稿清理｜去表情·网址·话题标签·Markdown符号"
display_name_en: "Voice Script Clean"
description_zh: "配音稿清理：配音之前把稿子里的表情符号、网址、#话题标签、@提及和Markdown标记清掉，重复标点收成一个，括号内容只列出不乱删，输出清理清单并可重新核对，本地运行无需显卡。"
description_en: "Voice script clean: before text-to-speech, strip emoji, links, hashtags, mentions and Markdown marks from a script, collapse repeated punctuation, list bracket text instead of deleting it, and verify the result. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音稿清理", "配音稿去表情", "配音稿去网址", "Markdown转配音稿", "话题标签去除", "文案去符号配音", "TTS text cleanup", "remove emoji before text to speech", "markdown to voiceover script", "clean script for TTS"]
---

# 配音稿清理

![配音稿清理：把不该读出来的东西先清掉](assets/cover.png)

配音稿清理是配音前的文稿处理技能：给要把网页、笔记、公众号或 Markdown 文档里的文字交给 AI 配音的人用，解决表情符号、网址、话题标签、@提及和 Markdown 标记被读出来或被卡住的问题，把它们清掉，重复标点收成一个，括号里的内容只登记不乱删，改完可以重新核对。

## 一句话定义

配音稿清理 = 一份每行一句的配音稿 → `voice_clean.py convert` 清掉表情、网址、话题标签、@提及、Markdown 标记、不可见字符，重复标点收成一个 → 写出 `clean.txt`（交给配音的版本）、`original.txt`、`changes.csv`、`review.csv`、`report.md` → `verify` 重新计算并核对；只改文字，括号内容只登记，不调用接口。

## 为什么配音前要先清稿

2026 年 12 月 16 日，聆芯智语发布 LingX-TTS 2.0，公开材料里写到模型具备文本规范化能力，并能在文本指定位置插入笑、叹气等 23 种副语言；同一天 ElevenLabs 的 MCP 教程里，配音标签 `[softly]`、`[laughs]` 也是写在稿子里的。稿子里什么是要读的文字、什么是给模型的指令、什么只是排版符号，越来越需要分清。从网页、笔记或 Markdown 文档复制来的文字，常带着表情、链接、`#话题#` 和 `**` 符号，直接送去配音，要么被读成怪声，要么让整句停顿。先清一遍，再逐句配音，试听时就少一轮返工。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 把公众号、小红书文案做成口播的人 | 文案里有表情、话题标签、@提及 |
| 把 Markdown 笔记做成音频的人 | 标题井号、列表符号、加粗星号 |
| 做文章转音频的人 | 正文里夹着网址和图片标记 |
| 做批量逐句配音流水线的人 | 在生成前加一步文字清理，并留下清理记录 |
| 做短视频口播的人 | 文案里有连续的感叹号、波浪线、省略号 |

和同类技能的分工：quips-voice-ad-wordcheck 检查广告违禁词；quips-voice-script-split 把长文案拆成逐句稿；quips-voice-unit-spoken 与 quips-voice-number-spoken 改单位和数字的读法；**配音稿清理只负责清掉不该读出来的符号和链接**，可以放在这些步骤的最前面。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `script.txt`（UTF-8）：每行一句，空行保留 | `clean.txt`（清理后的稿子）、`original.txt`（原稿副本）、`changes.csv`（行号、类型、原文、处理）、`review.csv`（括号内容）、`report.md` |
| 同上，运行 `verify` | 重新计算并与 `clean.txt` 比对，一致则通过 |

## 清理规则

- **图片和链接**：`![说明](地址)` 整个删除；`[文字](网址)` 只留文字。
- **网址**：以 http://、https://、www. 开头的整段删除。邮箱不动。
- **话题标签和提及**：`#数码测评#`、`#开箱` 删除；`@小王` 删除。
- **Markdown 标记**：行首的标题井号、列表符号（- * + 和引用符号）、`**加粗**` 和 `__加粗__`、行内反引号去掉，文字保留。
- **表情和不可见字符**：表情符号、零宽空格等删除。
- **标点和空格**：连续的 ！ ？ ， ； 、收成一个；连续的句号和三个以上的点收成“……”；连续的波浪线删除；多个空格收成一个。
- **不动的**：括号里的内容（可能是旁白说明，也可能是要读的）只登记在 `review.csv`，由你决定；文字本身不改写、不翻译、不纠错。
- 清理后整行为空的，保留为空行，行号不会错位。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_clean.py selftest
python3 scripts/voice_clean.py demo -o clean_demo
```

换成自己的稿子：把 `clean_demo/script.txt` 换成自己的文件。清理好的 `clean.txt` 交给官方客户端配音，账号里要有自己的角色，没有就先创建（本人或已获授权的录音）：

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
python3 scripts/miragea_audio.py generate --text "大家好，欢迎来到本期节目。" --actor-name 我的声音 --format wav --wait --output clean_test.wav
```

清理并核对：

```bash
python3 scripts/voice_clean.py scan clean_demo/script.txt
python3 scripts/voice_clean.py convert clean_demo/script.txt -o clean_out
python3 scripts/voice_clean.py verify clean_demo/script.txt clean_out
```

## 分步工作流

![配音稿清理工作流](assets/workflow.png)

1. **准备稿子**：每行一句，UTF-8。
2. **scan**：先看哪些地方会被清理，终端逐行列出，不写文件。
3. **convert**：写出 `clean.txt` 和记录；先看 `report.md` 的清理清单，再看 `review.csv` 里的括号内容。
4. **复核**：括号里是旁白说明的，手动从 `clean.txt` 里删掉；是要读的就保留。
5. **verify**：确认 `clean.txt` 与规则重新计算的结果一致（人工改过的行会提示不一致，属正常）。然后用官方客户端逐句配音，成片按平台要求标注 AI 生成内容。

命令清单见 `examples/notes.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这篇文案里的表情和链接帮我清掉再配音” | `convert 稿子 -o 目录`，交付 clean.txt 和 report.md |
| “先看看会删哪些” | `scan 稿子` |
| “括号里的内容要不要读” | 读出 `review.csv`，逐条问你 |
| “清完再确认一遍” | `verify 稿子 目录` |
| “单位和数字也一起处理” | 再对 clean.txt 运行单位读法、数字读法技能 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_clean.py selftest
selftest ok

$ python3 scripts/voice_clean.py demo -o clean_demo
wrote clean_demo/script.txt（8 行示例稿）

$ python3 scripts/voice_clean.py scan clean_demo/script.txt
第1行 [标题符号] # -> （删除）
第2行 [表情符号] 😀 -> （删除）
第2行 [重复标点] ！！！ -> ！
第3行 [网址] https://example.com/sale?id=12 -> （删除）
第3行 [列表符号] - -> （删除）
第3行 [加粗标记] **限时** -> 限时
第3行 [多余空格]    ->  
第4行 [话题标签] #数码测评# -> （删除）
第4行 [话题标签] #开箱 -> （删除）
第4行 [@提及] @小王 -> （删除）
第4行 [多余空格]    ->  
第4行 [多余空格]    ->  
第5行 [图片标记] ![封面](cover.png) -> （删除）
第5行 [链接标记] [官方说明](https://example.com/help) -> 官方说明
第7行 [省略号] ……。。。 -> ……
第7行 [波浪线] ~~~ -> （删除）
第8行 [代码标记] `ANC` -> ANC
第8行 [括号] （降噪版）（括号里的内容会被读出来，请确认是否保留）
共 17 处可清理，1 处括号内容待确认

$ python3 scripts/voice_clean.py convert clean_demo/script.txt -o clean_out
wrote clean_out/clean.txt, original.txt, changes.csv, review.csv, report.md（清理 17 处，括号待确认 1 处）

$ cat clean_out/clean.txt
今日好物分享
大家好欢迎来到本期节目！
限时活动，详情见 哦
关注我 一起聊
点击官方说明了解更多，图片不用读。

等等……真的吗
这款耳机（降噪版）续航很长，ANC模式更省电。

$ cat clean_out/review.csv
﻿行号,括号内容,提示
8,（降噪版）,括号里的内容会被读出来，请确认是否保留

$ python3 scripts/voice_clean.py verify clean_demo/script.txt clean_out
行数 8 / 8，不一致 0 行，仍含网址或表情的行 0 行
verify ok：clean.txt 与重新计算一致，行数相同
```

示例稿里的“（降噪版）”没有被删除，而是写进了 `review.csv`。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 直接把原稿交给配音 | 手工逐条删除 | 本技能 |
|---|---|---|---|
| 表情、网址、标签 | 可能被读出或卡住 | 靠眼睛找，易漏 | 按固定规则统一清理 |
| Markdown 符号 | 星号、井号可能被读出 | 要逐行改 | 规则化处理 |
| 括号里的内容 | 一起读出来 | 容易误删 | 单独登记，不乱删 |
| 留记录 | 无 | 无 | `changes.csv` 与 `report.md` |
| 会不会改原稿 | — | 会 | 不会，另存 clean.txt |

## 常见问题（FAQ）

**配音稿里的表情符号会被读出来吗？**
取决于模型，有的会跳过，有的会读成名称或让句子卡一下。配音前用 `convert` 清掉最稳。

**怎么去掉文案里的 #话题标签？**
`convert` 会删除 `#数码测评#` 和 `#开箱` 这类标签，并在 `changes.csv` 里记下每一处。

**Markdown 稿子怎么转成能直接配音的文字？**
本技能会去掉标题井号、列表符号、加粗星号和反引号，链接只留文字，保留原有句子。

**网址要不要读出来？**
整段删除。如果你想让配音说“链接见简介”，请在清理后自己加一句。

**括号里的内容会被删吗？**
不会。括号内容只登记在 `review.csv`，由你决定是旁白说明还是要读的。

**配音标签 [softly] 之类会被清掉吗？**
半角方括号里的内容不会被删，只有带网址的链接标记才会改。请以所用接口支持的标签为准。

**会修改我的原稿吗？**
不会，原稿保持不变，结果另存到输出目录。

**需要 Key、显卡吗？**
清理不需要 Key，不联网，不需要显卡，只用 Python 3.9+ 标准库；只有配音生成时需要 Key。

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

- 只处理 UTF-8 文本稿；不识别图片里的文字，不改写句子，不翻译，不纠错。
- 表情符号按常见的 Unicode 区间判断，少数小众符号可能漏掉，请看 `clean.txt` 再确认。
- 行首的井号一律按 Markdown 标题处理；如果你的稿子用井号写注释，请先自行删掉。
- 配音合成的声音是 AI 生成内容，请按平台要求做好标识；使用他人声音必须先取得本人授权。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voice script clean**: `voice_clean.py convert script.txt -o OUT` strips emoji, links, hashtags, mentions, Markdown marks and invisible characters from a script before text-to-speech, collapses repeated punctuation, writes `clean.txt`, `changes.csv`, `review.csv` and `report.md`, and `verify` recomputes the result. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- Text inside brackets is only listed in `review.csv`, never deleted. It edits text only and never calls the service.

**关键词**：配音稿清理、配音稿去表情、配音稿去网址、Markdown转配音稿、话题标签去除、文案去符号配音、TTS text cleanup、remove emoji before text to speech
