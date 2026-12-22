---
name: "voice-ab-versions"
description: "口播多版本A/B对照、配音前排多个版本的文字技能：给做短视频带货、广告投放和课程口播的人用，解决“一版配音不知道好不好、换了版本又怕文案悄悄变了”的问题；`plan` 读台词本和版本表（版本名、speed、model、tags），用同一个角色为每个版本排出同样的台词，生成 jobs.csv、blind_key.csv、score_sheet.csv、generate_ab.sh 和 report.md，generate_ab.sh 只写出来不自动运行；`verify` 核对每个版本的台词与台词本一字不差；`rank` 按评分表汇总各版本平均分并揭晓。脚本不联网，不调用接口；之后自己运行 generate_ab.sh 才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Plan several voiceover versions of one script with one role and blind-score them."
version: "1.0.0"
display_name: "口播多版本A/B对照｜同一角色只改语速和语气，排出盲听评分表"
display_name_en: "Voiceover A/B Versions Planner"
description_zh: "口播多版本A/B对照：做短视频带货和投放口播的人，配音前用同一个角色、同一份台词本，只改语速和语气标签排出急促、亲切、稳重版本，生成盲听评分表和生成命令，台词一字不改，不联网。"
description_en: "Voiceover A/B versions planner: take one script and one role of your account, change only speed, model and emotion tags, and get a blind-listening score sheet plus a generate script that is written but never run. Offline, never rewrites your lines."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["口播多版本A/B对照", "AI配音多版本对比", "口播配音A/B测试", "带货口播不同语速对比", "AI配音语速情绪怎么选", "短视频配音多版本投放", "配音盲听评分表", "voiceover A/B test", "TTS speed and tone comparison", "compare voiceover versions"]
---

# 口播多版本A/B对照

![口播多版本A/B对照：同一角色只改语速和语气](assets/cover.png)

口播多版本A/B对照是配音前的文字技能：给做短视频带货、广告投放和课程口播的人用，解决一版配音不知道好不好、换版本又怕文案悄悄变了的问题，让你给一份台词本和一张版本表，就用同一个角色排出急促、亲切、稳重这类只改语速和语气标签的版本，生成盲听评分表和生成命令，每个版本的台词一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

口播多版本A/B对照 = 一份台词本 + 一张版本表（版本名、speed、model、tags）→ `voice_abver.py plan` 用同一个角色为每个版本排出同样的台词，生成盲听评分表和只写不运行的生成命令 → 你自己运行命令、盲听打分 → `rank` 揭晓各版本平均分；脚本本身不联网，也不改写你的台词。

## 为什么要用同一个角色、只改语速和语气

做过带货或投放口播的人都知道，同一段文案换个语气，效果可能不一样。有配音服务方在 2026 年 12 月 21 日的一篇实测文章里写到：他们把一条 35 秒的限时优惠口播，文案、画面、字幕全部锁死，只改配音的语速档和情绪标签，配成急促、亲切、稳重三个版本做投放对照；文章没有给出具体百分比，强调的是方法，先把变量收窄到只有声音，再看数据。这是第三方的个例，不是本技能的结论。本技能只做这个方法里最容易出错的一步：把版本排整齐，保证每个版本念的字完全一样、角色完全一样，只有你在版本表里写的参数不同，并留下盲听评分表，避免先入为主。它不替你判断哪个版本更好，也不预测投放效果。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做短视频带货的人 | 一条限时优惠口播，想比较急促、亲切、稳重三种读法 |
| 做广告投放的人 | 素材之外的变量保持一致，只让配音不同再对照数据 |
| 做课程讲解、知识口播的人 | 想知道讲解适合偏慢还是偏快的语速 |
| 一个人做配音的人 | 想靠盲听而不是第一印象挑版本 |

和同类技能的分工：voice-audition 是同一批台词换不同角色试听；voice-emotion-arc 看一条多人对白的情绪强度曲线；voice-speed-check 在配音生成之后量语速。**口播多版本A/B对照固定一个角色，只改语速、模式和语气标签，在生成之前排任务单。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 台词本：每行一句，空行和 # 开头的行跳过 | `jobs.csv`（每个版本每一行的任务） |
| 版本表：版本名、speed（0.25 到 4，可空）、model（expressive 或 standard，可空）、tags（可空，多个用竖线隔开） | `blind_key.csv`（标签对应哪个版本，盲听时不看） |
| `--voice` 角色名称或 `--actor-id` | `score_sheet.csv`（评分表）、`generate_ab.sh`（只写不运行）、`report.md` |

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_abver.py selftest
python3 scripts/voice_abver.py demo -o ab_demo
python3 scripts/voice_abver.py plan ab_demo/script.txt ab_demo/versions.csv -o ab_plan --voice 我的声音一号
python3 scripts/voice_abver.py verify ab_demo/script.txt ab_plan
cat ab_plan/report.md
cat ab_plan/blind_key.csv
head -n 6 ab_plan/generate_ab.sh
```

示例台词本和版本表是虚构的。正式使用：先看账号里有哪些角色，没有就先创建（本人或已获授权的录音）：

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

`capabilities` 会返回当前可用的模式和语气标签，版本表里的 model 和 tags 照实时返回的写；tags 列留空就是不加标签。准备好自己的台词本和版本表，再排计划：

```bash
python3 scripts/voice_abver.py plan 我的台词本.txt 我的版本表.csv -o ab_plan --voice 角色名称
```

检查 `generate_ab.sh` 无误后自己运行，会按账号规则计费；音频放进 `ab_audio/` 后，盲听、在 `score_sheet.csv` 里给每条打 1 到 5 分，再运行 `python3 scripts/voice_abver.py rank ab_plan` 揭晓各版本平均分。

## 分步工作流

![口播多版本A/B对照工作流](assets/workflow.png)

1. **定稿台词本**：先把文案定下来，之后所有版本共用这一份。
2. **写版本表**：每个版本一行，只写要变的参数。
3. **plan**：同一个角色，为每个版本排出同样的台词。
4. **verify**：核对每个版本的台词与台词本一字不差。
5. **自己运行 generate_ab.sh**：检查后再运行，生成音频。
6. **盲听打分，rank 揭晓**：只看标签，不看对照表，最后汇总。

## 场景示例

**场景一：带货口播三版。** 一条限时优惠口播三行，版本表写急促版（speed 1.2）、亲切版（speed 0.95）、稳重版（speed 0.9、model 用 standard），`plan` 排出 9 条任务；盲听打分后用 `rank` 看哪个版本总平均最高，再拿去小范围投放，对照平台数据。

**场景二：课程讲解语速。** 同一段讲解只想比较快慢，版本表里写 0.9、1.0、1.15 三行，其他列留空，`plan` 排出任务单，听完用评分表选一个更适合学员的语速。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这条口播帮我排三个版本对比一下” | 写版本表，运行 `plan`，把 `report.md` 讲给你 |
| “确认三个版本念的字一样” | 运行 `verify` |
| “我打完分了，哪个版本最好” | 运行 `rank`，列出各版本平均分 |
| “先别花钱，看看要生成多少条” | 读 `report.md` 里的待生成条数，不运行 `generate_ab.sh` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_abver.py selftest
wrote /tmp/tmpbxa1ouv3/script.txt（3 行，虚构）和 versions.csv（3 个版本；tags 列要照 capabilities 实时返回的语气标签填写）
wrote /tmp/tmpbxa1ouv3/o/jobs.csv, blind_key.csv, score_sheet.csv, generate_ab.sh, report.md（3 行 x 3 个版本 = 9 条）
版本 3 个，音频 9 条，评分行 9 行，命令 9 条
verify ok：标签唯一，条数一致，每个版本的台词都与台词本一字不差，每条音频都有对应命令
selftest ok

$ python3 scripts/voice_abver.py demo -o ab_demo
wrote ab_demo/script.txt（3 行，虚构）和 versions.csv（3 个版本；tags 列要照 capabilities 实时返回的语气标签填写）

$ python3 scripts/voice_abver.py plan ab_demo/script.txt ab_demo/versions.csv -o ab_plan --voice 我的声音一号
wrote ab_plan/jobs.csv, blind_key.csv, score_sheet.csv, generate_ab.sh, report.md（3 行 x 3 个版本 = 9 条）

$ python3 scripts/voice_abver.py verify ab_demo/script.txt ab_plan
版本 3 个，音频 9 条，评分行 9 行，命令 9 条
verify ok：标签唯一，条数一致，每个版本的台词都与台词本一字不差，每条音频都有对应命令

$ cat ab_plan/report.md
# 口播多版本 A/B 对照计划

- 台词：3 行，每个版本都用同一份、一字不改
- 版本：3 个，同一个角色，只改 speed、model、tags
- 待生成音频：9 条
- 随机种子：7（同一种子、同一批版本，标签顺序可复现）

## 怎么对照

1. 检查 generate_ab.sh，确认角色、参数和文本无误后自己运行（会按账号规则计费，脚本不自动运行）。
2. 听的时候只看标签 A01、A02……，不看 blind_key.csv。
3. 在 score_sheet.csv 里给每条打 1 到 5 分，不确定的留空。
4. 运行 rank 揭晓：按版本汇总平均分。投放对照时，素材之外的变量保持一致。

## 台词

- 第2行：今晚十二点前下单，满两百减五十。
- 第3行：活动只到明天中午，库存卖完就没有了。
- 第4行：点下方链接就能领券，一单一券，不能叠加。

$ cat ab_plan/blind_key.csv
﻿标签,版本名,speed,model,tags
A01,亲切版,0.95,expressive,
A02,稳重版,0.9,standard,
A03,急促版,1.2,expressive,

$ head -n 6 ab_plan/generate_ab.sh
#!/bin/sh
# 多版本生成命令：只写出来，不会自动运行；检查无误后自己执行。
# 需要环境变量 MIRAGEA_API_KEY；一次生成 9 条音频，按账号规则计费。
mkdir -p ab_audio
python3 scripts/miragea_audio.py generate --text '今晚十二点前下单，满两百减五十。' --actor-name '我的声音一号' --format wav --model expressive --speed 1.2 --wait --output ab_audio/A03_L02.wav
python3 scripts/miragea_audio.py generate --text '活动只到明天中午，库存卖完就没有了。' --actor-name '我的声音一号' --format wav --model expressive --speed 1.2 --wait --output ab_audio/A03_L03.wav
```

路径以你运行时的目录为准。示例台词本是虚构的。

## 和常见做法的区别

| 对比项 | 手动一版一版试 | 换角色试听 | 本技能 |
|---|---|---|---|
| 是否固定角色和台词 | 容易漏改文案 | 角色是变量 | 角色和台词固定，只变参数 |
| 是否盲听 | 通常看着版本名打分 | 有 | 标签随机，对照表单独存放 |
| 是否自动花钱 | 取决于手动操作 | 不涉及 | 命令只写出来，你确认后才运行 |
| 能否核对台词一致 | 不能 | 不涉及 | `verify` 逐条核对 |

## 常见问题（FAQ）

**AI配音怎么做多个版本对比？**
固定一个角色和一份台词本，只改语速、模式和语气标签，每个版本生成同样的句子，再盲听打分。本技能把任务单和评分表排好。

**口播配音A/B测试要控制哪些变量？**
文案、角色、画面、字幕、投放时间和预算尽量保持一致，只让配音参数不同；本技能负责文案和角色两项，投放变量需要你自己把控。

**带货口播语速多快合适？**
没有统一答案，和品类、人群、平台都有关系。本技能不给标准，只帮你排出几个语速版本，由盲听和数据来选。

**AI配音语速和语气标签怎么选？**
speed 范围是 0.25 到 4，语气标签用 `capabilities` 实时返回的写法，不要自己编。想先试，就从小幅度的几档开始。

**盲听打分会不会受先入为主影响？**
标签是随机顺序，版本对应关系单独放在 `blind_key.csv`，打分时不看；`rank` 揭晓之后才对应回版本名。

**plan 会不会直接生成音频、产生费用？**
不会。`plan` 只写文件；`generate_ab.sh` 是你确认后自己运行的，生成按账号规则计费。

**会不会改我的台词？**
不会，每个版本的台词都和台词本一字不差，`verify` 可以核对。

**这个技能要 Key 吗？**
`demo`、`plan`、`verify`、`rank` 不需要 Key、不联网；运行生成命令时才需要。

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

- 写入 csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件把它当公式；report.md 里的特殊符号会加反斜杠转义。
- 本技能只排计划和汇总分数，不听音频，不判断哪个版本更好，也不预测投放效果。
- 评分是你自己的主观听感，真实效果以平台数据为准。
- 版本表里 tags 的写法需照 `capabilities` 实时返回的内容，写错时接口会返回错误。
- 示例台词本是虚构的；文中提到的文章来自第三方公开内容，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-audition：同一批台词换不同角色试听
- voice-emotion-arc：对白情绪节奏核对
- voice-speed-check：配音语速检查
- voice-hook-check：口播开头钩子检查
- voice-cta-check：口播结尾行动号召检查

**关键词**：口播多版本A/B对照、AI配音多版本对比、口播配音A/B测试、带货口播不同语速对比、配音盲听评分表、voiceover A/B test
