---
name: "voice-seam-declick"
description: "配音接缝爆音处理、配音拼接咔哒声、逐句配音淡入淡出技能：给把逐句生成的配音拼成整轨的人用，解决“每句之间啪一声”“拼起来像卡带”“不知道是哪个接缝出的问题”的麻烦；`check` 读取每个 WAV 片段，报告开头结尾最后 1 毫秒的电平，以及直接拼接时相邻两段接缝处的采样跳变（上一段最后一个采样与下一段第一个采样之差，按满幅比例），超过 --jump 的标为疑似爆音；`join` 给每段头尾做 --fade 毫秒的升余弦淡入淡出，再用 --gap 秒的静音隔开，或用 --overlap 毫秒让前一段尾部和后一段头部按互补权重交叠，输出 joined.wav（单声道 16 位）和 seams.csv，写出后立刻回读；`verify` 可随时对整轨再核对：采样率一致、整轨最大相邻采样跳变不超过阈值、开头结尾已淡入淡出。只改每段头尾，不改中段音量，不降噪，不重采样（采样率不同直接拒绝），不判断多长的淡入才好听，数值由你定。本地需要 Python 3.9+ 标准库，无需显卡，不需要 Key、不联网；生成各句配音用官方客户端 generate，需要 Key。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Voiceover seam declick: measure sample jumps between clips, fade the edges, join with a gap or crossfade."
version: "1.0.0"
display_name: "配音接缝爆音处理｜逐句拼接咔哒声·淡入淡出·交叠拼轨"
display_name_en: "Voiceover Seam Declick · Fade and Join Clips"
description_zh: "配音接缝爆音处理：检查逐句配音拼接处的采样跳变，用升余弦淡入淡出加固定间隔或交叠拼成整轨，写出接缝表并回读核对跳变已降低，适合有声书、课程、口播和短视频旁白，本地运行无需显卡。"
description_en: "Voiceover seam declicking: measure the sample jump where sentence clips meet, fade every clip edge with a raised cosine, join with a fixed gap or an overlap, write a seam table and read the track back to confirm the jumps are gone. Offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音接缝爆音处理", "配音拼接咔哒声", "逐句配音淡入淡出", "配音拼接爆音怎么消除", "AI配音句子之间有啪的一声", "音频拼接交叉淡化", "配音拼成整轨", "配音接缝检查", "voiceover seam declick", "tts audio clip click between sentences", "crossfade tts chunks", "join wav clips without click", "fix pop when concatenating audio"]
---

# 配音接缝爆音处理

![配音接缝爆音处理：给逐句配音的接缝做淡入淡出，拼成没有咔哒声的整轨](assets/cover.png)

配音接缝爆音处理是检查并消除逐句配音拼接处咔哒声的技能：给把一句一句生成的 WAV 拼成整轨的人用，解决句与句之间啪一声、像卡带的问题，先量出每个接缝的采样跳变，再用淡入淡出加固定间隔或交叠拼轨，写出后回读核对。

## 一句话定义

配音接缝爆音处理 = 一批逐句生成的 WAV 片段 → `voice_seam.py check` 量出每个接缝直接拼接的采样跳变 → `join` 给每段头尾做升余弦淡入淡出，用固定间隔或交叠拼成 `joined.wav` 并写出 `seams.csv` → `verify` 回读核对整轨没有超过阈值的跳变；不改中段音量，不降噪，不重采样。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做有声书、长文章配音的人 | 一句一条生成再拼成整章，句间总有一声轻响 |
| 做课程、讲稿配音的人 | 几十段讲解拼成一条音轨，想先知道是哪几个接缝有问题 |
| 做口播、短视频旁白的人 | 剪辑里把配音一条条摆进时间线，接缝处像卡带 |
| 做逐句配音流水线的人 | 在统一停顿之后再加一道接缝平滑，交给剪辑或混音 |
| 交付前核对的人 | 想拿到一份接缝表，证明每个接缝都处理过 |

和同类技能的分工：voice-pause-tune 统一每段头尾的静音长度和句间间隔；voice-loudness-normalize 统一各段响度；voice-qc 检查电平、削波和异常长度；voice-script-split 在生成前把文案切成逐句；**配音接缝爆音处理只管“拼接那一刻波形有没有突然跳变”**：量接缝、做淡入淡出、回读核对。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 若干 WAV 文件或一个文件夹，运行 `check` | 终端逐段报告时长、开头和结尾电平、与下一段接缝的跳变，标出疑似爆音；加 `-o` 写出 seam_check.csv |
| 同样的片段，运行 `join -o 目录` | `joined.wav`：单声道 16 位，采样率与输入一致，每段头尾已淡入淡出 |
| 同样的输入 | `seams.csv`：接缝序号、约在整轨第几秒、直接拼接时的跳变 |
| 片段加整轨，运行 `verify --joined` | 采样率一致、最大相邻采样跳变不超过阈值、开头结尾为静音，退出码 0，否则 1 |

## 规则说明

- **接缝跳变**：上一段最后一个采样与下一段第一个采样的差的绝对值，按满幅（1.0）的比例算。`--jump` 默认 0.05，超过就标“疑似爆音”，数值由你调。
- **淡入淡出**：每段开头 `--fade` 毫秒做升余弦淡入，结尾做淡出，默认 15 毫秒；只改头尾，中段不动；片段短于两倍淡入时长时，淡入淡出各取片段的一半。
- **间隔或交叠**：默认段间插入 `--gap` 秒静音（0.30）；也可以用 `--overlap` 毫秒让前后两段按互补的升余弦权重交叠混合，此时不留间隔，整轨会缩短相应的时长。两个参数只能选一个。
- **采样率**：片段采样率必须一致，不一致就拒绝并报出文件名，不做重采样；输出固定为单声道 16 位 WAV，多声道输入取平均。
- **回读核对**：写出 `joined.wav` 后重新读取，核对采样率并计算整轨最大相邻采样跳变，写在终端里。
- **不做的事**：不改中段音量，不降噪，不修复削波，不判断多长的淡入最自然，数值由你听过再定。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_seam.py selftest
python3 scripts/voice_seam.py demo -o seam_demo
python3 scripts/voice_seam.py check seam_demo
```

换成自己的配音：把 `seam_demo` 换成放 WAV 片段的文件夹（按文件名排序拼接）。逐句生成配音用账号里的角色（需要 Key）：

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
python3 scripts/miragea_audio.py generate --text "第一句配音文案。" --actor-name 我的声音 --format wav --wait --output clip01.wav
```

处理并核对：

```bash
python3 scripts/voice_seam.py join seam_demo -o seam_out --fade 15 --gap 0.3
cat seam_out/seams.csv
python3 scripts/voice_seam.py verify seam_demo --joined seam_out/joined.wav
```

## 分步工作流

![配音接缝爆音处理工作流](assets/workflow.png)

1. **准备片段**：把逐句配音保存成同一采样率的 WAV，文件名按顺序编号（clip01.wav、clip02.wav）。
2. **check**：看哪些接缝的跳变超过阈值，以及各段开头结尾是不是切在声音中间。
3. **join**：选 `--gap` 或 `--overlap`，写出 `joined.wav` 和 `seams.csv`。
4. **verify**：确认整轨没有超过阈值的跳变，开头结尾已淡入淡出。
5. **试听**：重点听接缝处；吃字就缩短 `--fade` 或 `--overlap`，仍有声响就适当加长。

命令清单见 `examples/notes.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这些配音拼起来每句中间啪一声，帮我看看” | `check 文件夹`，报告哪些接缝跳变过大 |
| “拼成一条，句间留半秒” | `join 文件夹 -o 输出目录 --gap 0.5` |
| “不要留空，用交叠拼” | `join 文件夹 -o 输出目录 --overlap 20` |
| “淡入短一点，怕吃字” | 把 `--fade` 改小再 `join` |
| “确认整轨没问题” | `verify 文件夹 --joined 输出目录/joined.wav` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_seam.py selftest
selftest ok

$ python3 scripts/voice_seam.py demo -o seam_demo
wrote 3 demo clips to seam_demo (24000 Hz, cut at non-zero samples on purpose)

$ python3 scripts/voice_seam.py check seam_demo
共 3 个片段，采样率 24000 Hz；--jump 0.050
clip01.wav               时长   1.20s 开头   -9.1 dBFS 结尾  -12.5 dBFS 与下一段接缝跳变 0.3335 疑似爆音
clip02.wav               时长   0.90s 开头   -9.1 dBFS 结尾  -14.2 dBFS 与下一段接缝跳变 0.5452 疑似爆音
clip03.wav               时长   1.50s 开头   -9.1 dBFS 结尾   -9.3 dBFS 与下一段接缝跳变 - 末尾
疑似爆音接缝：2 / 2

$ python3 scripts/voice_seam.py join seam_demo -o seam_out --fade 15 --gap 0.3
wrote seam_out/joined.wav (4.21s, 24000 Hz) and seams.csv
回读：采样率一致 是；整轨相邻采样最大跳变 0.0288（直接拼接的最大接缝跳变 0.5452）

$ cat seam_out/seams.csv
﻿接缝,约在秒,直接拼接的跳变
1,1.351,0.3335
2,2.553,0.5452

$ python3 scripts/voice_seam.py verify seam_demo --joined seam_out/joined.wav
整轨 4.21s，最大相邻采样跳变 0.0288
通过：整轨没有超过 --jump 的跳变，开头结尾已淡入淡出
```

示例中三段合成音在非零采样点处被切开，直接拼接的两个接缝跳变分别是 0.3335 和 0.5452；处理后整轨最大相邻采样跳变降到 0.0288，`verify` 通过。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 直接拼接（ffmpeg concat 或手工摆放） | 只加固定静音 | 本技能 |
|---|---|---|---|
| 接缝处波形 | 可能突然跳变，听成啪的一声 | 静音前后的跳变仍在 | 每段头尾淡入淡出，跳变被压低 |
| 哪个接缝有问题 | 靠耳朵找 | 靠耳朵找 | `check` 给出每个接缝的跳变数值 |
| 可调参数 | 无 | 间隔 | 淡入淡出毫秒数、间隔或交叠、阈值 |
| 结果核对 | 无 | 无 | 写出后回读，计算整轨最大跳变 |
| 接缝记录 | 无 | 无 | `seams.csv` 记录每个接缝的位置和原始跳变 |

## 常见问题（FAQ）

**AI配音句子之间有啪的一声怎么消除？**
先用 `check` 看哪几个接缝的跳变超过阈值，再用 `join` 给每段头尾做 15 毫秒左右的淡入淡出，最后用 `verify` 回读核对。仍有声响时把 `--fade` 加长一点。

**配音拼接爆音是什么原因？**
两段波形在接缝处数值突然不同（一段切在声音半途，下一段又从非零数值开始），播放时就是一次瞬间的跳变，听起来是咔哒或啪的一声。淡入淡出让两端都回到零附近。

**淡入淡出设多长合适？**
没有统一答案：太短压不住声响，太长会吃掉字头字尾。默认 15 毫秒只是起点，请试听后调整；脚本不替你判断。

**--gap 和 --overlap 怎么选？**
想要明显的句间停顿选 `--gap`；想让两段紧挨着连起来选 `--overlap`，但会缩短整轨，也可能让字头字尾叠在一起，务必试听。

**会改变我的音量或音色吗？**
不会。只改每段开头和结尾各 `--fade` 毫秒的幅度，中段原样保留；也不降噪、不重采样。

**采样率不一样的片段怎么办？**
脚本会拒绝并报出文件名，不会偷偷重采样。请先用你自己的工具统一采样率再处理。

**需要 Key、显卡或 ffmpeg 吗？**
检查、拼接和核对都不需要 Key，不联网，不需要显卡和 ffmpeg，只用 Python 3.9+ 标准库；只有用 `generate` 生成各句配音时需要 Key。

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

- 只读标准库能打开的 PCM WAV；MP3、M4A 请先转成 WAV。
- 只处理接缝处的幅度跳变，不处理底噪不一致、响度不一致、削波或读错的句子。
- 采样点之差只是爆音的一个指标，最终要靠试听确认。
- 输出固定为单声道 16 位 WAV。
- 配音合成的声音是 AI 生成内容，请按平台要求做好标识。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voiceover seam declicking**: `voice_seam.py check` measures the sample jump where sentence clips meet; `join` fades every clip edge with a raised cosine, joins with a fixed gap or an overlap and writes joined.wav plus seams.csv; `verify` reads the track back and checks the largest sample step. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It never changes the middle of a clip, removes noise or resamples; mixed sample rates are refused.

**关键词**：配音接缝爆音处理、配音拼接咔哒声、逐句配音淡入淡出、配音拼接爆音怎么消除、音频拼接交叉淡化、voiceover seam declick、crossfade tts chunks、join wav clips without click
