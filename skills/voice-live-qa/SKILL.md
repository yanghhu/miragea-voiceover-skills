---
name: "voice-live-qa"
description: "直播问答标准语音、直播间高频问答配音的文字技能：给做直播带货、门店直播、客服话术的人用，解决“同样的问题每场都要重复回答、口径不统一、活动一变旧答案还在用”的问题；`build` 读 `qa.csv`（问题、答案、可选的复核日期），生成问句、答句交替的 `script.txt`、带句条编号的 `lines.csv`、`report.md` 和 `ideas.txt`，并提示空答案、重复问句、过长答句、含时间词或复核日期已过的答案；`verify` 核对台词与问答表一字不差。脚本只读文字，不联网，不听音频，不调用接口，不会改你的文字；之后配音才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Turn a live-stream FAQ table into numbered question and answer rows for batch voiceover."
version: "1.0.0"
display_name: "直播问答标准语音｜高频问答做成编号句条"
display_name_en: "Live-Stream FAQ Voice Sheet"
description_zh: "直播问答标准语音：做直播带货、门店直播和客服的人，把高频问答整理成编号句条，查空答案、过长答句和会过期的口径，再用同一个角色批量配音，活动变了只重配改过的句子，脚本不联网、文字不改。"
description_en: "Live-stream FAQ voice sheet: turn a question and answer table into numbered question rows and answer rows, flag empty, long, duplicated or time-sensitive answers, then batch-dub with one voice. Reads files only, never rewrites your text, works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["直播问答标准语音", "直播间高频问答配音", "直播自动回复语音", "客服话术配音", "直播问答怎么做成语音", "问答批量配音", "问答句条编号", "live stream FAQ voiceover", "batch FAQ text to speech", "customer service script voiceover"]
---

# 直播问答标准语音

![直播问答标准语音：高频问答做成编号句条](assets/cover.png)

直播问答标准语音是配音之前的文字技能：给做直播带货、门店直播和客服话术的人用，解决同一个问题每场都要重复回答、口径不统一、活动一变旧答案还在用的问题，让你拿一张问答表，生成问句、答句交替的编号句条，查出空答案、过长答句和会过期的口径，再用同一个角色批量配音，文字一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

直播问答标准语音 = 一张问答表 → `voice_qa.py build` 生成问句、答句交替的编号句条和台词本，并提示空答案、过长答句、会过期的口径 → 你改好后用同一个角色批量配音；脚本本身不联网、不听音频，也不改写你的文字。

## 为什么要把直播间高频问答做成标准语音

直播间里被问得最多的问题，往往每场都一样：什么时候发货、能不能退换、尺码怎么选、优惠券怎么用。2026 年 12 月 22 日逗哥配音的一篇教程就提到一种做法：把最常被问的 20 个问题做成标准语音，问句和答句分成两个句条，主播不用一遍遍重复，回答口径也统一。这是第三方产品的做法，不是本技能的结论。本技能只做配音之前的文字阶段：把问答表整理成编号句条，先查出会出错的地方；配音本身用灵声妙语（Quips）账号里你自己的角色完成。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做直播带货的人 | 发货、退换、尺码、优惠券这类每场都被问的问题 |
| 做门店直播或社群的人 | 营业时间、地址、预约方式的固定回答 |
| 做客服话术的人 | 电话、小程序里反复使用的标准答复 |
| 做知识讲解的人 | 常见问题做成一问一答的短音频 |

和同类技能的分工：voice-hook-check 查口播开头钩子；voice-cta-check 查结尾行动号召；voice-spot-listen 在配音后列出该先听的行。**直播问答标准语音只做一件事：把问答表变成编号句条并检查答案本身会不会出问题。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `qa.csv`：UTF-8 表格，表头有 `问题`、`答案`，可选 `复核日期`（YYYY-MM-DD） | `script.txt`（问句、答句交替，一行一句，可直接配音） |
| 可选 `--today`：用来判断复核日期是否已过，不写就用电脑日期 | `lines.csv`（句条编号如 QA-01-Q、类型、文本、单位数、估算秒） |
| 可选 `--rate`：每秒念几个单位，默认 4，请换成你自己计时得到的数 | `report.md`、`ideas.txt` |

单位的算法：一个汉字、一个数字、一个英文单词各算一个，标点不算。估算秒 = 单位数 ÷ 语速，是估算，不是音频的实际时长。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_qa.py selftest
python3 scripts/voice_qa.py demo -o qa_demo
python3 scripts/voice_qa.py build qa_demo/qa.csv -o qa_out --today 2026-12-23
python3 scripts/voice_qa.py verify qa_demo/qa.csv qa_out
cat qa_out/report.md
cat qa_out/ideas.txt
cat qa_out/script.txt
```

示例问答表是虚构的网店问答，只用来试跑。正式使用：换成自己的问答表：

```bash
python3 scripts/voice_qa.py build 我的问答表.csv -o qa_out
```

改好之后配音，先看账号里有哪些角色，没有就先创建（本人或已获授权的录音）：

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

![直播问答标准语音工作流](assets/workflow.png)

1. **整理问答表**：从最近几场直播的聊天记录里数出被问最多的问题，写进 `qa.csv`，一行一个问题和它的答案。
2. **build**：看 `report.md`，每个句条的编号、字数和估算秒。
3. **看 ideas.txt**：空答案要补；重复问句要合并；答句太长考虑拆成两条；含“本周”“月底”这类时间词的答案要填复核日期。
4. **你来改**：脚本只提示，不改文字；改完问答表再 `build`。
5. **verify**：核对台词本和编号与问答表一字不差。
6. **配音**：`script.txt` 一行一句，用同一个角色逐句生成，音频文件用 `lines.csv` 里的句条编号命名。
7. **只重做变动的句条**：活动或政策变了，只改对应的行，再 `build` 和 `verify`，只重新配这几个编号。

## 场景示例

**场景一：网店直播间。** 问答表里有 5 个高频问题。`build` 提示第 4 条的答案含“本周”和“月底”，而且复核日期已过。你先确认现在的优惠口径，改了答案和复核日期，再 `build`，提示就消失了，只需要重新配第 4 条的答句。

**场景二：社区门店预约。** 门店把“怎么预约、营业到几点、能不能带宠物”写成三条问答。`build` 提示其中一条答句有 70 多个单位，估算要念十几秒。你把它拆成两条，一条讲预约方式，一条讲到店须知，每条都短。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这些直播常见问题做成语音” | 整理成 `qa.csv`，运行 `build` 和 `verify`，把 `ideas.txt` 讲给你，再逐句配音 |
| “哪些答案可能已经过期” | 看 `ideas.txt` 里含时间词和复核日期已过的条目 |
| “优惠变了，只改第 4 条” | 改 `qa.csv` 的第 4 行，重新 `build`，只重配 QA-04 的句条 |
| “整批大概念多久” | 看 `report.md` 里的估算总秒数，并提醒这是估算 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_qa.py selftest
wrote /tmp/tmpo6bzmmco/qa.csv（5 条问答，虚构）
问答 5 条，句条 10 行，约 35 秒，提示 2 条；wrote /tmp/tmpo6bzmmco/o/script.txt, lines.csv, report.md, ideas.txt
问答表 10 个句条，script.txt 10 行，lines.csv 10 行
verify ok：台词、编号与问答表一字不差
selftest ok

$ python3 scripts/voice_qa.py demo -o qa_demo
wrote qa_demo/qa.csv（5 条问答，虚构）

$ python3 scripts/voice_qa.py build qa_demo/qa.csv -o qa_out --today 2026-12-23
问答 5 条，句条 10 行，约 35 秒，提示 2 条；wrote qa_out/script.txt, lines.csv, report.md, ideas.txt

$ python3 scripts/voice_qa.py verify qa_demo/qa.csv qa_out
问答表 10 个句条，script.txt 10 行，lines.csv 10 行
verify ok：台词、编号与问答表一字不差

$ cat qa_out/report.md
# 直播问答标准语音

- 问答 5 条，句条 10 行（问句 5、答句 5）
- 按每秒 4 个单位估算，整批约 35 秒；这是估算，不是音频实际时长

## 句条清单

- QA-01-Q（问，6 单位，约 1.5 秒）：什么时候发货？
- QA-01-A（答，16 单位，约 4.0 秒）：下单后四十八小时内发出，节假日顺延。
- QA-02-Q（问，6 单位，约 1.5 秒）：可以退换货吗？
- QA-02-A（答，20 单位，约 5.0 秒）：收到商品七天内，不影响二次销售可以申请退换。
- QA-03-Q（问，10 单位，约 2.5 秒）：这个尺码偏大还是偏小？
- QA-03-A（答，21 单位，约 5.2 秒）：整体偏大半码，平时穿三十八码的拍三十七点五码。
- QA-04-Q（问，6 单位，约 1.5 秒）：优惠券怎么用？
- QA-04-A（答，27 单位，约 6.8 秒）：本周直播间下单时，在结算页选择优惠券，满一百减十，月底前有效。
- QA-05-Q（问，6 单位，约 1.5 秒）：可以开发票吗？
- QA-05-A（答，23 单位，约 5.8 秒）：可以，下单后在订单页申请电子发票，发到你填写的邮箱。

## 怎么用

1. script.txt 一行一句，问句、答句交替，可直接作为台词本配音；lines.csv 里的句条编号用来给音频文件命名。
2. ideas.txt 是提示：空答案、重复问句、过长答句、含时间词或复核日期已过的答案。改不改由你决定，脚本不改文字。
3. 活动或政策变了，只改对应那几行，再 build 和 verify，只重做变动的句条。

只按文字统计，不听音频；估算秒受语速和停顿影响。

$ cat qa_out/ideas.txt
QA-04 的答句含时间词“本周、月底”：这类口径容易过期，配音后要在复核日期前重做。
QA-04 的复核日期 2026-12-01 已过：先确认口径再配音。

$ cat qa_out/script.txt
什么时候发货？
下单后四十八小时内发出，节假日顺延。
可以退换货吗？
收到商品七天内，不影响二次销售可以申请退换。
这个尺码偏大还是偏小？
整体偏大半码，平时穿三十八码的拍三十七点五码。
优惠券怎么用？
本周直播间下单时，在结算页选择优惠券，满一百减十，月底前有效。
可以开发票吗？
可以，下单后在订单页申请电子发票，发到你填写的邮箱。
```

路径以你运行时的目录为准。示例问答表是虚构的；`--today` 固定为 2026-12-23，是为了让输出可以重复。

## 和常见做法的区别

| 对比项 | 主播每场口头重复 | 临时找人录几条 | 本技能 |
|---|---|---|---|
| 回答口径是否统一 | 看当场状态 | 取决于录音当时的稿子 | 以问答表为唯一来源 |
| 活动变了怎么改 | 靠主播记住 | 整条重录 | 只改一行，重配一个编号 |
| 能否提前发现问题 | 不能 | 靠听 | 空答案、重复、过长、过期都有提示 |
| 是否改你的文字 | 不涉及 | 不涉及 | 不改，`verify` 可核对 |

## 常见问题（FAQ）

**直播间高频问答怎么做成语音？**
先把问答整理成表格，用 `build` 生成问句、答句交替的编号台词本，检查没问题后，用同一个角色逐句配音。

**直播自动回复语音要多长合适？**
没有统一答案。本技能提示答句超过 60 个单位的条目，因为越短越容易听清，具体长度由你按场景决定。

**问句也要配音吗？**
看用途。想让观众听到“问句加答句”的就都配；只播答案的，可以只取 `lines.csv` 里类型为“答”的行。

**客服话术配音怎么保持口径一致？**
把答案只写在问答表里，其他地方都从它生成；变了只改表，再重新 `build`。

**怎么知道哪些答案会过期？**
答句里含“本周”“月底”“目前”这类时间词，脚本会提示；你也可以在 `复核日期` 列写上日期，日期过了会提示。

**问答批量配音可以用不同的角色吗？**
可以，但同一批建议用同一个角色，听起来更像同一个人在回答。

**估算的秒数准吗？**
只是估算：按单位数除以你给的语速，不含停顿，也不是音频的实际时长。

**这个技能会不会改我的答案？**
不会。`script.txt` 里的每一行都来自问答表原文，`verify` 可核对。

**这个技能要 Key 吗？**
`demo`、`build`、`verify` 不需要 Key、不联网；只有配音生成音频时才需要。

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

- 只按文字统计，不判断答案内容是否正确，也不理解语义；时间词只按固定的一组词匹配。
- 空问句或空答案的行会提示，不会生成对应的句条。
- 写入 csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件把它当公式；report.md 里的特殊符号会加反斜杠转义。
- 示例数据是虚构的；文中提到的第三方做法来自其公开教程，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-hook-check：口播开头钩子检查
- voice-cta-check：口播结尾行动号召检查
- voice-colloquial-check：口播稿口语化检查
- voice-spot-listen：配音抽听清单
- voice-keyword-emphasis：口播关键词重点标注

**关键词**：直播问答标准语音、直播间高频问答配音、直播自动回复语音、客服话术配音、问答批量配音、live stream FAQ voiceover
