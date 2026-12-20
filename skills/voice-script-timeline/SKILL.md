---
name: "voice-script-timeline"
description: "台词本估算时间轴、配音前估算时长和字幕草稿的文字技能：给做视频配音、对白广播剧、有声内容和口播的人用，解决“还没生成音频，不知道这段稿子要说多久、字幕时间轴没法先排”的问题；`plan` 读台词本（每行一句，可写“角色：台词”），按字数和标点停顿估算每句起止时间，输出 draft.srt（估算字幕）、timeline.csv、report.md（总时长和最长的句子）；`verify` 核对字幕文字与台词本逐行相同、时间递增；估算只是起点，生成真实配音后要用实际时长替换。脚本只做文字处理，不听音频，不联网，不调用接口；之后按账号里的角色逐句生成配音才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Estimate a script's timeline and subtitle draft before generating audio."
version: "1.0.1"
display_name: "台词本估算时间轴｜配音前按字数和标点估算每句起止时间，提前生成字幕草稿和总时长"
display_name_en: "Script Timeline Estimator"
description_zh: "台词本估算时间轴：给做视频配音、对白广播剧和有声内容的人，配音之前按字数和标点估出每句起止时间，提前写出字幕草稿和总时长，生成真实音频后再核对替换，整个过程不联网，无需显卡。"
description_en: "Script timeline estimator: before any audio exists, turn a script into an estimated subtitle draft and total running time from character counts and punctuation pauses, then replace it with real durations after generation. Offline text work only."
metadata:
  version: "1.0.1"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["台词本估算时间轴", "配音时长估算", "字数估算配音时长", "字幕草稿生成", "稿子要说多久", "对白时间轴估算", "配音前字幕时间轴", "estimate voiceover duration", "script to subtitle timing", "how long will my script take to read", "dialogue timeline estimate"]
---

# 台词本估算时间轴

![台词本估算时间轴：配音前按字数和标点估出每句起止时间](assets/cover.png)

台词本估算时间轴是配音前的文字技能：给做视频配音、对白广播剧和有声内容的人用，解决还没生成音频就不知道一段稿子要说多久、字幕时间轴没法先排的问题，让你给一份台词本，就按字数和标点停顿估出每句的起止时间，提前写出估算字幕草稿和总时长。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

台词本估算时间轴 = 台词本（每行一句）→ `voice_timeline.py plan` 按字数和标点停顿估算每句起止时间 → 得到 `draft.srt` 估算字幕和总时长 → `verify` 核对文字与台词本一致 → 生成真实配音后用实际时长替换；脚本本身不联网。

## 为什么要在配音前估时间

2026 年 12 月 18 日 ElevenLabs 在 Dubbing v2.5 里把时长约束放进了翻译环节，目标是让译文说出来的长度和原句窗口更接近；同一周 Gradium 的全双工对话模型也在强调谁什么时候开口。无论用哪家的声音，做视频和对白的人都会先问一句：这份稿子大概要说几分钟？字幕大概怎么排？本技能给的是最朴素的办法：数字数，加上标点的停顿，估出一条时间线。它不听音频，不理解语气，也不是对任何厂商功能的复刻，所以结果只能当草稿。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做视频配音的人 | 稿子写完先估总时长，判断要不要删减 |
| 做对白广播剧、有声书的人 | 先排出每句的大致位置，再逐句生成 |
| 做口播、短视频的人 | 提前写字幕草稿，对着画面排镜头 |
| 做字幕生成的人 | 没有音频时先给剪辑一份估算时间轴 |

和同类技能的分工：voice-length-budget 在文字阶段看每句有没有超出你给定的时间窗口；voice-slot-fit 在音频生成后测量每句的实际长度；voice-turn-gap 检查已有字幕里对白的接话间隔。**台词本估算时间轴发生在还没有任何时间和音频的时候，只负责从零估出一条时间线。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 台词本：每行一句，可写“角色：台词”，空行和 # 开头的行跳过 | `draft.srt`（估算字幕，与台词本逐行对应） |
| 可调参数：`--cps` 每秒几个字，`--gap` 行间空隙，`--min-dur` 每行最短秒数 | `timeline.csv`（起止秒、估算时长、字数）、`report.md`（总时长、最长的 3 句） |

## 规则说明

1. 空格和标点不算字数，其余每个字符计一个字，按 `--cps`（默认每秒 4.5 字）换算成基础时长。
2. 逗号、顿号、分号、冒号、句号、问号、感叹号、省略号和破折号各加一小段固定停顿。
3. 每行至少 `--min-dur` 秒，行与行之间留 `--gap` 秒空隙，时间从 0 开始往后排。
4. 默认数值只是起点：请用你自己生成过的一段真实配音算出每秒多少字，再用 `--cps` 改过来。
5. 全部是规则估算，不会听任何音频，不保证和真实配音一致。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_timeline.py selftest
python3 scripts/voice_timeline.py demo -o tl_demo
python3 scripts/voice_timeline.py plan tl_demo/script.txt -o tl_out
python3 scripts/voice_timeline.py verify tl_demo/script.txt -o tl_out
cat tl_out/report.md
cat tl_out/draft.srt
```

示例台词本是虚构的。正式使用：先看账号里有哪些角色，没有就先创建（本人或已获授权的录音）：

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

把自己的台词本准备好，再估算：

```bash
python3 scripts/voice_timeline.py plan 我的台词本.txt -o tl_out --cps 4.2
```

打开 `report.md` 看总时长，打开 `draft.srt` 给剪辑软件做估算字幕；然后按账号里的角色逐句生成配音（生成时按账号规则计费），拿到真实时长后，用 voice-slot-fit 核对每句，再把真实时间替换进字幕。

## 分步工作流

![台词本估算时间轴工作流](assets/workflow.png)

1. **整理台词本**：每行一句，需要时写成“角色：台词”。
2. **plan**：按字数和标点估算每句起止时间。
3. **看 report.md**：总时长和最长的句子一目了然。
4. **调参数**：用真实配音校准每秒字数，重新 plan。
5. **verify**：确认字幕文字与台词本逐行相同。
6. **生成配音后替换**：用真实音频时长替换估算时间。

## 场景示例

**场景一：两人对话节目稿。** `script.txt` 是 6 行虚构对话。`plan` 估出总时长约 29.5 秒，第 2 行最长约 6.5 秒；总时长超出你的节目时长时，先回头删减台词。

**场景二：口播短视频稿。** 没有“角色：”的整篇口播，每行一句也能用。先用默认值估一遍，等第一段真实配音生成后，量出实际时长，反推每秒字数，用 `--cps` 改好再重新估算整篇。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份稿子大概要说多久” | 运行 `plan`，读 `report.md` 告诉你总时长 |
| “先给我一份估算字幕” | 把 `draft.srt` 交给你，并说明这是估算 |
| “我这个声音说得慢一点” | 用你给的每秒字数重新 `plan --cps` |
| “确认字幕文字没有改动” | 运行 `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_timeline.py selftest
已写出示例：/tmp/tmp56aphhcl/script.txt（虚构的两人对话）
核对通过：6 条文字与台词本逐行相同，时间递增，与重新估算一致
selftest ok

$ python3 scripts/voice_timeline.py demo -o tl_demo
已写出示例：tl_demo/script.txt（虚构的两人对话）

$ python3 scripts/voice_timeline.py plan tl_demo/script.txt -o tl_out
共 6 行，估算总时长约 29.5 秒
估算字幕见 tl_out/draft.srt；明细见 tl_out/timeline.csv

$ python3 scripts/voice_timeline.py verify tl_demo/script.txt -o tl_out
核对通过：6 条文字与台词本逐行相同，时间递增，与重新估算一致

$ cat tl_out/report.md
# 台词本估算时间轴报告

共 6 行，估算总时长约 29.5 秒（0 分 29 秒）。参数：每秒 4.5 字，行间空隙 0.40 秒，每行至少 1.0 秒。

最长的 3 行：

- 第 2 行 约 6.5 秒：今天我们聊聊，怎么在配音之前，先估一估一段稿子要说多久。
- 第 6 行 约 5.8 秒：只是估算，真正生成之后，要用实际音频的长度去核对。
- 第 4 行 约 5.7 秒：对。逗号、句号都要留一点停顿，所以不能只看字数。

这是按字数和标点估算的时间，不是实测。生成配音后，用真实音频时长替换，再核对。

$ cat tl_out/draft.srt
1
00:00:00,000 --> 00:00:03,370
小林：大家好，欢迎来到今天的节目。

2
00:00:03,770 --> 00:00:10,270
阿哲：今天我们聊聊，怎么在配音之前，先估一估一段稿子要说多久。

3
00:00:10,670 --> 00:00:13,840
小林：先数字数，再看标点，对吗？

4
00:00:14,240 --> 00:00:19,990
阿哲：对。逗号、句号都要留一点停顿，所以不能只看字数。

5
00:00:20,390 --> 00:00:23,280
小林：那我估出来的时间准不准？

6
00:00:23,680 --> 00:00:29,520
阿哲：只是估算，真正生成之后，要用实际音频的长度去核对。
```

路径以你运行时的目录为准。示例台词本是虚构的。

## 和常见做法的区别

| 对比项 | 自己心算 | 直接生成再看时长 | 本技能 |
|---|---|---|---|
| 生成前能否知道总时长 | 很粗 | 不能 | 能给出估算 |
| 是否产生配音费用 | 不涉及 | 会 | 不会，纯文字处理 |
| 能否得到字幕草稿 | 要手排 | 要等音频 | 直接得到 `draft.srt` |
| 是否改动台词 | 不涉及 | 不涉及 | 不改台词，`verify` 可证明 |

## 常见问题（FAQ）

**配音时长怎么估算？**
数台词的字数（不含标点和空格），除以每秒字数，再加上标点的停顿；本技能的 `plan` 就是这样算的。

**一段稿子要说多久才能读完？**
先运行 `plan` 看 `report.md` 里的总时长；默认每秒 4.5 字只是起点，要用你自己的声音校准。

**怎么在没有音频时生成字幕草稿？**
`plan` 会输出 `draft.srt`，文字与台词本逐行对应，时间是估算的，等真实配音生成后再替换。

**估算时间准不准？**
只是按字数和标点算的，不听音频，语速、语气和声音不同都会有差别，请用实际音频核对。

**每秒几个字怎么设？**
先生成一小段真实配音，量出时长，用字数除以时长，再用 `--cps` 传进去重新估算。

**台词本一定要写角色名吗？**
不用。没有“角色：”的整篇口播每行一句也能估算；写了角色，字幕里会保留。

**估算字幕能直接上线吗？**
不能，它只是草稿；上线前请用真实配音的时间轴替换并核对。

**这个技能要 Key 吗？**
`plan`、`verify`、`demo` 不需要 Key，不联网；之后逐句生成配音时才需要。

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

- 写入 timeline.csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件把它当公式；report.md 里的特殊符号会加反斜杠转义。
- 只按字数和标点估算，不理解语气，也不会听音频；多音字、数字读法、语速都会影响真实时长。
- 英文、数字按字符计数，估得会偏差较大，请自己调 `--cps` 并核对。
- 每行必须是一句或一小段，太长的行请先拆开。
- 示例台词本是虚构的，用于演示流程。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-length-budget：配音文字阶段的时长预算
- voice-slot-fit：配音生成后逐句核对时长
- voice-turn-gap：对白接话间隔核对
- subtitle-drift-check：字幕时间漂移检查
- ai-subtitle-generator：AI字幕生成

**关键词**：台词本估算时间轴、配音时长估算、字数估算配音时长、字幕草稿生成、稿子要说多久、estimate voiceover duration
