---
name: "voice-cast-consistency"
description: "角色声音档案核对、多集配音角色声音不一致、短剧漫剧角色声线统一技能：给做短剧漫剧、广播剧、有声书和多集课程的人用，解决连续几十集里同一个角色这集一个声音、那集又换了一个声音的问题；你写一张角色表（角色、账号里的角色名称、模式、语速、标签），剧本每行写成“角色：台词”，`check` 找出未登记的角色、两个角色共用同一个声音、语速越界，并统计每集每个角色的台词条数和字数；`plan` 按档案写出逐条任务表 jobs.csv、台词文件和只写不运行的生成命令清单，并回读核对；`audit` 读入已经配好的台词记录，列出与档案不一致的 actor_name、model、speed。只做登记、核对和写清单，不判断声音好不好听、不改台词、不调用接口；真正生成用官方客户端的角色名称，需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Keep every role on one voice across episodes."
version: "1.0.0"
display_name: "角色声音档案核对｜多集配音同一角色同一声线·档案表·生成任务单"
display_name_en: "Voice Cast Sheet Check"
description_zh: "角色声音档案核对：给每个角色登记固定的声音、模式和语速，核对多集剧本里有没有未登记角色或共用声音，按档案写出逐条生成任务单，再对照档案查已配好的台词，只核对不判断声音，本地运行。"
description_en: "Voice cast sheet check: register one fixed voice, mode and speed per role, check episode scripts for unregistered roles and shared voices, write a per-line job list from the sheet and audit lines already voiced. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["角色声音档案核对", "多集配音角色声音不一致", "短剧配音角色声线统一", "漫剧配音角色固定声音", "广播剧多角色配音档案", "有声书角色声音表", "voice cast sheet", "consistent character voice across episodes", "per-role voice profile for dubbing", "dubbing job list per character"]
---

# 角色声音档案核对

![角色声音档案核对：多集配音同一角色同一声线](assets/cover.png)

角色声音档案核对是多集配音前后用的核对技能：给做短剧漫剧、广播剧、有声书和多集课程的人用，解决同一个角色在不同集数里被配成不同声音、不同语速的问题，让你先登记每个角色固定使用的声音、模式和语速，再核对剧本、写出逐条生成任务单，并对照档案检查已经配好的台词，由你决定怎么改。

## 一句话定义

角色声音档案核对 = 一张角色表（角色、账号里的角色名称、模式、语速、标签）+ 若干集“角色：台词”剧本 → `voice_cast.py check` 找出未登记角色、共用声音和语速越界并统计每集每个角色的台词 → `plan` 按档案写出逐条任务表和只写不运行的生成命令 → 配好之后用 `audit` 对照档案查有没有哪条用错了声音或语速；只登记、核对和写清单，不判断声音好不好听，不调用接口。

## 为什么要先建角色声音档案

2026 年 12 月 14 日至 15 日，配音圈和短剧出海的讨论集中在“声音”本身：经济观察网、新快报 12 月 14 日的报道谈声音被任意抓取、拼接、融合，使用声音必须有清晰的授权；12 月 15 日，ElevenLabs 发布 Dubbing v2.5，强调在 90 多种语言里保留说话者的辨识度；同日一篇短剧出海的实务文章建议为每个角色建立声音档案，记录年龄感、语速、情绪范围，避免连续数十集里像“换了演员”。逐条生成的整套台词，一旦有人手滑选错了角色名称或忘了设语速，听感就会前后不一致，而且很难在试听时发现。先把每个角色用哪个声音写成一张表，再让表去生成任务，比靠记忆可靠。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做短剧、漫剧、动态漫的人 | 几十集、十几个角色，每集由不同的人或不同的时间生成 |
| 做广播剧、有声书的人 | 旁白和多个人物，要保证旁白每章一个声音 |
| 做系列课程、知识口播的人 | 主讲声音和案例人物声音每期都要一致 |
| 团队里管交付的人 | 想在生成前就拿到逐条任务表，并在生成后核对有没有用错 |
| 做多语言版本的人 | 每个语言版本各登记一张表，对照同一份角色设定 |

和同类技能的分工：quips-ai-drama-dubbing 负责把一部剧本配成成品；quips-voice-casting-audition 负责试听、挑选声音；quips-voice-consent-ledger 登记声音授权；**角色声音档案核对只回答“定下来的声音，每一集每一条是不是都按表用了”**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `cast.csv`（UTF-8）：role、actor_name、model、speed、tags、note；每集一个 UTF-8 文本，每行“角色：台词” | `check`：`report.md`、`per_episode.csv`、`issues.csv` |
| 同上，运行 `plan` | `lines/集名_序号.txt`、`jobs.csv`、`generate_jobs.sh`（只写不运行） |
| 档案和已配好台词的记录 `jobs_done.csv`（episode、number、role、actor_name、model、speed） | `audit`：`audit.csv`、`report.md`，只列不一致项 |

## 核对什么

- **未登记角色**：剧本里出现、角色表里没有的名字，会让这一句没有声音可用。
- **共用声音**：两个角色登记了同一个 actor_name，只提醒，由你决定是不是有意。
- **档案本身**：actor_name 为空、speed 不在 0.25 到 4、model 不是 expressive 或 standard，都会列出。
- **没有台词的角色**：登记了但所给剧本里从未开口，只提醒。
- **audit**：actor_name 与档案不同；档案里写了 model 或 speed 而实际不同。档案留空的项不核对。
- 行格式固定为“角色：台词”（全角或半角冒号都行）；空行和以 # 开头的行忽略。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_cast.py selftest
python3 scripts/voice_cast.py demo -o cast_demo
```

换成自己的文件：把 `cast_demo/cast.csv` 换成自己的角色表，把 `ep01.txt`、`ep02.txt` 换成自己的剧本。账号里要有与 actor_name 同名的角色，没有就先创建（本人或已获授权的录音）：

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
python3 scripts/miragea_audio.py generate --text "你终于来了。" --actor-name 我的女声 --speed 1.0 --format wav --wait --output line001.wav
```

核对、写任务单、再核对：

```bash
python3 scripts/voice_cast.py check cast_demo/cast.csv cast_demo/ep01.txt cast_demo/ep02.txt -o cast_out
cat cast_out/report.md
python3 scripts/voice_cast.py plan cast_demo/cast.csv cast_demo/ep01.txt -o cast_plan
python3 scripts/voice_cast.py verify cast_demo/cast.csv cast_demo/ep01.txt -o cast_plan
python3 scripts/voice_cast.py audit cast_demo/cast.csv cast_demo/jobs_done.csv -o audit_out
```

## 分步工作流

![角色声音档案核对工作流](assets/workflow.png)

1. **建角色表**：每个角色一行，写账号里的角色名称（actor_name）、模式、语速、标签和备注。
2. **写剧本**：每集一个文本，每行“角色：台词”。
3. **check**：先看 `report.md`，补登记未登记的角色，确认共用声音是不是有意。
4. **plan**：按档案写出任务表和 `generate_jobs.sh`，确认后再自己运行，需要 Key；每条都带上角色自己的名称、模式、语速、标签。
5. **audit**：全部配好后，把记录整理成 `jobs_done.csv` 对照档案，不一致的重配。交付时成片按平台要求标注 AI 生成内容。

命令清单见 `examples/notes.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我看看这几集的角色都登记了吗” | `check 角色表 剧本… -o 目录`，交付 report.md |
| “按角色表把第一集的生成任务列出来” | `plan 角色表 第一集 -o 目录`，交付 jobs.csv 和 generate_jobs.sh，不运行 |
| “确认任务表和剧本是对得上的” | `verify 角色表 剧本… -o 目录` |
| “看看已经配好的有没有用错声音” | `audit 角色表 已生成记录 -o 目录` |
| “发现问题就让流水线停下” | `check` 或 `audit` 加 `--strict` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_cast.py selftest
已写出示例：/tmp/tmptfqbp0p7/cast.csv、ep01.txt、ep02.txt、jobs_done.csv（示例里故意有一个未登记角色「路人」、两个角色共用声音、两条与档案不符的已生成记录）
selftest ok

$ python3 scripts/voice_cast.py demo -o cast_demo
已写出示例：cast_demo/cast.csv、ep01.txt、ep02.txt、jobs_done.csv（示例里故意有一个未登记角色「路人」、两个角色共用声音、两条与档案不符的已生成记录）

$ python3 scripts/voice_cast.py check cast_demo/cast.csv cast_demo/ep01.txt cast_demo/ep02.txt -o cast_out
登记角色 4 个，剧本 2 集，台词 7 条
[提醒] 林夏、陈医生：共用同一个 actor_name「我的女声」，听起来会是同一个声音
[未登记角色] 路人：ep02 第 4 行：请问，车站怎么走？
[提醒] 陈医生：已登记但在所给剧本里没有台词
需要处理 1 项，提醒 2 项；输出：cast_out/report.md、per_episode.csv、issues.csv

$ cat cast_out/report.md
# 角色声音档案核对

登记角色 4 个，剧本 2 集，台词 7 条。需要处理 1 项，提醒 2 项。

| 集 | 角色 | 条数 | 字数 | actor_name | speed |
|---|---|---|---|---|---|
| ep01 | 旁白 | 2 | 22 | 我的旁白声 | 1.0 |
| ep01 | 林夏 | 1 | 6 | 我的女声 | 1.0 |
| ep01 | 老周 | 1 | 9 | 我的男声 | 0.9 |
| ep02 | 旁白 | 1 | 7 | 我的旁白声 | 1.0 |
| ep02 | 林夏 | 1 | 8 | 我的女声 | 1.0 |
| ep02 | 老周 | 1 | 7 | 我的男声 | 0.9 |

## 需要处理和提醒

- [提醒] 林夏、陈医生：共用同一个 actor_name「我的女声」，听起来会是同一个声音
- [未登记角色] 路人：ep02 第 4 行：请问，车站怎么走？
- [提醒] 陈医生：已登记但在所给剧本里没有台词

$ python3 scripts/voice_cast.py plan cast_demo/cast.csv cast_demo/ep01.txt -o cast_plan
共 4 条任务，回读核对通过：每个文件的文字、角色档案与剧本、档案一致
输出：cast_plan/lines/、jobs.csv、generate_jobs.sh（只生成，未运行）

$ cat cast_plan/generate_jobs.sh
#!/bin/sh
# 只生成、不运行：确认后再 sh generate_jobs.sh；需要 MIRAGEA_API_KEY 和账号里同名角色
mkdir -p audio
python3 scripts/miragea_audio.py generate --text-file lines/ep01_001.txt --actor-name '我的旁白声' --model standard --speed 1.0 --format wav --wait --output audio/ep01_001.wav
python3 scripts/miragea_audio.py generate --text-file lines/ep01_002.txt --actor-name '我的女声' --model expressive --speed 1.0 --tag '温柔' --format wav --wait --output audio/ep01_002.wav
python3 scripts/miragea_audio.py generate --text-file lines/ep01_003.txt --actor-name '我的男声' --model expressive --speed 0.9 --format wav --wait --output audio/ep01_003.wav
python3 scripts/miragea_audio.py generate --text-file lines/ep01_004.txt --actor-name '我的旁白声' --model standard --speed 1.0 --format wav --wait --output audio/ep01_004.wav

$ python3 scripts/voice_cast.py verify cast_demo/cast.csv cast_demo/ep01.txt -o cast_plan
核对通过：jobs.csv、lines/ 与剧本、档案一致

$ python3 scripts/voice_cast.py audit cast_demo/cast.csv cast_demo/jobs_done.csv -o audit_out
共核对 6 条，不一致 2 处
ep02 第 2 条 老周：speed 档案「0.9」 实际「1.3」
ep02 第 4 条 旁白：model 档案「standard」 实际「expressive」
输出：audit_out/audit.csv、report.md
```

示例里故意放了一个未登记的角色“路人”、两个共用声音的角色，以及两条与档案不符的已生成记录，`check` 和 `audit` 都把它们列了出来。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 靠记忆或聊天记录 | 手工维护表格 | 本技能 |
|---|---|---|---|
| 新增一集 | 容易忘设语速、选错角色名称 | 要逐条对照 | `check` 一次列出未登记角色 |
| 任务单 | 逐条手写命令 | 逐条复制 | `plan` 按档案批量写出，回读核对 |
| 事后核对 | 靠耳朵 | 靠眼睛 | `audit` 逐条对照档案 |
| 会不会调用接口 | 不涉及 | 不涉及 | 不会，生成命令只写不运行 |

## 常见问题（FAQ）

**多集配音怎么保证同一个角色声音不变？**
把每个角色用的账号角色名称、模式、语速写进一张角色表，每集都按表生成，生成后用 `audit` 对照档案核对。

**角色表要怎么写？**
UTF-8 的 csv，列为 role、actor_name、model、speed、tags、note，前两列必填，其余可以留空；多个标签用 | 隔开。

**剧本格式有什么要求？**
每集一个文本，每行写成“角色：台词”，全角或半角冒号都行，空行和以 # 开头的行会被忽略。

**两个角色可以共用一个声音吗？**
可以，技能只提醒不拦截；如果是不同的人物，建议各自登记不同的角色。

**plan 会直接生成音频吗？**
不会。只写文本文件、jobs.csv 和 generate_jobs.sh，由你确认后自己运行，运行时需要 Key。

**audit 的记录从哪里来？**
自己在生成时记录集名、序号、角色、actor_name、model、speed 即可；档案里留空的项不核对。

**能判断声音好不好听吗？**
不能。只核对登记和用法是否一致；选声音用 voice-casting-audition，授权记录用 voice-consent-ledger。

**需要 Key、显卡或 ffmpeg 吗？**
核对和写清单都不需要 Key，不联网，不需要显卡和 ffmpeg，只用 Python 3.9+ 标准库；只有运行生成命令时需要 Key。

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

- 只检查登记与用法是否一致，不听音频；一个 actor_name 在账号里是否真的存在，要在生成时由接口确认。
- 同一集内“角色：台词”必须一行写完，台词里再出现冒号没有问题，但角色名里不能有冒号。
- 官方客户端按账号里已有的角色名称生成，不支持在一次请求里切换多个角色，所以 `plan` 是逐条命令。
- 配音合成的声音是 AI 生成内容，请按平台要求做好标识；使用他人声音必须先取得本人授权。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voice cast sheet check**: register one voice, mode and speed per role in a csv, write episode scripts as one line per spoken line, then `voice_cast.py check` lists unregistered roles, shared voices and speeds out of range; `plan` writes a per-line job list and a generate script that is never run; `audit` compares lines already voiced with the sheet. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It only checks registration and usage; it never listens to audio and never calls the service.

**关键词**：角色声音档案核对、多集配音角色声音不一致、短剧配音角色声线统一、漫剧配音角色固定声音、广播剧多角色配音档案、voice cast sheet、consistent character voice across episodes
