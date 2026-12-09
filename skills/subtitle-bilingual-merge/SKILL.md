---
name: "subtitle-bilingual-merge"
description: "双语字幕合并、中英双语字幕制作技能：给做视频出海、课程和短剧译制的创作者用，解决“原文字幕和译文字幕怎么合成一份双语字幕”“两份字幕条数对不上”“译文漏了几句”的问题；`transcribe` 用官方客户端把音视频识别成带时间的 original.srt 原文字幕；`check` 把你的原文 SRT 或 WebVTT 和译文字幕按序号或按时间重叠配对，报告原文没有译文、译文没有原文、开始时间相差较大和偏宽的行；`merge` 写出 bilingual.srt（默认原文在上、译文在下，时间用原文）、bilingual.csv 和 bilingual_report.md。译文由你或 Agent 提供，本工具不翻译、不改文字、不重排时间，只读 UTF-8 的 SRT 和 WebVTT。本地只用 Python 3.9+ 标准库，无需显卡，`--dry-run` 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Bilingual subtitle merge: combine original and translated SRT into one two-line file and flag mismatches."
version: "1.0.0"
display_name: "双语字幕合并｜原文译文合成一份·中英字幕·漏配检查"
display_name_en: "Bilingual Subtitle Merge · Pair and Check"
description_zh: "双语字幕合并：把原文字幕和译文字幕按序号或时间重叠配对，合成原文在上、译文在下的双语字幕文件，检查漏配、开始时间相差和偏宽的行，译文由你自己提供，本地无需显卡，可离线试跑，无需联网。"
description_en: "Bilingual subtitle merge: pair an original subtitle file with a translated one by index or time overlap, write a two-line bilingual SRT, and flag unpaired cues, start-time gaps and wide lines. Standard library, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["双语字幕合并", "双语字幕制作", "中英双语字幕", "原文译文字幕合并", "两个字幕合成一个", "字幕条数对不上", "译文漏句检查", "SRT双语字幕", "bilingual subtitles", "merge two srt files", "dual language subtitles", "combine srt files", "bilingual srt"]
---

# 双语字幕合并

![双语字幕合并：原文在上、译文在下，合成一份并检查漏配](assets/cover.png)

双语字幕合并是把原文字幕和译文字幕合成一份双语字幕的技能：给做视频出海、课程和短剧译制的创作者用，解决两份字幕条数对不上、译文漏句的问题，按序号或时间重叠配对，写出原文在上、译文在下的 SRT，并检查漏配和时间相差，本地运行无需显卡。

## 一句话定义

双语字幕合并 = 原文字幕（可用 `subtitle_bilingual.py transcribe` 从音视频识别）+ 你或 Agent 提供的译文字幕 → `subtitle_bilingual.py check` 按序号或时间重叠配对并报告漏配、时间相差、偏宽的行 → `subtitle_bilingual.py merge` 写出原文在上、译文在下的 `bilingual.srt`。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 视频出海和短剧译制 | 译文是另一份 SRT，需要和原文合成中英双语字幕再交付 |
| 课程和讲座制作者 | 讲课字幕加一份英文译文，做成双语版本给不同观众 |
| 字幕翻译和校对者 | 译文条数和原文对不上，先找出哪几句漏了或多了 |
| 外语学习者 | 想要原文和译文上下对照的字幕文件来学习 |
| 字幕审核 | 交付前检查译文开始时间有没有和原文差太多、单行是否太宽 |

和同类技能的分工：视频翻译配音管“翻译后再配音”；字幕断句管一条字幕怎么分行；字幕格式转换管换格式；字幕不同步检查管字幕和声音差多少；**双语字幕合并只管把已有的两份字幕合成一份，并告诉你哪里对不上**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 原文字幕和译文字幕（UTF-8 的 SRT 或 WebVTT） | `bilingual.srt`：每条两行，默认原文在上、译文在下，时间用原文 |
| 同上 | `bilingual_report.md`：配对方式、原文没有译文的序号、译文没有原文的序号、开始时间相差较大的配对、偏宽的行；`bilingual.csv`：每条合并后的字幕一行，带原文和译文序号 |

## 怎么配对

- **按序号**（`--pair index`）：第 N 条原文配第 N 条译文，适合两份字幕条数相同、一一对应的情况。
- **按时间重叠**（`--pair time`）：每条原文配和它时间重叠最多的译文；几条原文共用一条译文时合并成一条，原文文字拼在一起；没人要的译文单独成条。
- **自动**（默认 `--pair auto`）：两份字幕条数相同且每条开始时间差在容差（`--tol`，默认 0.50 秒）内就按序号，否则按时间重叠。
- 译文是你提供的，脚本只负责配对和排版，不判断译得对不对，请抽查几条确认意思对应。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_bilingual.py selftest
python3 scripts/subtitle_bilingual.py check examples/original_demo.txt examples/translated_demo.txt -o test_check --max-width 20
python3 scripts/subtitle_bilingual.py merge examples/original_demo.txt examples/translated_demo.txt -o test_merge
```

换成自己的素材：只有从音视频识别原文（`transcribe`）要调用接口、需要 Key；`check` 和 `merge` 只读两份字幕文件，不联网。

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
python3 scripts/subtitle_bilingual.py transcribe 我的视频.mp4 -o bi_out
python3 scripts/subtitle_bilingual.py merge bi_out/original.srt 译文.srt -o bi_out --first original
```

## 分步工作流

![双语字幕合并工作流](assets/workflow.png)

1. **原文字幕**：已有原文 SRT 就直接用；没有就 `transcribe` 从音视频识别出 `original.srt`。
2. **译文字幕**：由你或 Agent 提供译文 SRT，每条译文尽量和一条或几条原文对应。
3. **check 先查**：看配对方式、漏配序号、开始时间相差和偏宽的行；译文漏句就先补上。
4. **merge 合并**：写出 `bilingual.srt`，需要译文在上时加 `--first translated`，需要用译文的时间时加 `--timing translated`。
5. **看报告**：`bilingual_report.md` 里每一项都对应具体序号，回到原文件修改后重新合并。
6. **导入播放器抽查**：在剪辑软件或播放器里看第一条、最后一条和报告里列出的几条。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这两份字幕合成双语字幕” | `merge 原文 译文`，把 `bilingual.srt` 给你 |
| “译文是不是漏了几句” | `check`，读报告里的“原文没有译文的序号” |
| “译文放在上面” | 加 `--first translated` |
| “单行不要太宽，超过 20 个字提醒我” | 加 `--max-width 20` |
| “两份字幕条数不一样怎么办” | 用 `--pair time` 按时间重叠配对 |
| “先别调用接口” | 加 `--dry-run`，或直接用已有的原文字幕 |

## dry-run 实际输出

```text
$ python3 scripts/subtitle_bilingual.py selftest
selftest ok

$ python3 scripts/subtitle_bilingual.py transcribe --dry-run -o test
wrote test/original.srt 和 translated.srt（示例字幕）  [dry-run：未调用接口]

$ python3 scripts/subtitle_bilingual.py check examples/original_demo.txt examples/translated_demo.txt -o test_check --max-width 20
原文 6 条  译文 4 条  配对：按时间重叠  合并后 5 条
原文无译文 1 条；译文无原文 0 条；开始相差超 0.50 秒 0 条
偏宽的行 3 处
wrote test_check/bilingual_report.md, bilingual.csv（check 不写字幕）

$ cat test_check/bilingual_report.md
# 双语字幕合并报告

- 原文 6 条，译文 4 条，配对方式：按时间重叠
- 合并后 5 条；原文没有译文 1 条；译文没有原文 0 条
- 开始时间相差超过 0.50 秒的配对 0 条
- 单行宽度超过 20 的 3 处（汉字算 1，其他字符算 0.5）

## 原文没有译文的字幕序号

6

## 偏宽的行

| 合并后序号 | 语言 | 宽度 |
|---|---|---|
| 2 | 译文 | 25.5 |
| 3 | 原文 | 23.5 |
| 3 | 译文 | 31.0 |

译文由你或 Agent 提供，本工具不翻译、不改文字；请抽查几条确认意思对应。

$ python3 scripts/subtitle_bilingual.py merge examples/original_demo.txt examples/translated_demo.txt -o test_merge
原文 6 条  译文 4 条  配对：按时间重叠  合并后 5 条
原文无译文 1 条；译文无原文 0 条；开始相差超 0.50 秒 0 条
wrote test_merge/bilingual.srt, bilingual.csv, bilingual_report.md

$ cat test_merge/bilingual.srt
1
00:00:00,400 --> 00:00:03,000
大家好，欢迎收看今天的视频。
Hello, welcome to today's video.

2
00:00:03,400 --> 00:00:06,800
这一期我们聊聊双语字幕怎么做。
This time we talk about making bilingual subtitles.

3
00:00:07,200 --> 00:00:13,600
原文在上，译文在下， 两种语言放在同一条字幕里。
Original on top, translation below, both languages in one cue.

4
00:00:14,200 --> 00:00:17,000
先合并，再检查有没有对不上的。
Merge first, then check for mismatches.

5
00:00:17,600 --> 00:00:20,500
好，我们现在就开始。
```

示例中原文 6 条、译文 4 条，所以自动按时间重叠配对：原文第 3、4 条共用译文第 3 条，原文第 6 条没有译文，报告里会列出。`--max-width 20` 只是演示单行宽度检查，换成你自己的字幕后结果以你的文件为准。

## 示例文件（examples/original_demo.txt）

```text
1
00:00:00,400 --> 00:00:03,000
大家好，欢迎收看今天的视频。

2
00:00:03,400 --> 00:00:06,800
这一期我们聊聊双语字幕怎么做。

3
00:00:07,200 --> 00:00:10,100
原文在上，译文在下，

4
00:00:10,400 --> 00:00:13,600
两种语言放在同一条字幕里。

5
00:00:14,200 --> 00:00:17,000
先合并，再检查有没有对不上的。

6
00:00:17,600 --> 00:00:20,500
好，我们现在就开始。
```

译文示例在 `examples/translated_demo.txt`，同样是演示数据，不是翻译质量的承诺。

## 和常见做法的区别

| 对比项 | 手动复制粘贴 | 字幕编辑软件 | 本技能 |
|---|---|---|---|
| 两份字幕合成一份 | 逐条复制，易错位 | 需要手动对轨 | 按序号或时间重叠自动配对 |
| 条数对不上 | 靠肉眼数 | 靠肉眼数 | 报告列出原文没有译文、译文没有原文的序号 |
| 一条译文对几条原文 | 手动合并 | 手动合并 | 按时间重叠把几条原文并到同一条 |
| 结果可复核 | 无 | 无 | `bilingual.csv` 留每条的原文序号和译文序号 |

## 常见问题（FAQ）

**怎么把两个字幕文件合成一个双语字幕？**
运行 `subtitle_bilingual.py merge 原文.srt 译文.srt -o bi_out`，得到 `bi_out/bilingual.srt`，每条两行，原文在上、译文在下。

**中英双语字幕的上下顺序怎么调？**
默认原文在上。想让译文在上，加 `--first translated`。

**原文和译文条数对不上怎么办？**
先用 `check` 看报告：原文没有译文的序号说明译文漏了；译文没有原文的序号说明译文多了。条数不同时默认按时间重叠配对，也可以用 `--pair time` 指定。

**译文一条对应原文两条怎么处理？**
按时间重叠配对时，共用同一条译文的几条原文会合并成一条，原文文字用空格拼在一起，时间取这几条的开头到结尾。

**这个技能会自动翻译吗？**
不会。译文由你或 Agent 提供，本工具只做配对、合并和检查，不翻译、不改文字。

**双语字幕的时间用原文还是译文？**
默认用原文的时间（`--timing original`）。译文来自带时间的翻配字幕且你想沿用其时间时，用 `--timing translated`。

**需要 Key 吗？需要显卡吗？哪些 Agent 能用？**
`check` 和 `merge` 不需要 Key，不联网；只有 `transcribe` 识别音视频要 Key。不需要显卡，只用 Python 标准库。Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等能运行 Python 的 Agent 都能用。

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

- 只读 UTF-8 的 SRT 和 WebVTT；其他格式先用字幕格式转换技能转成 SRT。
- 不翻译、不改字幕文字、不拆分字幕条，也不重排时间；时间只在 `--timing` 里二选一。
- 宽度检查按汉字 1、其他字符 0.5 估算，只是提醒，实际显示以播放器和字体为准。
- 按时间重叠配对依赖两份字幕的时间大致一致；时间差很大时请先用字幕不同步检查对齐。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Bilingual subtitle merge**: `subtitle_bilingual.py merge ORIGINAL TRANSLATED` pairs the two SRT or WebVTT files by index or by time overlap and writes `bilingual.srt` with the original on top and the translation below. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- `check` reports original cues with no translation, translated cues with no original, start-time gaps and wide lines. The translation is supplied by you or your Agent; the tool never translates or edits text.

**关键词**：双语字幕合并、双语字幕制作、中英双语字幕、两个字幕合成一个、字幕条数对不上、译文漏句检查、bilingual subtitles、merge two srt files、dual language subtitles
