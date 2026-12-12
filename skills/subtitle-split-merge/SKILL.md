---
name: "subtitle-split-merge"
description: "字幕拆分合并、SRT字幕拆分与合并技能：给长视频、直播回放、会议录音的字幕太长（平台限制时长、要分集上传、要给每个切片配字幕）的人用，解决“一份几小时的SRT要拆成每10分钟一份”“只想要某一段的字幕且从0秒开始”“上集下集的字幕要接成一份”“拆开后时间轴对不上视频”的问题；`info` 看条数、总长和最长间隔；`split` 按每N秒或指定切点拆分，每条字幕按开始时间归入一段、不会被切断，每份从00:00:00重新开始，也可用 --keep-timecode 保留原时间码，写出 split_report.csv；`cut` 截取某个时间范围，跨边界的字幕被截短；`join` 把多个SRT按顺序接成 joined.srt，可用 --lengths 填每集视频的真实时长，也可用 --gap 留间隔，写出 join_report.csv。每个输出文件都会回读核对条数、文字和时间，不一致就停止。`transcribe` 可用官方客户端的识别能力先出一份SRT。它不改文字、不翻译、不做对齐，条数一致只代表没丢字幕。本地需要 Python 3.9+ 标准库，无需显卡，selftest、demo、info、split、cut、join 不需要 Key。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Subtitle split and merge: split, cut and join SRT files with read-back verification."
version: "1.0.0"
display_name: "字幕拆分合并｜长SRT按时间切段·截取一段·多集拼接"
display_name_en: "Subtitle Split and Merge · SRT Cut, Join"
description_zh: "字幕拆分合并：把长SRT字幕按时间拆成几份、截取其中一段或把多份拼成一条时间轴；每条字幕不被切断，每份从零开始，写完回读核对条数和时间；不改文字不翻译，本地运行，无需显卡，可离线。"
description_en: "Subtitle split and merge: split a long SRT into parts by time, cut one range, or join several files on one timeline. Cues are never cut in half, every part restarts at zero, and each file is read back and verified. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕拆分合并", "SRT字幕拆分", "长字幕按时间切段", "SRT字幕截取一段", "多集字幕合并成一份", "直播回放字幕分段", "字幕时间轴从零开始", "subtitle split and merge", "split SRT file by time", "cut SRT subtitle range", "merge SRT files with offset", "split long subtitle file"]
---

# 字幕拆分合并

![字幕拆分合并：长 SRT 拆分、截取、拼接](assets/cover.png)

字幕拆分合并是把长 SRT 字幕按时间拆开、截取或拼接的技能：给长视频、直播回放、多集内容的字幕要分段上传或合成一份的人用，解决一份几小时的字幕要拆成每十分钟一份、只要某一段字幕且要从零秒开始、上下集字幕要接成一份的问题，每条字幕不被切断，每份回读核对条数和时间，不改文字，本地完成。

## 一句话定义

字幕拆分合并 = 一份 SRT（或多份）→ `subtitle_split.py` 的 `split`、`cut`、`join` → 拆好、截好或接好的 SRT 加一份 CSV 报告；每条字幕只归入一个部分、不会被切断，每个输出文件写完立刻回读，条数、文字和时间对得上才算完成。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 直播回放和长视频的剪辑 | 几小时的字幕太长，按每十分钟一份拆开，分别配给每个切片 |
| 做课程、讲座分集的人 | 一份总字幕拆成每集一份，每集从零秒开始 |
| 只需要某一段的人 | 截取精彩片段对应的字幕，从 00:00:00 重新开始，直接配短视频 |
| 把上下集合成一个文件的人 | 两集或多集字幕接成一份，按真实视频时长错开 |
| 用识别接口得到长字幕的人 | 长音频识别出一份大 SRT，再按需要切成小份 |

和同类技能的分工：字幕关键词切片管按关键词找片段并剪视频；字幕修复管 SRT 打不开、编号乱；多语言字幕交付包管多份语言字幕的验收；**字幕拆分合并只管一件事：字幕文件本身按时间拆开、截取、接起来，时间轴不乱**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 SRT 加 `split --every 秒数` 或 `--at 切点` | `名称.part01.srt`、`part02.srt` ……，每份从 00:00:00 开始；`split_report.csv` 写每段的首末条号、条数和起止时间 |
| 一份 SRT 加 `cut --start --end` | `名称.cut.srt`：范围内的字幕，跨边界的被截短 |
| 多份 SRT 加 `join` | `joined.srt` 和 `join_report.csv`，每份的起点和终点 |
| 一份 SRT 加 `info` | 一行：条数、第一条开始、最后一条结束、最长间隔 |
| 没有字幕、只有音视频 | `transcribe` 用识别接口先出 `transcript.srt` |

## 规则说明

- **时间写法**：秒数（`90`）、`1:30`、`1:30.5` 或 `0:01:30` 都可以。
- **split**：每条字幕按“开始时间落在哪一段”归入那一段，所以一条跨过切点的字幕留在前一段，不会被切成两半；默认每份从 00:00:00 重新开始，需要保留原时间码加 `--keep-timecode`；某段没有字幕会提示并跳过。拆完会核对各段条数之和等于原文件条数。
- **cut**：范围内的字幕全部保留，跨过起点或终点的字幕被截短到范围内；默认从 00:00:00 重新开始。
- **join**：第二份从第一份最后一条的结束时间之后开始；如果视频比字幕长，用 `--lengths` 按顺序给每个视频的真实秒数，`--gap` 再加间隔。
- **回读核对**：每个写出的文件重新读一遍，条数、文字和时间（1 毫秒内）必须和写入前一致，否则停止。
- **不做的事**：不改字、不翻译、不重新对齐时间轴；条数一致只说明没有丢字幕，不说明字幕和画面同步。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_split.py selftest
python3 scripts/subtitle_split.py demo -o split_demo
python3 scripts/subtitle_split.py info split_demo/demo_long.srt
```

换成自己的文件：把 `split_demo/demo_long.srt` 换成你的 SRT 路径。`info`、`split`、`cut`、`join` 只处理本地文件，不联网，不改原文件；只有 `transcribe` 调用识别接口，需要 Key。

拆成几份、截取一段、两份拼成一份：

```bash
python3 scripts/subtitle_split.py split split_demo/demo_long.srt -o split_out --every 20
cat split_out/split_report.csv
python3 scripts/subtitle_split.py cut split_demo/demo_long.srt -o cut_out --start 0:10 --end 0:20
python3 scripts/subtitle_split.py join split_demo/demo_a.srt split_demo/demo_b.srt -o join_out --gap 1
cat join_out/join_report.csv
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

```bash
python3 scripts/miragea_audio.py capabilities
python3 scripts/subtitle_split.py transcribe 你的视频.mp4 -o split_in --dry-run
```

正式识别：`python3 scripts/subtitle_split.py transcribe 你的视频.mp4 -o split_in`，得到 `split_in/transcript.srt`，再用 `split` 或 `cut` 处理。

## 分步工作流

![字幕拆分合并工作流](assets/workflow.png)

1. **info**：先看条数、总长和最长间隔，决定怎么切。
2. **split 或 cut**：整份拆成多段用 `split`（每 N 秒或指定切点），只要一段用 `cut`。
3. **join**：需要合成一份时，按顺序列出文件；视频时长和字幕末尾不同就加 `--lengths`。
4. **核对**：看屏幕上的条数和时间，再打开 `split_report.csv` 或 `join_report.csv`。
5. **配回视频**：每份字幕和对应切片视频一起使用；字幕和画面是否同步以播放器里看到的为准。

命令清单见 `examples/notes.txt`，文件命名示例：

```text
long.srt
long.part01.srt
long.part02.srt
ep01.srt
ep02.srt
joined.srt
```

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份字幕有多长？” | `info`，报条数、总长、最长间隔 |
| “按每十分钟拆开” | `split --every 600` |
| “在 12 分钟和 30 分钟处切开” | `split --at 12:00,30:00` |
| “只要 5 分钟到 8 分钟那段” | `cut --start 5:00 --end 8:00` |
| “上下集接成一份” | `join 上集.srt 下集.srt`，有视频时长就加 `--lengths` |

## dry-run 实际输出

```text
$ python3 scripts/subtitle_split.py selftest
selftest ok

$ python3 scripts/subtitle_split.py demo -o split_demo
wrote split_demo（demo_long.srt 8 条、demo_a.srt 3 条、demo_b.srt 2 条，示例字幕）

$ python3 scripts/subtitle_split.py info split_demo/demo_long.srt
demo_long.srt：8 条，第一条开始 00:00:00,000，最后一条结束 00:00:40,000，最长间隔 3.0 秒（出现在第 6 条之前）

$ python3 scripts/subtitle_split.py split split_demo/demo_long.srt -o split_out --every 20
demo_long.part01.srt  第 1–5 条，共 5 条，00:00:00 到 00:00:23
demo_long.part02.srt  第 6–8 条，共 3 条，00:00:04 到 00:00:20
共拆成 2 段，合计 8 条，与原文件一致；报告 split_out/split_report.csv

$ cat split_out/split_report.csv
﻿段,首条,末条,条数,开始,结束,文件
1,1,5,5,00:00:00,00:00:23,demo_long.part01.srt
2,6,8,3,00:00:04,00:00:20,demo_long.part02.srt

$ python3 scripts/subtitle_split.py cut split_demo/demo_long.srt -o cut_out --start 0:10 --end 0:20
demo_long.cut.srt：3 条（其中 2 条在边缘被截短），范围 00:00:10 到 00:00:20，从 00:00:00 重新开始

$ python3 scripts/subtitle_split.py join split_demo/demo_a.srt split_demo/demo_b.srt -o join_out --gap 1
demo_a.srt：3 条，放在 00:00:00 之后，到 00:00:09
demo_b.srt：2 条，放在 00:00:10 之后，到 00:00:16
合并后共 5 条，写入 join_out/joined.srt；报告 join_out/join_report.csv

$ cat join_out/join_report.csv
﻿文件,条数,起点,终点
demo_a.srt,3,00:00:00,00:00:09
demo_b.srt,2,00:00:10,00:00:16

$ python3 scripts/subtitle_split.py transcribe 你的视频.mp4 -o split_in --dry-run
wrote split_in/transcript.srt（8 条，示例字幕）  [dry-run：未调用接口]
```

示例字幕只用来演示流程，换成自己的文件后以你的文件为准。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 文本编辑器手动剪 | 只用视频软件导出 | 本技能 |
|---|---|---|---|
| 时间轴整体平移 | 每条手改 | 不一定支持 | 拆出的每份自动从零开始 |
| 字幕条被切断 | 容易 | 看软件 | 不会，按开始时间归段 |
| 合并后时间对不对 | 要自己算偏移 | 不适用 | 按末条结束或真实时长接 |
| 写完是否核对 | 没有 | 没有 | 回读条数、文字和时间 |

## 常见问题（FAQ）

**怎么把一个很长的 SRT 字幕文件按时间拆成几份？**
运行 `split`，写 `--every 600` 表示每十分钟一份，或 `--at 12:00,30:00` 指定切点。每份从 00:00:00 开始，并附 `split_report.csv`。

**拆开后的字幕时间轴要不要从零开始？**
配切片视频时通常要从零开始，这是默认。想保留原视频里的时间码，加 `--keep-timecode`。

**怎么只截取字幕里的一段？**
用 `cut --start 5:00 --end 8:00`。范围内的字幕保留，跨过边缘的会被截短，默认从零秒重新开始。

**怎么把两集或多集的 SRT 合并成一个文件？**
用 `join 第一集.srt 第二集.srt -o 输出文件夹`。第二集接在第一集之后；如果视频比字幕长，加 `--lengths 600,480` 按真实秒数错开。

**一条字幕正好跨过切点会被切成两半吗？**
不会。每条字幕按开始时间归入一段，跨过切点的那条留在前一段，所以文字不会被拆开。

**会改字幕文字或自动翻译吗？**
不会。只改时间的位置和归段，文字原样保留，写出后还会回读核对。

**需要 Key 和显卡吗？**
`selftest`、`demo`、`info`、`split`、`cut`、`join` 不需要 Key，也不需要显卡；只有 `transcribe` 用官方客户端的识别能力，需要 Key，按账号规则计费。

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

- 只处理 SRT，编码需为 UTF-8 或 GB18030；输出为 UTF-8。
- 本技能只移动和归段，不重新对齐：如果原字幕和视频本来就不同步，拆开后仍然不同步，请先处理时间偏差。
- 拆出的字幕要配同样切法的视频切片，切点相差几秒会造成整体偏移。
- 字幕涉及他人内容时请先确认有授权。AI 生成或识别的字幕、配音请按平台要求做好标识。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Subtitle split and merge**: `subtitle_split.py split` breaks a long SRT into parts every N seconds or at chosen points, `cut` keeps one time range, and `join` chains several SRT files on one timeline (optionally by real media length). Cues are assigned by start time and never cut in half, every part restarts at zero, and each output is read back and verified. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It does not change text, translate or re-align; matching cue counts only mean no cue was lost.

**关键词**：字幕拆分合并、SRT字幕拆分、长字幕按时间切段、SRT字幕截取一段、subtitle split and merge、split SRT file by time、cut SRT subtitle range、merge SRT files with offset
