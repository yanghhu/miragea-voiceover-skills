---
name: "voice-cue-sheet"
description: "配音画面提示点对照表、先配音后排画面的文字技能：给做讲解、教程、广告和口播视频的人用，解决“画面总是比旁白早或晚”“每个画面该放在第几秒、第几帧要手动去听去记”的问题；`transcribe` 用官方客户端把配音识别成带时间的 recognized.srt（可 `--dry-run` 离线看流程）；`build` 读你的 SRT 或 WebVTT 字幕和 `cues.txt`（每行“画面内容 | 字幕里的关键词”），在字幕里找到每个画面该出现的那一句，按你的帧率算出秒、帧号和时间码，生成 `cue_sheet.txt`，再写 `cues.csv`、`report.md` 和 `ideas.txt`，检查哪个画面的关键词没找到、哪两个画面相隔不到 0.5 秒；`verify` 核对对照表与字幕一致。脚本只读文字，不改字幕，不看画面；时间取整条字幕的开始，不是具体某个词，识别时间是估计值。本地只用 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Make a picture cue sheet from subtitles after the voice-over is done."
version: "1.0.0"
display_name: "配音画面提示点对照表｜先配音后排画面"
display_name_en: "Voice-over Picture Cue Sheet"
description_zh: "配音画面提示点对照表：先配音后排画面的视频创作者，用字幕按关键词找出每个画面的出现时间、帧号和时间码，生成剪辑对照表，并查未找到和挤在一起的画面，脚本不联网、不改字幕、无需显卡。"
description_en: "Voice-over picture cue sheet: turn a timed subtitle file and your list of picture actions into a cue sheet with seconds, frame numbers and timecodes for cutting the picture after the voice-over is done, and flag actions not found or crowded together. Reads files only, never edits subtitle text, works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音画面提示点对照表", "先配音后排画面", "字幕生成画面时间码", "配音和画面对不上", "视频画面时间点怎么定", "字幕转帧号", "旁白画面同步", "voice over cue sheet", "subtitle to timecode", "sync visuals to voice-over"]
---

# 配音画面提示点对照表

![配音画面提示点对照表：先配音后排画面](assets/cover.png)

配音画面提示点对照表是处理视频字幕的文字技能：给先配音、后排画面的讲解、教程、广告和口播视频创作者用，解决每个画面该放在旁白的第几秒、第几帧要靠人听着记、画面总是比声音早或晚的问题，让你用带时间的字幕和一张画面提示表，按关键词找到每个画面对应的那句话，算出秒、帧号和时间码，生成可按行放进剪辑软件的对照表，并检查没找到的画面和挤在一起的画面，字幕文字一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

配音画面提示点对照表 = 一份带时间的字幕（SRT 或 WebVTT） + 一张画面提示表（每行“画面内容 | 这个画面出现时旁白里说的词”） → `voice_cues.py build` 在字幕里找到每个画面对应的那句话，取它的开始时间，换算成秒、帧号和时间码，生成按行对照的 `cue_sheet.txt`；脚本只读文字，不改字幕，也不看画面。

## 为什么要先配音再排画面

做讲解类视频，先做画面、再把旁白贴上去，每一幕凭感觉给几秒，误差会一幕一幕累积；先配好旁白、再按旁白排画面，改一句话却要重排后面的镜头。2026 年 12 月 Cocoloop 的文章《AI代码视频先配音再排画面，靠时间戳对齐》把“先合成旁白、再按时间戳安排画面”列为一个独立阶段，指出猜字数估时长在中文里不准；Voxsail 本地化工作流的文章也强调要基于转写时间轴整体对齐，并检查字幕弹出和消失是否与配音匹配。这些来自第三方文章，不是本技能的结论。

本技能做其中最机械的一步：旁白已经有了，画面该放在第几秒，不用再手动听、手动记。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做讲解和教程的人 | 旁白念到某一步时切到对应的录屏或图 |
| 做商品和广告口播的人 | 说到卖点时出现字卡、价格贴纸或特写 |
| 做知识科普的人 | 提到数字、地名时弹出图表或地图 |
| 用 AI 配音做视频的人 | 配音后识别出字幕，立刻拿到每个画面的起点 |

和同类技能的分工：voice-shot-sheet 在配音之前，按镜头秒数检查台词放不放得下；voice-script-timeline 配音前按字数估算时间轴；voice-chapter-stamps 只生成章节列表。**配音画面提示点对照表在配音之后，把“画面动作”对到字幕的具体时间和帧号。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 字幕：UTF-8 的 SRT 或 WebVTT（没有就用 `transcribe` 从配音识别） | `cue_sheet.txt`（一行一个画面：时间码、秒、帧号、画面内容） |
| `cues.txt`：每行 `画面内容 \| 字幕里的关键词`，按视频顺序写；不写竖线时用画面内容本身去找 | `cues.csv`（序号、时间码、秒、帧、画面、命中的字幕条和原文） |
| 可选 `--fps` 帧率（默认 30）、`--lead` 画面整体提前几秒 | `report.md`、`ideas.txt`（没找到的画面、挤在一起的画面） |

时间取整条字幕的开始时间；帧号 = 秒数 × 帧率，四舍五入；时间码是“时:分:秒:帧”，用整数帧率，不含丢帧时码。关键词匹配忽略标点和空格，从上一个画面命中的那一条字幕开始找，同一条字幕里可以放两个画面。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_cues.py selftest
python3 scripts/voice_cues.py demo -o cue_demo
python3 scripts/voice_cues.py build cue_demo/subs.srt cue_demo/cues.txt -o cue_out
python3 scripts/voice_cues.py verify cue_demo/subs.srt cue_demo/cues.txt cue_out
cat cue_out/cue_sheet.txt
cat cue_out/ideas.txt
```

示例字幕和画面提示表是虚构的空气炸锅清洁教程，只用来试跑。正式使用先拿到自己配音的字幕。有现成字幕就直接用；没有字幕，用官方客户端识别（需要 Key，会按账号规则计费，先看 `capabilities`）：

```bash
python3 scripts/voice_cues.py transcribe 我的配音.wav -o cue_in --dry-run
python3 scripts/voice_cues.py transcribe 我的配音.wav -o cue_in
```

第一条加 `--dry-run`，离线写出示例字幕，只用来看流程；第二条才会调用接口，需要下面配置好 Key。然后：

```bash
python3 scripts/voice_cues.py build cue_in/recognized.srt 我的画面提示表.txt -o cue_out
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

## 分步工作流

![配音画面提示点对照表工作流](assets/workflow.png)

1. **拿到带时间的字幕**：配音定稿后导出 SRT，或用 `transcribe` 识别。字幕必须对应最终配音，改过台词就重新取字幕。
2. **写画面提示表**：按视频顺序，一行一个画面，写画面内容，再写这个画面出现时旁白里说的几个词，中间用“|”隔开。
3. **build**：设好帧率（和剪辑工程一致），看终端提示，再看 `report.md` 和 `ideas.txt`。
4. **按提示处理**：关键词没找到就换成字幕里真有的词；两个画面挤在一起，合并，或把第二个改到下一条字幕的词。
5. **verify**：核对对照表与字幕条的开始时间一致；加 `--strict` 时，没找到或挤在一起也会让它失败，适合交给剪辑前做最后检查。
6. **排画面**：按 `cue_sheet.txt` 的时间码在剪辑软件里放画面。想让画面比声音早一点出现，用 `--lead` 整体提前。
7. **复核**：播放一遍，听到词的同时画面刚好出现；偏了就调 `--lead` 或换更靠前的关键词。

## 场景示例

**场景一：七个画面有一个没找到。** 用 `demo` 的字幕和画面提示表，`build` 写入 6 行，提示一条：结尾字卡的查找词“谢谢观看”不在字幕里，没有写进对照表。这正是排画面时才发现旁白根本没说这句话的常见情况，现在在剪辑之前就知道了。

**场景二：改成 25 帧并提前 0.3 秒。** 去掉没有的结尾字卡，用 `examples/cues_fix.txt` 重新 `build`，加 `--fps 25 --lead 0.3`：每个画面都比旁白开口早 0.3 秒，帧号按 25 帧计算，`verify --strict` 通过。帧率请换成你剪辑工程的实际帧率。

```bash
python3 scripts/voice_cues.py build cue_demo/subs.srt examples/cues_fix.txt -o cue_fix --fps 25 --lead 0.3
python3 scripts/voice_cues.py verify cue_demo/subs.srt examples/cues_fix.txt cue_fix --fps 25 --lead 0.3 --strict
cat cue_fix/cue_sheet.txt
```

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “配音做好了，帮我排画面时间” | 先要字幕或用 `transcribe` 识别，和你一起写画面提示表，运行 `build` 和 `verify` |
| “这个画面比声音晚了” | 看 `cues.csv` 里命中的字幕原文，换更靠前的关键词，或加 `--lead` |
| “有个画面没出现在表里” | 看 `ideas.txt`，把查找词换成字幕里真有的词 |
| “先别调用接口” | `transcribe` 加 `--dry-run`，或直接用已有字幕 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_cues.py selftest
wrote /tmp/tmp2zr8j7zw/subs.srt, cues.txt（10 条字幕、7 个画面提示，虚构的清洁教程）
字幕 10 条，画面提示 7 行，写入 6 行，提示 1 条；wrote /tmp/tmp2zr8j7zw/o/cue_sheet.txt, cues.csv, report.md, ideas.txt
对照表 6 行，字幕里找到 6 个画面
verify ok：时间码和帧号与字幕条的开始时间一致
提示 1 条（见 ideas.txt）
selftest ok

$ python3 scripts/voice_cues.py transcribe 我的配音.wav -o cue_in --dry-run
wrote cue_in/recognized.srt（10 条，示例字幕）  [dry-run：未调用接口]

$ python3 scripts/voice_cues.py demo -o cue_demo
wrote cue_demo/subs.srt, cues.txt（10 条字幕、7 个画面提示，虚构的清洁教程）

$ python3 scripts/voice_cues.py build cue_demo/subs.srt cue_demo/cues.txt -o cue_out
字幕 10 条，画面提示 7 行，写入 6 行，提示 1 条；wrote cue_out/cue_sheet.txt, cues.csv, report.md, ideas.txt

$ python3 scripts/voice_cues.py verify cue_demo/subs.srt cue_demo/cues.txt cue_out
对照表 6 行，字幕里找到 6 个画面
verify ok：时间码和帧号与字幕条的开始时间一致
提示 1 条（见 ideas.txt）

$ cat cue_out/cue_sheet.txt
00:00:00:00  0.00 秒  第 0 帧  标题卡：空气炸锅清洁四步
00:00:09:15  9.50 秒  第 285 帧  拔掉电源插头特写
00:00:30:15  30.50 秒  第 915 帧  工具摆拍：软毛刷、洗洁精、干布
00:00:40:15  40.50 秒  第 1215 帧  内锅和炸篮泡水
00:01:01:15  61.50 秒  第 1845 帧  刷洗油垢近景
00:01:32:15  92.50 秒  第 2775 帧  擦干晾干镜头

$ cat cue_out/ideas.txt
画面「结尾字卡：收藏备用」：字幕里没有找到「谢谢观看」（或它出现在上一条画面之前），没有写进对照表。检查查找词，或按视频顺序排列。

$ python3 scripts/voice_cues.py build cue_demo/subs.srt examples/cues_fix.txt -o cue_fix --fps 25 --lead 0.3
字幕 10 条，画面提示 6 行，写入 6 行，提示 0 条；wrote cue_fix/cue_sheet.txt, cues.csv, report.md, ideas.txt

$ python3 scripts/voice_cues.py verify cue_demo/subs.srt examples/cues_fix.txt cue_fix --fps 25 --lead 0.3 --strict
对照表 6 行，字幕里找到 6 个画面
verify ok：时间码和帧号与字幕条的开始时间一致
没有未找到或挤在一起的画面

$ cat cue_fix/cue_sheet.txt
00:00:00:00  0.00 秒  第 0 帧  标题卡：空气炸锅清洁四步
00:00:09:05  9.20 秒  第 230 帧  拔掉电源插头特写
00:00:30:05  30.20 秒  第 755 帧  工具摆拍：软毛刷、洗洁精、干布
00:00:40:05  40.20 秒  第 1005 帧  内锅和炸篮泡水
00:01:01:05  61.20 秒  第 1530 帧  刷洗油垢近景
00:01:32:05  92.20 秒  第 2305 帧  擦干晾干镜头
```

路径以你运行时的目录为准。示例字幕和画面提示表是虚构的。

## 和常见做法的区别

| 对比项 | 听着配音手动记时间 | 让大模型直接估时间码 | 本技能 |
|---|---|---|---|
| 时间来源 | 人工听，容易差几秒 | 按字数猜，可能和实际配音不符 | 取自字幕条的开始时间，`cues.csv` 里能看到命中的原文 |
| 帧号 | 自己换算 | 容易算错 | 按你设的帧率四舍五入，`verify` 复算 |
| 改一个画面 | 重新听 | 重新生成 | 改提示表一行，重新 `build` |
| 是否改字幕 | 不涉及 | 可能改写 | 不改，只读 |

## 常见问题（FAQ）

**配音画面提示点对照表是什么？**
一张按时间排好的表：每一行是一个画面、它在旁白里对应的那句话的开始时间、帧号和时间码，用来配音做好后排画面。

**先配音后排画面怎么做？**
配音定稿，拿到字幕，写画面提示表，运行 `build`，再按 `cue_sheet.txt` 的时间码在剪辑软件里放画面。

**怎么用字幕生成画面时间码？**
准备 SRT 或 WebVTT 字幕和一张“画面内容 | 关键词”的提示表，运行 `build`，`cue_sheet.txt` 里就是时间码。没有字幕可以先用 `transcribe` 识别。

**配音和画面对不上怎么办？**
先看 `cues.csv` 里每个画面命中的是哪句字幕，不对就换关键词；整体偏晚用 `--lead` 让画面提前，也要核对帧率和剪辑工程一致。

**字幕转帧号准吗？**
帧号 = 秒数 × 帧率四舍五入，是确定的计算；但时间取整条字幕的开始，识别出来的字幕时间本身是估计值，排好后要播放确认。

**能精确到某个词吗？**
不能。本技能取整条字幕的开始时间，不是词级时间戳；画面要对准句中的词，请用更短的字幕断句，或在剪辑软件里微调。

**关键词在字幕里找不到怎么办？**
`ideas.txt` 会列出没找到的画面。换成字幕里确实出现的词；识别字幕可能有错字，可以去 `cues.csv` 的命中原文里对照。

**这个技能要 Key 吗？**
`demo`、`build`、`verify` 不需要 Key、不联网；只有 `transcribe` 识别配音时才需要。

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

- 只读字幕文字：不改字幕、不翻译、不看画面，也不替你决定哪里该换画面。
- 时间是整条字幕的开始，不是词级时间；识别时间是估计值。
- 字幕必须对应最终配音；配音重做后要重新取字幕再 `build`。
- 画面提示表必须按视频顺序写；关键词从上一个画面命中的字幕条开始找。
- 时间码用整数帧率，不含丢帧时码；29.97 帧的工程请在剪辑软件里核对。
- 写入 csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件当公式。
- 示例数据是虚构的；文中提到的第三方文章来自其公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-shot-sheet：配音前按镜头秒数检查台词放不放得下
- voice-script-timeline：配音前按字数和标点估算台词本时间轴
- voice-chapter-stamps：字幕按章节关键句生成章节时间戳列表
- narration-subtitle-sync：旁白和字幕对轨检查
- timeline-dubbing：按时间轴逐句配音

**关键词**：配音画面提示点对照表、先配音后排画面、字幕生成画面时间码、配音和画面对不上、字幕转帧号、旁白画面同步、voice over cue sheet
