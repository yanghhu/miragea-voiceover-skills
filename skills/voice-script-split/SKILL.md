---
name: "voice-script-split"
description: "配音文案分句、长文案拆成逐句稿、配音文案分段技能：给要把长文章、讲稿或小说分句配音的人用，解决“整篇一次生成太长、某一句读错只能整篇重来”“手工按句号切几百行容易漏字、编号乱”的问题；`plan` 先报告按你的字数上限会拆成多少行、最长一行和硬切数；`split` 按句末标点（。！？!?…；以及句号加空格，不切 3.5 这样的小数）切开，引号和括号留在句子里，同一段内的短句在上限内合并，超长句优先在逗号、顿号或空格处再切，实在没有才按上限硬切并标出；写出 lines/line001.txt 等编号文件、lines.csv（序号、段落、字符数、备注、文本）和 generate_lines.sh，后者是逐行调用官方客户端生成配音的命令清单，只写出不运行；写出后回读，所有行拼起来必须与原文一致（忽略空白）；`verify` 可随时再核对。不改字、不翻译、不纠错、不判断多长一行才好听，字数上限由你定。本地需要 Python 3.9+ 标准库，无需显卡，不需要 Key、不联网；逐行生成配音用官方客户端 generate，需要 Key。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Voiceover script splitting: cut a long script into numbered sentence lines under a character limit."
version: "1.0.0"
display_name: "配音文案分句｜长文案拆成逐句稿·按字数上限分行·配音前编号"
display_name_en: "Voiceover Script Splitter · Numbered Line Files"
description_zh: "配音文案分句：把长文案按句末标点和你定的字数上限拆成带编号的逐行文本文件，段落不合并，引号括号跟句，写出行表和生成命令清单并回读核对一字不改，适合有声书、课程和口播，本地运行。"
description_en: "Voiceover script splitting: cut a long script into numbered one-line text files at sentence ends under a character limit you choose, keep paragraphs apart, write a line table and a generate command list, and read everything back to prove no word changed. Offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音文案分句", "长文案拆成逐句稿", "配音文案分段", "配音文案按句拆分", "有声书分句配音", "TTS文本太长怎么拆", "配音逐句生成", "配音稿编号", "voiceover script splitter", "split text for tts", "split long script into sentences", "tts character limit chunking", "sentence by sentence voiceover"]
---

# 配音文案分句

![配音文案分句：长文案按句拆成带编号的逐行文本，一字不改](assets/cover.png)

配音文案分句是把长文案拆成带编号逐行文本文件的技能：给要把文章、讲稿或小说分句配音的人用，解决整篇一次生成太长、一句读错只能整篇重来、手工切句容易漏字的问题，按句末标点和你定的字数上限拆分，段落不合并，写出行表和生成命令清单，并回读核对一字不改，本地完成。

## 一句话定义

配音文案分句 = 一份长文案 → `script_split.py plan` 先看会拆成多少行 → `split` 按句末标点和你定的字数上限拆成 `lines/line001.txt` 等编号文件，并写出 `lines.csv` 与 `generate_lines.sh` → 回读核对所有行拼起来与原文一致；不改字，不翻译。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做有声书、长文章配音的人 | 整篇一次生成太长，想一句一句生成，哪句读错只重做那一句 |
| 做课程、讲稿配音的人 | 讲稿几千字，要按句编号，方便后面对字幕和对时间 |
| 做口播、短视频旁白的人 | 想把每一行控制在 40 到 60 个字符内，气口自然 |
| 做逐句配音流水线的人 | 需要一份编号文件加行表，交给后面的生成、停顿统一和拼接步骤 |
| 交付前核对的人 | 想确认拆分没有丢字、没有多字，行表可以直接发给同事 |

和同类技能的分工：article-video-shots 把文章拆成视频分镜并逐镜配音；voice-length-budget 在配音前估算文案时长；revision-redub 改稿后只重配改动的句子；voice-pause-tune 统一逐句配音的头尾静音并拼接；**配音文案分句管“生成之前把文案拆成编号的逐行文件”**：只拆分与核对，不生成、不改字。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一个 UTF-8 文本文件，运行 `plan` | 终端报告共几段、几行，每行最短、最长、平均字符数，硬切数，最长一行的开头 |
| 同样的文件，运行 `split -o 目录` | `lines/line001.txt` 等：每行一个文件（UTF-8、LF） |
| 同样的输入 | `lines.csv`：序号、段落、字符数、备注（硬切会标出）、文本 |
| 同样的输入 | `generate_lines.sh`：逐行调用官方客户端 `generate` 的命令清单，只写出，不运行 |
| 原文件加输出目录，运行 `verify` | 所有行拼起来与原文一致退出码 0，否则 1 |

## 规则说明

- **段落**：原文里的换行就是段落边界，不同段落的句子不会合并到一行。
- **句末**：。！？!?…； 和半角分号之后切开；英文句号后面跟空格也切，数字里的小数点（如 3.5）不切；紧跟句末的引号、括号留在这一句里。
- **合并**：同一段内，相邻短句在 `--max` 字符内合并成一行；短于 `--min` 的句子优先和邻句合并。
- **超长句**：超过 `--max` 的句子，优先在逗号、顿号、冒号或空格处再切；找不到这些位置才按上限硬切，`lines.csv` 的备注列写“硬切”。
- **回读核对**：写出所有行后重新读取并拼接，与原文比较（忽略空白）；不一致就停止并报出位置。
- **不做的事**：不改字、不翻译、不纠错、不加标点，不判断一行多长才好听，数值由你定。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/script_split.py selftest
python3 scripts/script_split.py demo -o split_demo
python3 scripts/script_split.py plan split_demo/demo_script.txt --max 40
```

换成自己的文案：把 `split_demo/demo_script.txt` 换成你的 UTF-8 文本文件。逐行生成配音用账号里的角色（需要 Key）：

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
python3 scripts/miragea_audio.py generate --text "第一句配音文案。" --actor-name 我的声音 --format wav --wait --output line001.wav
```

拆分并核对：

```bash
python3 scripts/script_split.py split split_demo/demo_script.txt -o split_out --max 40
cat split_out/lines.csv
python3 scripts/script_split.py verify split_demo/demo_script.txt split_out
```

## 分步工作流

![配音文案分句工作流](assets/workflow.png)

1. **准备文案**：保存成 UTF-8 文本文件，段落之间用换行隔开。
2. **plan**：看会拆成多少行、有没有硬切，调整 `--max` 和 `--min`。
3. **split**：写出编号的逐行文件、`lines.csv` 和 `generate_lines.sh`。
4. **verify**：确认所有行拼起来与原文一致。
5. **逐行生成**：看一眼 `generate_lines.sh`，确认角色名后再运行；也可以只重跑某一行的命令。

命令清单见 `examples/notes.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这篇稿子一句一句拆开，我要逐句配音” | `split`，交付 `lines/` 和 `lines.csv` |
| “每行不要超过 50 个字” | `split --max 50` |
| “先看看会拆成几行” | `plan`，只报告，不写文件 |
| “确认一下有没有丢字” | `verify 原文件 输出目录` |
| “第 12 行读错了，只重做它” | 只运行 `generate_lines.sh` 里 line012 那一行的命令 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/script_split.py selftest
selftest ok

$ python3 scripts/script_split.py demo -o split_demo
wrote split_demo/demo_script.txt（三段示例文案：中文长段、带引号的对话、英文短段）

$ python3 scripts/script_split.py plan split_demo/demo_script.txt --max 40
共 3 段、6 行；每行最短 13、最长 40、平均 28.5 个字符（上限 40）
没有硬切：每次都停在句末或逗号、空格处
最长的一行（40 字符）：Thanks for listening. See you next week!

$ python3 scripts/script_split.py split split_demo/demo_script.txt -o split_out --max 40
共 3 段、6 行；每行最短 13、最长 40、平均 28.5 个字符（上限 40）
没有硬切：每次都停在句末或逗号、空格处
回读核对通过：各行拼起来与原文一致（忽略空白）
输出：split_out/lines/（6 个文件）、lines.csv、generate_lines.sh（只生成，未运行）

$ cat split_out/lines.csv
﻿序号,段落,字符数,备注,文本
1,1,31,,欢迎收听本期节目。今天我们聊三件事：第一，睡前一小时放下手机；
2,1,13,,第二，固定每天起床的时间；
3,1,32,,第三，卧室保持安静和偏暗，这样入睡会更容易，也更不容易半夜醒来。
4,2,36,,“坚持一周，你会感受到变化吗？”主持人问。嘉宾笑着说：“会的，但别急。”
5,3,40,,Thanks for listening. See you next week!
6,3,19,,Version 3.5 is out.

$ python3 scripts/script_split.py verify split_demo/demo_script.txt split_out
一致：6 个行文件拼起来与原文相同（忽略空白）
```

示例中三段文案拆成 6 行：第一段按分号和逗号合并成三行，带引号的对话保持完整一行，英文两句按句号拆开，Version 3.5 的小数点没有被切开。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 手工按句号切 | 用正则一行命令切 | 本技能 |
|---|---|---|---|
| 引号、括号 | 容易把右引号甩到下一行 | 常被切散 | 紧跟句末的引号括号留在本句 |
| 小数和英文句号 | 靠眼睛 | 3.5 容易被切开 | 数字里的小数点不切 |
| 超长句 | 自己找位置 | 不处理 | 先在逗号处切，找不到才硬切并标出 |
| 漏字多字 | 难发现 | 难发现 | 写出后回读，拼起来与原文比对 |
| 编号与行表 | 手工命名 | 没有 | line001 起编号，lines.csv 给出段落和字符数 |

## 常见问题（FAQ）

**TTS 文本太长怎么拆？**
先用 `plan --max 60` 看会拆成多少行，再用 `split` 写出编号的逐行文件，每行一次 `generate` 请求，哪一行不满意只重做那一行。

**配音文案怎么按句子拆分，又不丢字？**
`split` 按句末标点拆分，写出后自动回读，把所有行拼起来与原文比对（忽略空白）；也可以随时用 `verify` 再核对一次。

**一行多少个字最合适？**
没有统一标准，取决于角色、语速和平台的单次限制，脚本不替你判断。单次字数上限请以 `capabilities` 实时返回为准，再用 `--max` 设一个不超过它的数。

**数字、英文缩写会被切开吗？**
数字里的小数点（如 3.5）不会被切；英文只有句号后面跟空格才切。缩写后面带空格的情况请 `plan` 后看一眼 `lines.csv`。

**一个句子特别长，没有逗号怎么办？**
先找逗号、顿号、冒号和空格，都没有才按 `--max` 硬切，并在 `lines.csv` 备注列写“硬切”，你可以手工加标点后重拆。

**脚本会改我的文案吗？**
不会。不改字、不加标点、不翻译；写出的每个文件只有原文的一小段，回读核对保证拼起来一致。

**需要 Key、显卡或 ffmpeg 吗？**
拆分和核对都不需要 Key，不联网，不需要显卡和 ffmpeg，只用 Python 3.9+ 标准库；只有用 `generate` 逐行生成配音时需要 Key。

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

- 只读 UTF-8 文本文件；Word、PDF 请先复制成纯文本。
- 只按标点和字符数拆分，不理解语义；一行是否读得自然，要听过才知道。
- 字符数按字符计，不是时长；估算时长请用 voice-length-budget。
- `generate_lines.sh` 只写出命令，不会自动运行；运行前请确认角色名和输出目录。
- 配音合成的声音是 AI 生成内容，请按平台要求做好标识。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voiceover script splitting**: `script_split.py plan` reports how many lines a script becomes; `split` cuts it at sentence ends under a character limit you choose, writes numbered line files, lines.csv and a generate command list, then reads everything back to confirm the joined lines equal the script. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It never rewrites, translates or fixes a word; paragraphs stay apart, decimals such as 3.5 stay whole, and hard cuts are marked.

**关键词**：配音文案分句、长文案拆成逐句稿、配音文案分段、有声书分句配音、TTS文本太长怎么拆、voiceover script splitter、split text for tts、tts character limit chunking
