---
name: "voice-qc"
description: "配音质检、批量配音音量不一致怎么办、配音爆音削波检查技能：给批量做口播、课程、有声内容、游戏语音包的人用，解决“一批配音交付前不知道哪几句音量忽大忽小、有爆音、结尾空白太长、被截断”的问题；`check` 纯本地读取 WAV，逐个测量时长、峰值、语音电平（RMS，不是 LUFS）、削波点数、开头和结尾静音、句中最长停顿，把偏离的文件标出来；给出文稿（一行对应一个文件）时，再按每字秒数找出时长异常的句子，并把需要重配的句子写进 redo.txt；`fix` 输出副本：把电平调向目标值（不超过峰值上限）并裁掉首尾多余静音；`demo` 生成一组带问题的示例音频，方便先试跑。不联网、不需要 Key；不能修复削波、句中停顿和读错的字，这些句子要重新配音。本地只用 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Batch QC for voiceover WAV files: level, clipping, silence, odd length."
version: "1.0.0"
display_name: "配音质检｜批量检查音量·爆音·静音·时长异常"
display_name_en: "Voiceover QC · Level, Clipping, Silence, Odd Length"
description_zh: "配音质检：批量检查配音WAV的音量是否一致、有没有爆音削波、开头结尾静音和句中停顿是否过长、每句时长是否异常，生成质检表和待重配清单，音量与首尾静音可一键调整，本地无需显卡。"
description_en: "Voiceover QC: check a folder of voiced WAV files for uneven level, clipping, long head and tail silence, long pauses and odd sentence length, write a report and a re-voice list, and fix level and silence in copies. Local, no GPU, no network."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音质检", "AI配音音量不一致怎么办", "配音爆音削波检查", "批量配音质检", "配音结尾静音太长", "配音音量统一", "配音检查清单", "待重配清单", "voiceover QC", "TTS clipping check", "batch audio level check", "AI voice quality check", "trim silence voiceover"]
---

# 配音质检

![配音质检：测量音量、爆音、静音和时长，标出问题，生成待重配清单](assets/cover.png)

配音质检是配音交付前的批量检查技能：给批量做口播、课程、有声内容和游戏语音包的人用，解决音量忽大忽小、爆音削波、首尾静音过长、句子被截断却没人发现的问题，纯本地测量一批 WAV 并标出问题文件，生成质检表和待重配清单，音量与首尾静音可输出副本修正，无需显卡。

## 一句话定义

配音质检 = 一批配音 WAV → `voice_qc.py check` 本地测量音量、爆音、首尾静音、句中停顿和每字秒数 → `qc_report.csv` 质检表 + `redo.txt` 待重配清单 → `fix` 把音量和首尾静音修成副本 → 只重配真正有问题的句子。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 批量做口播和短视频的人 | 一次配几十句，剪辑前想先知道哪几句声音忽大忽小 |
| 做课程和有声内容的人 | 章节音频交付前统一音量，找出结尾空白过长的文件 |
| 做游戏和语音包的人 | 几百条台词里挑出爆音、被截断或几乎无声的文件 |
| 做门店广播和电话提示音的人 | 循环播放前确认每条首尾不要有多余静音 |
| 带团队做配音的人 | 把质检表发给同事，大家按同一套阈值验收 |

本技能只读音频文件、只在本地计算：不联网、不需要 Key、不判断读得对不对。**它负责让“有问题的句子”被找出来，并把能自动修的先修掉。** 和同系列技能的区别：分轨导出和字幕对齐处理的是“怎么产出”，配音质检处理的是“产出之后能不能交付”，对任何来源的 WAV 都能用。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `check 文件夹或WAV` | 屏幕列出每个文件的时长、峰值、电平和问题；`qc_report.csv`、`qc_report.md` |
| `check ... --script 文稿.txt` | 额外按每字秒数找时长异常的句子，写出 `redo.txt` 待重配清单 |
| `fix 文件夹或WAV -o 目录` | 调整过电平、裁掉首尾静音的副本，和 `fix_log.csv` |
| `demo -o 目录` | 7 个带问题的示例 WAV（用音调代替人声，只用来试跑） |

## 检查项和默认阈值

| 检查项 | 怎么判断 | 默认值 | 参数 |
|---|---|---|---|
| 偏小声、偏大声 | 语音部分的 RMS 电平（dBFS）偏离目标 | 目标为本批中位数，偏差 4 dB | `--target-rms`、`--tolerance` |
| 削波 | 接近满幅的采样点数达到阈值 | 3 个 | `--clip-limit` |
| 开头静音长 | 第一个声音之前的静音 | 0.6 秒 | `--max-lead` |
| 结尾静音长 | 最后一个声音之后的静音 | 1.2 秒 | `--max-tail` |
| 句中停顿长 | 声音中间最长的一段静音 | 1.6 秒 | `--max-gap` |
| 时长异常 | 每字秒数偏离本批中位数的比例 | 40% | `--dur-tol` |
| 几乎无声 | 有声帧占比极低 | 5% | 固定 |

这些是经验阈值，不是行业标准；电平是 RMS，不是 LUFS 响度。需要广播或平台响度标准时，请用专业工具复核。

## 快速开始

全部命令离线可用，不需要 Key、不联网：

```bash
python3 scripts/voice_qc.py selftest
python3 scripts/voice_qc.py demo -o test/demo
python3 scripts/voice_qc.py check test/demo --script examples/script.txt -o test/qc
python3 scripts/voice_qc.py fix test/demo -o test/fixed
python3 scripts/voice_qc.py check test/fixed -o test/qc_after
```

换成自己的配音文件：把 WAV 放进一个文件夹（mp3 等格式先转成 WAV），文稿一行对应一个文件、按文件名排序，再运行 `check`。

配音本身需要 Miragea 的 API Key 和账号里已有的角色（https://miragea.ai）：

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

把 `redo.txt` 里需要重配的句子单独配音（示例：一句话）：

```bash
python3 scripts/miragea_audio.py generate --text "再看有没有爆音和削波。" --actor-name 我的声音 --format wav --wait --output redo_line_04.wav
```

## 分步工作流

![配音质检工作流](assets/workflow.png)

1. **放好文件**：一批配音 WAV 放进一个文件夹，文件名按顺序排好。
2. **check**：本地测量，看屏幕和 `qc_report.csv`；有文稿就加 `--script`。
3. **看标记**：偏小声、偏大声可以直接 `fix`；削波、句中停顿长、时长异常要重配。
4. **fix**：输出副本，原文件不动，改动写在 `fix_log.csv`。
5. **重配**：`redo.txt` 里列出需要重配的句子，用账号角色重新生成。
6. **再 check**：对 `fix` 的结果和重配的文件再跑一遍，确认标记清掉了。
7. **交付**：保留质检表，方便团队复核。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这批配音哪几句有问题” | `check` 并按文件列出标记，不替你判断读得对不对 |
| “把音量统一一下” | `fix` 输出副本，并说明哪些因峰值上限没达到目标 |
| “结尾空白太长” | `check` 找出结尾静音长的文件，`fix` 裁到保留 0.15 秒 |
| “有爆音的句子重配” | 读取 `redo.txt`，用账号角色逐句重新生成 |
| “别联网” | 本技能本来就不联网；只有重配才需要 Key |

## dry-run 实际输出

```text
$ python3 scripts/voice_qc.py selftest
selftest ok

$ python3 scripts/voice_qc.py demo -o test/demo
wrote 7 demo WAV files to test/demo (stand-in tones, not speech)

$ python3 scripts/voice_qc.py check test/demo --script examples/script.txt -o test/qc
checked 7 files, target level -16.2 dBFS (batch median)
line_01.wav        3.50s peak   -6.3 level  -16.2  ok
line_02.wav        3.70s peak   -6.2 level  -16.3  ok
line_03.wav        3.50s peak  -32.5 level  -39.1  偏小声
line_04.wav        3.30s peak    0.0 level   -4.2  偏大声、削波
line_05.wav        6.00s peak   -6.1 level  -16.2  结尾静音长
line_06.wav        5.50s peak   -6.7 level  -16.0  句中停顿长
line_07.wav        1.00s peak   -6.0 level  -16.2  时长异常
flagged 5 of 7; wrote test/qc/qc_report.csv, qc_report.md, redo.txt

$ python3 scripts/voice_qc.py fix test/demo -o test/fixed
line_01.wav      ok       增益-3.8dB 开头裁0.05s 结尾裁0.15s 
line_02.wav      ok       增益-3.7dB 开头裁0.05s 结尾裁0.15s 
line_03.wav      ok       增益+19.1dB 开头裁0.05s 结尾裁0.15s 
line_04.wav      ok       增益-15.8dB 开头裁0.00s 结尾裁0.15s 
line_05.wav      ok       增益-3.8dB 开头裁0.05s 结尾裁2.65s 
line_06.wav      ok       增益-4.0dB 开头裁0.05s 结尾裁0.15s 
line_07.wav      ok       增益-3.8dB 开头裁0.05s 结尾裁0.15s 
wrote 7 files to test/fixed (fix_log.csv has the changes)

$ python3 scripts/voice_qc.py check test/fixed -o test/qc_after
checked 7 files, target level -20.0 dBFS (batch median)
line_01.wav        3.30s peak  -10.2 level  -20.0  ok
line_02.wav        3.50s peak   -9.9 level  -20.0  ok
line_03.wav        3.30s peak  -13.3 level  -21.4  ok
line_04.wav        3.15s peak  -15.8 level  -20.0  ok
line_05.wav        3.30s peak   -9.9 level  -20.0  ok
line_06.wav        5.30s peak  -10.7 level  -20.1  句中停顿长
line_07.wav        0.80s peak   -9.9 level  -20.2  ok
flagged 1 of 7; wrote test/qc_after/qc_report.csv, qc_report.md
```

## 和常见做法的区别

| 对比项 | 剪辑时一条条听 | 在剪辑软件里整体加响度 | 本技能 |
|---|---|---|---|
| 发现问题 | 靠耳朵，容易漏 | 只改整体音量 | 每个文件都有数字，偏离的自动标出 |
| 削波爆音 | 听到才知道 | 加大音量反而更严重 | 单独列出，提示重配 |
| 首尾静音 | 手动裁 | 不处理 | 统一裁到保留 0.15 秒 |
| 重配范围 | 凭印象 | 全部重来 | `redo.txt` 只列出有问题的句子 |

## 常见问题（FAQ）

**AI配音音量不一致怎么办？**
先用 `check` 看每个文件的语音电平，再用 `fix --target-rms -20` 输出副本，把偏差拉近。电平是 RMS 不是 LUFS，有平台响度要求时再用专业工具复核。

**配音爆音削波怎么检查？**
`check` 会统计接近满幅的采样点数，达到阈值就标“削波”。削波后的波形无法还原，只能降低音量避免继续变大，真正要解决请重配这一句。

**配音结尾静音太长怎么处理？**
`check` 标出“结尾静音长”的文件，`fix` 会把首尾静音裁到各保留 0.15 秒，原文件不动，改动写进 `fix_log.csv`。

**批量配音质检要检查哪些项？**
音量是否一致、有没有削波、开头和结尾静音、句中停顿、几乎无声的文件，以及给出文稿时每字秒数是否异常，对应上面的检查项表。

**怎么发现被截断的句子？**
给 `check` 加 `--script`，文稿一行对应一个文件。某句每字秒数和本批中位数差得多，就标“时长异常”，进入 `redo.txt`。

**质检会判断读错字吗？**
不会。本技能只测量声音本身，读错字请用读音校对或人工试听。

**支持 mp3 吗？需要联网吗？**
读取标准 PCM WAV；mp3 先转成 WAV。`check`、`fix`、`demo` 都不联网、不需要 Key。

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

- 电平是 RMS（dBFS），不是 LUFS 响度，阈值是经验值，可以用参数调整。
- `fix` 只能调电平和裁首尾静音，修不了削波、句中停顿和读错的字；会提示这些文件要重配。
- 语音极轻的帧被当作静音，所以调高电平后，整体电平可能比目标略低几分贝。
- 示例音频是音调，不是人声，只用来检查流程；`--script` 的行数必须和文件数一致。
- 纯 Python 逐点计算，几百个短句没问题；长时间的整段录音会比较慢。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voiceover QC**: `voice_qc.py check` measures every WAV locally: length, peak, speech level (RMS dBFS, not LUFS), clipped samples, head and tail silence and the longest inner pause, and flags the files that stand out; with `--script` it also finds odd sentence lengths and writes `redo.txt`.
- `fix` writes copies with the level moved toward a target and head and tail silence trimmed; clipping, long inner pauses and wrong readings still need a re-voice. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- Thresholds are rules of thumb you can change; no network and no key for `check`, `fix` and `demo`.

**关键词**：配音质检、AI配音音量不一致怎么办、配音爆音削波检查、批量配音质检、配音结尾静音太长、配音音量统一、voiceover QC
