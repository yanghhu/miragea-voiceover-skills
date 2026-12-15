---
name: "voice-speed-check"
description: "配音语速检查、配音语速不一致、配音太快太慢怎么查技能：给做视频配音、多语言配音和课程旁白的人用，解决整轨配音里有的句子念得又急又快、有的句子拖得很慢，试听时很难发现、交付后才被反馈的问题；`check` 读入一份 SRT 和一条整轨 WAV，按 10 毫秒帧音量算出每条字幕下面真正有声的秒数，用字数除以有声秒数得到每秒几个字，以全轨中位数为参照，标出偏快（默认高于 1.25 倍）和偏慢（默认低于 0.8 倍）的句子，并按生成时用的 speed 推算重配可以先试的值；写出 speeds.csv 和 report.md，`verify` 重新测量并与报告核对。只测量，不改音频和字幕；字数按汉字、英文单词、数字串计，句子太短或有声不足 0.5 秒的跳过，建议 speed 只是起点，重配后要再测一遍。本地需要 Python 3.9+ 标准库，无需显卡，不需要 Key、不联网；重配句子用官方客户端 generate 的 --speed，需要 Key。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Check the speaking speed of every dubbed line."
version: "1.0.0"
display_name: "配音语速检查｜逐句语速测量·偏快偏慢清单·建议speed"
display_name_en: "Dub Speed Check"
description_zh: "配音语速检查：整轨配音交付前对照字幕逐条测量每句有声时间和每秒说多少字，找出比全轨明显偏快或偏慢的句子，给出重配时可以试的语速值，导出清单，只测量不改动，本地运行无需显卡。"
description_en: "Dub speed check: measure how fast each subtitle line is spoken in a finished dub track, list the lines clearly faster or slower than the rest and give a speed value to try when regenerating them. Measures only. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音语速检查", "配音语速不一致", "配音太快怎么调", "配音语速太慢怎么办", "字幕语速测量", "多语言配音语速核对", "配音每秒多少字", "短剧译制配音审核", "dubbing speaking rate check", "dub too fast or too slow", "words per second per subtitle line", "dub speed report"]
---

# 配音语速检查

![配音语速检查：整轨配音交付前逐句测量语速](assets/cover.png)

配音语速检查是整轨配音交付前核对语速的技能：给做视频配音、多语言配音和课程旁白的人用，解决有的句子念得太急、有的句子拖得太慢而试听时听不出来的问题，对照字幕逐条测出每秒说多少字，找出比全轨偏快或偏慢的句子，并给出重配时可以先试的 speed 值，由你决定改哪几句。

## 一句话定义

配音语速检查 = 一份 SRT 字幕 + 一条整轨配音 WAV → `voice_speed.py check` 按 10 毫秒帧音量算出每条字幕下面真正有声的秒数，用字数除以有声秒数得到每秒几个字，以全轨中位数为参照标出偏快和偏慢的句子，写出 `speeds.csv` 和 `report.md`，并给出重配可以先试的 speed 值 → 你决定改哪几句 → `verify` 重新测量核对；只测量和提示，不改音频、不改字幕。

## 为什么交付前要测语速

2026 年 12 月 12 日至 15 日，几篇配音实操文章都在讲同一件事：语速要和原片、和内容类型对得上，调完要试听。云帆数科 12 月 15 日的本地化实战把语速设置为 0.9 到 1.2 倍并强调先抽样试音；蝉镜 12 月 15 日讲“语速调整后怎么试听”；昆仑万维天工配音台 12 月 13 日的报道里，译句比原片说得长时系统会直接标出来，点一下提速对齐。逐句生成的整轨里，个别句子比其他句子快一倍或慢一倍，耳朵在长片里很难一句句抓出来，用数字先筛一遍更省事。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做多语言配音、视频本地化的人 | 译文比原文长，个别句子被挤得很快，想先拿到清单 |
| 做课程、知识口播旁白的人 | 整课几百句，想确认节奏前后一致 |
| 做短剧、漫剧译制的人 | 每集几十条字幕，想知道哪几句要单独调速重配 |
| 配音后期和审片的人 | 听感“有点急”，想用数字确认是哪几句 |
| 团队里管交付的人 | 想让流水线在语速差异太大时返回非零，自动拦下 |

和同类技能的分工：quips-voice-length-budget 在生成前按字数估时长；quips-voice-gap-check 查字幕下面有没有声音；quips-voice-pause-tune 统一句间停顿；**配音语速检查只回答“已经生成好的整轨里，哪几句说得比其他句子明显快或慢”**，不识别内容、不联网。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 和一条 PCM WAV，运行 `check` | `speeds.csv`：序号、时间、字数、有声秒、每秒字数、相对中位数的倍数、状态（正常、快、慢、跳过）、建议 speed、字幕文字 |
| 同上 | `report.md`：全轨中位数语速、各状态条数、需要处理的字幕条和建议 speed |
| 加输出目录，运行 `verify` | 重新测量，与 speeds.csv 逐行比对，一致退出码 0，否则 1 |

## 怎么测、怎么判断

- **字数**：汉字每个算 1，英文单词每个算 1，数字串（如 2026、3.5）每串算 1，标点和空格不算。
- **有声秒**：10 毫秒帧均方根高于 `--threshold`（默认 -45 dBFS）算有声，间隔不足 0.25 秒的有声段连成一段；每条字幕的统计窗口是字幕时间段前后各放宽 `--margin`（默认 0.3 秒），但不越过相邻字幕的中点。
- **语速**：字数除以有声秒。以所有可测量句子的中位数为参照，相对倍数高于 `--fast`（默认 1.25）为快，低于 `--slow`（默认 0.8）为慢。
- **跳过**：字数不足 `--min-units`（默认 4）或有声不足 0.5 秒的句子不参与比较。
- **建议 speed**：`--base-speed` 乘以中位数再除以该句语速，限制在 0.25 到 4 之间。`--base-speed` 填生成这条整轨时用的 speed，没设过就是 1.0。
- 字数相同的句子读起来快慢本来就不同（数字、英文、长词），所以结果是筛选清单，不是判决。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_speed.py selftest
python3 scripts/voice_speed.py demo -o speed_demo
```

换成自己的文件：把 `speed_demo/cues.srt` 和 `speed_demo/dub.wav` 换成你的字幕和整轨配音（PCM WAV，其他格式先用 ffmpeg 转换）。重配被标出的句子用账号里的角色生成（需要 Key）：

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
python3 scripts/miragea_audio.py generate --text "这一句字数很多，需要放慢一点再配一遍。" --actor-name 我的声音 --speed 0.9 --format wav --wait --output line003.wav
```

检查并核对：

```bash
python3 scripts/voice_speed.py check speed_demo/cues.srt speed_demo/dub.wav -o speed_out
cat speed_out/report.md
python3 scripts/voice_speed.py verify speed_demo/cues.srt speed_demo/dub.wav speed_out
```

## 分步工作流

![配音语速检查工作流](assets/workflow.png)

1. **准备文件**：定稿字幕存成 UTF-8 的 SRT；整轨配音导出成 PCM WAV（其他格式先用 ffmpeg 转换）。
2. **check**：写出 `speeds.csv` 和 `report.md`，先看 `report.md` 里偏快和偏慢的清单。
3. **判断**：逐句试听——台词本来就该急促（惊呼）或缓慢（沉思）的保留；其余的按建议 speed 重配。
4. **重配**：只重配改过的句子，`generate` 加 `--speed` 建议值，再合回整轨。
5. **再检查并 verify**：重新 `check` 到清单只剩有意保留的，再用 `verify` 核对。交付时成片按平台要求标注 AI 生成内容。

命令清单见 `examples/notes.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这条配音里哪几句说得太快” | `check 字幕 配音轨 -o 目录`，交付 report.md |
| “我生成时用的是 speed 1.1，帮我算重配的值” | `check` 加 `--base-speed 1.1` |
| “差一点点的也要标出来” | 调小 `--fast`、调大 `--slow` 重新检查 |
| “只看特别离谱的” | 调大 `--fast`、调小 `--slow` 重新检查 |
| “语速差太多就让流水线停下” | `check` 加 `--strict` |
| “确认报告和文件是对得上的” | `verify 字幕 配音轨 目录` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_speed.py selftest
selftest ok

$ python3 scripts/voice_speed.py demo -o speed_demo
wrote speed_demo（cues.srt 6 条字幕，dub.wav 合成示例配音轨：第3条字数多、声音短，偏快；第4条字数少、声音长，偏慢）

$ python3 scripts/voice_speed.py check speed_demo/cues.srt speed_demo/dub.wav -o speed_out
第1条 0.50-3.00秒 12字 有声2.30秒 5.22字每秒 相对1.09 正常
第2条 3.40-6.00秒 11字 有声2.25秒 4.89字每秒 相对1.02 正常
第3条 6.40-8.80秒 27字 有声2.20秒 12.27字每秒 相对2.56 快 建议speed 0.39
第4条 9.20-14.00秒 9字 有声4.49秒 2.00字每秒 相对0.42 慢 建议speed 2.39
第5条 14.40-17.00秒 11字 有声2.34秒 4.70字每秒 相对0.98 正常
第6条 17.40-19.80秒 9字 有声2.04秒 4.41字每秒 相对0.92 正常
共 6 条字幕：正常 4、快 1、慢 1；中位数语速 4.79 字每秒
输出：speed_out/speeds.csv、report.md

$ cat speed_out/report.md
# 配音语速检查报告

字幕 6 条，配音轨 20.40 秒；全轨中位数语速 4.79 字每秒；偏快线 1.25 倍，偏慢线 0.80 倍；基准 speed 1。

| 状态 | 条数 |
|---|---|
| 正常 | 4 |
| 快 | 1 |
| 慢 | 1 |
| 跳过 | 0 |

## 需要处理的字幕条

- 第 3 条（6.40 到 8.80 秒）偏快：12.27 字每秒，是中位数的 2.56 倍，重配可试 --speed 0.39：这一句字数很多但是配得非常快所以听起来很急促不容易听清。
- 第 4 条（9.20 到 14.00 秒）偏慢：2.00 字每秒，是中位数的 0.42 倍，重配可试 --speed 2.39：这一句很短，配得很慢。

说明：字数 = 汉字 + 英文单词 + 数字串；只测量速度，不判断音色、译文和表演，不改音频，不改字幕。建议 speed 只是起点，重配后要再测一遍。

$ python3 scripts/voice_speed.py verify speed_demo/cues.srt speed_demo/dub.wav speed_out
字幕 6 条，报告 6 行；中位数语速 4.79 字每秒
核对通过：重新测量的结果与报告一致
```

示例字幕 6 条：第 3 条字多声短，被标为快；第 4 条字少声长，被标为慢；其余正常；`verify` 通过。示例里的建议 speed 来自合成示例音，仅演示算法。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 从头到尾听一遍 | 看整轨时长是否等于视频时长 | 本技能 |
|---|---|---|---|
| 个别句子过快或过慢 | 靠注意力，长片容易漏 | 整轨对得上也可能有局部偏差 | 逐条字幕算每秒字数，列清单 |
| 要调多少 | 凭感觉试 | 不涉及 | 按中位数推算先试的 speed |
| 可复现 | 否 | 是 | 同样的文件和参数，结果相同，`verify` 核对 |
| 会不会改文件 | 不涉及 | 不涉及 | 只读字幕和音频，只写报告 |

## 常见问题（FAQ）

**配音太快或太慢怎么检查？**
把定稿字幕存成 SRT，整轨导出 WAV，运行 `check 字幕 配音轨 -o 目录`，看 `report.md` 里偏快和偏慢的字幕条。

**配音每秒多少字算合适？**
没有统一标准，不同语言、内容和风格都不一样。本技能不设绝对值，只拿这一条整轨的中位数做参照，找出和其余句子差得多的。

**建议 speed 是怎么来的？**
用你生成时的 speed（`--base-speed`）乘以全轨中位数，再除以这一句的语速；这是线性推算，只是起点，重配后用 `check` 再测一遍。

**为什么有些句子被跳过？**
字数不足 4 或有声不足 0.5 秒的句子样本太小，测出来不准，默认不参与比较；用 `--min-units` 可以调整。

**数字、英文多的句子容易被标成慢吗？**
有可能。数字串和英文单词按 1 个单位计，但读起来比汉字长，所以结果只作筛选，请试听后再决定。

**能判断译文对不对、读得好不好吗？**
不能。只测量声音的有无和时长，不识别内容。要把声音转成文字对照文稿，用 voice-readback-check。

**需要 Key、显卡或 ffmpeg 吗？**
检查和核对都不需要 Key，不联网，不需要显卡和 ffmpeg，只用 Python 3.9+ 标准库；只有重配句子用 `generate` 时需要 Key。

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

- 只测量字数和有声时长，不理解语义；背景音乐、环境声很响时会被算作有声，请先用人声干轨或调高 `--threshold`。
- 只读标准 PCM WAV（8/16/24/32 位整数），多声道会混成单声道再测；字幕时间轴有误时，统计窗口会跟着错。
- 句内停顿也算在有声秒之外，所以停顿多的句子语速会被算得偏高。
- 配音合成的声音是 AI 生成内容，请按平台要求做好标识；使用他人声音必须先取得本人授权。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Dub speed check**: `voice_speed.py check` reads an SRT and a dub WAV, measures voiced seconds under every subtitle line, divides the unit count by it, flags lines clearly faster or slower than the track median and suggests a `--speed` value to try when regenerating; `verify` measures again against the report. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It only measures: results are hints, not verdicts, and some fast or slow lines are intended.

**关键词**：配音语速检查、配音语速不一致、配音太快怎么调、配音语速太慢怎么办、字幕语速测量、多语言配音语速核对、dubbing speaking rate check、dub too fast or too slow
