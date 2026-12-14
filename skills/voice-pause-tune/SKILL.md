---
name: "voice-pause-tune"
description: "配音停顿统一、配音静音裁剪、逐句配音拼接技能：给把长文案逐句生成配音再拼成整轨的人用，解决“有的句子开头空一秒、有的句子结尾拖半天，拼起来节奏忽快忽慢”“每句头尾静音长短不一，句间停顿全凭运气”的问题；`measure` 读取一批 WAV，报告每段开头静音、结尾静音和句中最长停顿，并算出相邻两句现在的停顿范围；`tune` 把每段头尾静音裁成你指定的长度（句首 --lead、句尾 --tail，不足会补数字静音），再用固定的 --gap 间隔按文件名顺序拼成 joined.wav，同时写出 timeline.csv（每句在整轨里的起止秒）和 pause_report.csv，写出后回读核对每段头尾和总长；`verify` 复核一批文件的头尾静音是否在上限内。只裁静音，不改人声、不改句中停顿（只报告）、不调音量、不做降噪，不判断多长的停顿才好听；采样率不同的文件会拒绝而不重采样。本地需要 Python 3.9+ 标准库，无需显卡，不需要 Key、不联网；逐句生成配音用官方客户端 generate，需要 Key。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Voiceover pause tuning: trim leading and trailing silence of sentence clips and join them with an even gap."
version: "1.0.0"
display_name: "配音停顿统一｜逐句配音静音裁剪·句间停顿统一·拼接整轨"
display_name_en: "Voiceover Pause Tune · Trim Silence and Even Gaps"
description_zh: "配音停顿统一：测量逐句配音WAV的句首句尾静音和句中最长停顿，按你定的数值裁成统一长度，再用固定间隔拼成整轨并给出时间表，只裁静音不碰人声，适合有声书、口播和课程旁白，本地运行。"
description_en: "Voiceover pause tuning: measure the leading and trailing silence and the longest inner pause of every sentence WAV, trim each clip to one lead and tail, join them with a fixed gap and write a timeline. It only removes silence and never touches the voice. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音停顿统一", "配音静音裁剪", "配音句间停顿", "逐句配音拼接", "配音头尾静音", "配音节奏均匀", "AI配音停顿太长", "去除配音首尾空白", "voiceover pause tuning", "trim silence from tts clips", "even gap between audio clips", "join wav clips with fixed gap", "ai voice pacing"]
---

# 配音停顿统一

![配音停顿统一：测量句首句尾静音，统一裁剪，固定间隔拼成整轨](assets/cover.png)

配音停顿统一是把逐句生成的配音 WAV 统一成均匀节奏的技能：给把长文案分句配音再拼成整轨的人用，解决每句开头结尾静音长短不一、拼起来忽快忽慢的问题，先测量句首句尾静音和句中最长停顿，再裁成同一长度并用固定间隔拼成整轨，给出时间表，只裁静音不碰人声，本地完成。

## 一句话定义

配音停顿统一 = 一批逐句生成的配音 WAV → `voice_pause.py measure` 量出每段句首静音、句尾静音和句中最长停顿 → `tune` 把头尾静音裁成统一长度并用固定间隔拼成 `joined.wav` → `timeline.csv` 给出每句在整轨里的位置；只裁静音，不改人声。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 有声书、长文章配音的人 | 分句生成几百段配音，每段头尾空白长短不一，拼成整轨后节奏忽快忽慢 |
| 口播、课程配音的人 | 每句开头多空一秒、结尾拖半天，需要把停顿压到统一的自然长度 |
| 做字幕或对轨的人 | 整轨里每句的起止时间要准，统一头尾后 timeline.csv 直接给出每句位置 |
| 做视频旁白的人 | 想让句间停顿固定为 0.3 到 0.5 秒这样的数，便于后期剪辑 |
| 交付前质检的人 | 批量检查头尾静音是否超限，不合格的找出来重配或重裁 |

和同类技能的分工：voice-loudness-normalize 统一各段音量，不管停顿；voice-qc 检查时长、峰值等质量问题；voice-length-budget 在配音前估算文案时长；voice-stem-handoff 把逐句配音按字幕时间放置并导出标签；**配音停顿统一管“每段头尾静音和句间停顿”**：裁成统一长度，再按固定间隔拼接。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一个文件夹或多个 WAV，运行 `measure` | 终端逐段报告开头静音、结尾静音、句中最长停顿，以及相邻两句现在的停顿范围；加 `-o` 写出 `pause_report.csv` |
| 同样的 WAV，运行 `tune` | `trimmed/`：头尾静音统一后的每一段（mono 16 位 WAV） |
| 同样的输入 | `joined.wav`：按文件名顺序、用固定间隔拼成的整轨 |
| 同样的输入 | `timeline.csv`：每句在整轨里的开始秒和结束秒；`pause_report.csv`：处理前后对照 |
| 一批 WAV，运行 `verify` | 每段头尾静音是否在上限内，全部达标退出码 0，否则 1 |

## 规则说明

- **静音判定**：每 10 毫秒为一帧，帧的 RMS 低于 `--threshold`（默认 -45 dBFS）算静音；第一个有声帧之前是句首静音，最后一个有声帧之后是句尾静音。底噪很高的录音请把阈值调高，例如 -35。
- **统一长度**：`--lead` 是句首保留的静音（默认 0.05 秒），`--tail` 是句尾保留的静音（默认 0.10 秒）；原来更长就裁掉，更短就补数字静音。
- **句间停顿**：相邻两句的停顿 = 前一句 `--tail` + `--gap`（默认 0.35 秒）+ 后一句 `--lead`，所有句子之间一样长。
- **句中停顿只报告**：逗号处、换气处的停顿属于表达的一部分，脚本只列出最长的一处，不缩短。
- **回读核对**：写出每个文件后重新读取，头尾静音与设定值相差超过 0.011 秒就停止；`joined.wav` 的总长必须等于各段加间隔之和。
- **不做的事**：不改人声、不调音量、不降噪、不重采样（采样率不同的文件会被拒绝）、不判断多长的停顿才好听，数值由你定。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_pause.py selftest
python3 scripts/voice_pause.py demo -o pause_demo
python3 scripts/voice_pause.py measure pause_demo -o pause_report
```

换成自己的文件：把 `pause_demo` 换成存放逐句 WAV 的文件夹，文件名按句子顺序排好（如 line001.wav、line002.wav）。逐句生成配音用账号里的角色（需要 Key）：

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
python3 scripts/miragea_audio.py generate --text "第一句配音文案。" --actor-name 我的声音 --format wav --wait --output clips/line001.wav
```

统一并复核：

```bash
python3 scripts/voice_pause.py tune pause_demo -o pause_out --lead 0.05 --tail 0.10 --gap 0.35
cat pause_out/timeline.csv
python3 scripts/voice_pause.py verify pause_out/trimmed
```

## 分步工作流

![配音停顿统一工作流](assets/workflow.png)

1. **逐句生成**：长文案先按句拆开，用官方客户端 `generate` 分别生成 WAV，文件名按顺序编号。
2. **measure**：看每段头尾静音和相邻两句现在的停顿范围，判断是否需要统一。
3. **tune**：选定句首、句尾和句间数值，生成 `trimmed/`、`joined.wav` 和 `timeline.csv`。
4. **verify**：对 `trimmed/` 复核，确认每段头尾都在上限内。
5. **听一遍**：连起来试听。数值适不适合文体由你判断，诗朗诵、新闻和儿童故事的合适停顿不一样。

命令清单见 `examples/notes.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “看看这些配音每句前后空了多久” | `measure`，报告头尾静音和句中最长停顿 |
| “把每句前后的空白统一一下” | `tune`，交付 `trimmed/` 和 `pause_report.csv` |
| “拼成一条整轨，句子之间停 0.4 秒” | `tune --gap 0.4`，交付 `joined.wav` 和 `timeline.csv` |
| “哪几句头尾超过 0.2 秒” | `verify --lead-max 0.2 --tail-max 0.2` |
| “这批配音底噪有点大，静音识别不准” | 调高 `--threshold`（如 -35）重新 `measure` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_pause.py selftest
selftest ok

$ python3 scripts/voice_pause.py demo -o pause_demo
wrote pause_demo（line1.wav 到 line4.wav，合成示例音，开头和结尾的静音长短不一）

$ python3 scripts/voice_pause.py measure pause_demo -o pause_report
line1.wav：开头静音 1.20 秒，结尾静音 0.10 秒，句中最长停顿 0.16 秒（共 3.80 秒）
line2.wav：开头静音 0.05 秒，结尾静音 1.48 秒，句中最长停顿 0.16 秒（共 4.45 秒）
line3.wav：开头静音 0.60 秒，结尾静音 0.62 秒，句中最长停顿 0.16 秒（共 3.20 秒）
line4.wav：开头静音 0.15 秒，结尾静音 0.90 秒，句中最长停顿 0.16 秒（共 3.85 秒）
相邻两句之间的停顿 = 前一句结尾静音 + 后一句开头静音，现在最短约 0.15 秒，最长约 2.08 秒
报告：pause_report/pause_report.csv

$ python3 scripts/voice_pause.py tune pause_demo -o pause_out --lead 0.05 --tail 0.10 --gap 0.35
line1.wav：开头 1.20→0.05 秒，结尾 0.10→0.10 秒，句中最长停顿 0.16 秒（未改动）
line2.wav：开头 0.05→0.05 秒，结尾 1.48→0.10 秒，句中最长停顿 0.16 秒（未改动）
line3.wav：开头 0.60→0.05 秒，结尾 0.62→0.10 秒，句中最长停顿 0.16 秒（未改动）
line4.wav：开头 0.15→0.05 秒，结尾 0.90→0.10 秒，句中最长停顿 0.16 秒（未改动）
共 4 段，相邻两句停顿统一为 0.50 秒（句尾 0.10 + 间隔 0.35 + 句首 0.05）；总长 11.85 秒
输出：pause_out/joined.wav、timeline.csv、pause_report.csv、trimmed/（4 个文件）

$ cat pause_out/timeline.csv
﻿序号,文件,开始秒,结束秒
1,line1.wav,0.000,2.650
2,line2.wav,3.000,6.070
3,line3.wav,6.420,8.550
4,line4.wav,8.900,11.850

$ python3 scripts/voice_pause.py verify pause_out/trimmed
line1.trim.wav：开头 0.05 秒，结尾 0.10 秒，达标（上限 0.15 / 0.20）
line2.trim.wav：开头 0.05 秒，结尾 0.10 秒，达标（上限 0.15 / 0.20）
line3.trim.wav：开头 0.05 秒，结尾 0.10 秒，达标（上限 0.15 / 0.20）
line4.trim.wav：开头 0.05 秒，结尾 0.10 秒，达标（上限 0.15 / 0.20）
全部达标
```

示例中四段合成音的句首句尾静音从 0.05 到 1.48 秒不等，统一后每段都是句首 0.05、句尾 0.10 秒，相邻两句的停顿都是 0.50 秒。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 在剪辑软件里逐段拖 | 整轨加一个“去静音”效果 | 本技能 |
|---|---|---|---|
| 头尾静音 | 靠眼睛对波形 | 句中换气也可能被一起吃掉 | 只裁句首句尾，句中停顿只报告 |
| 句间停顿 | 手工量，每句不一样 | 无法固定 | 前句尾 + 间隔 + 后句首，处处一样 |
| 每句位置 | 要另外记 | 没有 | `timeline.csv` 给出起止秒 |
| 核对 | 听 | 听 | 写出后回读头尾和总长 |
| 批量 | 几百句要几小时 | 一次处理整条 | 一条命令处理整个文件夹 |

## 常见问题（FAQ）

**AI 配音每句前后空白太长怎么处理？**
先用 `measure` 看每段的句首和句尾静音，再用 `tune --lead 0.05 --tail 0.10` 把它们裁成统一长度；只有静音被裁掉，人声不变。

**怎么让逐句生成的配音拼起来停顿均匀？**
`tune` 会把每段头尾静音统一后，用固定的 `--gap` 间隔拼成 `joined.wav`，相邻两句的停顿处处等于句尾加间隔加句首。

**配音里的静音怎么批量去掉？**
把所有 WAV 放进一个文件夹，运行 `voice_pause.py tune 文件夹 -o 输出目录`，头尾静音按设定值批量裁剪，原文件不会被修改。

**句子中间的停顿会被删掉吗？**
不会。逗号和换气处的停顿属于表达的一部分，脚本只在报告里列出每段最长的一处，不缩短。

**静音阈值怎么选？**
默认 -45 dBFS。录音底噪高、头尾裁不掉时，把 `--threshold` 调高到 -35 左右再 `measure` 看结果；人声很轻时则调低。

**停顿多长才自然？**
没有统一标准，取决于文体和语速，脚本不替你判断。可以先用默认值拼一段试听，再调整 `--gap`。

**需要 Key、显卡或 ffmpeg 吗？**
测量、裁剪、拼接都不需要 Key，不联网，不需要显卡和 ffmpeg，只用 Python 3.9+ 标准库；只有用 `generate` 逐句生成配音时需要 Key。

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

- 只读取 PCM WAV（8/16/24/32 位），多声道会合并成单声道输出；MP3 等格式请先转成 WAV。
- 所有片段采样率必须相同，脚本不重采样。
- 静音按音量阈值判断，很轻的气声、尾音可能被当作静音；请听一遍确认，必要时调低阈值。
- 不改音量、不降噪、不修复读错的字；音量统一请用 voice-loudness-normalize。
- 配音合成的声音是 AI 生成内容，请按平台要求做好标识。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voiceover pause tuning**: `voice_pause.py measure` reports the leading silence, trailing silence and longest inner pause of every WAV clip; `tune` trims each clip to a fixed lead and tail and joins them with a fixed gap into joined.wav with a timeline.csv. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It only removes silence and never changes the voice, the inner pauses, the volume or the sample rate: lead, tail and total length are read back after writing.

**关键词**：配音停顿统一、配音静音裁剪、配音句间停顿、逐句配音拼接、配音头尾静音、配音节奏均匀、voiceover pause tuning、trim silence from tts clips、even gap between audio clips
