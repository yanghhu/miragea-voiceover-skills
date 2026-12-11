---
name: "long-audio-transcribe"
description: "长音频转写、长录音转文字技能：给手里有一小时以上的会议录音、讲座、访谈、播客或课程录音，不想一次整个交出去、又怕中途失败要重来的人用，解决“录音太长转不了”“切成几段手工对时间轴很麻烦”“中途断了要从头来”的问题；`plan` 在录音的停顿处找切点，把长录音切成每段不超过设定秒数的小段，找不到停顿时才硬切并标出；`split` 写出各段 WAV；`transcribe` 逐段调用官方客户端的识别能力，已完成的段会跳过，可断点续传；`merge` 按每段的开始时间平移字幕，合并成一份 merged.srt 和 merged.txt，并在报告里列出缺文件、空结果和硬切的位置。它不提升识别质量、不区分说话人、不翻译；每段的长度和文件大小限制以 `capabilities` 返回为准。本地只用 Python 3.9+ 标准库（非 WAV 文件需要本机已装 ffmpeg），无需显卡，可用示例音频离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Long audio transcription: split at pauses, recognise each piece, merge one SRT and transcript."
version: "1.0.0"
display_name: "长音频转写｜长录音按停顿分段识别·合并成一份SRT"
display_name_en: "Long Audio Transcribe · Split at Pauses, Merge One SRT"
description_zh: "长音频转写：把几十分钟到数小时的长录音按停顿切成小段，逐段调用识别再合成一份带时间轴的SRT字幕和文字稿，可断点续传并列出空白与硬切片段，本地无需显卡，可用示例音频离线试跑。"
description_en: "Long audio transcription: split a long recording at pauses, recognise each piece, and merge one timed SRT and text transcript. Resumable, with a report of empty pieces and hard cuts. Offline demo, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["长音频转写", "长录音转文字", "一小时录音转文字", "音频分段识别", "录音太长怎么转文字", "长音频切分合并字幕", "会议录音分段转写", "讲座录音转文字", "long audio transcription", "transcribe long recording", "split audio at silence", "merge SRT from chunks", "resume transcription"]
---

# 长音频转写

![长音频转写：长录音在停顿处切段，识别后合成一份字幕](assets/cover.png)

长音频转写是长录音转文字的分段技能：给手里有会议、讲座、访谈、播客等一小时以上录音的人用，解决录音太长不好一次交出、手工切段再对时间轴很麻烦、中途失败要从头来的问题，在停顿处切段、逐段识别、再合成一份带时间轴的 SRT 和文字稿，可断点续传。

## 一句话定义

长音频转写 = 一份长录音 → `long_audio.py plan` 在停顿处找切点 → `split` 切成小段 → `transcribe` 逐段识别（可断点续传）→ `merge` 按每段起点平移并合并 → `merged.srt` 字幕和 `merged.txt` 文字稿，外加一份写明空白片段和硬切位置的报告。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 会议和访谈整理者 | 一两个小时的录音要出文字稿，不想一次整个交出去 |
| 讲座和课程录音 | 长课录音转成带时间轴的字幕，方便回看定位 |
| 播客作者 | 整期节目转成文字，做节目文稿和章节整理的原料 |
| 做过“转到一半失败”的人 | 逐段识别，已完成的段会保留，重新运行同一命令只补没做完的段 |
| 手工切过音频的人 | 自动在停顿处切，不再手工记每段的起点、再去对字幕时间 |

和同类技能的分工：字幕生成技能面向一次完整的识别；会议纪要技能在文字稿之后整理要点；视频章节技能在字幕之后找章节；**长音频转写专管“录音太长”这一步：切、识别、合，并说明哪里可能有问题**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 WAV 录音，或 ffmpeg 能读的其他音视频文件 | `plan.json`、`plan.md`：每段的开始、结束、时长和切法 |
| 切分计划 | `chunk_001.wav` 等：16 kHz 单声道的各段音频 |
| 各段音频 | `chunk_001.srt` 等：每段的识别字幕，时间从该段 0 秒起算 |
| 各段字幕 | `merged.srt`、`merged.txt`：按整份录音的时间轴合并 |
| 同一批数据 | `merge_report.md`：缺文件、空结果、硬切、重叠的统计 |

## 切分与合并的规则

- **找停顿**：把录音按 50 毫秒一窗量音量，连续低于 `--silence-db`（默认 -40 dBFS）且不短于 `--min-silence`（默认 0.4 秒）的区间算一处停顿。阈值是经验值，底噪大的录音请调高。
- **选切点**：每段长度落在 `--min-sec`（默认 10 秒）到 `--max-sec`（默认 30 秒）之间，在这个范围里挑最长的停顿，从中间切开。范围里一处停顿都没有时才在 `--max-sec` 处硬切，并在计划里标出。
- **段长怎么定**：每段的时长、文件大小限制以官方客户端 `capabilities` 返回为准，先看限制再决定 `--max-sec`；整段连续说话没有停顿的录音，会出现硬切。
- **合并**：每段字幕的时间加上该段的开始时间，按时间排序后重新编号，同时输出纯文字稿。
- 以上都是按音量的规则化处理，不理解内容，也不会修补被硬切断开的词。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/long_audio.py selftest
python3 scripts/long_audio.py demo -o demo_in
python3 scripts/long_audio.py plan demo_in/long_demo.wav -o plan_out
python3 scripts/long_audio.py split demo_in/long_demo.wav --plan plan_out/plan.json -o chunks
python3 scripts/long_audio.py transcribe --plan plan_out/plan.json --chunks chunks -o srt_parts --dry-run
python3 scripts/long_audio.py merge --plan plan_out/plan.json --parts srt_parts -o merged
```

换成自己的录音：`plan 我的长录音.wav`，`split` 之后去掉 `--dry-run` 运行 `transcribe`。`plan`、`split`、`merge` 只处理本地文件，不联网；只有 `transcribe` 调用识别接口，需要 Key。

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
```

## 分步工作流

![长音频转写工作流](assets/workflow.png)

1. **看限制**：运行 `capabilities`，了解识别接口的文件大小和时长限制，据此定 `--max-sec`。
2. **plan**：在停顿处切点，打开 `plan.md` 看每段多长、有没有硬切。
3. **split**：写出各段 WAV。
4. **transcribe**：逐段识别；中途失败时已完成的段保留，重新运行同一命令继续。
5. **merge**：合成 `merged.srt` 和 `merged.txt`，读 `merge_report.md`。
6. **抽查**：重点听报告里列出的空结果片段和硬切位置前后，必要时改参数重新 plan 那一段。

示例命令清单见 `examples/notes.txt`：

```text
# 长音频转写之后：常见的下一步命令示例
# 1) 合并后的字幕想改成整句稿再配音：用同系列的字幕转配音稿技能
#    python3 scripts/dub_script.py build merged/merged.srt -o script_out
# 2) 只想看文字：merged/merged.txt 每条字幕一行
# 3) 某一段识别为空：用 plan.md 里的时间范围听一下，必要时改小 --max-sec 重新 plan 再转写那一段
# 4) 命令行里查服务端的限制：
python3 scripts/miragea_audio.py capabilities
```

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这个两小时的录音转成文字” | `plan`、`split`、`transcribe`、`merge`，交付 `merged.srt` 和 `merged.txt` |
| “先看看会切成几段” | 只运行 `plan`，读 `plan.md` |
| “转到一半断了” | 重新运行同一条 `transcribe`，已有字幕的段自动跳过 |
| “有一段是空的” | 读报告，告诉你空的是第几段、对应的时间范围 |
| “每段短一点” | 调小 `--max-sec` 重新 `plan` |

## dry-run 实际输出

```text
$ python3 scripts/long_audio.py selftest
selftest ok

$ python3 scripts/long_audio.py demo -o demo_in
wrote demo_in/long_demo.wav（81.5 秒，音调加停顿的合成示例，不含人声）

$ python3 scripts/long_audio.py plan demo_in/long_demo.wav -o plan_out
总长 81.5 秒，找到 7 处停顿，切成 4 段，硬切 0 处
  第 1 段 00:00:00.000 - 00:00:22.100（22.1 秒）
  第 2 段 00:00:22.100 - 00:00:42.000（19.9 秒）
  第 3 段 00:00:42.000 - 00:00:52.750（10.8 秒）
  第 4 段 00:00:52.750 - 00:01:21.500（28.8 秒）
已写入 plan_out/plan.json、plan.md

$ python3 scripts/long_audio.py split demo_in/long_demo.wav --plan plan_out/plan.json -o chunks
已写出 4 个片段到 chunks/（16 kHz 单声道 WAV）

$ python3 scripts/long_audio.py transcribe --plan plan_out/plan.json --chunks chunks -o srt_parts --dry-run
本次处理 4 段，字幕文件在 srt_parts/  [dry-run：示例字幕，未调用接口]

$ python3 scripts/long_audio.py merge --plan plan_out/plan.json --parts srt_parts -o merged
合并 4 段 → 4 条字幕；缺文件 0 段，空结果 0 段，硬切 0 处
已写入 merged/merged.srt、merged.txt、merge_report.md

$ cat merged/merged.srt
1
00:00:00,500 --> 00:00:09,340
各位听众好，今天我们分段整理一段很长的录音。

2
00:00:22,600 --> 00:00:30,560
第一步先找到停顿，在停顿的地方切开。

3
00:00:42,500 --> 00:00:46,800
第二步把每一段交给识别，再合成一份时间轴。

4
00:00:53,250 --> 00:01:04,750
这样即使录音很长，也不用一次交出整个文件。

$ cat merged/merge_report.md
# 合并报告

- 片段 4 段，字幕 4 条，总长 81.5 秒
- 缺少字幕文件的片段：没有
- 识别结果为空的片段：没有
- 硬切的片段（切点后一段开头可能缺字）：没有
- 时间轴重叠的相邻字幕：0 处
```

示例音频是脚本合成的音调加停顿，不含人声；示例字幕是脚本内置的演示文字，不是真实识别结果。换成自己的录音后以你的文件为准。

## 和常见做法的区别

| 对比项 | 整个文件一次交出 | 手工用剪辑软件切段 | 本技能 |
|---|---|---|---|
| 超长录音 | 可能超出限制，失败要从头来 | 可以，但耗时 | 自动切段，失败后续传 |
| 切点位置 | 无 | 靠耳朵找 | 按停顿自动选，找不到才硬切并标出 |
| 时间轴 | 一份 | 每段要手工加起点 | 自动平移合并成一份 |
| 哪里可能有问题 | 看不出 | 看不出 | 报告列出空白片段、硬切和重叠 |

## 常见问题（FAQ）

**录音太长转不了怎么办？**
先用 `capabilities` 查识别接口的文件大小和时长限制，再用 `plan --max-sec` 把录音切成不超限的小段，逐段转写后用 `merge` 合并。

**一小时的录音怎么转成文字？**
`plan` 一小时录音，`split` 切段，`transcribe` 逐段识别，`merge` 得到带时间轴的 `merged.srt` 和纯文字的 `merged.txt`。

**转到一半失败了要重来吗？**
不用。已经生成字幕的段会被跳过，重新运行同一条 `transcribe` 命令，只补没做完的段。

**切在话中间会不会丢字？**
优先在停顿处切，所以大多数切点不在句子中间。没有停顿时才硬切，硬切的位置会在 `plan.md` 和报告里标出，请抽查那里前后的文字。

**可以转 mp3、m4a 或视频文件吗？**
可以，前提是本机装了 ffmpeg，脚本会先转成 16 kHz 单声道 WAV。没有 ffmpeg 时请先自己转成 WAV。

**能区分谁在说话吗？**
不能。本技能只切分、识别和合并，不做说话人区分，也不翻译。需要分说话人时请在合并后的文字稿上人工标注。

**需要 Key 吗？需要显卡吗？哪些 Agent 能用？**
`plan`、`split`、`merge` 不需要 Key，不联网；只有 `transcribe` 需要 Key，按账号规则计费。不需要显卡。Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等能运行 Python 的 Agent 都能用。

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

- 切点按音量选择，不理解内容；硬切可能把一个词切成两半，请抽查报告里标出的位置。
- 每段的长度和大小限制以 `capabilities` 为准；识别质量取决于录音清晰度，本技能不提升识别质量。
- 不区分说话人、不翻译、不修改识别出的文字。
- 识别按账号规则计费；`--dry-run` 只用于检查流程，输出的是演示文字。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Long audio transcription**: `long_audio.py plan` finds pauses and cuts a long recording into pieces, `split` writes them as 16 kHz mono WAV, `transcribe` recognises each piece through the official client (resumable), and `merge` shifts every piece by its start time into one `merged.srt` and `merged.txt`. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- The report lists empty pieces, hard cuts and overlaps. Cuts follow loudness only, so spot-check the marked places; it does not separate speakers or translate.

**关键词**：长音频转写、长录音转文字、一小时录音转文字、音频分段识别、录音太长怎么转文字、会议录音分段转写、long audio transcription、transcribe long recording、split audio at silence
