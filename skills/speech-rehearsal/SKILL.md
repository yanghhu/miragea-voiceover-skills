---
name: "speech-rehearsal"
description: "演讲稿试讲、讲稿朗读、述职报告试讲音频技能：给要上台汇报、年会发言、竞聘演讲的人用，解决“稿子写好了不知道读出来多长、节奏和停顿对不对”的问题；讲稿用 `## 小节标题` 分节、每行一段，`check` 先按字数估算每节和全文时长，提示过长的句子、长数字和英文缩写；`build` 用账号里的一个角色逐句朗读，小节之间留停顿，生成 rehearsal.wav 整篇试讲音频、sections 分节音频和 cue_card.md 时间卡，`--minutes` 按目标分钟数估算并调语速（限制在 0.8–1.4 倍）；`template` 生成起步讲稿。只做朗读试听和时间统计，不评价内容、不做演讲教练、不改变任何人的声音；角色须是你本人或已获授权的声音。本地只用 Python 3.9+ 标准库，无需显卡，`--dry-run` 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Speech rehearsal audio: one role reads the script, with a time card per section."
version: "1.0.0"
display_name: "演讲稿试讲｜讲稿朗读·停顿·小节时间卡"
display_name_en: "Speech Rehearsal · Listen-Through with Time Card"
description_zh: "演讲稿试讲：把述职、发言、年会讲稿按小节写好，用账号里的一个角色逐句朗读，小节之间留停顿，生成整篇试讲音频和每节起止时间卡，可按目标分钟数调语速，改稿只重读改动句，本地运行无需显卡。"
description_en: "Speech rehearsal: write a talk in sections, have one account role read it sentence by sentence with pauses between sections, and get a listen-through audio file plus a time card of every section. Optional target length. Local, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["演讲稿试讲", "讲稿朗读", "述职报告试讲", "AI朗读演讲稿", "演讲稿多长时间", "年会发言稿试讲", "讲稿时长估算", "小节时间卡", "speech rehearsal", "read my speech aloud", "speech timing", "presentation script audio", "script read-through"]
---

# 演讲稿试讲

![演讲稿试讲：分小节朗读讲稿，输出试讲音频和小节时间卡](assets/cover.png)

演讲稿试讲是上台前把讲稿读给自己听的配音技能：给要述职、发言、年会致辞的人用，解决稿子读出来多长、节奏和停顿对不对、哪一节太长的问题，用账号里的一个角色逐句朗读，生成整篇试讲音频和每节起止时间的时间卡，无需显卡。

## 一句话定义

演讲稿试讲 = 讲稿（`## 小节标题` + 每行一段）→ `speech_rehearsal.py check` 估算时长并提示问题 → `speech_rehearsal.py build` 用一个角色逐句朗读 → `rehearsal.wav` 试讲音频 + `cue_card.md` 时间卡 + `sections/` 分节音频。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 年底述职、工作汇报的人 | 五分钟的汇报稿，先听一遍看有没有超时 |
| 年会、婚礼、毕业致辞的人 | 发言稿写好后听节奏，找出读起来拗口的地方 |
| 竞聘、答辩、路演的人 | 每一节有时间限制，用时间卡对照各节长短 |
| 做培训、讲课的人 | 讲稿按章节分开试讲，改一节只重听一节 |
| 想练习脱稿的人 | 先听音频跟读，再自己读 |

和同系列技能的分工：整篇文章转音频用文章转音频；按秒卡点配视频用时间轴配音；逐句检查读音用读音校对。**演讲稿试讲专门处理“一篇讲稿、一个声音、关心总时长和每节时长”的试听场景**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 讲稿 `speech.txt` | 小节标题与每节段落 |
| `check` | 屏幕上每节估算时长、字数、提示 |
| `build -o 目录` | `rehearsal.wav` 整篇音频、`sections/` 分节 WAV、`cue_card.md` 时间卡、`info.json` |

## 文件格式

讲稿，`## ` 开头是小节标题，下面每行一段，单个 `#` 开头的行是注释：

```text
# 年终述职讲稿示例：用 ## 开头写小节标题，小节里每段一行；目标时长用 --minutes 指定
## 开场
各位领导、各位同事，大家好。我是运营组的小林，今天用一分钟汇报今年的工作。
## 本年成绩
今年我们把用户回访从每月一次改成每周一次，投诉处理时间明显缩短。新上线的自助问答覆盖了 2000 多个常见问题，客服同事轻松了不少。
## 遇到的问题
也有做得不够的地方：活动高峰期人手紧，回复不够及时；部分数据口径不统一，月底对账花了很多时间。
## 明年计划
明年我们打算做三件事：第一，把回访话术固定下来；第二，统一数据口径；第三，高峰期提前排班。
## 结尾
我的汇报到这里，谢谢大家，欢迎批评指正。
```

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/speech_rehearsal.py selftest
python3 scripts/speech_rehearsal.py check examples/speech.txt --minutes 1
python3 scripts/speech_rehearsal.py build examples/speech.txt -o test/out --dry-run --minutes 1
python3 scripts/speech_rehearsal.py template -o test/mine
```

换成自己的讲稿：先看账号里有哪些角色，选一个自己的，再去掉 `--dry-run`。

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

正式试讲：

```bash
python3 scripts/speech_rehearsal.py build 我的讲稿.txt -o out --voice 我的声音 --minutes 5
```

## 分步工作流

![演讲稿试讲工作流](assets/workflow.png)

1. **写讲稿**：`template` 生成起步文件，用 `## 小节标题` 分节，每行一段，句子尽量短。
2. **check**：看每节估算时长，处理被提示的长句、长数字和英文缩写。
3. **build**：用你自己的角色逐句朗读，小节间自动留停顿；有目标时长就加 `--minutes`。
4. **看时间卡**：打开 `cue_card.md`，对照每节起止时间和每分钟字数，找出偏长的小节。
5. **改稿再试**：改完重跑 `build`，没改的句子读缓存，只重新朗读改动的句子。
6. **上台前**：对着 `rehearsal.wav` 跟读几遍，再自己脱稿练。
7. **标注**：如果把试讲音频用于对外发布，按平台要求标注 AI 生成内容。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我听听这篇述职稿读出来多长” | `check` 看估算，再 `build` 得到真实时长 |
| “要控制在五分钟” | 加 `--minutes 5`，看 `cue_card.md` 的全长，超了就删减 |
| “哪一段太长” | 看 `cue_card.md` 每节时间和每分钟字数 |
| “只改了第三段” | 改讲稿后重跑，其余句子读缓存 |
| “别联网” | 加 `--dry-run`，只生成占位提示音 |

## dry-run 实际输出

```text
$ python3 scripts/speech_rehearsal.py selftest
4 个小节 → /tmp/tmpmjk5d83j/o/rehearsal.wav（全长 0:23）+ sections/ + cue_card.md  [dry-run：占位提示音，未调用接口]
selftest ok

$ python3 scripts/speech_rehearsal.py check examples/speech.txt --minutes 1
5 个小节，共 189 字，估算总长 0:45（按字数估算，参考值）
  01 开场  32 字  估算 0:08
  02 本年成绩  60 字  估算 0:14
  03 遇到的问题  42 字  估算 0:10
  04 明年计划  38 字  估算 0:09
  05 结尾  17 字  估算 0:04
目标 1.0 分钟：估算需要语速约 0.75 倍；build 会取 0.80（限制在 0.8–1.4，自定默认值）
  提示：比目标短很多，可以补充内容，不建议放慢到不自然
检查完成：没有发现需要处理的地方（估算值，以 build 后的 cue_card.md 为准）

$ python3 scripts/speech_rehearsal.py build examples/speech.txt -o test/out --dry-run --minutes 1
5 个小节 → test/out/rehearsal.wav（全长 0:52）+ sections/ + cue_card.md  [dry-run：占位提示音，未调用接口]

$ python3 scripts/speech_rehearsal.py template -o test/mine
已写入 test/mine/speech.txt：把小节和段落换成你自己的讲稿
```

## 和常见做法的区别

| 对比项 | 自己对着稿子默读 | 通用文字转语音 | 本技能 |
|---|---|---|---|
| 听整体节奏 | 容易跳读 | 一整段，难定位 | 分小节，每节单独成文件 |
| 知道每节多长 | 要掐表 | 只有总长 | `cue_card.md` 给出每节起止和字数 |
| 目标时长 | 靠感觉 | 不涉及 | `--minutes` 估算并调语速 |
| 改一段 | 全部重读 | 全部重来 | 按句缓存，只重读改动的句子 |

## 常见问题（FAQ）

**演讲稿多长时间能读完？**
用 `check` 看按字数的估算，再用 `build` 生成试讲音频，`cue_card.md` 里的全长就是该声音朗读的实际时长；你本人的语速会有差别，上台前仍要自己读一遍。

**AI朗读演讲稿可以用来练习吗？**
可以。先听音频的节奏和停顿，再跟读，最后脱稿；音频只是参照，不评价你的内容，也不替代彩排。

**述职报告怎么控制在规定时间内？**
用 `--minutes` 指定目标分钟数，`check` 会告诉你估算需要的语速倍数；如果需要加速到很多倍才放得下，说明稿子太长，应先删减，而不是一味提速。

**年会发言稿试讲要注意什么？**
分小节写，句子写短，数字和英文缩写确认读法；看 `check` 的提示，听 `sections/` 里每一节的节奏。

**讲稿里的数字和英文缩写怎么读？**
`check` 会提示长数字和英文缩写，让你提前确认读法；需要纠正读音时可以改写成口语写法，或配合读音校对技能。

**试讲音频是真人声音吗？**
不是。用的是账号里已有的角色，也就是你本人或已获授权的声音；对外发布时要按平台要求标注 AI 生成内容。

**需要联网和 Key 吗？**
`selftest`、`check`、`template` 和 `build --dry-run` 都不联网；正式朗读要 Key，并按账号规则计费。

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

- `check` 的时长按字数估算，是参考值，不是实测；以 `build` 后 `cue_card.md` 的时间为准。
- 只做朗读试听和时间统计：不评价讲稿内容、不给演讲教练建议、不识别你本人的朗读。
- 一次只用一个角色；多人对话请用其他多角色技能。
- 语速限制在 0.8–1.4 倍是本技能自定的默认值，不是行业标准；可用 `--speed` 直接指定。
- 角色必须已在账号里；本技能不提供角色，也不做变声。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Speech rehearsal**: a script with `## Section` headings and one paragraph per line; `speech_rehearsal.py check` estimates the length of every section and flags very long sentences, long digit strings and English abbreviations.
- `speech_rehearsal.py build` reads every sentence with one account role, leaves a pause between sections and writes `rehearsal.wav`, `sections/` and `cue_card.md` (start, end and characters per minute of each section); `--minutes` fits the speed to a target length within 0.8 to 1.4. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- Listen-through and timing only: no content grading, no coaching, no voice changing; use roles that are yours or authorised.

**关键词**：演讲稿试讲、讲稿朗读、述职报告试讲、AI朗读演讲稿、演讲稿多长时间、年会发言稿试讲、讲稿时长估算、speech rehearsal
