---
name: "voice-audition"
description: "配音音色试听对比、AI配音怎么选音色技能：给要为一个项目选定配音声音的人用，解决“账号里好几个角色，听来听去不知道选哪个”的问题；`plan` 把同一份试听稿和候选角色表变成任务单 jobs.csv、随机标签对照表 blind_key.csv、打分表 score_sheet.csv 和只写不运行的 generate_audition.sh；`check` 检查试听音频是否齐全、时长是否正常，并算出各角色之间的响度差，响度差大时提醒先统一音量再打分；`rank` 读取你填好的 1 到 5 分，按角色汇总平均分并揭晓排名；`verify` 核对计划自洽。脚本本身不调用接口，试听音频由你检查命令后用官方客户端生成，需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Audition several roles on the same script with blind scoring."
version: "1.0.0"
display_name: "配音音色试听对比｜同稿多角色盲听打分·任务单·响度检查·汇总排名"
display_name_en: "Voice Audition Kit"
description_zh: "配音音色试听对比：同一稿子在账号多个角色上批量试听，随机打乱标签盲听打分，自动生成任务单与生成命令、检查音频齐全和响度差、汇总平均分揭晓排名，帮你选定项目音色，本地运行无需显卡。"
description_en: "Voice audition kit: pick the voice for a project by trying the same lines on several roles of your account. It shuffles blind labels, writes the job list and generate commands (never run for you), checks that every file exists and how far apart the loudness is, then averages your 1 to 5 scores and reveals the ranking. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音音色试听对比", "AI配音怎么选音色", "配音声音选择", "多个音色试听", "盲听打分", "TTS音色对比", "compare TTS voices", "voice audition for voiceover", "blind listening test TTS", "choose a voice for AI voiceover"]
---

# 配音音色试听对比

![配音音色试听对比：同稿多角色盲听打分](assets/cover.png)

配音音色试听对比是选音色的技能：给要为视频、课程或有声内容定下配音声音的人用，解决同一个账号里有好几个角色、不知道哪个最适合项目的问题，用同一份试听稿让每个角色各念一遍，随机打乱标签做盲听打分，再检查音频是否齐全、响度是否公平，最后汇总平均分揭晓排名。

## 一句话定义

配音音色试听对比 = 一份试听稿 + 一张候选角色表 → `voice_audition.py plan` 写出任务单、随机标签对照表、打分表和生成命令 → 你检查后用官方客户端生成试听音频 → `check` 核对音频与响度 → 盲听打分 → `rank` 汇总平均分揭晓排名；脚本本身不调用接口。

## 为什么选音色要用同稿盲听

2026 年 12 月 16 日，聆芯智语发布 LingX-TTS 2.0，据报道，Artificial Analysis 的 Controlled Voice Arena 用同样的 8 组克隆音色让不同模型念同样的内容再做听感比较，目的就是排除音色偏好的干扰；同一天 ElevenLabs 发布 Voice Design v4，也用盲测对比（报道称 2,646 次对比）来说明效果；Gradium 的 Phonon 同样公布了盲听评分。共同点是：想公平地比较声音，就要同一段稿子、同样的条件、不告诉听的人谁是谁。你给自己的项目选声音，也一样：只听名字和印象很容易选错，先把稿子固定，再把标签打乱，再打分。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 口播、解说博主 | 账号里有几个克隆角色，想定下频道固定声线 |
| 做课程的讲师 | 比较哪个角色讲知识点更清晰、不累耳朵 |
| 做有声书、小说推文的作者 | 给旁白和主角各选一个合适的声音 |
| 短剧、广告团队 | 同一句台词多个角色试一遍，再让几个人一起盲听 |
| 要给客户出方案的人 | 把试听包和打分结果一起交给客户确认 |

和同类技能的分工：voice-cast-consistency 管多集配音里每个角色用的声音档案；voice-loudness-normalize 统一音量；voice-speed-check 测逐句语速；**配音音色试听对比只管“先选哪个声音”这一步**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 试听稿 `script.txt`（一行一句，建议 3 到 5 句）和角色表 `actors.csv`（名称或 actor_id） | `jobs.csv`、`blind_key.csv`、`score_sheet.csv`、`generate_audition.sh`、`report.md` |
| 计划目录和试听音频目录，运行 `check` | 终端报告和 `audio_check.csv`（时长、响度、缺失和损坏文件） |
| 填好分数的 `score_sheet.csv`，运行 `rank` | `ranking.csv`、`ranking.md`，按角色平均分排名 |

## 规则说明

1. 试听稿一行一句，空行和以 `#` 开头的注释行跳过；一轮最多 26 个角色，至少 2 个。
2. 标签 V01、V02……按随机种子打乱，同一个种子、同一批角色能复现；对照表在 `blind_key.csv`，听的时候不要打开。
3. 角色优先按 `actor_id` 生成，没有就按名称；名称要和账号里的角色完全一致。
4. `generate_audition.sh` 只写出来，不自动运行；可用 `--speed`（0.25 到 4）和 `--model`（expressive 或 standard）固定同一个条件。
5. 响度差超过 3 dB 时 `check` 会提醒：较响的声音往往更容易得高分，先统一音量再打分更公平。
6. 打分 1 到 5，空着的不算；`rank` 按每个角色所有句子、所有维度取平均。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_audition.py selftest
python3 scripts/voice_audition.py demo -o audition_demo
python3 scripts/voice_audition.py plan audition_demo/script.txt audition_demo/actors.csv -o audition_plan --seed 7
```

核对计划，并用占位音调试跑 `check` 和 `rank`（占位音是音调，不是语音，只用来演示流程）：

```bash
python3 scripts/voice_audition.py verify audition_plan
python3 scripts/voice_audition.py fake audition_plan
python3 scripts/voice_audition.py check audition_plan audition_plan/audition
python3 scripts/voice_audition.py rank audition_plan audition_plan/score_demo.csv
```

正式试听：先看账号里有哪些角色，没有就先创建（本人或已获授权的录音）：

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

把角色名写进 `actors.csv`，重新 `plan`，检查 `generate_audition.sh` 里的文本和角色没问题后自己运行，音频会生成到 `audition/` 目录：

```bash
python3 scripts/miragea_audio.py capabilities
python3 scripts/miragea_audio.py actors --limit 20
```

## 分步工作流

![配音音色试听对比工作流](assets/workflow.png)

1. **选稿**：挑 3 到 5 句最能代表项目的句子，包含一句长句、一句带情绪的、一句带数字或专有名词的。
2. **plan**：写出任务单、标签对照表、打分表和生成命令。
3. **生成**：检查命令后自己运行，试听音频放进同一个目录。
4. **check**：看音频齐不齐、响度差大不大，必要时先统一音量。
5. **盲听打分**：只看标签，在 `score_sheet.csv` 打分；有条件让两三个人各打一份。
6. **rank**：揭晓角色和排名；前两名分数很接近时，加几句再试一轮。

命令清单见 `examples/notes.txt`。

## 场景示例

**场景一：口播博主选频道声线。** 账号里有三个克隆角色，用 4 句稿子 `plan` 一次，得到 12 条音频任务；盲听后 `rank` 揭晓，发现自己原本偏爱的角色在“带情绪的那句”上得分最低，最后选了总平均分最高的那个。

**场景二：课程讲师和助教各选一个声音。** 用同一份讲稿片段给 5 个角色打分，打分表按“清晰度”和“适合本项目”两列取平均，讲师声音选清晰度最高的，助教声音选情绪贴合最高的。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我选个配音声音，账号里这几个角色对比一下” | 写 actors.csv，`plan`，给你看生成命令 |
| “生成命令没问题，开始试听” | 运行 generate_audition.sh，再 `check` |
| “我打完分了，谁第一” | `rank`，给出排名和各维度平均分 |
| “几个声音音量不一样，先拉平” | 先统一音量再重新打分 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_audition.py selftest
selftest ok

$ python3 scripts/voice_audition.py demo -o audition_demo
wrote audition_demo/script.txt（4 句）和 actors.csv（3 个角色名，请换成你账号里真实的角色）

$ python3 scripts/voice_audition.py plan audition_demo/script.txt audition_demo/actors.csv -o audition_plan --seed 7
wrote audition_plan/jobs.csv, blind_key.csv, score_sheet.csv, generate_audition.sh, report.md（4 句 x 3 个角色 = 12 条）

$ python3 scripts/voice_audition.py verify audition_plan
角色 3 个，音频 12 条，评分行 12 行，命令 12 条
verify ok：标签唯一，条数一致，文件名不重复，每条音频都有对应命令

$ head -n 6 audition_plan/generate_audition.sh
#!/bin/sh
# 试听生成命令：只写出来，不会自动运行；检查无误后自己执行。
# 需要环境变量 MIRAGEA_API_KEY；一次生成 12 条音频。
mkdir -p audition
python3 scripts/miragea_audio.py generate --text '大家好，欢迎收听今天的节目，我是你们的主播。' --actor-name '我的声音一号' --format wav --wait --output audition/V03_L02.wav
python3 scripts/miragea_audio.py generate --text '这款产品只需要三步就能上手，现在我来演示一遍。' --actor-name '我的声音一号' --format wav --wait --output audition/V03_L03.wav

$ head -n 6 audition_plan/blind_key.csv
﻿标签,角色名称,actor_id
V01,我的声音二号,
V02,我的声音三号,
V03,我的声音一号,

$ python3 scripts/voice_audition.py fake audition_plan
wrote audition_plan/audition/ (12 个音调占位文件，不是语音) 和 score_demo.csv（示例评分）

$ python3 scripts/voice_audition.py check audition_plan audition_plan/audition
已找到 12 / 12 条，缺失 0 条，读不开或过短 0 条
V01 平均响度 -29.1 dBFS
V02 平均响度 -24.0 dBFS
V03 平均响度 -20.8 dBFS
角色之间响度差 8.3 dB
提示：响度差超过 3 dB，较响的声音容易被打高分；试听前先统一音量再打分。
check ok：音频齐全，可以开始盲听打分

$ python3 scripts/voice_audition.py rank audition_plan audition_plan/score_demo.csv
第1名 我的声音一号（V03）总平均 4.62，评分 4 条
第2名 我的声音三号（V02）总平均 3.56，评分 4 条
第3名 我的声音二号（V01）总平均 2.44，评分 4 条
wrote audition_plan/ranking.csv, ranking.md
```

路径以你运行时的目录为准。示例稿、角色名和占位音都是虚构的。

## 和常见做法的区别

| 对比项 | 凭印象选 | 随手各配一句 | 本技能 |
|---|---|---|---|
| 试听稿 | 不固定 | 每个角色念的不一样 | 同一份稿子，每个角色都念一遍 |
| 打分方式 | 看名字和印象 | 边听边看名字 | 随机标签盲听，听完才揭晓 |
| 音量公平 | 不管 | 不管 | `check` 提醒响度差 |
| 留痕 | 无 | 无 | 任务单、对照表、打分表、排名都留文件 |

## 常见问题（FAQ）

**AI 配音怎么选音色？**
先固定一份 3 到 5 句的试听稿，让候选角色各念一遍，打乱标签盲听打分，再看平均分。本技能把这几步做成任务单和打分表。

**多个音色怎么公平地试听对比？**
同一份稿子、同样的语速和模式、统一音量、隐藏角色名。`plan` 固定前两项，`check` 提醒音量，标签随机负责隐藏名字。

**试听稿选几句合适？**
3 到 5 句，覆盖长句、带情绪的句子、含数字或专有名词的句子；句子太多会让打分疲劳。

**为什么要盲听？**
知道角色名字会影响判断；用 V01、V02 这样的随机标签，打完分再揭晓，结果更可靠。

**生成试听音频要花钱吗？**
`plan`、`check`、`rank` 都不调用接口；`generate_audition.sh` 里的命令会走官方客户端，是否计费以你账号的规则为准，所以脚本只写出来不自动运行。

**打分要打几个维度？**
默认四列：自然度、清晰度、情绪贴合、适合本项目，1 到 5 分，不确定就留空。

**分数很接近怎么办？**
再加几句不同类型的稿子重新试一轮，或者让另一个人单独打一份再合并。

**需要 Key、显卡吗？**
计划、检查和汇总不需要 Key，不联网，不需要显卡，只用 Python 3.9+ 标准库；生成试听音频才需要 Key。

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

- 脚本不调用接口、不听音频、不评判好坏；响度检查只测量，不修改音频。
- 排名只反映你这一轮、这几句的主观听感，换稿子或换听的人结果可能不同。
- 角色名称要和账号里完全一致；同名角色请改用 actor_id。
- 一轮最多 26 个角色，更多请分批试听。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-cast-consistency：多集配音里每个角色的声音档案核对
- voice-loudness-normalize：统一多段配音的音量
- voice-speed-check：逐句语速测量和建议 speed
- voice-batch-audit：逐句批量配音产物检查
- voice-script-split：把长稿拆成逐句稿

## English Summary

- **Voice audition kit**: `voice_audition.py plan SCRIPT ACTORS -o OUT` turns one test script and a list of roles into a job list, a shuffled blind-label key, a score sheet and a generate script (written, never run); `check` verifies files and the loudness gap between voices; `rank` averages your 1 to 5 scores and reveals the ranking. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- Plan, check and rank never call the service and need no key; you run the generate commands yourself after reading them.

**关键词**：配音音色试听对比、AI配音怎么选音色、配音声音选择、多个音色试听、盲听打分、TTS音色对比、compare TTS voices、voice audition for voiceover
