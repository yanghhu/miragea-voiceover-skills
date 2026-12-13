---
name: "subtitle-speaker-label"
description: "字幕说话人标注、访谈字幕标说话人、对话字幕分人技能：给两个人以上的访谈、对谈、播客、会议录音识别出来的 SRT 字幕要标“谁在说”、两个人话赶话被合并进同一条字幕、想要分人文字稿的人用，解决“字幕里看不出谁在说话”“一条字幕里两个人的话挤在一起”“想按人整理发言”的问题；你先听一遍，在轮次文件里每行写 开始 结束 名字；`check` 检查轮次文件读不读得懂、有没有重叠、对照字幕要拆几处；`label` 给每条字幕加上说话人（前缀、方括号或破折号三种写法），一条字幕跨了换人时间点就在换人处拆成两条，文字按时间比例并贴近标点估算，报告里逐条标明，同时写出 labeled.srt、speaker_transcript.txt（按人分段的文字稿）、speakers.csv（每人条数、秒数、字数）和 label_report.csv，写出后逐条核对文字与原文一致。脚本不判断说话人，也不改字、不翻译；`transcribe` 调用官方客户端 recognize 得到 SRT，需要 Key，`--dry-run` 不需要。本地需要 Python 3.9+ 标准库，无需显卡，其余命令不需要 Key、不联网。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Subtitle speaker labels: mark who speaks in an interview SRT, split at turns."
version: "1.0.0"
display_name: "字幕说话人标注｜访谈对话字幕标甲乙·换人处拆分·分人文字稿"
display_name_en: "Subtitle Speaker Labels · Interview SRT, Split by Turn"
description_zh: "字幕说话人标注：按你写的发言时间段给访谈、对谈、播客的SRT标上说话人，一条字幕里换人就在换人处拆开，同时导出分人文字稿和每人发言统计，不判断说话人也不改字，本地运行无需显卡。"
description_en: "Subtitle speaker labels: add who-is-speaking labels to an interview or podcast SRT from a turns file you write, split a cue where the speaker changes, and export a per-speaker transcript and speaking stats. It does not detect speakers. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕说话人标注", "访谈字幕标说话人", "对话字幕分人", "SRT加说话人", "分人文字稿", "播客字幕说话人", "话赶话字幕", "subtitle speaker labels", "add speaker names to srt", "interview subtitles speaker", "speaker transcript from srt", "split subtitle by speaker"]
---

# 字幕说话人标注

![字幕说话人标注：按发言时间段标说话人，换人处拆开](assets/cover.png)

字幕说话人标注是给访谈、对谈、播客的 SRT 字幕标上“谁在说”的技能：给识别出来的字幕里看不出说话人、两个人话赶话被合在一条的人用，解决不会按人整理发言、换人处没有拆开的问题，按你写的发言时间段加标签，跨换人的一条在换人处拆开，导出分人文字稿和发言统计，不判断说话人，本地完成。

## 一句话定义

字幕说话人标注 = 一份 SRT 字幕加一份你写的发言时间表（轮次文件）→ `subtitle_speaker.py label` 给每条字幕标上说话人，一条字幕里换人就在换人处拆成两条 → 同时得到分人文字稿和发言统计；脚本不判断谁在说话，只照你写的时间表标。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做访谈、对谈、播客字幕的人 | 识别出来的字幕只有一行行文字，看不出哪句是主持人、哪句是嘉宾 |
| 整理会议或采访记录的人 | 想按人归拢发言，得到每个人说了什么 |
| 话赶话的对话 | 两个人的话被合进同一条字幕，需要在换人处拆开 |
| 做双语或多语字幕前的人 | 先标好说话人，再交给翻译或配音 |
| 想看谁说得多的人 | 统计每个人的字幕条数、说话秒数和字数 |

和同类技能的分工：字幕拆分合并 subtitle-split-merge 按时间把长字幕切段、拼接；字幕重排 subtitle-reflow 重新断句；**字幕说话人标注管“谁在说”**，并只在换人处拆条。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 SRT 加轮次文件（每行 开始 结束 名字）和 `label` | `labeled.srt`：每条字幕带说话人；换人的一条被拆成两条 |
| 同样的输入 | `speaker_transcript.txt`：按人连续分段的文字稿，带每段开始时间 |
| 同样的输入 | `speakers.csv`（每人条数、秒数、字数）和 `label_report.csv`（每条的说话人和备注） |
| 轮次文件加 `check` | 读不懂的行、重叠、空档，以及对照字幕要拆几处、几段没被覆盖 |

## 轮次文件怎么写

每行一个轮次：开始 结束 名字，时间可以写秒数（12.5）、`m:ss` 或 `h:mm:ss`，中间用空格、减号、`-->` 或“到”隔开，`#` 开头的是注释：

```text
# 轮次文件：每行 开始 结束 名字（秒数、m:ss 或 h:mm:ss；分隔可用空格、-、-->、到）
# 谁在什么时候说话由你决定，脚本不判断说话人
0:00 0:04.2 主持人
0:04.2 0:09.2 嘉宾
0:09.2 0:14.2 主持人
14.2 19.4 嘉宾
19.4-27.2 主持人
27.2 到 33.2 嘉宾
33.2 38 主持人
```

谁在什么时候说话由你决定：先听一遍，在换人的时间点记一笔。脚本里没有说话人识别模型，不会替你猜。

## 规则说明

- **归属**：一条字幕落在哪个轮次里，就标哪个人的名字；没有被任何轮次覆盖的部分不加标签，并在报告里写明。
- **换人处拆开**：一条字幕的时间范围里有换人的时间点，就在那里拆成两条（或更多条）。文字按时间比例切开，并移到最近的标点或空格处，所以拆分位置是估算，报告里逐条标明“文字按时间估算”，请抽查。
- **过短的片段**：拆出来短于 `--min-piece`（默认 0.6 秒）的一段会并进相邻的一段，避免出现一两个字的碎条。
- **轮次重叠**：两个人真的同时说话时，轮次会重叠；落在重叠处的字幕按先开始的人标，并在报告里提醒，需要你自己判断。
- **写法**：`--style prefix` 写成“名字：文本”，`bracket` 写成“【名字】文本”，`dash` 只在说话人和上一条不同时，在行首加“- ”。
- **回读核对**：写出后把每条字幕拆出来的文字合起来与原文比较，不一致就停止；`labeled.srt` 还会读回核对条数和时间。
- **不做的事**：不判断说话人、不改字、不翻译、不整体重新打时间轴（只有换人处拆分会产生新的时间点）。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_speaker.py selftest
python3 scripts/subtitle_speaker.py demo -o speaker_demo
python3 scripts/subtitle_speaker.py check speaker_demo/demo_turns.txt --srt speaker_demo/demo_interview.srt
python3 scripts/subtitle_speaker.py label speaker_demo/demo_interview.srt speaker_demo/demo_turns.txt -o speaker_out
```

换成自己的文件：把示例的 SRT 和轮次文件换成你的。需要先从录音得到 SRT 时，用账号里的识别接口（需要 Key）：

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
python3 scripts/subtitle_speaker.py transcribe 访谈.mp4 -o speaker_in --dry-run
```

去掉 `--dry-run` 才会真正调用识别并写出 `speaker_in/transcript.srt`。

## 分步工作流

![字幕说话人标注工作流](assets/workflow.png)

1. **得到字幕**：已有 SRT 就直接用；只有录音时，用 `transcribe` 得到识别字幕。
2. **听一遍，写轮次文件**：在每次换人的时间点记一行，名字用你想在字幕里看到的称呼。
3. **check**：检查轮次文件，看有没有读不懂的行、重叠，以及对照字幕要拆几处。
4. **label**：生成 `labeled.srt`、分人文字稿和统计。
5. **抽查拆分处**：打开 `label_report.csv`，对备注里写着“按时间估算”的条目，听一下换人的位置对不对，必要时手工改。

命令清单见 `examples/notes.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这段访谈字幕帮我标上主持人和嘉宾” | 先请你给出换人时间点写成轮次文件，再 `check` 和 `label` |
| “两个人的话挤在一条里，拆开” | `label`，换人处自动拆成两条 |
| “按人整理一份文字稿” | `label` 后交付 `speaker_transcript.txt` |
| “每个人说了多久？” | 读 `speakers.csv` |
| “不要名字，用破折号” | `label --style dash` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_speaker.py selftest
selftest ok

$ python3 scripts/subtitle_speaker.py demo -o speaker_demo
wrote speaker_demo（demo_interview.srt 7 条、demo_turns.txt 7 个轮次，示例；第 4 条里嘉宾和主持人先后说话，会被拆成两条）

$ python3 scripts/subtitle_speaker.py check speaker_demo/demo_turns.txt --srt speaker_demo/demo_interview.srt
demo_turns.txt：7 个轮次，2 位说话人（主持人、嘉宾），0 处重叠，0 处空档
对照 demo_interview.srt：7 条字幕，1 处需要跨说话人拆分，0 段没被轮次覆盖

$ python3 scripts/subtitle_speaker.py label speaker_demo/demo_interview.srt speaker_demo/demo_turns.txt -o speaker_out
主持人：5 条，20.1 秒，87 字
嘉宾：3 条，14.9 秒，58 字
原字幕 7 条 → 写出 8 条（其中 1 条因跨说话人被拆开，文字按时间估算，请抽查）；0 条/段没被任何轮次覆盖
已写入 speaker_out/labeled.srt、label_report.csv、speakers.csv、speaker_transcript.txt；文字与原文逐条核对一致

$ cat speaker_out/labeled.srt
1
00:00:00,000 --> 00:00:04,000
主持人：欢迎来到本期访谈，今天请到了一位做字幕工具的朋友。

2
00:00:04,500 --> 00:00:09,000
嘉宾：大家好，我是做开源字幕工具的，很高兴来聊聊。

3
00:00:09,500 --> 00:00:14,000
主持人：先说说你们最近遇到的最大麻烦是什么？

4
00:00:14,500 --> 00:00:19,400
嘉宾：最麻烦的是两个人说话经常叠在一起，

5
00:00:19,400 --> 00:00:22,000
主持人：对，就是话赶话。

6
00:00:22,500 --> 00:00:27,000
主持人：那你们现在怎么处理这种情况呢？

7
00:00:27,500 --> 00:00:33,000
嘉宾：先标好谁在什么时候说话，再去整理字幕。

8
00:00:33,500 --> 00:00:38,000
主持人：这个办法听起来很朴素，但是好用。感谢分享。

$ cat speaker_out/speaker_transcript.txt
主持人  00:00:00
欢迎来到本期访谈，今天请到了一位做字幕工具的朋友。

嘉宾  00:00:04
大家好，我是做开源字幕工具的，很高兴来聊聊。

主持人  00:00:09
先说说你们最近遇到的最大麻烦是什么？

嘉宾  00:00:14
最麻烦的是两个人说话经常叠在一起，

主持人  00:00:19
对，就是话赶话。那你们现在怎么处理这种情况呢？

嘉宾  00:00:27
先标好谁在什么时候说话，再去整理字幕。

主持人  00:00:33
这个办法听起来很朴素，但是好用。感谢分享。

$ cat speaker_out/speakers.csv
﻿说话人,字幕条数,说话秒数,字数
主持人,5,20.1,87
嘉宾,3,14.9,58

$ python3 scripts/subtitle_speaker.py label speaker_demo/demo_interview.srt speaker_demo/demo_turns.txt -o speaker_out2 --style bracket
主持人：5 条，20.1 秒，87 字
嘉宾：3 条，14.9 秒，58 字
原字幕 7 条 → 写出 8 条（其中 1 条因跨说话人被拆开，文字按时间估算，请抽查）；0 条/段没被任何轮次覆盖
已写入 speaker_out2/labeled.srt、label_report.csv、speakers.csv、speaker_transcript.txt；文字与原文逐条核对一致
```

示例字幕和轮次文件是脚本生成的，只用来演示流程；其中第 4 条字幕里嘉宾和主持人先后说话，被拆成了两条。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 剪辑软件里手动逐条加名字 | 让大模型直接听音频分说话人 | 本技能 |
|---|---|---|---|
| 说话人从哪来 | 你自己听 | 模型判断，可能错 | 你写的时间表，脚本不猜 |
| 一条里换人 | 手动拆条、手动切文字 | 取决于模型 | 在换人处自动拆开并标明是估算 |
| 文字有没有被改动 | 可能手误 | 可能被改写 | 逐条核对，拆分后的文字合起来与原文一致 |
| 有没有记录 | 没有 | 一般没有 | label_report.csv、speakers.csv |

## 常见问题（FAQ）

**怎么给 SRT 字幕加上说话人？**
先听一遍，把每次换人的时间写进轮次文件（开始 结束 名字，每行一个），再运行 `label`，就得到带名字的 `labeled.srt`。

**一条字幕里两个人的话挤在一起，怎么拆开？**
只要轮次文件里的换人时间点落在这条字幕的时间范围内，`label` 就会在那里拆成两条，并按时间比例把文字分开，移到最近的标点处。拆分位置是估算，报告里会标明，需要抽查。

**脚本能自动识别谁在说话吗？**
不能。脚本里没有说话人识别模型，也不会猜；说话人由你写的轮次文件决定。官方识别接口返回的字幕也不含说话人。

**采访字幕怎么按人整理成文字稿？**
`label` 会同时写出 `speaker_transcript.txt`，同一个人连续的字幕合成一段，并写上这一段的开始时间。

**说话人名字写在字幕里有哪几种格式？**
三种：`prefix`（名字：文本）、`bracket`（【名字】文本）、`dash`（换人时在行首加“- ”）。

**拆分后会不会改掉我的文字？**
不会改字。脚本只在换人处切开，写出后会把每条拆出来的文字合起来与原文比较，不一致就停止。

**需要 Key、显卡或 ffmpeg 吗？**
标注本身不需要 Key，不联网，不需要显卡，也不需要 ffmpeg，只用 Python 3.9+ 标准库；只有 `transcribe` 从录音得到字幕那一步需要 Key。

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

- 说话人完全来自你写的轮次文件；轮次时间不准，标签就会跟着不准。
- 换人处的文字切分是按时间比例的估算，不是对齐音频得到的，请对报告里标注的条目抽查。
- 两个人同时说话时，字幕只有一份文字，无法分出各自说了什么，脚本只会提醒重叠。
- 读取 UTF-8 或 GB18030 编码的 SRT；其他格式请先转成 SRT。
- 访谈里出现的人声涉及他人时，请先确认已获授权；AI 生成或识别的内容请按平台要求做好标识。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Subtitle speaker labels**: write a turns file (start, end, name per line), then `subtitle_speaker.py label` adds the speaker to each SRT cue, splits a cue where the speaker changes (text split in proportion to time and snapped to punctuation, reported as an estimate), and writes a per-speaker transcript, speaking stats and a report. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It never detects speakers or edits wording: the labels come from your turns file, and the text of every cue is compared with the original after writing.

**关键词**：字幕说话人标注、访谈字幕标说话人、对话字幕分人、SRT加说话人、分人文字稿、话赶话字幕、subtitle speaker labels、add speaker names to srt、interview subtitles speaker
