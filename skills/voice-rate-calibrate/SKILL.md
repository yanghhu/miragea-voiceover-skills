---
name: "voice-rate-calibrate"
description: "口播语速校准、口播时长换算字数的文字技能：给做短视频口播、社区和门店通知、课程讲解的人用，解决“30 秒口播到底该写多少字、这份稿子念出来会不会超时”的问题；`fit` 读你自己计过时的几句话（文本加秒数），按汉字、数字、英文单词算出每秒多少个单位，偏离太多的样本会标出来；`budget` 按目标秒数给出能放的字数范围；`check` 把整份台词本逐行估算时长，对照目标秒数给出需要删减的字数和最长的几行；`verify` 核对估算表与台词本一字不差、单位数正确。脚本只读文字和你填的秒数，不联网，不听音频，不调用接口，不会改你的台词；之后配音才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Calibrate your speaking rate from timed lines and budget a voiceover script."
version: "1.0.0"
display_name: "口播语速校准｜用计时样本换算字数与时长"
display_name_en: "Voiceover Speaking Rate Calibration"
description_zh: "口播语速校准：做短视频口播、通知公告和课程配音的人，用自己计过时的几句话算出实际语速，再换算目标时长能放多少字、整份台词本要念多久、超了该删多少，脚本不联网，台词一字不改。"
description_en: "Voiceover speaking rate calibration: time a few real lines, then turn them into your own units-per-second rate, see how many words a target length allows, estimate how long a whole script runs and how much to trim. Reads files only, never rewrites your lines, works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["口播语速校准", "口播时长换算字数", "口播30秒多少字", "配音稿字数时长估算", "AI配音一分钟多少字", "配音稿超时删多少字", "短视频口播字数计算", "voiceover words per second", "voiceover script length calculator", "how many words for a 30 second voiceover"]
---

# 口播语速校准

![口播语速校准：用计时样本换算字数与时长](assets/cover.png)

口播语速校准是配音之前的文字技能：给做短视频口播、通知公告和课程讲解的人用，解决不知道 30 秒口播该写多少字、稿子念出来会不会超时的问题，让你拿几句自己计过时的话，算出实际语速，再换算目标时长能放多少字、整份台词本要念多久、超了该删多少，台词一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

口播语速校准 = 几句你自己计过时的话 → `voice_rate.py fit` 算出每秒多少个单位 → `budget` 看目标秒数能放多少字、`check` 估算整份台词本要念多久 → 你决定删哪里；脚本本身不联网、不听音频，也不改写你的台词。

## 为什么要先校准语速再写稿

“30 秒口播写多少字”没有通用答案，因为每个人、每个角色、每个语速档、每种语气的快慢都不同。2026 年 12 月 23 日一篇关于用 ChatGPT 写短视频口播的文章建议：先念一段自己的稿子计时，用字数除以秒数得到自己的语速，再用语速乘以目标时长得到字数上限，不要只对模型说“写一条 30 秒的口播”。这是第三方的做法，不是本技能的结论。本技能把这个换算做成脚本：你把几句计过时的话放进表格，它算出语速范围，再对照整份台词本估算时长。它只数字数、不听音频，所以样本的秒数要你自己填（自己读一遍用手机计时，或用配音后的成品时长）。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做短视频口播的人 | 视频已经定了时长，稿子要刚好放进去 |
| 做社区、门店、学校通知的人 | 广播或电话语音有固定播放时长 |
| 做课程和讲解的人 | 一页幻灯片配一段话，每页大概多少秒 |
| 一个人做配音的人 | 想在配音前就知道稿子会不会超时，少返工 |

和同类技能的分工：voice-length-budget 按目标时长算字数预算；voice-script-timeline 按字数和标点估算每句起止时间并出字幕草稿；voice-speed-check 查配音语速是否忽快忽慢。**口播语速校准只做一件事：用你自己的计时样本得到实测语速，并据此换算字数和时长。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `samples.csv`：表头 文本,秒数，至少 3 条，建议 5 条以上，长短不同 | `rate.json`（语速、较慢、较快）、`fit.csv`（逐条语速和是否偏离）、`report.md` |
| `budget`：rate.json 加 `--seconds` 目标秒数 | 终端打印目标秒数能放的单位范围 |
| `check`：台词本、rate.json、可选 `--seconds` | `est.csv`（逐行单位数和估算秒数）、`report.md`、`trim.txt`（最长的几行，供你精简） |

单位的算法：一个汉字、一个数字、一个英文单词各算一个，标点不算。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_rate.py selftest
python3 scripts/voice_rate.py demo -o rate_demo
python3 scripts/voice_rate.py fit rate_demo/samples.csv -o rate_out
python3 scripts/voice_rate.py budget rate_out/rate.json --seconds 30
python3 scripts/voice_rate.py check rate_demo/script.txt rate_out/rate.json --seconds 20 -o rate_check
python3 scripts/voice_rate.py verify rate_demo/script.txt rate_check
cat rate_out/report.md
cat rate_check/trim.txt
```

示例样本和台词本都是虚构的，示例秒数也是虚构的，只用来试跑。正式使用：把你自己读过或配过音的几句话和实际秒数写进 `samples.csv`，再换成自己的台词本：

```bash
python3 scripts/voice_rate.py fit 我的样本.csv -o rate_out
python3 scripts/voice_rate.py check 我的台词本.txt rate_out/rate.json --seconds 30 -o rate_check
```

改好台词之后配音，先看账号里有哪些角色，没有就先创建（本人或已获授权的录音）：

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

## 分步工作流

![口播语速校准工作流](assets/workflow.png)

1. **选样本**：从要配的台词里挑 5 句左右，长短不同，标点和正式稿保持一致。
2. **计时**：自己读一遍用手机计时，或先用同一个角色、同一语速档配出来看成品时长，把文本和秒数填进 `samples.csv`。
3. **fit**：算出语速；被标成“偏离”的样本多半是停顿特别多或特别少，换一句再计。
4. **budget / check**：先用 `budget` 看目标秒数大概放多少字，写完稿再用 `check` 估算整份台词本。
5. **你来精简**：对照 `trim.txt` 里最长的几行自己改；脚本不会替你改。
6. **verify 与复核**：`verify` 核对估算表与台词本一致；配音后用成品实际时长再 `fit` 一次，下次更准。

## 场景示例

**场景一：30 秒的社区通知。** 视频只有 30 秒。先用 5 句计时样本 `fit`，再 `budget --seconds 30` 得到字数范围，照着写稿；写完 `check`，估算是否在 30 秒内。

**场景二：稿子超了要删。** 台词本 `check --seconds 20` 提示按校准语速超出约 10 秒、约需删减几十个单位，`trim.txt` 列出最长的 3 行。你自己决定是删举例还是合并两句，改完再 `check`，直到估算落在目标内。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “我读了五句话，帮我算算我的语速” | 把文本和秒数写进 `samples.csv`，运行 `fit` |
| “30 秒口播最多放多少字” | 运行 `budget --seconds 30` |
| “这份稿子念出来会不会超 20 秒” | 运行 `check --seconds 20`，把 `report.md` 讲给你 |
| “确认估算表和台词本一致” | 运行 `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_rate.py selftest
wrote /tmp/tmpgd18jz_b/samples.csv（5 条，虚构计时）和 script.txt（6 行，虚构）
样本 5 条，采用 5 条；每秒 4.41 个单位（较慢 3.33，较快 4.57）；wrote /tmp/tmpgd18jz_b/f/rate.json, fit.csv, report.md
目标 30.0 秒：约 132 个单位（较慢语速下 99，较快语速下 137）
台词 6 行，133 个单位，估算 30.1 秒；wrote /tmp/tmpgd18jz_b/o/est.csv, report.md, trim.txt
台词 6 行，清单 6 行
verify ok：清单里每一行都与台词本一字不差，单位数正确，没有重复也没有遗漏
selftest ok

$ python3 scripts/voice_rate.py demo -o rate_demo
wrote rate_demo/samples.csv（5 条，虚构计时）和 script.txt（6 行，虚构）

$ python3 scripts/voice_rate.py fit rate_demo/samples.csv -o rate_out
样本 5 条，采用 5 条；每秒 4.41 个单位（较慢 3.33，较快 4.57）；wrote rate_out/rate.json, fit.csv, report.md

$ python3 scripts/voice_rate.py budget rate_out/rate.json --seconds 30
目标 30.0 秒：约 132 个单位（较慢语速下 99，较快语速下 137）

$ python3 scripts/voice_rate.py check rate_demo/script.txt rate_out/rate.json --seconds 20 -o rate_check
台词 6 行，133 个单位，估算 30.1 秒；wrote rate_check/est.csv, report.md, trim.txt

$ python3 scripts/voice_rate.py verify rate_demo/script.txt rate_check
台词 6 行，清单 6 行
verify ok：清单里每一行都与台词本一字不差，单位数正确，没有重复也没有遗漏

$ cat rate_out/report.md
# 口播语速校准

- 样本：5 条，采用 5 条，偏离 0 条（偏离指每秒单位数比中位数快或慢 25% 以上）
- 校准语速：每秒 4.41 个单位（中位数）；较慢 3.33，较快 4.57
- 单位：一个汉字、一个数字或一个英文单词算一个，标点不算

## 逐条

- 第1条：15 单位，3.40 秒，每秒 4.41（采用）：大家好，这里是青禾社区的周末通知。
- 第2条：21 单位，4.60 秒，每秒 4.57（采用）：本周六上午九点，社区活动室有免费的手机使用课。
- 第3条：19 单位，4.30 秒，每秒 4.42（采用）：请带上自己的手机和充电器，课程大约一小时。
- 第4条：21 单位，5.00 秒，每秒 4.20（采用）：名额有限，报名请到一楼服务台，或者拨打服务电话。
- 第5条：4 单位，1.20 秒，每秒 3.33（采用）：谢谢大家。

## 怎么用

1. 偏离的样本多半是停顿特别多或特别少，换一条更接近正式台词的再计时。
2. 用 budget 看目标时长能放多少单位，用 check 估算整份台词本。
3. 这是你这批样本的语速，换角色、换语速档、换语气后要重新校准。

语速来自你自己填的秒数；脚本不听音频，也不保证成品时长与估算一致。

$ cat rate_check/trim.txt
第3行 32 个单位，可考虑精简：本周六上午九点，社区活动室开设手机使用课，适合第一次用智能手机的居民。
第4行 28 个单位，可考虑精简：课程分三个部分：打电话和发消息、拍照和分享、识别常见的诈骗短信。
第5行 27 个单位，可考虑精简：请带上自己的手机和充电器，课程大约一小时，中间有十分钟休息。
```

路径以你运行时的目录为准。示例样本、秒数和台词本都是虚构的。

## 和常见做法的区别

| 对比项 | 凭感觉估 | 配音后才发现超时 | 本技能 |
|---|---|---|---|
| 是否有实测依据 | 没有 | 有，但已经配完 | 用你自己的计时样本 |
| 是否需要音频 | 不需要 | 需要 | 只读文字和你填的秒数 |
| 发现超时的时间 | 看运气 | 配音之后 | 配音之前 |
| 是否改台词 | 取决于手动操作 | 取决于手动操作 | 不改，`verify` 可核对 |

## 常见问题（FAQ）

**口播 30 秒大概写多少字？**
没有通用答案，取决于你的语速。用 `fit` 拿自己计过时的几句话算出语速，再 `budget --seconds 30` 得到范围。

**AI 配音一分钟能读多少字？**
不同角色、语速档和语气不一样。想知道你的账号角色，就先用同一个角色配几句话，把成品秒数填进样本再 `fit`。

**配音稿怎么估算时长？**
先 `fit` 得到语速，再对台词本 `check`，它按单位数逐行估算，并给出总时长和较快、较慢两种情况。

**稿子超时了该删多少字？**
`check --seconds 目标秒数` 会给出需要删减的单位数，并列出最长的几行供你精简。

**标点和停顿算不算？**
标点不算单位，但停顿体现在你的样本秒数里，所以样本的标点要和正式稿保持一致。

**这个技能会不会改我的台词？**
不会，估算表里每一行都与台词本一字不差，`verify` 可以核对。改不改由你决定。

**估算和成品时长会完全一致吗？**
不会。它按字数换算，不含画面停顿和片头片尾；配音后用实际时长再 `fit` 一次会更准。

**这个技能要 Key 吗？**
`demo`、`fit`、`budget`、`check`、`verify` 不需要 Key、不联网；只有配音生成音频时才需要。

**英文稿能用吗？**
可以，英文按单词数算；中英混排时汉字和英文单词都算一个单位。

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

- 估算只按字数换算，不理解语义，不含画面停顿和片头片尾；换角色、语速档或语气后要重新校准。
- 样本至少 3 条；偏离中位数 25% 以上的样本不参与语速计算，会在 `fit.csv` 里标出。
- 写入 csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件把它当公式；report.md 里的特殊符号会加反斜杠转义。
- 脚本不听音频，样本秒数需要你自己填。
- 示例数据是虚构的；文中提到的做法来自第三方公开内容，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-length-budget：按目标时长算字数预算
- voice-script-timeline：台词本估算时间轴
- voice-speed-check：配音语速检查
- voice-slot-fit：配音时长与画面窗口对齐
- voice-colloquial-check：口播稿口语化检查

**关键词**：口播语速校准、口播时长换算字数、口播30秒多少字、配音稿字数时长估算、AI配音一分钟多少字、voiceover words per second
