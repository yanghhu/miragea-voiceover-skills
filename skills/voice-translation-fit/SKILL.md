---
name: "voice-translation-fit"
description: "配音译文时长预算核对、翻译配音前的时长检查技能：给做视频翻译配音、短剧出海、课程本地化的人用，解决“译文翻好了，一配音却比原句长一大截，要么拖出镜头，要么压着下一句”的问题；翻译表每行写 `开始-结束 | 原文 | 译文`，`check` 按译文的字数（中日韩）或词数（其他语言）和你设定的每秒速度估算说完要几秒，与原句窗口比较，输出 report.md、fit.csv、shorten.txt；提醒包括译文超出窗口、译文明显偏短（可能漏译），并给出每条的字数预算，缩短清单里附原文和现译文方便改写；`verify` 重新统计并与 fit.csv 对照。脚本只做文字处理，不听音频，不联网、不调用接口；改好译文后逐句生成配音时才需要 Key 和账号里的角色。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Check whether translated lines fit the time window before dubbing."
version: "1.0.0"
display_name: "配音译文时长预算核对｜翻译配音前逐句看译文放不放得进原句时间窗口，超出的给出字数预算和缩短清单"
display_name_en: "Dubbing Translation Fit Check"
description_zh: "配音译文时长预算核对：给视频翻译配音、出海本地化的翻译表逐条估算译文说完要几秒，提醒超出原句时间窗口或明显偏短的句子，并给出每句的字数预算和缩短清单，全程不联网、不调用接口。"
description_en: "Dubbing translation fit check: estimate how long each translated line takes to speak against the time window of the original line, flag lines that run over or are far too short, and write a shorten list with a unit budget per line. Offline text work only."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音译文时长预算核对", "视频翻译配音译文太长", "翻译配音时长对齐", "短剧出海配音译文", "译文字数预算", "课程本地化配音时长", "字幕译文太长怎么配音", "translated dubbing script too long", "dubbing translation duration check", "video localization script length budget", "ai dubbing time window fit"]
---

# 配音译文时长预算核对

![配音译文时长预算核对：译文放不放得进原句的时间窗口](assets/cover.png)

配音译文时长预算核对是翻译配音前的文字处理技能：给做视频翻译配音、短剧出海和课程本地化的人用，解决译文翻好后比原句长很多、配出来拖出镜头或压住下一句的问题，让你在逐句生成之前按每秒字数或词数估算每条译文要说几秒，找出超出时间窗口和明显偏短的句子，并拿到每句的字数预算。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

配音译文时长预算核对 = 翻译表每行写 `开始-结束 | 原文 | 译文` → `voice_tfit.py check` 按字数或词数估算每条译文要说几秒 → 看 `report.md` 和 `shorten.txt`（超出窗口、明显偏短、每句预算） → 改写后 `verify` → 再逐句生成配音；脚本本身不联网。

## 为什么要在配音前先核对译文时长

2026 年 12 月 18 日 ElevenLabs 发文介绍 Eleven Dubbing v2.5 的配音专用翻译模型，核心问题正是：原说话人 4 秒说完一句，译文配音也要在差不多的 4 秒内说完，否则台词会拖出场景或压住下一句，还会在翻译环节就把时长约束考虑进去。不少人自己做视频翻译配音时，是先翻译、再配音、最后才发现一句话比原来长了一倍。逐句生成要按账号规则计费，先在文字阶段估算一遍，比生成完再返工划算。注意：本技能只是文字阶段的估算，不替代真实生成后的时长核对，也不是对任何厂商模型的评测。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做短剧出海的人 | 中文台词译成英文后，每句是否放得进原来的镜头时间 |
| 做课程本地化的人 | 讲解句译文偏长，提前列出要缩短的句子 |
| 做产品视频多语种版本的团队 | 同一条视频出多个语种，先过一遍时间预算 |
| 做字幕译文再配音的人 | 字幕译文可以读，但说起来太长 |
| 外语转中文配音的人 | 译文太短、可能漏译的句子提前发现 |

和同类技能的分工：voice-slot-fit 在配音生成后对照字幕核对真实时长；voice-lang-matrix 把多个语种的逐句配音对照同一份字幕；voice-script-split 按长度切分稿子；voice-speed-check 检查语速；**配音译文时长预算核对发生在生成之前，只用字数或词数估算译文能不能放进窗口**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 翻译表：每行 `开始-结束 \| 原文 \| 译文`，时间可写秒数或 分:秒 | `report.md`（逐条估算和提醒）、`fit.csv`（每条一行）、`shorten.txt`（需缩短的句子，附预算、原文、现译文） |
| 可选：`--cps`、`--wps`、`--tol`、`--min-fill` | 每秒字数、每秒词数、允许超出比例、最低填满比例由你设定 |

## 规则说明

1. 译文以中日韩文字为主时按字数计，其余语言按词数计；数字和字母算在内，标点不算。
2. 估算秒数 = 字数 ÷ `--cps`（默认每秒 4.5 字）或 词数 ÷ `--wps`（默认每秒 2.5 词）。这是计划用数字，不代表任何声音的真实语速，请按自己生成过的样本调整。
3. 估算秒数超过窗口的 `1 + --tol`（默认 0.1）倍，标为“超出”，并给出这一句的字数或词数预算。
4. 估算秒数不到窗口的 `--min-fill`（默认 0.4）倍，标为“过短”，提醒确认有没有漏译。
5. 脚本不会改译文，改写由你或 Agent 在 `shorten.txt` 的基础上完成。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_tfit.py selftest
python3 scripts/voice_tfit.py demo -o tfit_demo
python3 scripts/voice_tfit.py check tfit_demo/translation.txt -o tfit_out
python3 scripts/voice_tfit.py check tfit_demo/translation_ok.txt -o tfit_ok
python3 scripts/voice_tfit.py verify tfit_demo/translation.txt -o tfit_out
cat tfit_out/shorten.txt
```

示例译文是虚构的。正式使用：先看账号里有哪些角色，没有就先创建（本人或已获授权的录音）：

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

把自己的翻译表写好，再核对：

```bash
python3 scripts/voice_tfit.py check 我的翻译表.txt -o tfit_out --wps 2.8
```

按 `shorten.txt` 改写超出的句子，再次 `check` 到没有“超出”为止，然后逐句生成配音（生成时按账号规则计费），生成后可再用 `slot-fit` 类技能核对真实时长。

## 分步工作流

![配音译文时长预算核对工作流](assets/workflow.png)

1. **写翻译表**：每行 `开始-结束 | 原文 | 译文`，时间取自原视频字幕或剪辑时间线。
2. **标定速度**：用自己的声音角色生成一两句样本，量出每秒字数或词数，写进 `--cps` 或 `--wps`。
3. **check**：看 `report.md` 的逐条估算和提醒。
4. **改写**：按 `shorten.txt` 的预算缩短超出的句子；过短的句子确认有没有漏译。
5. **verify**：重新统计，确认 `fit.csv` 与翻译表一致。
6. **生成**：逐句生成配音，之后再核对真实时长和接话间隔。

命令清单见 `examples/notes.txt`，示例翻译表见 `examples/translation.txt`。

## 场景示例

**场景一：社区安全短视频出英文版。** `translation.txt` 共 4 条：第 1 条窗口 3 秒，英文译文 19 词，估算约 7.6 秒，被标为“超出”，预算约 7 词；第 4 条窗口 5 秒，译文只有 1 个词，估算 0.4 秒，被标为“过短”。`shorten.txt` 里直接列出第 1 条的原文和现译文，你只需要改这一句，其余两条合格，不必动。

**场景二：课程片头本地化。** `translation_ok.txt` 三条译文都落在窗口内，`check` 显示提醒 0 条，可以直接去逐句生成配音。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份英文译文配音会不会超时” | 运行 `check`，把超出的条数和预算告诉你 |
| “哪几句要改短” | 打开 `shorten.txt`，按预算逐句改写后再 `check` |
| “我的声音每秒大概多少词” | 先生成一两句样本量出速度，再用 `--wps` 或 `--cps` 重新核对 |
| “有没有漏翻的” | 看标为“过短”的条目，对照原文确认 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_tfit.py selftest
已写出示例：/tmp/tmpgabrlkpo/translation.txt（有超出和过短的译文）、translation_ok.txt（合格对照）
核对通过：4 条，与翻译表一致
selftest ok

$ python3 scripts/voice_tfit.py demo -o tfit_demo
已写出示例：tfit_demo/translation.txt（有超出和过短的译文）、translation_ok.txt（合格对照）

$ python3 scripts/voice_tfit.py check tfit_demo/translation.txt -o tfit_out
共 4 条：超出 1 条、过短 1 条、合格 2 条
  第 1 条：窗口 3.0 秒，译文 19词，估算 7.6 秒（超出）
  第 2 条：窗口 2.0 秒，译文 2词，估算 0.8 秒（ok）
  第 3 条：窗口 4.0 秒，译文 11词，估算 4.4 秒（ok）
  第 4 条：窗口 5.0 秒，译文 1词，估算 0.4 秒（过短）
提醒 2 条，详见 tfit_out/report.md；需缩短的见 tfit_out/shorten.txt

$ python3 scripts/voice_tfit.py check tfit_demo/translation_ok.txt -o tfit_ok
共 3 条：超出 0 条、过短 0 条、合格 3 条
  第 1 条：窗口 3.0 秒，译文 4词，估算 1.6 秒（ok）
  第 2 条：窗口 4.0 秒，译文 9词，估算 3.6 秒（ok）
  第 3 条：窗口 3.0 秒，译文 5词，估算 2.0 秒（ok）
提醒 0 条，详见 tfit_ok/report.md；需缩短的见 tfit_ok/shorten.txt

$ python3 scripts/voice_tfit.py verify tfit_demo/translation.txt -o tfit_out
核对通过：4 条，与翻译表一致

$ cat tfit_out/shorten.txt
第 1 条｜窗口 3.0 秒｜预算约 7词｜现在 19词｜原文：今天我们来看一下社区的冬季用电安全。｜现译文：Today we take a look at winter electrical safety in our community, including heaters, power strips and old wiring.
```

路径以你运行时的目录为准。示例译文是虚构的。

## 和常见做法的区别

| 对比项 | 配完音再返工 | 凭感觉看译文长短 | 本技能 |
|---|---|---|---|
| 发现问题的时间 | 生成之后 | 不确定 | 生成之前 |
| 给出改写依据 | 只知道超时 | 没有 | 每句有字数或词数预算 |
| 漏译提示 | 靠听 | 靠看 | 过短的句子单独标出 |
| 脚本是否联网 | 要调用接口 | 不涉及 | 不联网，只处理文字 |

## 常见问题（FAQ）

**翻译配音译文太长怎么办？**
先用 `check` 找出超出窗口的句子，按 `shorten.txt` 里的预算缩短译文，再逐句生成；实在放不下，也可以回到剪辑里调整镜头长度。

**视频翻译配音怎么让译文和原句时长对齐？**
本技能在生成前估算：译文字数或词数除以每秒速度，与原句窗口比较。生成后还要用真实音频核对一次。

**英文译文一秒大概能说几个词？**
没有统一数字，和声音、语速、内容都有关。脚本默认每秒 2.5 词只是计划用数字，请先生成一两句自己的样本，量出后用 `--wps` 改掉。

**字幕译文能直接拿来配音吗？**
可以读不一定能说完。字幕译文常比口语长，配音前先用 `check` 看有没有超出窗口。

**译文太短是不是漏翻了？**
不一定，也可能是原句里有停顿或语气词。标为“过短”的句子建议对照原文确认，再决定是否补充。

**脚本会替我改译文吗？**
不会，它只读翻译表并输出报告，改写由你或 Agent 完成。

**这个技能要 Key 吗？**
`check`、`verify`、`demo` 不需要 Key，不联网；之后逐句生成配音时才需要。

**和配音时长对齐检查有什么区别？**
时长对齐检查在配音生成后用真实音频对照字幕；本技能在生成前用字数或词数估算，只处理文字。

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

- 估算只按字数或词数换算，不含停顿，也不理解语气，真实时长以生成后的音频为准。
- 中日韩文字与其他语言混写的句子，按占多数的一类计数。
- 时间窗口需要来自原视频，写错开始或结束时间会得到错误结论。
- 示例译文是虚构的，用于演示流程。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-slot-fit：配音时长对齐检查
- voice-lang-matrix：多语言配音版本核对
- voice-speed-check：配音语速检查
- voice-script-split：配音稿切分
- subtitle-language-pack：多语言字幕交付包

**关键词**：配音译文时长预算核对、视频翻译配音译文太长、翻译配音时长对齐、短剧出海配音译文、译文字数预算、translated dubbing script too long
