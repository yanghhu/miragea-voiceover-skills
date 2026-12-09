---
name: "talking-head-rough-cut"
description: "口播粗剪、口播视频去口癖、口播剪辑清单技能：给录口播、网课和访谈的创作者用，解决“一遍录了好几次不知道删哪句”“嗯啊呃占了不少时间”“中间停了十几秒要手动找”的问题；`transcribe` 用官方客户端把音视频识别成 SRT（`--dry-run` 给出示例口播字幕）；`check` 先预览：整条只有语气词的字幕、紧挨着又说了一遍的重录句（保留后一遍）、两句之间过长的停顿，不写文件；`cutlist` 写出 `cutlist.csv`（删哪段、为什么）、`keep.csv`（保留哪段、剪后从几秒开始）、`subtitles_cut.srt`（字幕改成剪后的时间轴）和 `cut_report.md`；字幕条内夹着的语气词只列出来让你自己听，不自动删。粒度是一条字幕，时间只来自字幕，不看音频、不剪视频、不判断内容好坏，语气词表和长停顿阈值可自己改。本地只用 Python 3.9+ 标准库，无需显卡，`--dry-run` 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Talking-head rough cut: find filler cues, retakes and long pauses from a transcript and export a cut list."
version: "1.0.0"
display_name: "口播粗剪｜口癖·重复句·长停顿·剪辑清单"
display_name_en: "Talking-Head Rough Cut · Filler, Retake, Pause List"
description_zh: "口播粗剪：把口播视频识别出的字幕按条检查，找出整句语气词、重录的句子和过长的停顿，导出剪辑清单、保留片段表和剪后字幕，剪辑前先有个底，只给清单不剪视频，无需显卡，可离线试跑。"
description_en: "Talking-head rough cut: scan a transcript SRT for filler-only cues, retakes and long pauses, then export a cut list, the ranges to keep and subtitles re-timed to the shortened video. A list only, it never edits the video. Standard library, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["口播粗剪", "口播去口癖", "口播剪辑清单", "口播视频重录怎么剪", "视频停顿太长怎么剪", "字幕找废话", "口癖检测", "talking head rough cut", "remove filler words from video", "jump cut list", "retake detection", "silence trimming list"]
---

# 口播粗剪

![口播粗剪：按字幕找出口癖整句、重录句和长停顿，导出剪辑清单](assets/cover.png)

口播粗剪是把口播视频的剪辑清单先做出来的技能：给录口播、网课和访谈的创作者用，解决一遍录好几次不知道删哪句、嗯啊呃占时间、停顿太长要手动找的问题，按识别出的字幕找出整句语气词、重录句和长停顿，导出剪辑清单、保留片段表和剪后字幕，只给清单不剪视频，无需显卡。

## 一句话定义

口播粗剪 = 口播视频识别出的 SRT 字幕 → `rough_cut.py check` 预览会删哪几条 → `rough_cut.py cutlist` 导出 `cutlist.csv` 删除清单、`keep.csv` 保留片段和 `subtitles_cut.srt` 剪后字幕。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 口播博主 | 同一句话录了三四遍，想先知道哪几遍是重录，保留最后一遍 |
| 网课和培训讲师 | 录课时的“嗯”“呃”单独成句、停顿很长，想在剪辑前拿到清单 |
| 访谈和播客视频 | 嘉宾思考时停了十几秒，想把长停顿压短到一个自然的间隔 |
| 剪辑助理 | 拿到几十分钟素材，先出一份“删哪段、为什么”的清单再动手 |
| 剪辑后换字幕 | 剪完需要字幕跟着缩短的时间轴走，直接导入 `subtitles_cut.srt` |

和同类技能的分工：视频章节生成找的是“在哪里分章”；字幕断句管的是“一条字幕怎么分行”；字幕生成只负责识别；**口播粗剪回答“哪几段该删、删完时间轴变成什么样”**，只给清单，不剪视频。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 任意 UTF-8 的 SRT 字幕文件（自己的，或 `transcribe` 识别出来的） | `cutlist.csv`：删除或压短的时间段、动作、原因、文字 |
| `--gap`、`--keep-gap`、`--fillers`、`--similar`、`--retake-window` | `keep.csv`：保留片段的原时间和剪后起点；`subtitles_cut.srt`：剪后时间轴的字幕 |
| 同上 | `cut_report.md`：建议删的字幕条、条内有语气词的字幕条、剪前剪后时长 |

## 三种情况怎么判断

- **整句语气词**：一条字幕去掉语气词表里的词（默认 嗯、啊、呃、额、哦、诶、那个、就是、然后呢、um、uh、er、hmm）以后什么都不剩，就建议删整条。
- **重录句**：后一条在 `--retake-window` 秒内（默认 10 秒），和前一条的文字相似度不低于 `--similar`（默认 0.75），或者以前一条的全部文字开头，就认为前一条是没说好的一遍，建议删前一条、保留后一条。
- **长停顿**：两段保留内容之间的静音超过 `--gap` 秒（默认 1 秒）就剪开，只在接缝处留 `--keep-gap` 秒（默认 0.3 秒）。
- 一条字幕里夹着的语气词只列在报告里，不自动删，因为只凭字幕不知道它在音频里占多长。
- 这些默认值只是脚本的初始设置，请按你的口播节奏调整。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/rough_cut.py selftest
python3 scripts/rough_cut.py transcribe --dry-run -o test
python3 scripts/rough_cut.py check test/transcript.srt
python3 scripts/rough_cut.py cutlist test/transcript.srt -o test
cat test/cutlist.csv
cat test/keep.csv
cat test/cut_report.md
```

换成自己的素材：已有 SRT 就直接 `check` 和 `cutlist`，不需要 Key。只有从音视频识别字幕才要调用接口，需要 Key。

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
python3 scripts/rough_cut.py transcribe 我的口播.mp4 -o cut_out
python3 scripts/rough_cut.py check cut_out/transcript.srt --gap 1.5
python3 scripts/rough_cut.py cutlist cut_out/transcript.srt -o cut_out --gap 1.5
```

## 分步工作流

![口播粗剪工作流](assets/workflow.png)

1. **拿到 SRT**：用自己已有的字幕，或 `transcribe` 把音视频识别成 `transcript.srt`，识别错字先校对一遍。
2. **check 预览**：看哪几条会被建议删、哪里的停顿会被压短，不满意就调 `--gap`、`--similar`、`--fillers`。
3. **cutlist 导出**：生成 `cutlist.csv`、`keep.csv`、`subtitles_cut.srt` 和 `cut_report.md`。
4. **看报告**：重点看“建议删除的字幕条”，以及“条内有语气词”的几条，自己听一遍再决定。
5. **剪辑软件里处理**：按 `cutlist.csv` 的时间段删除，或按 `keep.csv` 的保留片段重新拼接。
6. **导入字幕**：剪后的视频导入 `subtitles_cut.srt`，抽几条对照画面确认。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这条口播里重录的是哪几句” | `check`，看“疑似重录”的条目 |
| “停顿超过 1.5 秒的都压短” | `--gap 1.5` |
| “把语气词表加上‘对吧’” | `--fillers` 在默认词表后追加 |
| “给我一份保留片段表” | `cutlist`，把 `keep.csv` 给你 |
| “剪完字幕要跟着变” | `cutlist`，把 `subtitles_cut.srt` 给你 |
| “先别联网” | `transcribe --dry-run`，或直接对已有 SRT 操作 |

## dry-run 实际输出

```text
$ python3 scripts/rough_cut.py selftest
selftest ok

$ python3 scripts/rough_cut.py transcribe --dry-run -o test
wrote test/transcript.srt（8 条，示例口播字幕）  [dry-run：未调用接口]

$ python3 scripts/rough_cut.py check test/transcript.srt
共 8 条字幕，建议删除 3 条，压短长停顿 1 处，另有 1 条条内有语气词待你听
口癖整句：第 1 条（00:00:00）嗯。（整条只有语气词）
疑似重录：第 3 条（00:00:06）第一步先把口播稿读一遍。（与第 4 条相似度 0.92，保留后一条）
口癖整句：第 6 条（00:00:21）呃……（整条只有语气词）
语气词：第 5 条约 2 处：那个，就是，然后我们再看第二步，找出重复的句子。

$ python3 scripts/rough_cut.py cutlist test/transcript.srt -o test
字幕 8 条，建议删除 3 条；剪去 4 段；字幕时长 36.5 秒 → 约 18.6 秒
wrote test/cutlist.csv、keep.csv、subtitles_cut.srt 和 cut_report.md

$ cat test/cutlist.csv
﻿序号,开始,结束,时长秒,动作,原因,文字
1,00:00:00.000,00:00:02.450,2.45,删除,口癖整句,嗯。
2,00:00:06.150,00:00:11.450,5.30,删除,疑似重录,第一步先把口播稿读一遍。
3,00:00:18.550,00:00:22.150,3.60,删除,口癖整句,呃……
4,00:00:26.150,00:00:32.850,6.70,压短,长停顿,

$ cat test/keep.csv
﻿序号,原开始,原结束,时长秒,剪后开始
1,00:00:02.450,00:00:06.150,3.70,00:00:00.000
2,00:00:11.450,00:00:18.550,7.10,00:00:03.700
3,00:00:22.150,00:00:26.150,4.00,00:00:10.800
4,00:00:32.850,00:00:36.650,3.80,00:00:14.800

$ cat test/cut_report.md
# 口播粗剪报告

- 设置：长停顿 1 秒，剪开处保留 0.3 秒停顿，相似度 0.75
- 字幕 8 条，保留 5 条，删除 3 条
- 字幕覆盖时长 36.5 秒 → 剪后约 18.6 秒（只按字幕时间计算，媒体尾部空白不计）

## 建议删除的字幕条

- 第 1 条（00:00:00）口癖整句：嗯。（整条只有语气词）
- 第 3 条（00:00:06）疑似重录：第一步先把口播稿读一遍。（与第 4 条相似度 0.92，保留后一条）
- 第 6 条（00:00:21）口癖整句：呃……（整条只有语气词）

## 条内有语气词（没有自动删，请自己听）

- 第 5 条（00:00:14）约 2 处：那个，就是，然后我们再看第二步，找出重复的句子。

说明：时间都来自字幕，粒度是一条字幕；本脚本不剪视频，也不判断内容，请在剪辑软件里按 cutlist.csv 对照后手动或批量处理。
```

dry-run 的示例字幕是脚本里写好的几句话，只用来演示命令；换成你自己的字幕后，结果以你的文件为准。

## 和常见做法的区别

| 对比项 | 靠耳朵手动找 | 一键自动剪的工具 | 本技能 |
|---|---|---|---|
| 找问题 | 一遍遍回放 | 直接剪，结果难复查 | `check` 先列出每一条为什么删 |
| 重录句 | 凭记忆 | 常常保留第一遍 | 相邻相似句保留后一遍，原因写进清单 |
| 长停顿 | 拖时间线 | 一刀切 | 只压短超过阈值的，接缝保留一小段 |
| 视频 | 手动剪 | 直接改视频 | 只给清单和剪后字幕，视频由你剪 |

## 常见问题（FAQ）

**口播视频怎么快速找出重录的句子？**
对识别出的 SRT 运行 `check`：相邻两条文字很像，或者后一条以前一条开头，就会标成“疑似重录”，建议保留后一遍。相似度门槛用 `--similar` 调整。

**怎么去掉口播里的“嗯”“啊”？**
整条字幕只有语气词时，`cutlist` 会把它列进删除清单；夹在长句里的语气词只在报告里列出来，需要你听过之后再剪。语气词表可以用 `--fillers` 改。

**视频里停顿太长怎么剪？**
`--gap` 决定超过几秒算长停顿，`--keep-gap` 决定接缝处留多久。`cutlist.csv` 里“压短”的行就是要剪掉的那段静音。

**这个技能会直接剪我的视频吗？**
不会。它只写 CSV 清单和剪后字幕，视频要你在剪辑软件里按清单处理。

**剪完的字幕怎么对上新的时间轴？**
`subtitles_cut.srt` 已经按保留片段重新计算了时间，导入剪后的视频即可；请抽查几条确认。

**停顿和语气词是怎么判断的，准吗？**
只看字幕的文字和时间，不看音频，所以粒度是一条字幕，识别断句不准时结果也会偏。它给的是清单和理由，最后由你决定剪不剪。

**没有 Key 能用吗？需要显卡吗？**
对已有的 SRT 做 `check` 和 `cutlist` 不需要 Key，不联网，不需要显卡，只用 Python 标准库。只有 `transcribe` 识别音视频才需要 Key。

**支持哪些 Agent？**
Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等能运行 Python 的 Agent 都能用。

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

- 时间只来自字幕，粒度是一条字幕；不看音频，不能判断一个“嗯”在声音里有多长。
- 重录判断只比文字相似度，不理解意思；意思相近但说法不同的两遍不会被认出来。
- 默认的语气词表和阈值是初始设置，请按自己的口播习惯调整。
- 不剪视频、不改字幕文字、不判断内容好坏；`transcribe` 的识别结果可能有错字，请自行校对。
- 字幕时长只算到最后一条字幕结束，媒体尾部的空白不计入。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Talking-head rough cut**: `rough_cut.py check` previews which cues of a transcript SRT are filler-only, which are retakes of the next cue, and where the pauses are longer than your limit; `cutlist` writes `cutlist.csv`, `keep.csv`, `subtitles_cut.srt` (re-timed to the shortened video) and `cut_report.md`. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It works at cue level from the transcript timing only, never edits the video and never judges the content. Filler words inside a longer cue are listed, not cut. Limits are your own settings.

**关键词**：口播粗剪、口播去口癖、口播剪辑清单、口播视频重录怎么剪、视频停顿太长怎么剪、talking head rough cut、remove filler words from video、jump cut list
