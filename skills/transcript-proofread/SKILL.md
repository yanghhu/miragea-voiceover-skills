---
name: "transcript-proofread"
description: "转写校对、字幕校对、热词表纠错技能：给要把录音转写稿或字幕定稿的人用，解决专有名词、产品名、英文大小写被识别写错、要逐句回听的问题；`transcribe` 调用 Miragea 开放 API 的语音识别，输出带时间轴的 transcript.srt 和 transcript.txt；`fix` 按你写的热词表（错写=正确写法）替换，输出 fixed.srt、fixed.txt 和逐处记录时间点与前后句子的 changes.md；`scan` 标出和词表相近但没替换的可疑词、连续重复的口误、汉字写的版本号；`timing` 检查字幕过长、过快、时间重叠；`listen` 用账号里你自己的角色把改动过的句子语音试听。不做说话人区分，不静默改写，所有改动都列在清单里。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Transcript proofreading with a glossary, subtitle check."
version: "1.0.0"
display_name: "转写校对｜热词表纠错·字幕校对·可疑词标出"
display_name_en: "Transcript Proofread · Glossary Fix · Subtitle Check"
description_zh: "转写校对：把录音识别出的字幕按你的热词表替换错写，标出相近的可疑词和重复口误，检查字幕过长过快与时间重叠，逐处记入改动清单，还能用账号角色语音试听改过的句子，本地无需显卡可离线试跑。"
description_en: "Proofread a speech-to-text transcript with your own glossary: replace known wrong spellings, flag look-alike terms and stutters, check subtitle length, speed and overlaps, log every change, and voice the changed lines with your own account role. No GPU, offline dry run."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["转写校对", "字幕校对", "热词表纠错", "转写稿校对", "语音转文字校对", "专有名词纠错", "字幕时间轴检查", "音频转文字", "AI配音", "transcript proofreading", "subtitle proofreading", "custom vocabulary", "glossary correction", "speech to text"]
---

# 转写校对

![转写校对：热词表纠错，逐处留痕，标出可疑词](assets/cover.png)

转写校对是把录音识别出的文字稿和字幕校到可以定稿的 Agent 技能：给做字幕、会议记录、访谈整理的人用，解决专有名词和英文大小写被识别写错、重复口误和字幕过长过快难发现的问题，按热词表替换并逐处记录，再标出可疑词、检查时间轴，本地无需显卡。

## 一句话定义

转写校对 = 录音 → `transcript_proofread.py transcribe` 识别成 `transcript.srt` → `transcript_proofread.py fix` 按热词表替换错写并写出 `changes.md` → `transcript_proofread.py scan` 标出可疑词 → `transcript_proofread.py timing` 查字幕时间轴 → `transcript_proofread.py listen` 把改动句子念出来试听。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 短视频、课程创作者 | 口播里的产品名、软件名、英文缩写总被识别错，出字幕前统一替换 |
| 会议记录、访谈整理的人 | 人名、公司名、项目代号在转写稿里写法不一，定稿前过一遍词表 |
| 字幕组、剪辑师 | 字幕太长、太快、时间重叠，导出前先查一遍 |
| 做课程、播客文字稿的人 | 把识别出的汉字版本号、英文大小写统一成规范写法 |
| 用 Agent 做内容整理的人 | 让 Agent 先转写和替换，再按 `changes.md` 逐处确认 |

本技能只处理你本人拥有或已获同意录制的本地录音和字幕文件，不接入在线会议软件，不做说话人区分。**脚本负责转写、按词表替换、标出可疑和检查时间轴；它不会替你猜词，没写进词表的错写，只会在 `scan` 里作为“可疑”提醒。** 和同系列技能的区别：字幕生成只负责出字幕；会议录音转纪要面向决议和待办；转写校对面向“已经有了转写稿，要把专有名词和字幕定稿”。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `transcribe 录音.m4a` | `transcript.srt`（带时间轴）、`transcript.txt` |
| `fix transcript.srt --glossary glossary.txt` | `fixed.srt`、`fixed.txt`、`changes.md`（每处替换的时间点、改前句、改后句） |
| `scan fixed.srt --glossary glossary.txt` | 屏幕逐条提示：接近词表但未替换的词（带相似度）、连续重复、汉字写的版本号 |
| `timing fixed.srt --max-chars 22 --max-cps 9` | 屏幕逐条提示：过长、过快、与下一条时间重叠 |
| `listen changes.md --voice 角色名` | `listen.wav`、`listen.txt`：只念改动过的句子，听听改后的词怎么读 |

## 热词表怎么写

`examples/glossary.txt`：

```text
# 词表示例：每行一个正确写法；“错写,错写=正确写法”用于自动替换
ChatGPT
几批提,吉普提=ChatGPT
Seed TTS 3.0
Seed TTS 三点零=Seed TTS 3.0
扣子
剪映
字幕识别
```

- 每行一个正确写法，供 `scan` 查找相近词，也用来统一英文词的大小写（chatgpt 会改成 ChatGPT）。
- `错写,错写=正确写法` 表示出现左边任何一种写法就替换成右边；多个错写用英文逗号隔开，较长的错写优先替换。
- 以 `#` 开头的行是注释。词表全是你自己写的，脚本不会联网查词，也不会自作主张加词。

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/transcript_proofread.py selftest
python3 scripts/transcript_proofread.py transcribe -o test/out --dry-run
python3 scripts/transcript_proofread.py fix test/out/transcript.srt --glossary examples/glossary.txt -o test/out
python3 scripts/transcript_proofread.py scan examples/sample_transcript.txt --glossary examples/glossary.txt
python3 scripts/transcript_proofread.py timing test/out/fixed.srt
python3 scripts/transcript_proofread.py listen test/out/changes.md -o test/listen --dry-run
```

正式转写和试听需要 Miragea 的 API Key（试听还需要账号里你自己的角色，https://miragea.ai）：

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

然后处理自己的录音：

```bash
python3 scripts/transcript_proofread.py transcribe 我的录音.m4a -o out
python3 scripts/transcript_proofread.py fix out/transcript.srt --glossary 我的词表.txt -o out
python3 scripts/transcript_proofread.py scan out/fixed.srt --glossary 我的词表.txt
python3 scripts/transcript_proofread.py listen out/changes.md -o out --voice 我的声音
```

录音支持的格式和大小以 `python3 scripts/miragea_audio.py capabilities` 实时返回为准。已经有字幕文件的话，可以跳过 `transcribe`，直接对 SRT 做 `fix`、`scan`、`timing`。

## 分步工作流

![转写校对工作流](assets/workflow.png)

1. **transcribe**：录音转成带时间轴的 SRT 和文字稿。
2. **准备词表**：把这期内容里的产品名、人名、英文缩写写进词表，常见的识别错写用 `=` 写上。
3. **fix**：替换并生成 `changes.md`，逐处对照录音确认，替换错了就改词表再重跑，原始 `transcript.srt` 不会被覆盖。
4. **scan**：看“可疑”提示，回到对应时间点复听，确认后把新的错写补进词表，再跑一次 `fix`。
5. **timing**：把过长的字幕拆开，把过快的字幕延长或精简，修正重叠。
6. **listen**（可选）：把改过的句子念出来，听听专有名词的读法是否自然，再交付。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这段录音转成字幕，产品名帮我统一” | `transcribe`，按你给的名词写词表，`fix` 后读取 `changes.md` 汇报 |
| “哪些地方可能还有错字” | `scan`，把可疑项连同时间点列给你 |
| “字幕太长了帮我检查” | `timing`，按提示拆分 |
| “改过的句子念给我听听” | `listen changes.md --voice 角色名` |
| “先别调用接口” | 加 `--dry-run` |

## dry-run 实际输出

```text
$ python3 scripts/transcript_proofread.py selftest
selftest ok

$ python3 scripts/transcript_proofread.py transcribe -o test/out --dry-run
wrote test/out/transcript.srt, transcript.txt (6 句)  [dry-run：示例录音，未调用接口]

$ python3 scripts/transcript_proofread.py fix test/out/transcript.srt --glossary examples/glossary.txt -o test/out
wrote test/out/fixed.srt, fixed.txt, changes.md（改动 3 处，涉及 3 句，共 6 句）

$ cat test/out/changes.md
# 转写校对改动清单

共改动 3 处，涉及 3 句。每一处都请对照录音确认。

## [00:00]
- 替换：chatgpt → ChatGPT（1 处）
- 改前：大家好，欢迎收看本期的 chatgpt 使用技巧。
- 改后：大家好，欢迎收看本期的 ChatGPT 使用技巧。

## [00:05]
- 替换：几批提 → ChatGPT（1 处）
- 改前：今天我们用几批提和扣子做一个自动剪辑的流程。
- 改后：今天我们用ChatGPT和扣子做一个自动剪辑的流程。

## [00:19]
- 替换：Seed TTS 三点零 → Seed TTS 3.0（1 处）
- 改前：最后检查一下专有名词，比如 Seed TTS 三点零 有没有写对。
- 改后：最后检查一下专有名词，比如 Seed TTS 3.0 有没有写对。

$ python3 scripts/transcript_proofread.py scan test/out/fixed.srt --glossary examples/glossary.txt
[00:10] 可疑：“字母识别” 接近词表里的“字幕识别”（相似度 0.75）  整句：先把素材放进剪映，再用字母识别生成文字稿。
[00:16] 可疑：“特别特别特别”连续重复3次，可能是口误或识别重复  整句：这一步大概需要三到五分钟，如果文件特别特别特别大的话还会更久一些。
可疑项扫描：共 2 处，请回到对应时间点复听

$ python3 scripts/transcript_proofread.py timing test/out/fixed.srt
[00:00] 太长：23 字，建议不超过 22 字，拆成两条  大家好，欢迎收看本期的 ChatGPT 使用技巧。
[00:05] 太长：26 字，建议不超过 22 字，拆成两条  今天我们用ChatGPT和扣子做一个自动剪辑的流程。
[00:16] 太长：33 字，建议不超过 22 字，拆成两条  这一步大概需要三到五分钟，如果文件特别特别特别大的话还会更久一些。
[00:16] 太快：每秒 16.5 字，建议不超过 9.0  这一步大概需要三到五分钟，如果文件特别特别特别大的话还会更久一些。
[00:19] 太长：29 字，建议不超过 22 字，拆成两条  最后检查一下专有名词，比如 Seed TTS 3.0 有没有写对。
时间轴检查：共 6 条字幕，5 处提醒

$ python3 scripts/transcript_proofread.py listen test/out/changes.md -o test/listen --dry-run
3 句 → test/listen/listen.wav（16.2 秒）+ listen.txt  [dry-run：占位音频，未调用接口]

$ cat test/listen/listen.txt
大家好，欢迎收看本期的 ChatGPT 使用技巧。
今天我们用ChatGPT和扣子做一个自动剪辑的流程。
最后检查一下专有名词，比如 Seed TTS 3.0 有没有写对。
```

## 和常见做法的区别

| 对比项 | 全文手动查找替换 | 只做转写的工具 | 本技能 |
|---|---|---|---|
| 替换依据 | 凭记忆 | 无 | 你写的词表，可反复复用 |
| 改动留痕 | 无 | 无 | `changes.md` 记时间点和前后句 |
| 找漏网错写 | 靠通读 | 无 | `scan` 标出相近词和重复口误 |
| 字幕时间轴 | 另查 | 视工具而定 | `timing` 查过长、过快、重叠 |
| 改后读法 | 靠想象 | 无 | `listen` 语音试听改动句 |

## 常见问题（FAQ）

**语音转文字后专有名词总写错，怎么批量改？**
把正确写法和常见错写写进热词表（`错写=正确写法`），用 `fix` 一次替换，所有改动都记在 `changes.md` 里，方便逐处确认。

**字幕校对怎么检查字幕太长或太快？**
用 `timing`，默认每条不超过 22 字、每秒不超过 9 字，可以用 `--max-chars` 和 `--max-cps` 改成你的平台要求。

**识别出来的英文大小写不对（chatgpt）怎么统一？**
把正确写法 ChatGPT 单独写一行进词表，`fix` 会把不同大小写的写法统一成它，数字和字母相连的词不会被误改。

**脚本会自动猜出该改成什么词吗？**
不会。`fix` 只替换你词表里写明的错写；没写明的，`scan` 只告诉你哪里“像”词表里的词，由你决定要不要改。

**已经有字幕文件，还需要先转写吗？**
不需要，已经有 SRT 就直接 `fix`、`scan`、`timing`，只有想从录音生成新的文字稿时才用 `transcribe`。

**能区分谁说了什么吗？**
不能，语音识别结果不区分说话人。

**可疑词扫描会漏吗？**
会。`scan` 靠字形相似度判断，同音不同字的错误未必能发现，所以重要内容请回到时间点复听。

**需要显卡吗？哪些 Agent 能用？**
不需要显卡，只跑 Python 标准库。Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等能运行 Python 的 Agent 都能用。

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

- 只处理本地录音和字幕文件：不接入在线会议、不抓取链接、不做说话人区分。
- `fix` 是纯文本替换，不判断语境：词表里的错写如果在别处是正确用词，也会被替换，请看 `changes.md` 确认。
- `scan` 按字形相似度提示，同音字错误可能漏掉；`timing` 只检查字数和时间，不判断断句是否自然。
- `--dry-run` 使用内置的示例录音，只用于检查流程和输出格式。
- 录音含他人声音和公司信息，请只在自己的电脑上处理，并取得相关人员同意；文件大小和格式以 `capabilities` 为准。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Transcript proofreading**: `transcript_proofread.py transcribe` runs the official `recognize` endpoint on a local recording and writes a timed `transcript.srt` plus `transcript.txt`.
- `fix` replaces wrong spellings from your own glossary (`wrong=right`) and fixes the letter case of English terms, writing `fixed.srt`, `fixed.txt` and a `changes.md` with every change; `scan` flags look-alike terms, stutters and spelled-out version numbers; `timing` checks length, speed and overlaps; `listen` voices the changed lines with your own account role.
- No speaker separation, no silent rewriting, local files only. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：转写校对、字幕校对、热词表纠错、转写稿校对、语音转文字校对、专有名词纠错、字幕时间轴检查、音频转文字、AI配音、transcript proofreading、subtitle proofreading、custom vocabulary
