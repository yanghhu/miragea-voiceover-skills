---
name: "subtitle-reading-speed"
description: "字幕阅读速度检查、字幕太快看不清怎么办、字幕每秒多少字合适的文字技能：给做教程、课程、口播和短视频的人用，解决“字幕一闪而过、观众来不及读”的问题；`scan` 读入 SRT，逐条计算每秒字数、单行最长字数和显示时长，写出 `cues.csv`、`flags.csv` 和 `report.md`；`extend` 只把过快字幕的结束时间往后延（不越过下一条），文字不动，仍不够的写入 `remaining.csv`；`verify` 核对输出与重新计算一致、原字幕没被改。阈值是可调的工作参考值，不是平台硬性规定；本地只用 Python 3.9+ 标准库，无需显卡，不联网。Subtitle reading speed check."
version: "1.0.0"
display_name: "字幕阅读速度检查｜字幕太快看不清自查"
display_name_en: "Subtitle Reading Speed Check"
description_zh: "字幕阅读速度检查：逐条算每秒字数、单行字数和显示时长，标出观众来不及读的字幕，可只延长结束时间并列出仍需精简的条目，原字幕不改，不联网，适合教程、口播、课程和短视频发布前自查。"
description_en: "Subtitle reading speed check for SRT: count characters per second, longest line and on-screen time for every cue, and list the cues viewers cannot finish reading. The extend command only moves end times later (never past the next cue) and lists cues that still need shorter text. Limits are your own working values, not a platform rule. Read-only on the input file. Runs offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕阅读速度检查", "字幕太快看不清", "字幕每秒多少字合适", "字幕一行多少字", "字幕显示时长", "字幕速度检查", "SRT字幕检查", "字幕读速", "subtitle reading speed", "subtitle CPS checker", "subtitles too fast to read"]
---

# 字幕阅读速度检查

![字幕阅读速度检查：字幕太快看不清自查](assets/cover.png)

字幕阅读速度检查是给做教程、课程、口播和短视频的人用的文字技能：解决字幕一闪而过、观众来不及读的问题，读入一份 SRT 或 WebVTT 字幕，逐条算出每秒字数、单行最长字数和显示时长，标出超过你设定阈值的字幕，还能只延长结束时间来缓解，原字幕不改，阈值是工作参考值，最终以人工判断为准。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。检查字幕本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

字幕阅读速度检查 = 一份 SRT 或 WebVTT 字幕 + `subtitle_speed.py scan` → `cues.csv`（每条的每秒字数、单行字数、时长）、`flags.csv`（超限条目和原因）和 `report.md`；`extend` 只延长结束时间并把延不够的写进 `remaining.csv`；`verify` 核对输出与重新计算一致、原字幕没被改。脚本不联网，不改原字幕，阈值是你可以调整的工作参考值。

## 字幕太快看不清怎么办：它解决什么问题

语音识别或手工切出来的字幕，常有几种毛病：一句十几个字只停了一秒多，观众读不完；单条字幕一行太长，要来回扫视；“好”这样的单字条只闪半秒；一条字幕挂着七八秒，画面早就换了。这些问题靠肉眼通读很难全部发现。本技能把每条字幕的字数和时长算出来，列成清单，让你只看有问题的几条。它不判断内容对错，也不会替你改写文字。

## 字幕每秒多少字合适

没有放之四海皆准的数字。不同平台、语种和观众（成人或儿童）的公开规范各不相同，脚本默认用每秒 9 个字、单行 16 个字、显示 0.8 到 7 秒作为起步的工作参考值，你可以用 `--max-cps`、`--max-cpl`、`--min-dur`、`--max-dur` 换成自己交付规范里的数字。字数按去掉空白后的字符数计，标点计入。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做教程、课程视频的人 | 发布前自查哪几条字幕太快，补时间或精简 |
| 做口播、短视频的人 | 自动识别的字幕切得碎，检查单字条和过长条 |
| 做字幕翻译的人 | 译文比原文长，译后检查读速是否超限 |
| 剪辑交付前质检的人 | 按交付规范里的数字跑一遍，留下清单 |

和同类技能的分工：subtitle-reflow 重新断行分条；subtitle-drift-check 检查时间轴漂移；subtitle-lead-tune 整体调字幕出现的提前量；subtitle-acceptance-sheet 交付前做整体体检。**字幕阅读速度检查解决的是观众读不读得完：每条字幕的字数除以时长。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕文件 | `cues.csv`：条号、起止秒、时长、字数、每秒字数、单行最长、备注 |
| 命令：`scan`、`extend`、`verify`、`demo`、`transcribe` | `flags.csv`：只列超限条目，写明原因和原文 |
| 四个阈值参数和 `--gap`（与下一条的最小间隔，默认 0.08 秒） | `report.md`、`extended.srt`（延长后的字幕）、`remaining.csv`（延不够的条目） |

已知限制：只数字符，不区分汉字、数字串、英文单词的实际阅读难度；不识别断句是否自然；`extend` 只往后延结束时间，后一条开始得太近就延不动，这些条目要靠精简文字或拆条解决。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_speed.py selftest
python3 scripts/subtitle_speed.py demo -o sp_demo
python3 scripts/subtitle_speed.py scan sp_demo/talk.srt -o sp_out
cat sp_out/flags.csv
python3 scripts/subtitle_speed.py verify sp_demo/talk.srt -o sp_out
```

示例字幕是虚构的。正式使用换成你自己的文件：

```bash
python3 scripts/subtitle_speed.py scan 我的字幕.srt -o sp_out
```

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

字幕如果是用官方客户端从音频识别出来的，识别完成后再检查：

```bash
python3 scripts/miragea_audio.py recognize --file 我的录音.wav --subtitle-format srt --wait --output 识别结果.srt
python3 scripts/subtitle_speed.py scan 识别结果.srt -o sp_out
```

## 分步工作流

![字幕阅读速度检查工作流](assets/workflow.png)

1. **准备**：拿到 SRT 或 WebVTT（UTF-8）；没有字幕就先用 `transcribe` 或官方客户端识别。
2. **scan 检查**：先用默认阈值跑一遍，看标出几条、最快多少。
3. **调阈值**：按你的交付规范改 `--max-cps` 等参数再跑，清单以自己的标准为准。
4. **extend 延长**：能延长的先延长，得到 `extended.srt`；延不够的看 `remaining.csv`。
5. **人工处理**：对剩下的条目精简文字或拆成两条，再对延长后的字幕重新 `scan`。
6. **verify 核对**：确认输出与重新计算一致、原字幕没被改，再留档。

## 场景示例

**场景一：课程视频发布前自查。** 示例 8 条字幕，默认阈值下标出 5 条：第 2 条 11.8 字/秒、第 4 条 15.6 字/秒、第 6 条只显示 0.55 秒、第 7 条单行 24 字、第 8 条显示 7.9 秒。其中第 2 条只要把结束时间延到 4.54 秒就达标，`extend` 会自动处理；第 4 条后面贴着下一条，延不动，写入 `remaining.csv`，需要精简成短句。

**场景二：按自己的规范放宽。** 短视频字幕每行可以长一点，用 `--max-cps 12 --max-cpl 20` 重新检查，清单会明显变短，用来对照自己交付规范里的数字。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “检查这份字幕有没有太快看不清的” | 运行 `scan`，汇报标出几条和最快多少 |
| “能延长的先帮我延长” | 运行 `extend`，汇报延了几条、还剩几条 |
| “我们规范是每秒 12 个字” | 加 `--max-cps 12` 重新运行 |
| “确认没改我的原字幕” | 运行 `verify`，汇报是否通过 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_speed.py selftest
已写出示例：/tmp/tmpcp89xrcr/talk.srt（虚构，8 条字幕课程口播，约 27 秒）
字幕 8 条，标出 5 条；最快 15.6 字/秒
  第 2 条：读速 11.8 字/秒
  第 4 条：读速 15.6 字/秒
  第 6 条：显示仅 0.55 秒
  第 7 条：单行 24 字
  第 8 条：显示 7.9 秒过长
明细见 /tmp/tmpcp89xrcr/o/cues.csv、flags.csv、report.md
核对通过：字幕 8 条，标出 5 条，原字幕未被修改（指纹 99d446f491497c86）
selftest ok

$ python3 scripts/subtitle_speed.py demo -o sp_demo
已写出示例：sp_demo/talk.srt（虚构，8 条字幕课程口播，约 27 秒）

$ python3 scripts/subtitle_speed.py scan sp_demo/talk.srt -o sp_out
字幕 8 条，标出 5 条；最快 15.6 字/秒
  第 2 条：读速 11.8 字/秒
  第 4 条：读速 15.6 字/秒
  第 6 条：显示仅 0.55 秒
  第 7 条：单行 24 字
  第 8 条：显示 7.9 秒过长
明细见 sp_out/cues.csv、flags.csv、report.md

$ cat sp_out/flags.csv
cue,start,seconds,chars,cps,longest_line,reason,text
2,3.10,1.10,13,11.8,13,读速 11.8 字/秒,今天我们要讲三件重要的事情
4,9.10,0.90,14,15.6,14,读速 15.6 字/秒,接下来检查所有字幕有没有错字
6,13.05,0.55,1,1.8,1,显示仅 0.55 秒,好
7,16.00,3.00,24,8.0,24,单行 24 字,最后导出成片，上传之前再完整看一遍，确认没有问题
8,19.10,7.90,4,0.5,4,显示 7.9 秒过长,谢谢大家

$ cat sp_out/report.md
# 字幕阅读速度检查报告

字幕 8 条（输入指纹 99d446f491497c86），标出 5 条；最快 15.6 字/秒，全片平均 4.3 字/秒。
阈值：读速 9 字/秒、单行 16 字、显示 0.8 到 7 秒（可用参数调整，均为工作参考值，不是平台硬性规定）。

- 第 2 条（3.1 秒起，13 字，1.1 秒）：读速 11.8 字/秒：今天我们要讲三件重要的事情
- 第 4 条（9.1 秒起，14 字，0.9 秒）：读速 15.6 字/秒：接下来检查所有字幕有没有错字
- 第 6 条（13.1 秒起，1 字，0.5 秒）：显示仅 0.55 秒：好
- 第 7 条（16.0 秒起，24 字，3.0 秒）：单行 24 字：最后导出成片，上传之前再完整看一遍，确认没有问题
- 第 8 条（19.1 秒起，4 字，7.9 秒）：显示 7.9 秒过长：谢谢大家

字数按去掉空白后的字符数，标点计入；读速过快可延长显示时间、精简文字或拆成两条，脚本只标记不改原字幕。

$ python3 scripts/subtitle_speed.py scan sp_demo/talk.srt -o sp_loose --max-cps 12 --max-cpl 20
字幕 8 条，标出 4 条；最快 15.6 字/秒
  第 4 条：读速 15.6 字/秒
  第 6 条：显示仅 0.55 秒
  第 7 条：单行 24 字
  第 8 条：显示 7.9 秒过长
明细见 sp_loose/cues.csv、flags.csv、report.md

$ python3 scripts/subtitle_speed.py extend sp_demo/talk.srt -o sp_fix
延长 2 条的结束时间，仍不够的 1 条（后一条开始太近）；文字未改动
  第 4 条：现 0.92 秒，需要 1.56 秒
已写出 sp_fix/extended.srt、remaining.csv

$ cat sp_fix/remaining.csv
cue,start,chars,seconds_now,seconds_needed,suggest
4,9.10,14,0.92,1.56,精简文字或拆成两条

$ python3 scripts/subtitle_speed.py verify sp_demo/talk.srt -o sp_out
核对通过：字幕 8 条，标出 5 条，原字幕未被修改（指纹 99d446f491497c86）

$ python3 scripts/subtitle_speed.py transcribe 我的录音.wav -o sp_in --dry-run
wrote sp_in/recognized.srt（8 条，示例字幕）  [dry-run：未调用接口]
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 肉眼通读 | 在线检查网页 | 本技能 |
|---|---|---|---|
| 是否要上传字幕 | 不涉及 | 多数在浏览器里或要上传 | 不联网，本地处理 |
| 能否自动延长时间 | 手动 | 多数只检查 | `extend` 只延结束时间，不动文字 |
| 阈值能否自己定 | 看人 | 常为固定档位 | 四个参数自己设 |
| 可重复核对 | 否 | 否 | `verify` 可核对 |
| 是否改原字幕 | 不涉及 | 不涉及 | 只读，另写文件 |

## 常见问题（FAQ）

**字幕阅读速度检查怎么做？**
准备一份 SRT 字幕，运行 `subtitle_speed.py scan 字幕.srt -o sp_out`，打开 `flags.csv` 看超限的几条。

**字幕太快看不清怎么办？**
先用 `extend` 把结束时间往后延；延不动的说明后一条贴得太近，需要精简文字或拆成两条。

**字幕每秒多少字合适？**
没有统一数字，要看平台、语种和观众。脚本默认每秒 9 个字只是起步的工作参考值，请换成你的交付规范里的数字。

**字幕一行多少字合适？**
同样看规范；默认单行 16 个字，用 `--max-cpl` 调整。单行太长可以拆成两行或两条。

**字幕最短、最长显示多久？**
默认 0.8 秒到 7 秒，用 `--min-dur`、`--max-dur` 调整；一闪而过的单字条和挂太久的长条都会被标出。

**会改我的字幕文字吗？**
不会。`scan` 只读原字幕；`extend` 只把结束时间往后延，文字一字不改，结果另写 `extended.srt`。

**要 Key 吗？**
检查字幕不需要 Key、不联网；只有用官方客户端把音频识别成字幕时才需要。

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

- 只检查和延长时间，不改写文字；字数按字符数计，不等于真实阅读难度。
- 阈值是工作参考值，不是平台硬性规定，请以你的交付要求为准。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）。
- 延长结束时间会让字幕多停留一会儿，发布前请再播放核对。
- 示例字幕是虚构的。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-reflow：重新断行分条
- subtitle-drift-check：检查字幕时间轴漂移
- subtitle-lead-tune：整体调字幕出现的提前量
- subtitle-split-merge：按时间拆分和合并字幕
- subtitle-acceptance-sheet：交付前给字幕做时间码体检

**关键词**：字幕阅读速度检查、字幕太快看不清、字幕每秒多少字合适、字幕一行多少字、subtitle reading speed
