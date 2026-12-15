---
name: "voice-gap-check"
description: "配音漏配检查、配音漏句检查、字幕对轨检查技能：给做视频配音、多语言配音和短剧译制的人用，解决“整轨配音交付后才发现某句没配”“配音比字幕长、拖到下一句”“字幕和声音对不上”的问题；`check` 读入一份 SRT 和一条整轨 WAV，逐条字幕测量覆盖率、起声延迟和超出秒数，标出漏配、偏少、超出，另列字幕外有声音的片段，写出 coverage.csv、extra_voice.csv 和 report.md；`verify` 重新测量并与报告比对。只测量，不判断译文和表演，不剪不移音频，不改字幕；覆盖率靠 10 毫秒帧音量判断，背景音乐和环境声过大时需要调高阈值，结果是提示不是结论。本地需要 Python 3.9+ 标准库，无需显卡，不需要 Key、不联网；补录漏配的句子用官方客户端 generate，需要 Key。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Check a dubbing track against its SRT for missing or short voice lines."
version: "1.0.0"
display_name: "配音漏配检查｜字幕对轨·漏配句清单·配音拖出字幕"
display_name_en: "Dub Gap Check"
description_zh: "配音漏配检查：整轨配音交付前逐条核对字幕，找出没有声音的漏配句、声音偏少的句子、拖出字幕结尾的配音和字幕外多余的声音，导出覆盖率报告，只测量不改动，本地运行无需显卡可离线试跑。"
description_en: "Dub gap check: compare a finished dubbing track with its SRT before delivery, list subtitle lines with no voice or too little voice, voice that runs past the line, and voice where no subtitle exists, and write a coverage report. Measures only. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音漏配检查", "配音漏句检查", "字幕对轨检查", "配音与字幕对不上", "多语言配音交付核对", "整轨配音覆盖率", "短剧译制配音审核", "配音比字幕长怎么查", "dubbing track missing lines check", "dub vs subtitle coverage checker", "find untranslated dubbing gaps", "srt voice coverage report"]
---

# 配音漏配检查

![配音漏配检查：整轨配音交付前逐条字幕查有没有声音](assets/cover.png)

配音漏配检查是整轨配音交付前核对字幕的技能：给做视频配音、多语言配音和短剧译制的人用，解决某句字幕下面根本没有声音、配音拖出字幕结尾、字幕外多出一段声音而没人发现的问题，逐条字幕测量声音覆盖率并导出清单，由你决定补录哪几句。

## 一句话定义

配音漏配检查 = 一份 SRT 字幕 + 一条整轨配音 WAV → `voice_gap.py check` 对每条字幕的时间段测量声音覆盖率、起声延迟和超出秒数，标出漏配、偏少、超出，并列出字幕外多出来的声音，写出 `coverage.csv`、`extra_voice.csv`、`report.md` → 你只补录有问题的句子 → `verify` 重新测量核对；只测量，不剪不移音频，不改字幕，不评价译文和表演。

## 为什么交付前要查

2026 年 12 月 15 日 ElevenLabs 发布 Eleven Dubbing v2.5，官方用“未配音片段减少 64%”“重复旁白配音减少 96%”说明新模型的改进，这两项恰好是配音交付审核最看重的问题：该有声音的地方没声音，不该重复的地方重复。无论配音由哪个模型或工具生成，整轨交付前都值得按字幕时间轴对一遍，漏了的句子在这里发现，比成片上线后被观众发现便宜得多。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做多语言配音、视频本地化的人 | 一条整轨配音要按原字幕时间轴验收，逐语言查有没有漏句 |
| 做短剧、漫剧译制的人 | 每集几十条字幕，人工听一遍容易漏，想先拿到一份漏配清单 |
| 做口播和课程视频的人 | 逐句配音拼成整轨后，担心某一句生成失败被拼成了静音 |
| 配音后期和审片的人 | 想知道哪些句子配音比字幕长、压到了下一句 |
| 团队里管交付的人 | 想让流水线在有漏配时返回非零，自动拦下 |

和同类技能的分工：voice-qc 查单个音频的音量、爆音和静音；quips-subtitle-drift-check 用识别把声音转成文字再对字幕；quips-dub-delivery-check 对照多语言配音版本；**配音漏配检查只回答“这条字幕的时间段里有没有声音、声音有多满、有没有拖出去”**，不识别内容、不联网。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 和一条整轨 PCM WAV，运行 `check` | `coverage.csv`：序号、字幕起止、覆盖率、起声延迟、超出秒数、状态、字幕文字 |
| 同上 | `extra_voice.csv`：字幕外有声音的片段起止和时长 |
| 同上 | `report.md`：各状态的条数、需要处理的字幕条清单、字幕外有声音的片段 |
| 加输出目录，运行 `verify` | 重新测量，与 coverage.csv、extra_voice.csv 逐行比对，一致退出码 0，否则 1 |

## 状态怎么判断

- **有声**：10 毫秒一帧，帧音量高于 `--threshold`（默认 -45 dBFS）算有声；间隔不到 0.25 秒的有声段连在一起，词与词之间的换气不算空洞。
- **漏配**：这条字幕的时间段里覆盖率低于 10%。
- **偏少**：覆盖率低于 `--min-cover`（默认 60%），常见于只配了前半句。
- **超出**：声音在字幕结束后继续超过 `--margin`（默认 0.3 秒），最多算到下一条字幕开始。
- **字幕外有声音**：一段声音与任何字幕（前后各放宽 `--margin`）都不相交。
- **起声延迟**：这条字幕开始后多久才出现第一个声音，只列出，不判断。
- 所有数字都只是测量值，阈值由你调；配音轨里带背景音乐或环境声时，把 `--threshold` 调高，或者先用干声轨检查。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_gap.py selftest
python3 scripts/voice_gap.py demo -o gap_demo
```

换成自己的文件：把 `gap_demo/cues.srt` 和 `gap_demo/dub.wav` 换成你的字幕和整轨配音（PCM WAV）。补录漏配的句子用账号里的角色生成（需要 Key）：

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
python3 scripts/miragea_audio.py generate --text "这一句在配音轨里是空的。" --actor-name 我的声音 --format wav --wait --output line003.wav
```

检查并核对：

```bash
python3 scripts/voice_gap.py check gap_demo/cues.srt gap_demo/dub.wav -o gap_out
cat gap_out/report.md
python3 scripts/voice_gap.py verify gap_demo/cues.srt gap_demo/dub.wav gap_out
```

## 分步工作流

![配音漏配检查工作流](assets/workflow.png)

1. **准备两个文件**：定稿字幕存成 UTF-8 的 SRT，整轨配音导出成 PCM WAV（其他格式先用 ffmpeg 转换）。
2. **check**：写出 `coverage.csv`、`extra_voice.csv`、`report.md`，先看 `report.md` 里的清单。
3. **补录**：只重配清单里的句子，用逐句生成，再合回整轨；超出和偏少的句子先看是不是文案比字幕时间长，必要时改稿或调语速。
4. **再检查并 verify**：重新 `check` 到清单清零，再用 `verify` 核对报告和测量一致。
5. **交付**：把整轨合成进视频，成片按平台要求标注 AI 生成内容。

命令清单见 `examples/notes.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这条配音轨按字幕查一下有没有漏句” | `check 字幕 配音轨 -o 目录`，交付 report.md |
| “配音有没有拖到下一句” | 看报告里状态为超出的条目和超出秒数 |
| “背景音乐太大，整条都判成有声” | 调高 `--threshold` 重新检查，或改用干声轨 |
| “有漏配就让流水线停下” | `check` 加 `--strict` |
| “确认报告和音频是对得上的” | `verify 字幕 配音轨 目录` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_gap.py selftest
wrote /tmp/tmpb2a6fmfv（cues.srt 6 条字幕，dub.wav 合成示例配音轨：第3条没有声音，第5条只配了一部分，第2条的声音拖过了结尾，字幕外另有一段声音）
selftest ok

$ python3 scripts/voice_gap.py demo -o gap_demo
wrote gap_demo（cues.srt 6 条字幕，dub.wav 合成示例配音轨：第3条没有声音，第5条只配了一部分，第2条的声音拖过了结尾，字幕外另有一段声音）

$ python3 scripts/voice_gap.py check gap_demo/cues.srt gap_demo/dub.wav -o gap_out
第1条 0.50-3.00秒 覆盖率92% 起声延迟0.10秒 超出0.00秒 正常
第2条 3.40-6.40秒 覆盖率97% 起声延迟0.10秒 超出0.40秒 超出
第3条 6.80-9.00秒 覆盖率9% 起声延迟0.00秒 超出0.00秒 漏配
第4条 9.40-12.40秒 覆盖率93% 起声延迟0.10秒 超出0.00秒 正常
第5条 12.80-16.00秒 覆盖率51% 起声延迟0.31秒 超出0.00秒 偏少
第6条 16.40-18.40秒 覆盖率86% 起声延迟0.11秒 超出0.00秒 正常
字幕外有声音：19.20-19.80秒（0.60秒）
共 6 条字幕：正常 3、超出 1、漏配 1、偏少 1；字幕外有声音 1 段
输出：gap_out/coverage.csv、extra_voice.csv、report.md

$ cat gap_out/report.md
# 配音漏配检查报告

字幕 6 条，配音轨 20.20 秒；阈值 -45 dBFS，覆盖率下限 60%，容差 0.30 秒。

| 状态 | 条数 |
|---|---|
| 正常 | 3 |
| 漏配 | 1 |
| 偏少 | 1 |
| 超出 | 1 |
| 字幕外有声音 | 1 |

## 需要处理的字幕条

- 第 2 条（3.40 到 6.40 秒）超出，覆盖率 97%：先看第一个问题，配音为什么会漏句。
- 第 3 条（6.80 到 9.00 秒）漏配，覆盖率 9%：这一句在配音轨里是空的。
- 第 5 条（12.80 到 16.00 秒）偏少，覆盖率 51%：第五句只配了前半截，后面没有声音了。

## 字幕外有声音

- 19.20 到 19.80 秒（0.60 秒）

说明：只测量声音有没有、在哪里，不判断译文和表演，不改音频，不改字幕。

$ python3 scripts/voice_gap.py verify gap_demo/cues.srt gap_demo/dub.wav gap_out
字幕 6 条，报告 6 行；字幕外有声音 1 段，报告 1 段
核对通过：重新测量的结果与报告一致
```

示例字幕 6 条、合成配音轨一条：第 3 条没有声音，第 5 条只配了一部分，第 2 条的声音拖过了结尾，字幕外另有一段声音；`verify` 通过。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 从头到尾听一遍 | 看波形目测 | 本技能 |
|---|---|---|---|
| 漏句发现 | 靠注意力，长片容易漏 | 要逐条对时间轴 | 逐条字幕自动测量，列清单 |
| 记录形式 | 没有 | 没有 | CSV 和 Markdown 报告，带起止秒 |
| 声音拖出字幕 | 凭感觉 | 要放大看 | 给出超出秒数 |
| 可复现 | 否 | 否 | 同样的文件和参数，结果相同，`verify` 核对 |
| 会不会改文件 | 不涉及 | 不涉及 | 只读字幕和音频，只写报告 |

## 常见问题（FAQ）

**配音漏句怎么检查？**
把定稿字幕存成 SRT，整轨配音导出成 PCM WAV，运行 `check 字幕 配音轨 -o 目录`，看 `report.md` 里状态为“漏配”的字幕条。

**配音比字幕长、压到下一句怎么发现？**
看 `coverage.csv` 的“超出秒数”和状态“超出”。超出的部分最多算到下一条字幕开始，因为那段时间属于下一句。

**配音轨有背景音乐，结果全是“正常”怎么办？**
背景音乐会让整条轨都超过阈值。把 `--threshold` 调高，或者用只含人声的干声轨检查。

**覆盖率 60% 就算正常吗？**
默认下限是 60%，可以用 `--min-cover` 改；语速慢、句中停顿多的配音，覆盖率本来就低一些，所以结果是提示，不是结论。

**能检查译文对不对、读得好不好吗？**
不能。只测量某条字幕的时间段里有没有声音，不识别内容。要把声音转成文字对照文稿，用 voice-readback-check。

**需要 Key、显卡或 ffmpeg 吗？**
检查和核对都不需要 Key，不联网，不需要显卡和 ffmpeg，只用 Python 3.9+ 标准库；只有补录句子用 `generate` 时需要 Key。

**支持 MP3 或视频文件吗？**
不直接支持，只读 PCM WAV；先用 ffmpeg 把音轨导出成 WAV 再检查。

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

- 靠音量判断“有没有声音”，不分人声和音乐，不识别语言和内容，可能多报也可能漏报。
- 只读标准 PCM WAV（8/16/24/32 位整数），多声道会混成单声道再测量。
- 字幕时间轴本身有误时，报告会跟着错，先确认字幕准确。
- 配音合成的声音是 AI 生成内容，请按平台要求做好标识；使用他人声音必须先取得本人授权。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Dub gap check**: `voice_gap.py check` compares a dubbing track (WAV) with its SRT, measures voice cover, late start and overrun for every subtitle line, flags missing, short and overrunning lines and voice with no subtitle, and `verify` measures again against the report. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It only measures loudness per 10 ms frame: results are hints, not verdicts, and loud background music needs a higher threshold.

**关键词**：配音漏配检查、配音漏句检查、字幕对轨检查、配音与字幕对不上、多语言配音交付核对、dubbing track missing lines check、dub vs subtitle coverage checker
