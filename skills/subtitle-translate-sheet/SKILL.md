---
name: "subtitle-translate-sheet"
description: "字幕翻译对照表、SRT导出翻译表、字幕译文回填技能：给要把中文视频字幕做成外语字幕（或外语字幕译成中文）的人用，解决“把 SRT 直接丢给大模型，序号、时间轴被改乱”“译句比原句长太多，观众来不及读”“译文少了一行或数字漏了，对不上原片”的问题；`export` 读取 SRT，写出 sheet.csv（序号、开始、结束、秒数、原文、空的译文列、按读速算出的字数上限）和便于粘贴给 Agent 的 sheet.md；译文由你、翻译人员或 Agent 填写；`import` 按序号（不是按行顺序）读回译文，沿用原字幕每一条的开始和结束时间写出 translated.srt，并写出 import_report.txt 和 flagged.csv，提醒译文为空、超过字数上限、原文里的数字在译文里没出现的条目，写出后回读核对条数和时间与原字幕一致。不翻译、不改时间轴、不评判译文质量，译文空着时默认停止，加 --fill-empty 才保留原文；`transcribe` 调用官方客户端 recognize 得到 SRT，需要 Key，`--dry-run` 不需要。本地需要 Python 3.9+ 标准库，无需显卡，其余命令不需要 Key、不联网。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Subtitle translation sheet: export SRT to a sheet, fill translations, import back on the original timing."
version: "1.0.0"
display_name: "字幕翻译对照表｜SRT导出翻译表·译文回填·保留时间轴·字幕翻译"
display_name_en: "Subtitle Translation Sheet · SRT Export and Re-import"
description_zh: "字幕翻译对照表：把SRT字幕导出成带序号和字数上限的翻译表，译文填好后按序号回填，沿用原时间轴生成新字幕，并提醒译句过长、漏填、数字缺失，适合出海字幕，不改时间不评译文，本地运行。"
description_en: "Subtitle translation sheet: export an SRT to a numbered sheet with a length limit per cue, fill in the translations, then import them back on the original timing. It flags lines that are too long, empty or missing numbers. It never translates or changes timing. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕翻译对照表", "SRT导出翻译表", "字幕译文回填", "字幕翻译保留时间轴", "出海字幕翻译", "译句过长检查", "视频字幕翻译", "subtitle translation sheet", "translate srt keep timestamps", "srt to csv for translation", "import translated subtitles", "subtitle localization"]
---

# 字幕翻译对照表

![字幕翻译对照表：导出翻译表，译文回填，沿用原时间轴](assets/cover.png)

字幕翻译对照表是把 SRT 字幕导出成翻译表、译文填好后再回填成新字幕的技能：给要做外语字幕或出海字幕的人用，解决直接翻译整份 SRT 时序号和时间轴被改乱、译句太长来不及读的问题，按序号回填并沿用原时间轴，提醒译文为空、过长和数字漏掉，不翻译不评判译文，本地完成。

## 一句话定义

字幕翻译对照表 = 一份 SRT 字幕 → `subtitle_translate_sheet.py export` 导出带序号和字数上限的翻译表 → 你、译员或 Agent 填写译文列 → `import` 按序号回填，沿用原时间轴写出 `translated.srt`，并提醒译文为空、过长、数字漏掉；只搬运和核对，不翻译、不改时间。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做视频出海的人 | 中文视频字幕要出英文、日文等版本，每个语言版本都要和原片时间对齐 |
| 把字幕交给 Agent 或大模型翻译的人 | 整份 SRT 丢进对话，序号和时间轴容易被改乱，改成只翻译一列文字更稳 |
| 字幕组、译员 | 译员在表格里逐行填，不碰时间轴，交稿后一键回填成 SRT |
| 要核对译句长度的人 | 译句比原句长很多，观众来不及读，需要事先知道每条最多能放多少字 |
| 做双语字幕的人 | 先回填出译文 SRT，再交给 subtitle-bilingual-merge 合成双语 |

和同类技能的分工：subtitle-bilingual-merge 把原文和译文两份 SRT 合成双语；subtitle-language-pack 对多个语言版本逐个验收后打包；subtitle-glossary-check 查术语写法；**字幕翻译对照表管“翻译这一步的进出”**：把文字安全地交出去，再原样接回来。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 SRT 和 `export` | `sheet.csv`：序号、开始、结束、秒数、原文、空的译文列、字数上限（UTF-8 带 BOM，Excel 可直接打开） |
| 同样的输入 | `sheet.md`：每条一行的编号清单，便于整段粘贴给 Agent |
| 填好的 `sheet.csv` 和原 SRT，运行 `import` | `translated.srt`：每条的开始、结束时间与原字幕一致，文字换成译文 |
| 同样的输入 | `import_report.txt` 和 `flagged.csv`：译文为空、过长、数字漏掉的条目 |
| 音视频文件和 `transcribe` | `transcript.srt`：识别接口得到的字幕（需要 Key） |

## 规则说明

- **字数上限**：秒数 × `--cps`（默认每秒 17 个字符）× `--ratio`（默认 1.0），向下取整，至少 1。它只是读速参考，不是平台标准；你可以用 `--cps` 按目标语言和受众调整。
- **按序号回填**：`import` 读 `序号` 列，不依赖行顺序；序号重复、缺少或多出原字幕没有的序号都会停止并说明。
- **译文为空**：默认停止并列出序号；加 `--fill-empty` 才会保留这一条的原文并记入报告。
- **只提醒的项目**：译文字符数（不含空白）超过字数上限；原文里的数字（如 3、2.5）在译文里没有出现。数字写成单词、换算单位都会被提醒，是否需要改由你判断。
- **换行**：`--wrap N` 在译文超过 N 个字符时换行（中日文按字数切，其他语言按词），默认不换行。
- **回读核对**：写出 `translated.srt` 后重新读取，条数以及每条开始、结束时间与原字幕不一致就停止。
- **不做的事**：不翻译、不改时间轴、不拆分合并字幕条、不评判译文好坏。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_translate_sheet.py selftest
python3 scripts/subtitle_translate_sheet.py demo -o sheet_demo
python3 scripts/subtitle_translate_sheet.py export sheet_demo/demo_talk.srt -o sheet_out
```

换成自己的文件：把示例 SRT 换成你的。需要先从录音得到 SRT 时，用账号里的识别接口（需要 Key）：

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
python3 scripts/subtitle_translate_sheet.py transcribe 讲座.mp4 -o sheet_in --dry-run
```

去掉 `--dry-run` 才会真正调用识别并写出 `sheet_in/transcript.srt`。

## 分步工作流

![字幕翻译对照表工作流](assets/workflow.png)

1. **得到字幕**：已有 SRT 就直接用；只有录音时，用 `transcribe` 得到识别字幕，先人工校对原文。
2. **export**：导出 `sheet.csv` 和 `sheet.md`，原文和字数上限都在表里。
3. **填译文**：自己填，或把 `sheet.md` 交给 Agent 翻译；要求保留序号、每行一条、不合并不拆分。
4. **import**：回填成 `translated.srt`，看 `import_report.txt`。
5. **修改提醒项**：打开 `flagged.csv`，缩短过长译句、补上漏掉的数字，改 `sheet.csv` 后重新 `import`。
6. **通读发布**：译文质量脚本不评判，请通读一遍；需要双语字幕就接 subtitle-bilingual-merge。

命令清单见 `examples/notes.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这个字幕导出成翻译表” | `export`，交付 `sheet.csv` 和 `sheet.md` |
| “把这些译文放回字幕里，时间别动” | `import`，交付 `translated.srt` |
| “看看哪些译句太长” | 读取 `flagged.csv`，列出超过字数上限的序号 |
| “有几条我还没翻，先用原文顶着” | `import --fill-empty` |
| “帮我翻译成英文” | 由 Agent 翻译 `sheet.md` 并填回 `sheet.csv`（脚本本身不翻译），再 `import` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_translate_sheet.py selftest
selftest ok

$ python3 scripts/subtitle_translate_sheet.py demo -o sheet_demo
wrote sheet_demo/demo_talk.srt（7 条）和 demo_filled.csv（已填好示例译文，第 2 条把数字 3 写成了英文单词、第 4 条偏长，仅作演示）

$ python3 scripts/subtitle_translate_sheet.py export sheet_demo/demo_talk.srt -o sheet_out
字幕 7 条 → sheet_out/sheet.csv（译文列为空，字数上限按 17.0 字/秒 x 1.00 计算）和 sheet.md

$ cat sheet_out/sheet.md
1. [00:00:00, 上限 51 字] 大家好，欢迎来到这期分享。
2. [00:00:03, 上限 56 字] 今天我们用 3 步整理字幕。
3. [00:00:06, 上限 56 字] 第一步，先导出对照表。
4. [00:00:10, 上限 56 字] 第二步，把译文填在右边一列。
5. [00:00:13, 上限 56 字] 第三步，导入后生成新的字幕文件。
6. [00:00:17, 上限 56 字] 整个过程不会改动任何时间轴。
7. [00:00:20, 上限 56 字] 最后别忘了通读一遍再发布，谢谢。

$ python3 scripts/subtitle_translate_sheet.py import sheet_demo/demo_talk.srt sheet_demo/demo_filled.csv -o sheet_done
导入 7 条译文 → sheet_done/translated.srt（条数与每条开始、结束时间与原字幕一致，已回读核对）
第 2 条原文的数字 3 在译文里没有出现
第 4 条（00:00:10）82 字，超过 17 字/秒的上限 56 字
提醒共 2 条，已列入 flagged.csv；译文质量脚本不评判，请人工通读

$ cat sheet_done/flagged.csv
﻿序号,问题,原文,译文
2,数字缺失 3,今天我们用 3 步整理字幕。,Today we tidy up subtitles in three steps.
4,过长 82/56,第二步，把译文填在右边一列。,"Step two: type each translation in the column on the right, and keep it short enough to read in time."

$ python3 scripts/subtitle_translate_sheet.py import sheet_demo/demo_talk.srt sheet_out/sheet.csv -o sheet_empty --fill-empty
导入 7 条译文 → sheet_empty/translated.srt（条数与每条开始、结束时间与原字幕一致，已回读核对）
第 1 条译文为空，已保留原文
第 2 条译文为空，已保留原文
第 3 条译文为空，已保留原文
第 4 条译文为空，已保留原文
第 5 条译文为空，已保留原文
第 6 条译文为空，已保留原文
第 7 条译文为空，已保留原文
提醒共 7 条，已列入 flagged.csv；译文质量脚本不评判，请人工通读

$ cat sheet_empty/translated.srt
1
00:00:00,000 --> 00:00:03,000
大家好，欢迎来到这期分享。

2
00:00:03,200 --> 00:00:06,500
今天我们用 3 步整理字幕。

3
00:00:06,700 --> 00:00:10,000
第一步，先导出对照表。

4
00:00:10,200 --> 00:00:13,500
第二步，把译文填在右边一列。

5
00:00:13,700 --> 00:00:17,000
第三步，导入后生成新的字幕文件。

6
00:00:17,200 --> 00:00:20,500
整个过程不会改动任何时间轴。

7
00:00:20,700 --> 00:00:24,000
最后别忘了通读一遍再发布，谢谢。
```

示例中第 2 条把数字 3 写成了英文单词、第 4 条译文偏长，所以被写进 flagged.csv；最后一组命令用空的译文列加 `--fill-empty`，7 条全部保留原文。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 整份 SRT 直接丢给大模型翻译 | 在字幕软件里逐条改 | 本技能 |
|---|---|---|---|
| 序号和时间轴 | 可能被改乱、合并或漏条 | 不会乱 | 译文单独一列，时间轴由原字幕回填 |
| 译句长度 | 事后才发现来不及读 | 逐条目测 | 每条给出字数上限，超出自动提醒 |
| 漏翻、漏数字 | 不容易发现 | 靠眼睛 | 空译文默认停止，数字缺失逐条列出 |
| 回填后核对 | 没有 | 没有 | 重新读取，核对条数和每条时间 |
| 多人协作 | 难 | 难 | 表格交给译员，序号对得上就能合并 |

## 常见问题（FAQ）

**SRT 字幕怎么导出成翻译表？**
运行 `subtitle_translate_sheet.py export 你的字幕.srt -o 输出目录`，得到 `sheet.csv`（可用 Excel 打开）和 `sheet.md`。

**翻译后怎么保留原来的时间轴？**
把译文填进 `sheet.csv` 的“译文”列，再运行 `import 原字幕.srt sheet.csv -o 输出目录`；每条的开始和结束时间直接取自原字幕。

**翻译 SRT 时怎么避免序号和时间轴被大模型改乱？**
只把 `sheet.md` 里的文字交给大模型，要求保留编号、一行一条；回填时按序号对应，序号缺少或重复会被报出来，时间轴从不经过大模型。

**译句比原句长太多怎么办？**
看 `flagged.csv` 里标“过长”的条目，缩短译文后重新导入；字数上限是按每秒字符数（`--cps`）算的参考值，不同语言和受众可以调整。

**脚本会帮我翻译吗？**
不会。脚本只负责导出、回填和核对，翻译由你、译员或 Agent 完成，译文质量也不由脚本评判。

**译文漏了几条会怎样？**
默认停止，并列出空着的序号；确实想先用原文顶着，加 `--fill-empty`，这些条目会保留原文并记入报告。

**需要 Key、显卡或 ffmpeg 吗？**
导出和回填不需要 Key，不联网，不需要显卡和 ffmpeg，只用 Python 3.9+ 标准库；只有 `transcribe` 那一步需要 Key。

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

- 每条字幕作为一行处理，字幕条内部的换行会合并成一个空格；回填后需要换行请用 `--wrap`。
- 字数上限是读速参考，不是任何平台的硬性规定；数字提醒只比较阿拉伯数字，写成文字的数字不会被识别。
- 不拆分、不合并字幕条，译文必须按原字幕的条数一一对应。
- 读取 UTF-8 或 GB18030 编码的 SRT 和 CSV；用 Excel 保存 CSV 时请选 UTF-8 编码。
- 翻译他人的视频或课程字幕前，请确认已获得授权；AI 识别或翻译的内容请按平台要求做好标识。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Subtitle translation sheet**: `subtitle_translate_sheet.py export` turns an SRT into sheet.csv (id, start, end, seconds, source text, empty translation column, character limit) and sheet.md; `import` reads the filled sheet by id, writes translated.srt on the original timing and reports empty, too-long and number-missing lines. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It never translates, never changes timing and never judges the translation: cue count and times are compared with the original after writing.

**关键词**：字幕翻译对照表、SRT导出翻译表、字幕译文回填、字幕翻译保留时间轴、出海字幕翻译、译句过长检查、subtitle translation sheet、translate srt keep timestamps、srt to csv for translation
