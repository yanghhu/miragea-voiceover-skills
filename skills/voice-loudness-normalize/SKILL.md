---
name: "voice-loudness-normalize"
description: "配音响度统一、配音音量一致、音频响度标准化技能：给一段段分开生成的配音（逐句、逐章、多角色）连起来听忽大忽小、不同批次的配音音量对不上、交付前要把音量统一到同一个响度的人用，解决“每段配音音量不一样”“想知道这批配音到底差多少”“统一到某个 LUFS 目标又怕削波”的问题；`measure` 按 ITU-R BS.1770 的 K 计权和门限算法测每个 WAV 的综合响度（LUFS）、样本峰值和响度范围，写出 loudness_report.csv；`normalize` 给每个文件加一个固定增益到你指定的目标（默认 -16 LUFS），增益会让峰值超过上限时自动减小并如实标出“受峰值上限限制”，写出 .norm.wav 并回读复测；`verify` 检查一批文件是否都在目标±容差内。只调音量：不压缩、不限幅、不降噪、不改时间和音色。本地需要 Python 3.9+ 标准库，无需显卡，全部命令不需要 Key、不联网。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Voiceover loudness normalize: measure LUFS, match a batch to one target, report."
version: "1.0.0"
display_name: "配音响度统一｜多段配音音量一致·LUFS测量·批量标准化"
display_name_en: "Voiceover Loudness Normalize · LUFS Measure, Match"
description_zh: "配音响度统一：测量一批配音WAV的响度LUFS和峰值，统一到同一目标，连起来听不再忽大忽小；按BS.1770算法只调音量，不压缩不改声音，写出前后对照报告，本地运行无需显卡。"
description_en: "Voiceover loudness normalize: measure integrated loudness (LUFS) and peak of a batch of voiced WAV files, bring each to one target so clips no longer jump in volume, and write a before and after report. Gain only, no compressor. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音响度统一", "配音音量统一", "音频响度标准化", "多段配音音量一致", "批量统一音频音量", "LUFS响度测量", "配音忽大忽小", "voiceover loudness normalize", "normalize audio to -16 LUFS", "match volume of audio clips", "measure LUFS python", "batch loudness normalization"]
---

# 配音响度统一

![配音响度统一：测量 LUFS，统一到同一目标](assets/cover.png)

配音响度统一是把一批配音 WAV 测出响度并统一到同一目标的技能：给逐句、逐章或多角色分段生成的配音连起来忽大忽小、交付前要音量一致的人用，解决不知道各段差多少 LU、手动拖音量不准、统一后又怕削波的问题，按 BS.1770 门限算法测 LUFS，只加固定增益，写出前后对照报告并回读复测，本地完成。

## 一句话定义

配音响度统一 = 一批配音 WAV → `voice_loudness.py measure` 测每个文件的响度（LUFS）和峰值 → `normalize` 给每个文件加一个固定增益到同一目标 → `verify` 回读复测；只调音量，不压缩、不限幅、不降噪，不改时间和音色。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 逐句生成配音的人 | 每句单独生成，拼起来有的句子明显更轻或更响 |
| 做有声书、课程的人 | 每章一个文件，章与章之间音量差很多，要统一后再交付 |
| 多角色对话配音 | 不同角色的音色响度不同，要放到同一水平再混音 |
| 交付给剪辑师的人 | 把一批配音干声统一到约定的目标，再交给后期 |
| 想先看差距的人 | 只想知道这批配音最响和最轻差多少 LU，不想改文件 |

和同类技能的分工：配音质检 voice-qc 按有声部分的 RMS 电平和削波、静音查问题；**配音响度统一按 BS.1770 的 LUFS 测量，统一整批的听感响度**；配音干声交付管把逐句音频放到同一条时间轴，不管音量。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| WAV 文件或存放 WAV 的文件夹加 `measure` | 屏幕上每个文件的 LUFS、峰值，最响与最轻的差；可选 `loudness_report.csv` |
| 同样的输入加 `normalize --target -16` | `名称.norm.wav`（单声道 16 位，采样率不变）和 `loudness_report.csv`：测量值、增益、复测值、状态 |
| 处理后的文件加 `verify` | 每个文件是否在目标 ± 容差内，全部达标返回成功 |

## 规则说明

- **测量**：按 ITU-R BS.1770 的 K 计权，400 毫秒分块、75% 重叠，先去掉低于 -70 LUFS 的块，再去掉比平均低 10 LU 的块，得到综合响度；多声道先平均成单声道再测。
- **统一**：每个文件只加一个固定增益，等于“目标减测量值”；没有压缩器和限幅器，所以动态范围不变。
- **峰值上限**：默认 -1.5 dBFS。如果加到目标会让峰值超过上限，增益会被减小，该文件在报告里标“受峰值上限限制，未到目标”，并写出它实际达到的响度，不会硬削波。
- **目标由你定**：默认 -16 LUFS 只是一个常见的起点，脚本不替任何平台担保数值，请按成片去向自己确定。
- **整段静音**：低于测量门限的文件不处理，并在报告里说明。
- **不做的事**：不压缩、不降噪、不修削波、不改时间和音色；已经削波的文件调音量救不回来，请重新生成。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_loudness.py selftest
python3 scripts/voice_loudness.py demo -o loud_demo
python3 scripts/voice_loudness.py measure loud_demo -o loud_report
```

换成自己的文件：把 `loud_demo` 换成存放 WAV 的文件夹。全部命令只处理本地文件，不联网，不改原文件。

测量、统一、复核：

```bash
python3 scripts/voice_loudness.py normalize loud_demo -o loud_out --target -16 --peak -1.5
cat loud_out/loudness_report.csv
python3 scripts/voice_loudness.py verify loud_out --target -16 --tolerance 1
```

如果配音还没生成，先用账号里你自己的角色逐句生成 WAV，再回到上面的命令。生成这一步需要 Key：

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
```

## 分步工作流

![配音响度统一工作流](assets/workflow.png)

1. **准备**：把要统一的 WAV 放在同一个文件夹，文件名按顺序排好。
2. **measure**：先看每段的 LUFS 和最响最轻的差，判断是否需要统一。
3. **normalize**：选定目标和峰值上限，生成 `.norm.wav` 并读报告里的状态列。
4. **verify**：对处理后的文件复测，确认都在容差内。
5. **听一遍**：连起来试听。测量只说明响度一致，不说明音质好坏或有没有读错。

命令清单见 `examples/notes.txt`，参数记录示例：

```text
target=-16
peak=-1.5
tolerance=1
# 目标值由你按成片去向自己决定，脚本不替任何平台担保数值
```

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这批配音音量差多少？” | `measure`，报每个文件的 LUFS 和最响最轻相差几 LU |
| “统一到 -16” | `normalize --target -16` |
| “别让声音爆掉” | 保持默认 `--peak -1.5`，必要时调低 |
| “处理完检查一下” | `verify` 复测并报是否达标 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_loudness.py selftest
selftest ok

$ python3 scripts/voice_loudness.py demo -o loud_demo
wrote loud_demo（clip_quiet.wav、clip_normal.wav、clip_loud.wav，合成示例音，各 6 秒，音量故意不同）

$ python3 scripts/voice_loudness.py measure loud_demo -o loud_report
clip_loud.wav：-23.1 LUFS，峰值 -10.8 dBFS，时长 6.0 秒
clip_normal.wav：-32.6 LUFS，峰值 -20.3 dBFS，时长 6.0 秒
clip_quiet.wav：-41.5 LUFS，峰值 -29.3 dBFS，时长 6.0 秒
最响与最轻相差 18.4 LU（相差越大，连起来听越忽大忽小）
报告：loud_report/loudness_report.csv

$ python3 scripts/voice_loudness.py normalize loud_demo -o loud_out --target -16 --peak -1.5
clip_loud.wav：-23.1 → -16.0 LUFS（增益 +7.1 dB，峰值 -3.7 dBFS）
clip_normal.wav：-32.6 → -16.0 LUFS（增益 +16.6 dB，峰值 -3.7 dBFS）
clip_quiet.wav：-41.5 → -16.0 LUFS（增益 +25.5 dB，峰值 -3.8 dBFS）
共 3 个文件，3 个达标；报告 loud_out/loudness_report.csv

$ cat loud_out/loudness_report.csv
﻿文件,时长秒,响度LUFS,样本峰值dBFS,响度范围LU,目标LUFS,增益dB,结果响度LUFS,状态
clip_loud.wav,6.0,-23.1,-10.8,1.0,-16.0,+7.1,-16.0,达标
clip_normal.wav,6.0,-32.6,-20.3,0.8,-16.0,+16.6,-16.0,达标
clip_quiet.wav,6.0,-41.5,-29.3,1.1,-16.0,+25.5,-16.0,达标

$ python3 scripts/voice_loudness.py verify loud_out --target -16 --tolerance 1
clip_loud.norm.wav：-16.0 LUFS，达标（目标 -16 ± 1）
clip_normal.norm.wav：-16.0 LUFS，达标（目标 -16 ± 1）
clip_quiet.norm.wav：-16.0 LUFS，达标（目标 -16 ± 1）
全部达标
```

示例音是脚本合成的，只用来演示流程；在示例音上，测量结果与 ffmpeg 的 ebur128 滤镜读数一致（-23.1、-32.6、-41.5 LUFS）。路径以你运行时的目录为准。

想自己交叉核对时，可以这样（需要本机装有 ffmpeg，这一条不属于技能的必需步骤）：

```text
ffmpeg -nostats -i loud_demo/clip_loud.wav -af ebur128 -f null -
```

## 和常见做法的区别

| 对比项 | 剪辑软件里手动拖音量 | 峰值归一化 | 本技能 |
|---|---|---|---|
| 依据 | 凭耳朵 | 只看最高点 | 按 BS.1770 的综合响度 LUFS |
| 一批文件 | 一个个拖 | 能批量，但响度仍不齐 | 批量统一到同一目标 |
| 会不会削波 | 容易 | 不会 | 有峰值上限，达不到会如实标出 |
| 有没有记录 | 没有 | 一般没有 | 报告里有测量值、增益、复测值 |

## 常见问题（FAQ）

**多段配音音量忽大忽小，怎么统一？**
先 `measure` 看每段的 LUFS，再 `normalize --target -16` 把整批统一到同一目标，最后 `verify` 复测。

**配音音量统一到多少 LUFS 合适？**
没有放之四海皆准的数。脚本默认 -16 LUFS 只是一个常见起点，请按成片要上传的平台和交付要求自己定，改 `--target` 即可。

**LUFS 和普通的音量、峰值有什么区别？**
峰值只看最高的那一点，LUFS 是按人耳感受加权、在整段上平均出来的响度，所以更接近“听起来一样大”。

**为什么有的文件没到目标响度？**
统一只加固定增益，不压缩不限幅。如果加到目标会让峰值超过 `--peak`，脚本会少加一点并在报告里标出“受峰值上限限制”。需要更响时可以放宽 `--peak`，但要留意削波。

**会改变音色或降噪吗？**
不会。只乘一个固定系数，不压缩、不降噪、不改时间，也不修复已经削波的文件。

**需要 Key、显卡或 ffmpeg 吗？**
测量和统一都不需要 Key，不联网，不需要显卡，也不需要 ffmpeg，只用 Python 3.9+ 标准库；只有生成配音那一步才需要 Key。

**支持 MP3 吗？**
脚本直接读写 WAV。MP3 请先用 ffmpeg 等工具转成 WAV 再处理。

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

- 只读 PCM WAV（8/16/24/32 位整数），输出为单声道 16 位 WAV；多声道文件会被平均成单声道。
- 测得的 LUFS 用来比较各段之间的响度；它不是经过认证的电平表读数，也不含真峰值（True Peak）测量，峰值上限按样本峰值计算。
- 连续的长音频按整段给一个增益，不做逐句自适应；需要逐句调整请先把音频分句。
- 配音涉及他人声音时请先确认已获授权。AI 生成的配音请按平台要求做好标识。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voiceover loudness normalize**: `voice_loudness.py measure` reports integrated loudness (LUFS, ITU-R BS.1770 with gating), sample peak and loudness range for each WAV; `normalize` applies one constant gain per file toward your target (default -16 LUFS) with a peak ceiling, and `verify` re-measures the result. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- Gain only: no compressor, limiter, denoise or timing change. Files that cannot reach the target under the peak ceiling are reported as such. On the demo files the readings match ffmpeg's ebur128 filter.

**关键词**：配音响度统一、配音音量统一、音频响度标准化、多段配音音量一致、批量统一音频音量、LUFS响度测量、voiceover loudness normalize、normalize audio to -16 LUFS、match volume of audio clips
