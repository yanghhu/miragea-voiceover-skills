---
name: "voice-repeat-check"
description: "配音重复旁白检查、配音重复句检查、字幕重复句检查技能：给做视频配音、多语言配音和短剧译制的人用，解决“整轨配音里同一句旁白被念了两遍”“译文重复贴了两次”“一句话里同一个词组连说两遍”却没人发现的问题；`check` 读入一份 SRT，列出文字完全重复和相近的字幕条、一条字幕内部的句内重复，给出 0.5 到 1 之间可调的相似度；再给一条整轨 WAV 时，对照两段声音的响度起伏，看重复句是不是真的配了两遍；写出 repeats.csv、inline.csv 和 report.md，`verify` 重新比较并与报告核对。只读取和提示，不删除、不合并、不重配；短句如“好的”常被故意重复，默认跳过 4 个字以内的句子，声音相似度只是响度起伏相近的提示。本地需要 Python 3.9+ 标准库，无需显卡，不需要 Key、不联网；重配被确认多余或错误的句子用官方客户端 generate，需要 Key。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Check dubbing subtitles for repeated or doubled lines."
version: "1.0.0"
display_name: "配音重复旁白检查｜重复句清单·句内重复·字幕与声音对照"
display_name_en: "Dub Repeat Check"
description_zh: "配音重复旁白检查：整轨配音交付前读取字幕，找出文字完全相同或几乎相同的重复句和一句话里说了两遍的片段，有配音轨时再对照两段声音是否一样，导出清单，只检查不改动，本地运行无需显卡。"
description_en: "Dub repeat check: read the subtitle file of a dub before delivery, list lines that repeat word for word or almost, phrases said twice inside one line, and compare the voice of the repeated lines when a dub track is given. Reads only. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音重复旁白检查", "配音重复句检查", "字幕重复句检查", "配音念了两遍怎么查", "多语言配音交付核对", "译文重复检查", "短剧译制配音审核", "字幕里重复的句子怎么找", "dubbing duplicate narration check", "repeated subtitle lines checker", "find duplicate lines in srt", "dub repeat report"]
---

# 配音重复旁白检查

![配音重复旁白检查：整轨配音交付前读字幕找重复句](assets/cover.png)

配音重复旁白检查是整轨配音交付前核对字幕的技能：给做视频配音、多语言配音和短剧译制的人用，解决同一句旁白被配了两遍、译文被重复贴入、一句话里同一个词组连说两遍而没人发现的问题，读取字幕列出重复句清单，有配音轨时再对照两段声音，由你决定删哪一句。

## 一句话定义

配音重复旁白检查 = 一份 SRT 字幕（可再加一条整轨配音 WAV）→ `voice_repeat.py check` 去掉空格和标点后逐条比较文字，列出完全重复和相近的字幕条，以及一条字幕内部连说两遍的片段；有 WAV 时再对照两段声音的响度起伏，写出 `repeats.csv`、`inline.csv`、`report.md` → 你决定删掉或改写哪一句 → `verify` 重新比较核对；只读取和提示，不删除、不合并、不重配。

## 为什么交付前要查

2026 年 12 月 15 日 ElevenLabs 发布 Eleven Dubbing v2.5，官方把“重复旁白配音减少 96%”和“未配音片段减少 64%”并列为这一代模型的改进指标，说明配音里同一句被念两遍，和漏句一样，是交付审核要盯的问题。无论配音由哪个模型或工具生成，整轨交付前，先按字幕文字找一遍重复句，再看那两段声音是不是真的配了两遍，比成片上线后被观众发现便宜得多。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做多语言配音、视频本地化的人 | 译文表格回填字幕时同一句贴了两次，配音就念了两遍 |
| 做短剧、漫剧译制的人 | 每集几十条字幕，人工听容易漏，想先拿到一份重复句清单 |
| 做口播和课程视频的人 | 稿子里一句话写重了，连说两遍的词组要在配音前找出来 |
| 配音后期和审片的人 | 想知道重复的两句是真的配了两遍，还是只是台词本来就重复 |
| 团队里管交付的人 | 想让流水线在发现重复句时返回非零，自动拦下 |

和同类技能的分工：quips-voice-gap-check 查“字幕下面有没有声音”；quips-subtitle-drift-check 用识别把声音转成文字再对字幕；quips-dub-delivery-check 对照多语言配音版本；**配音重复旁白检查只回答“哪些字幕写重复了、重复的两句声音是不是一样”**，不识别内容、不联网。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT，运行 `check` | `repeats.csv`：两条字幕的序号、时间、文字相似度、类型（完全重复或相近）、声音相似度、两条文字 |
| 同上 | `inline.csv`：一条字幕内部连说两遍的片段，带序号和开始秒 |
| 同上 | `report.md`：各类型数量、重复句清单、句内重复清单 |
| 再加一条整轨 PCM WAV | `repeats.csv` 里多出声音相似度，两段声音响度起伏越像数值越高 |
| 加输出目录，运行 `verify` | 重新比较，与 repeats.csv、inline.csv 逐行比对，一致退出码 0，否则 1 |

## 怎么判断重复

- **文字处理**：先去掉空格和常见中英文标点，英文转小写，再比较。
- **完全重复**：处理后两条文字相等。
- **相近**：文字相似度不低于 `--similar`（默认 0.85，取值 0.5 到 1）。
- **向后比较**：每条字幕和后面 `--window` 条（默认 30）比较，处理后不足 `--min-chars`（默认 4）个字的句子跳过，因为“好的”这类短句常被故意重复。
- **句内重复**：一条字幕里同一个至少 3 个字的片段紧挨着出现两次，如“很常见很常见”。
- **声音相似度**：把两条字幕时间段里的 10 毫秒帧音量切成 40 段求相关，数值只表示响度起伏相近，同一句话两次分别生成、起伏也可能很像，所以它是提示，不是结论。
- 台词本来就需要重复（口号、副歌）时，保留即可，由你决定。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_repeat.py selftest
python3 scripts/voice_repeat.py demo -o repeat_demo
```

换成自己的文件：把 `repeat_demo/cues.srt` 和 `repeat_demo/dub.wav` 换成你的字幕和整轨配音（PCM WAV，WAV 可省略）。重配被确认多余或错误的句子用账号里的角色生成（需要 Key）：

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
python3 scripts/miragea_audio.py generate --text "先看第一个问题，配音为什么会重复。" --actor-name 我的声音 --format wav --wait --output line002.wav
```

检查并核对：

```bash
python3 scripts/voice_repeat.py check repeat_demo/cues.srt repeat_demo/dub.wav -o repeat_out
cat repeat_out/report.md
python3 scripts/voice_repeat.py verify repeat_demo/cues.srt repeat_demo/dub.wav repeat_out
```

## 分步工作流

![配音重复旁白检查工作流](assets/workflow.png)

1. **准备文件**：定稿字幕存成 UTF-8 的 SRT；有整轨配音时导出成 PCM WAV（其他格式先用 ffmpeg 转换），没有就只查文字。
2. **check**：写出 `repeats.csv`、`inline.csv`、`report.md`，先看 `report.md` 里的清单。
3. **判断**：逐对看——台词本来就重复的保留；贴重复的删掉一条，或改写；句内连说两遍的改稿。
4. **重配**：只重配改过的句子，用逐句生成，再合回整轨。
5. **再检查并 verify**：重新 `check` 到清单只剩有意保留的，再用 `verify` 核对报告和比较一致。交付时成片按平台要求标注 AI 生成内容。

命令清单见 `examples/notes.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份字幕里有没有重复的句子” | `check 字幕 -o 目录`，交付 report.md |
| “配音里有没有同一句念了两遍” | `check 字幕 配音轨 -o 目录`，看声音相似度 |
| “句子差一两个字也要算重复” | 调低 `--similar` 重新检查 |
| “短句也别放过” | 调低 `--min-chars` 重新检查 |
| “有重复就让流水线停下” | `check` 加 `--strict` |
| “确认报告和文件是对得上的” | `verify 字幕 [配音轨] 目录` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_repeat.py selftest
wrote /tmp/tmpgvezlddu（cues.srt 7 条字幕：第2、3条文字完全相同，第1、5条只差两个字，第4条句内说了两遍；dub.wav 合成示例配音轨，第2、3条是同一段声音）
selftest ok

$ python3 scripts/voice_repeat.py demo -o repeat_demo
wrote repeat_demo（cues.srt 7 条字幕：第2、3条文字完全相同，第1、5条只差两个字，第4条句内说了两遍；dub.wav 合成示例配音轨，第2、3条是同一段声音）

$ python3 scripts/voice_repeat.py check repeat_demo/cues.srt repeat_demo/dub.wav -o repeat_out
第1条与第5条 相近 文字88% 声音0%
第2条与第3条 完全重复 文字100% 声音98%
第4条 句内重复：很常见
共 7 条字幕：完全重复 1 对，相近 1 对，句内重复 1 处
输出：repeat_out/repeats.csv、inline.csv、report.md

$ cat repeat_out/report.md
# 配音重复旁白检查报告

字幕 7 条，配音轨 23.00 秒；相似度下限 85%，最短 4 个字，向后比较 30 条。

| 类型 | 数量 |
|---|---|
| 完全重复 | 1 |
| 相近 | 1 |
| 句内重复 | 1 |

## 重复或相近的字幕条

- 第 1 条（0.50-3.40 秒）与第 5 条（14.00-16.80 秒）相近，文字相似度 88%，声音相似度 0%：大家好，欢迎收看今天的节目。
- 第 2 条（3.80-6.80 秒）与第 3 条（7.20-10.20 秒）完全重复，文字相似度 100%，声音相似度 98%：先看第一个问题，配音为什么会重复。

## 句内重复

- 第 4 条（10.60 秒）里“很常见”连续出现两次：这个问题很常见很常见，检查一下就能发现。

说明：只读字幕和配音轨并给出提示，不删除、不合并、不重配；是否保留由你决定，声音相似度只表示两段声音的响度起伏相近。

$ python3 scripts/voice_repeat.py verify repeat_demo/cues.srt repeat_demo/dub.wav repeat_out
重复对 2，报告 2 行；句内重复 1 处，报告 1 处
核对通过：重新比较的结果与报告一致
```

示例字幕 7 条：第 2、3 条文字完全相同且声音是同一段，第 1、5 条文字只差两个字但声音不同，第 4 条句内说了两遍；`verify` 通过。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 从头到尾听一遍 | 文档里查找替换 | 本技能 |
|---|---|---|---|
| 重复句发现 | 靠注意力，长片容易漏 | 要先知道重复的是哪句 | 逐条字幕两两比较，列清单 |
| 差几个字的相近句 | 容易当成不同句 | 查不到 | 按相似度列出 |
| 声音是否真配了两遍 | 要回放对比 | 不涉及 | 给出两段声音的相似度 |
| 可复现 | 否 | 否 | 同样的文件和参数，结果相同，`verify` 核对 |
| 会不会改文件 | 不涉及 | 会改 | 只读字幕和音频，只写报告 |

## 常见问题（FAQ）

**配音里同一句念了两遍怎么检查？**
把定稿字幕存成 SRT，运行 `check 字幕 配音轨 -o 目录`，看 `report.md` 里完全重复的字幕条和声音相似度。

**字幕里重复的句子怎么找出来？**
只有字幕时省略 WAV：`check 字幕 -o 目录`，会按去掉标点后的文字两两比较，列出完全重复和相近的字幕条。

**两句只差一两个字，算重复吗？**
默认相似度 0.85 以上算相近，会列出来；想更严或更松，用 `--similar` 调整，取值 0.5 到 1。

**台词本来就重复，比如口号或副歌，会被误报吗？**
会列出，因为程序不懂创作意图。确认有意保留即可；“好的”这类 4 个字以内的短句默认不比较。

**声音相似度高，就一定是同一段音频吗？**
不一定。它只比较两段声音的响度起伏，同一句话两次分别生成，起伏也可能很像，所以只是提示，不是结论。

**能判断译文对不对、读得好不好吗？**
不能。只比较字幕文字和声音的响度起伏，不识别内容。要把声音转成文字对照文稿，用 voice-readback-check。

**需要 Key、显卡或 ffmpeg 吗？**
检查和核对都不需要 Key，不联网，不需要显卡和 ffmpeg，只用 Python 3.9+ 标准库；只有重配句子用 `generate` 时需要 Key。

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

- 只比较文字相似度和声音响度起伏，不理解语义：意思相同、写法完全不同的两句查不出来。
- 只读标准 PCM WAV（8/16/24/32 位整数），多声道会混成单声道再比较；字幕时间轴有误时，声音相似度会跟着错。
- 每条字幕只和后面 `--window` 条比较，相隔很远的重复句要调大。
- 配音合成的声音是 AI 生成内容，请按平台要求做好标识；使用他人声音必须先取得本人授权。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Dub repeat check**: `voice_repeat.py check` reads an SRT, lists lines whose text repeats word for word or almost, lists phrases said twice inside one line, and with a dub WAV compares the loudness shape of the repeated lines; `verify` compares again against the report. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It only reads and measures: results are hints, not verdicts, and some repeats are intended.

**关键词**：配音重复旁白检查、配音重复句检查、字幕重复句检查、配音念了两遍怎么查、多语言配音交付核对、dubbing duplicate narration check、repeated subtitle lines checker
