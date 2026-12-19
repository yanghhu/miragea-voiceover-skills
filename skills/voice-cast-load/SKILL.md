---
name: "voice-cast-load"
description: "对白角色台词量统计、多人对白配音生成前的戏份检查技能：给做多人对白配音、AI播客、广播剧、短剧台词的人用，解决“台词本写完了，却不知道每个角色到底说了多少、谁戏份太重、谁只有一句、角色名和账号里的角色对不上”的问题；台词本每行写 `角色：台词`，`check` 按角色统计行数、字数、最长一行、占全部字数的比例和按每秒字数估算的时长，输出 report.md、roles.csv、lines.csv、flags.csv；提醒包括某个角色占比超过设定值、整本只有一句台词的角色、单行超过设定字数、角色名不在 ROLES.txt；`verify` 重新数一遍并与 roles.csv 对照。脚本只做文字处理，不听音频，不联网、不调用接口；之后逐行生成配音时才需要 Key 和账号里的角色。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Count lines and characters per role in a dialogue script before voiceover."
version: "1.0.0"
display_name: "对白角色台词量统计｜多人对白配音生成前看每个角色多少行多少字占比多少，戏份失衡提前发现"
display_name_en: "Dialogue Cast Load Counter"
description_zh: "对白角色台词量统计：给多人对白配音、AI播客和广播剧的台词本按角色数行数、字数、占比和估算时长，提醒某个角色戏份过重、只有一句台词、单行过长或角色名不在账号角色表，不联网不调用接口。"
description_en: "Dialogue cast load counter: count lines, characters, share and estimated time per role in a multi-speaker script, flag a role that carries too much, a role with one line, over-long lines and role names missing from your account roles. Offline text work only."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["对白角色台词量统计", "多人对白配音台词分配", "AI播客主持人嘉宾台词占比", "广播剧角色戏份统计", "配音角色名核对", "台词本字数统计", "短剧配音角色台词数量", "dialogue script role line count", "multi speaker voiceover script balance", "podcast host guest talk time ratio", "ai voice cast script check"]
---

# 对白角色台词量统计

![对白角色台词量统计：每个角色多少行多少字占比多少](assets/cover.png)

对白角色台词量统计是多人对白台词的文字处理技能：给做 AI 播客、广播剧、短剧配音和多角色视频配音的人用，解决台词本写完后不知道每个角色说了多少、某个角色戏份过重、有角色只有一句台词、角色名和账号里的角色对不上的问题，让你在逐句生成之前按角色数清行数、字数、占比和估算时长。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

对白角色台词量统计 = 台词本每行写 `角色：台词` → `voice_castload.py check` 按角色数行数、字数、占比和估算时长 → 看 `report.md` 里的提醒（戏份过重、只有一句、单行过长、角色名对不上） → `verify` 重新数一遍 → 再逐行生成配音；脚本本身不联网。

## 为什么要在生成前数一遍每个角色的台词量

2026 年 12 月 18 日语音之家介绍 AAAI 2027 论文 From Script to Drama 与评测基准 DRAMA-Eval 时提到，现有模型在长对话里仍难保持同一角色的音色一致；12 月 19 日 Gradium 发布的全双工文字转语音一次最多生成三个人的对话。多人对白越做越常见，但台词本本身的问题往往在生成前就能看出来：主持人说了大半，嘉宾只有一句；某个角色名多写了一个字，账号里找不到；有一行写了一大段，一次生成太长。逐句生成要按账号规则计费，先在文字阶段数清楚，比生成完再返工划算。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做 AI 播客的人 | 主持人与嘉宾的台词占比，想让嘉宾有足够的发言 |
| 做广播剧、有声剧的人 | 每个角色的戏份、估算每个角色要生成多久 |
| 做短剧配音的团队 | 角色名写法不统一，生成前先和账号角色表核对 |
| 视频多角色配音 | 旁白与搭档的字数分配，预估整段时长 |
| 做课程对话样例的人 | 老师和学生的发言比例是否合理 |

和同类技能的分工：voice-backchannel 处理“一个人连说太久”并插入附和；voice-turn-gap 量时间线上相邻两条的间隔；voice-emotion-arc 看情绪强度；voice-cast-consistency 核对角色声音档案；**对白角色台词量统计只数台词本里每个角色的量，并核对角色名**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 台词本：每行 `角色：台词`（全角或半角冒号） | `report.md`（汇总表和提醒）、`roles.csv`（每个角色一行）、`lines.csv`（每条台词的字数）、`flags.csv`（提醒清单） |
| 可选：`--max-share`、`--max-line`、`--cps`、`--roles ROLES.txt` | 提醒阈值和估算速度由你设定，ROLES.txt 每行一个账号角色名 |

## 规则说明

1. 字数不计空格和标点；行数按非空行计。
2. 占比 = 角色字数 ÷ 全部字数；超过 `--max-share`（默认 0.7）提醒“占比过高”。
3. 整本只有 1 行台词的角色会提醒，常见原因是角色名写错一个字。
4. 单行超过 `--max-line`（默认 120 字）提醒，建议拆开再生成。
5. 估算时长 = 字数 ÷ `--cps`（默认每秒 4.5 字）。这是计划用的数字，不代表任何声音的真实语速，请按自己生成过的样本调整。
6. 给了 `--roles` 时，不在名单里的角色名会提醒。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_castload.py selftest
python3 scripts/voice_castload.py demo -o cast_demo
python3 scripts/voice_castload.py check cast_demo/cast.txt -o cast_out --roles cast_demo/roles.txt
python3 scripts/voice_castload.py check cast_demo/balanced.txt -o cast_balanced
python3 scripts/voice_castload.py verify cast_demo/cast.txt -o cast_out
cat cast_out/report.md
```

示例台词是虚构的。正式使用：先看账号里有哪些角色，没有就先创建（本人或已获授权的录音）：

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

把账号里的角色名逐行写进 ROLES.txt，再统计自己的台词本：

```bash
python3 scripts/voice_castload.py check 我的对白.txt -o cast_out --roles ROLES.txt --max-share 0.6
```

确认没有问题后，再逐行生成配音（生成时按账号规则计费），并用 `miragea_audio.py` 现有的子命令查看任务。

## 分步工作流

![对白角色台词量统计工作流](assets/workflow.png)

1. **写台词本**：每行 `角色：台词`。
2. **准备 ROLES.txt**：把账号里已有的角色名每行一个写进去。
3. **check**：看 `report.md` 的汇总表和提醒。
4. **调整**：占比失衡就改稿或拆分，只有一句的角色确认名字，过长的行拆开。
5. **verify**：重新数一遍，确认统计和台词本一致。
6. **生成**：再逐行生成配音；之后可用其他技能检查接话间隔和情绪节奏。

命令清单见 `examples/notes.txt`，示例台词见 `examples/cast.txt`。

## 场景示例

**场景一：社区广播。** `cast.txt` 共 7 行、3 个角色，主持人 5 行占全部字数的 86%，嘉宾和群众各只有 1 行；`roles.txt` 里没有“群众”。`check` 给出 4 条提醒：占比过高、两个角色只有一句、“群众”不在账号角色表。你就能在生成前决定是削减主持人稿子、给嘉宾加台词，还是把“群众”改成“听众”。

**场景二：会议安排对话。** `balanced.txt` 三人各有 2 行左右，没有任何角色占比超过设定值，`check` 显示提醒 0 条，可以直接去生成配音。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “看看这份对白每个人说了多少” | 运行 `check`，把汇总表交给你 |
| “主持人是不是说太多了” | 看占比，必要时用 `--max-share` 调阈值再看提醒 |
| “角色名和我账号里的对得上吗” | 用你给的 ROLES.txt 运行 `check --roles` |
| “估一下每个角色要生成多久” | 看估算秒数，并按你的样本用 `--cps` 调整 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_castload.py selftest
已写出示例：/tmp/tmp9gtlb538/cast.txt（主持人戏份过重）、balanced.txt（三人均衡的对照）、roles.txt（账号角色表）
核对通过：7 行、170 字，与台词本一致
selftest ok

$ python3 scripts/voice_castload.py demo -o cast_demo
已写出示例：cast_demo/cast.txt（主持人戏份过重）、balanced.txt（三人均衡的对照）、roles.txt（账号角色表）

$ python3 scripts/voice_castload.py check cast_demo/cast.txt -o cast_out --roles cast_demo/roles.txt
共 7 行、3 个角色、170 字
  主持人：5 行 146 字（86%）约 32 秒
  嘉宾：1 行 16 字（9%）约 4 秒
  群众：1 行 8 字（5%）约 2 秒
提醒 4 条，详见 cast_out/report.md

$ python3 scripts/voice_castload.py check cast_demo/balanced.txt -o cast_balanced
共 7 行、3 个角色、59 字
  甲：3 行 22 字（37%）约 5 秒
  丙：2 行 22 字（37%）约 5 秒
  乙：2 行 15 字（25%）约 3 秒
提醒 0 条，详见 cast_balanced/report.md

$ python3 scripts/voice_castload.py verify cast_demo/cast.txt -o cast_out
核对通过：7 行、170 字，与台词本一致

$ cat cast_out/report.md
# 角色台词量报告

共 7 行、3 个角色、170 字（不含标点）；估算时长按每秒 4.5 字计，只是计划用数字。

| 角色 | 行数 | 字数 | 最长一行 | 占比 | 估算秒数 |
|---|---|---|---|---|---|
| 主持人 | 5 | 146 | 46 | 86% | 32 |
| 嘉宾 | 1 | 16 | 16 | 9% | 4 |
| 群众 | 1 | 8 | 8 | 5% | 2 |

## 提醒（4 条）

- 角色台词占比过高｜主持人｜占全部字数 86%，超过 70%
- 只有一句台词｜嘉宾｜整本只有 1 行，确认是不是角色名写错
- 只有一句台词｜群众｜整本只有 1 行，确认是不是角色名写错
- 角色不在账号角色表｜群众｜ROLES.txt 里没有这个名字，生成前先创建或改名
```

路径以你运行时的目录为准。示例对白是虚构的。

## 和常见做法的区别

| 对比项 | 凭感觉看台词本 | 用表格软件手动统计 | 本技能 |
|---|---|---|---|
| 统计方式 | 目测 | 手动整理 | 一条命令按角色统计 |
| 角色名核对 | 逐个对照 | 逐个对照 | 对照 ROLES.txt 自动提醒 |
| 结果留存 | 无 | 表格 | report.md 与三份 CSV |
| 脚本是否联网 | 不涉及 | 不涉及 | 不联网，只处理文字 |

## 常见问题（FAQ）

**多人对白配音怎么看每个角色说了多少？**
台词本每行写成“角色：台词”，运行 `check`，会按角色给出行数、字数和占比。

**AI播客主持人和嘉宾的台词占比多少合适？**
没有统一标准，要看节目形式。本技能默认超过 70% 提醒，你可以用 `--max-share` 改成自己的数值。

**广播剧怎么估算每个角色要生成多久？**
用字数除以每秒字数得到估算秒数，默认每秒 4.5 字，只是计划用数字，请按自己生成过的样本调整。

**角色名写错了会怎样？**
整本只有 1 行的角色会被提醒；给了 ROLES.txt 时，不在账号角色表里的名字也会被提醒，生成前先改。

**台词本里的行数怎么算？**
空行不算，每个非空行算一条台词；每行必须有“角色：”前缀，否则会提示出错行号。

**统计会改我的台词本吗？**
不会，脚本只读台词本，把结果写到输出目录。

**这个技能要 Key 吗？**
`check`、`verify`、`demo` 不需要 Key，不联网；之后逐行生成配音时才需要。

**和对白附和语规划有什么区别？**
附和语规划处理“一个人连说太久没人接话”并插入短行；本技能只统计每个角色的量并核对角色名，不改台词。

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

- 字数统计不理解剧情，占比高不一定是问题，是否调整由你决定。
- 估算时长只按字数换算，不含停顿，不等于真实生成时长。
- 角色名需要完全一致才算同一个角色。
- 示例台词是虚构的，用于演示流程。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-backchannel：对白附和语规划
- voice-turn-gap：对白接话间隔核对
- voice-emotion-arc：对白情绪节奏核对
- voice-cast-consistency：角色声音档案核对
- ai-podcast-voiceover：AI播客双人对谈生成

**关键词**：对白角色台词量统计、多人对白配音台词分配、AI播客主持人嘉宾台词占比、广播剧角色戏份统计、配音角色名核对、dialogue script role line count
