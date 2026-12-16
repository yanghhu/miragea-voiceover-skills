---
name: "voice-batch-audit"
description: "配音批量产物检查、逐句配音缺文件、配音音频被截断检查技能：给逐句批量生成配音的人用，解决几十上百句生成完之后，不知道哪一句没生成出来、哪个文件是空的、哪句声音只有半截、哪个文件采样率和别的不一样的问题；你给一份每行一句的句子表和存放逐句 WAV 的文件夹，`check` 按序号对应文件名，列出缺文件、空文件或读不开、全静音、每个字用时明显偏短（疑似被截断）或偏长、采样率声道位深与多数不一致，以及文件夹里多出来的文件，写出 batch.csv、report.md 和待重配序号清单 redo.txt；`verify` 重新检查并与报告比对。只检查文件，不判断声音好不好听、不改音频、不调用接口；重新生成用官方客户端，需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Find missing, empty and cut-off dubbing files before joining."
version: "1.0.0"
display_name: "配音批量产物检查｜逐句配音缺号·空文件·疑似截断·格式不一致"
display_name_en: "Voice Batch Audit"
description_zh: "配音批量产物检查：逐句配音拼成整轨之前，对照句子表检查每个WAV文件，列出缺文件、空文件、全静音、疑似被截断、采样率不一致和多余文件，并写出待重配序号清单，只读不改，本地运行。"
description_en: "Voice batch audit: before line-by-line dubbing files are joined into one track, check every WAV against the script and list missing, empty, silent, possibly cut-off, format-mismatched and stray files, plus a redo list. Read-only, offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音批量产物检查", "逐句配音缺文件", "配音音频被截断检查", "批量配音文件检查", "配音空文件静音检查", "配音采样率不一致", "dubbing batch audit", "find missing audio files in batch TTS", "detect truncated TTS audio", "check TTS output before concatenation"]
---

# 配音批量产物检查

![配音批量产物检查：逐句配音拼轨前核对每个文件](assets/cover.png)

配音批量产物检查是逐句配音拼轨之前用的核对技能：给批量生成几十上百句配音的人用，解决生成完不知道哪一句缺了、哪个文件是空的、哪句只有半截声音、哪个文件格式和别的不一样的问题，对照句子表逐个检查 WAV 文件，列出问题并写出待重配的序号清单，由你决定重配哪些。

## 一句话定义

配音批量产物检查 = 一份每行一句的句子表 + 一个存放逐句 WAV 的文件夹 → `voice_batch.py check` 按序号对应文件名，逐个检查有没有文件、是不是空的、能不能读、是不是全静音、时长相对字数是否偏短或偏长、格式是否和多数一致 → 写出 `batch.csv`、`report.md` 和待重配序号清单 `redo.txt` → 重配后再检查一遍；只读不改，不判断声音好不好听，不调用接口。

## 为什么要在拼轨前检查每个文件

2026 年 12 月 15 日，ElevenLabs 发布 Dubbing v2.5，官方用“未配音片段减少 64%、重复旁白减少 96%”作为卖点，说明批量配音交付时，缺句和异常片段是审核的重点；12 月 16 日云帆数科的本地化流程文章提到，音画合成之前要校验字幕截断和音画同步；12 月 15 日开源的 YouDub Desktop 则强调逐句生成、句子与音频一一对应。逐句生成的好处是哪句不对重做哪句，代价是文件多：一次中断、一次限流或一次手滑，就可能留下一个缺号、一个 0 字节文件或一句只有半截的声音，拼成整轨后很难听出来。先在文件层面扫一遍，比拼完再逐句听省事得多。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做长稿配音的人 | 一篇几百句的文稿逐句生成，想确认每一句都有文件 |
| 做短剧、漫剧、有声书的人 | 多集多角色批量生成，每集生成完先查一遍再拼 |
| 做字幕配音的人 | 按字幕一条一条配，拼接前核对是否有缺条 |
| 写自动化流水线的人 | 生成脚本跑完后自动检查，带 `--strict` 时有问题就让流水线停下 |
| 做交付的人 | 交付前要留一份“全部文件已核对”的记录 |

和同类技能的分工：quips-voice-gap-check 拿整轨配音对字幕，找没有声音的字幕条；quips-voice-qc 检查单个音频的质量；quips-voice-seam-declick 处理拼接处的爆音；**配音批量产物检查只回答“句子表里的每一句，对应的文件是不是都在、都能用”**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `lines.txt`（UTF-8）：每行一句，空行和以 # 开头的行忽略；WAV 文件夹，默认 `001.wav`、`002.wav` 按行号命名 | `batch.csv`（每句一行：文件、字数、秒数、每字秒、相对中位数、格式、状态）、`report.md`、`redo.txt` |
| 同上，运行 `verify` | 重新检查并与 `batch.csv` 比对，一致则通过 |

## 检查什么

- **缺文件**：按文件名规则找不到这一句的文件。
- **空文件、读不开**：大小为 0，或者不是标准库能读取的 PCM WAV。
- **全静音**：每 10 毫秒一帧的电平都低于 `--threshold`（默认 -60 dBFS）。
- **偏短、偏长**：每个字平均用的秒数与所有可读文件的中位数相比，低于 `--short`（默认 0.5 倍）算偏短，疑似被截断；高于 `--long`（默认 2 倍）算偏长。这只是提示，很短的句子本来就可能说得快。字数不足 `--min-units`（默认 4）的句子不参与比较。
- **格式不同**：采样率、声道、位深与多数文件不一致，拼接前需要统一。
- **多余文件**：文件夹里有 WAV 但不对应任何一句。
- 字数 = 汉字 + 英文单词 + 数字串；标点和空格不算。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_batch.py selftest
python3 scripts/voice_batch.py demo -o batch_demo
```

换成自己的文件：把 `batch_demo/lines.txt` 换成自己的句子表，把 `batch_demo/wavs` 换成自己存放逐句 WAV 的文件夹。逐句生成本身用官方客户端，账号里要有自己的角色，没有就先创建（本人或已获授权的录音）：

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
python3 scripts/miragea_audio.py generate --text "大家好，欢迎收看今天的节目。" --actor-name 我的声音 --format wav --wait --output 001.wav
```

检查并核对：

```bash
python3 scripts/voice_batch.py check batch_demo/lines.txt batch_demo/wavs -o batch_out
cat batch_out/report.md
python3 scripts/voice_batch.py verify batch_demo/lines.txt batch_demo/wavs batch_out
```

文件名不是三位数字时，用 `--pattern` 说明，例如 `--pattern "line_{n:03d}.wav"`。

## 分步工作流

![配音批量产物检查工作流](assets/workflow.png)

1. **准备句子表**：每行一句，顺序与生成时一致，第 1 行对应序号 1。
2. **逐句生成**：用官方客户端把每一句生成到文件夹里，文件名带序号。
3. **check**：看终端汇总和 `report.md`，缺的、空的、全静音的先补；偏短的听一下是不是真的被截断。
4. **重配**：按 `redo.txt` 的序号重新生成这些句子，覆盖原文件。
5. **verify**：再检查一遍直到问题清零，格式不同的先统一再拼轨。交付时成片按平台要求标注 AI 生成内容。

命令清单见 `examples/notes.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “看看这一批逐句配音有没有缺的” | `check 句子表 文件夹 -o 目录`，交付 report.md |
| “哪些句子要重新生成” | 把 `redo.txt` 里的序号读给你，并列出对应文字 |
| “文件名是 line_001.wav 这种” | 加 `--pattern "line_{n:03d}.wav"` |
| “有问题就让流水线停下” | `check` 加 `--strict` |
| “重配完再确认一遍” | 重新 `check`，再 `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_batch.py selftest
selftest ok

$ python3 scripts/voice_batch.py demo -o batch_demo
wrote batch_demo（lines.txt 8 句，wavs/ 里：第3句缺文件、第4句采样率不同、第5句空文件、第6句偏短、第7句全静音，另有一个多余的 099.wav）

$ python3 scripts/voice_batch.py check batch_demo/lines.txt batch_demo/wavs -o batch_out
第1句 001.wav 12字 2.60秒 24000Hz/1声道/16位 正常
第2句 002.wav 15字 3.30秒 24000Hz/1声道/16位 正常
第3句 003.wav 12字 -秒 - 缺文件
第4句 004.wav 15字 3.40秒 16000Hz/1声道/16位 格式不同
第5句 005.wav 13字 -秒 - 空文件
第6句 006.wav 24字 0.80秒 24000Hz/1声道/16位 偏短
第7句 007.wav 14字 3.00秒 24000Hz/1声道/16位 全静音
第8句 008.wav 9字 2.00秒 24000Hz/1声道/16位 正常
多余文件 099.wav
共 8 句：正常 3、缺文件 1、格式不同 1、空文件 1、偏短 1、全静音 1；多余文件 1 个
输出：batch_out/batch.csv、report.md、redo.txt

$ cat batch_out/report.md
# 配音批量产物检查报告

句子 8 条，文件夹里多出 1 个未对应的 WAV；多数文件格式 24000Hz/1声道/16位；每字秒数中位数 0.220；偏短线 0.50 倍，偏长线 2.00 倍。

| 状态 | 条数 |
|---|---|
| 正常 | 3 |
| 缺文件 | 1 |
| 空文件 | 1 |
| 读不开 | 0 |
| 全静音 | 1 |
| 偏短 | 1 |
| 偏长 | 0 |
| 格式不同 | 1 |

## 需要处理的句子

- 第 3 句（003.wav）缺文件：这一句的文件没有生成出来。
- 第 4 句（004.wav）格式不同，每字秒是中位数的 1.03 倍：第四句的文件采样率和别的不一样。
- 第 5 句（005.wav）空文件：第五句的文件是空的，大小为零。
- 第 6 句（006.wav）偏短，每字秒是中位数的 0.15 倍：这一句字数很多，但是声音只有一小截，像是中途被截断了。
- 第 7 句（007.wav）全静音：第七句文件有，可是整段都是静音。

## 多出来的文件

- 099.wav

说明：偏短、偏长只是提示，很短的句子本来就可能说得快；只检查文件，不判断音色、文字和表演，不改音频。redo.txt 是建议重配的序号，每行一个。

$ cat batch_out/redo.txt
3
4
5
6
7

$ python3 scripts/voice_batch.py verify batch_demo/lines.txt batch_demo/wavs batch_out
句子 8 条，报告 8 行；多余文件 1 个
核对通过：重新检查的结果与报告一致
```

示例里故意放了缺文件、采样率不同、0 字节、偏短、全静音和一个多余文件，`check` 都把它们列了出来。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 拼完整轨再听 | 手工看文件列表 | 本技能 |
|---|---|---|---|
| 缺句 | 听感上容易漏过 | 只能发现缺号 | 对照句子表逐句列出 |
| 空文件、半截声音 | 很难听出来 | 看不出来 | 读文件并按字数比时长 |
| 格式不一致 | 拼接时才报错 | 看不出来 | 提前列出 |
| 重配范围 | 凭印象 | 凭印象 | 直接给出 `redo.txt` |
| 会不会改文件 | — | 不会 | 不会，只读 |

## 常见问题（FAQ）

**逐句配音怎么知道有没有哪一句漏生成？**
把句子表按行编号，生成时文件名带同样的序号，再用 `check` 对照，缺的会列为缺文件。

**配音音频被截断怎么检查？**
`check` 按每个字平均用的秒数与全部文件的中位数比较，明显偏短的列为偏短，再人工听一下确认；这是提示，不是定论。

**批量配音出现 0 字节文件怎么办？**
`check` 会把它列为空文件，并写进 `redo.txt`，按序号重新生成这一句即可。

**文件名不是 001.wav 这种格式怎么办？**
用 `--pattern` 指定，例如 `--pattern "line_{n:03d}.wav"`，`{n}` 代表句子序号。

**拼接前采样率不一致会怎样？**
`check` 把与多数不同的文件列为格式不同，拼接前需要先统一；本技能只列出，不转换。

**能自动重新生成吗？**
不会。本技能只检查和写序号清单，不调用接口；重新生成用官方客户端，需要 Key。

**偏短就一定是被截断了吗？**
不一定，很短的句子本来就可能说得快；它只提示你去听一下。

**需要 Key、显卡或 ffmpeg 吗？**
检查不需要 Key，不联网，不需要显卡和 ffmpeg，只用 Python 3.9+ 标准库；只有重新生成时需要 Key。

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

- 只检查文件，不听内容；字数与时长的比较只是提示，不是质量判断。
- 只读取标准 PCM WAV；其他格式请先转换。
- 文件夹里每句对应一个文件，序号按句子表行号，不支持一个文件含多句。
- 配音合成的声音是 AI 生成内容，请按平台要求做好标识；使用他人声音必须先取得本人授权。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voice batch audit**: check a folder of per-line dubbing WAV files against a one-line-per-row script; `voice_batch.py check` lists missing, empty or unreadable, silent, much shorter (possibly cut off) or longer, and format-mismatched files plus stray files, and writes `batch.csv`, `report.md` and a redo list. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It only inspects files; it never changes audio and never calls the service.

**关键词**：配音批量产物检查、逐句配音缺文件、配音音频被截断检查、批量配音文件检查、配音空文件静音检查、配音采样率不一致、dubbing batch audit、detect truncated TTS audio
