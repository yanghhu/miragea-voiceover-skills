---
name: "voice-stem-handoff"
description: "配音干声交付、纯人声整轨导出技能：给做短剧、课程和视频配音，需要把对白交给后期混音的创作者和剪辑师用，解决“逐句配音文件怎么对到时间线上”“后期要的干声整轨和标记点怎么做”“交付前怎么确认标记和声音对得上”的问题；`build` 读取原片 SRT 的开始时间，把 001.wav、002.wav 等逐行配音放到同一条单声道整轨 dry_stem.wav 上，整轨里只有人声，没有音乐和音效，同时写出 Audacity 标签轨 labels.txt、带秒数和时间码的 markers.csv、音频 EDL 的 cues.edl，以及报告 handoff_report.md，标出比槽位长和与下一句重叠的行；`verify` 把写出的文件读回来，核对标签数量、EDL 起点时间码和整轨里每句起点处是否真的有声音，全部一致才算通过。它不混音乐音效、不改声音、不判断文字内容，也不调用接口；重配某一行用官方客户端 generate。EDL 按常见 CMX3600 写法输出，正式使用前请先在你的软件里导入一条试验。本地只用 Python 3.9+ 标准库，无需显卡，无需 Key，可离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Voice stem handoff: one dry vocal track with Audacity labels and an EDL, verified by reading them back."
version: "1.0.0"
display_name: "配音干声交付｜纯人声整轨·Audacity标签·EDL·后期混音接手"
display_name_en: "Voice Stem Handoff · Dry Vocal Track and Markers"
description_zh: "配音干声交付：把逐句配音WAV按字幕起点放进同一条纯人声整轨，并导出Audacity标签、时间码标记表和EDL，回读核对后报告超槽位与重叠，后期混音接手即用，本地无需显卡。"
description_en: "Voice stem handoff: place line-by-line dub WAVs on one dry vocal track at the subtitle start times, export Audacity labels, a timecode marker sheet and an EDL, read them back to confirm, and report lines that run over the slot or overlap. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音干声交付", "纯人声整轨导出", "配音按字幕时间对轨", "后期混音干声", "配音导出Audacity标签", "配音EDL标记", "对白干声整轨", "dry vocal stem export", "dialogue stem for mixing", "place dub lines by subtitle time", "Audacity labels from SRT", "audio EDL from subtitles"]
---

# 配音干声交付

![配音干声交付：逐句配音按字幕起点放进一条纯人声整轨，附标记点](assets/cover.png)

配音干声交付是配音交给后期混音前的整理技能：给做短剧、课程和视频配音的创作者与剪辑师用，解决逐句配音文件对不上时间线、后期要干声整轨和标记点的问题，在本地按字幕起点把每句配音放到同一条纯人声整轨，导出 Audacity 标签、时间码标记表和 EDL，并回读核对，不联网、无需显卡。

## 一句话定义

配音干声交付 = 原片字幕 source.srt（每条的开始时间是这句配音的起点）+ 逐行配音 WAV（001.wav、002.wav ……）→ `stem_handoff.py build` 在本地把每句放到同一条纯人声整轨 dry_stem.wav，并写出 Audacity 标签、时间码标记表和 EDL → `verify` 读回核对。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做短剧和短视频的配音人员 | 对白逐句生成好以后，要交给后期一条“只有人声”的整轨，不想让后期自己一句句拖 |
| 后期混音和剪辑师 | 拿到干声整轨和标记点，直接在音乐、音效轨旁边对位，不必再对着字幕找每一句 |
| 课程和培训视频制作者 | 讲解逐句配音后需要一条整轨叠到录屏上，并保留每句的位置做修改记录 |
| 需要改某一句的人 | 标记点写明每句的序号和起止时间，只重配 003 号再重新 build，其他位置不变 |
| 交付前验收的人 | 想确认标记点、EDL 和整轨三者对得上，而不是靠耳朵抽查 |

和同类技能的分工：时间轴配音负责从带时间的台词表生成配音并放到音轨；台词分轨导出按角色拆分多条分轨；配音版本验收检查各语言版本是否超出槽位；**配音干声交付站在已经有逐句 WAV 之后，只做整轨对位、标记点导出和回读核对**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 原片 SRT（每条的开始时间是配音起点） | 每句在整轨上的位置 |
| `lines/` 文件夹里的 001.wav、002.wav …… | `dry_stem.wav`：单声道 16 位，每句在自己的起点，其余位置是静音 |
| 同一批数据 | `labels.txt`（Audacity 标签轨）、`markers.csv`（秒数和时间码）、`cues.edl`（音频 EDL） |
| 比槽位长或和下一句重叠的行 | `handoff_report.md` 里写明第几行、超出多少秒 |
| `verify` | 读回文件，输出“全部一致”或逐条列出不一致 |

## 导出哪些文件

- **dry_stem.wav**：所有配音按字幕起点叠在一条轨上，整轨长度是最后一句的结束时间再加 `--tail`（默认 0.5 秒）。两句重叠时会相加，报告里会写出重叠多少秒。
- **labels.txt**：Audacity 的标签轨格式，三列用制表符分隔（开始秒、结束秒、名称），在 Audacity 里选“文件，导入，标签”。
- **markers.csv**：名称、开始秒、结束秒、开始时间码、结束时间码、字幕文字，用 Excel 或脚本都能读，时间码按 `--fps`（24、25、30）和 `--start-tc` 计算。
- **cues.edl**：每句一个事件，源入点从 00:00:00:00 起，记录入点是起始时间码加上字幕起点，按常见 CMX3600 写法输出。不同软件对 EDL 的兼容程度不同，请先导入一条试验。
- **handoff_report.md**：整轨长度、采样率、起始时间码，以及需要留意的行。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/stem_handoff.py selftest
python3 scripts/stem_handoff.py demo -o demo_stem
python3 scripts/stem_handoff.py build --source demo_stem/source.srt --lines demo_stem/lines -o stem_out
```

换成自己的素材：把逐句配音存成 WAV，放进 `lines/`，文件名 001.wav、002.wav 与字幕条序号一一对应。`build` 和 `verify` 只读本地文件，不联网；只有重配某一行时才用官方客户端的 `generate`，需要 Key。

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
python3 scripts/stem_handoff.py build --source source.srt --lines lines -o stem_out
python3 scripts/stem_handoff.py verify --source source.srt --out stem_out
```

## 分步工作流

![配音干声交付工作流](assets/workflow.png)

1. **准备字幕和逐句配音**：SRT 的开始时间决定每句的起点；配音按行存成 001.wav、002.wav ……，可用官方客户端 `generate` 逐行生成。
2. **build 对位**：每句放到整轨上，同时写出标签、标记表、EDL 和报告。
3. **看报告**：比槽位长或与下一句重叠的行，决定是提速重配还是缩短文字后再配。
4. **改动后重新 build**：只替换有变化的那一句 WAV，重新 build，其他句子的位置不变。
5. **verify 回读**：标签数量、EDL 起点时间码、整轨每句起点处的声音都核对一遍。
6. **交付**：把 dry_stem.wav、markers.csv 和 cues.edl 一起交给后期。

重配一行的命令示例见 `examples/notes.txt`，下面是它的内容：

```text
# 干声交付目录约定
# source.srt  原片字幕，每条的开始时间就是这一行配音在整轨上的起点
# lines/001.wav 002.wav ...  逐行配音，文件序号对应字幕条序号
# 重配某一行：用官方客户端生成，保存成同一个序号，再运行 build 和 verify
python3 scripts/miragea_audio.py generate --text "This is the retaken line." --actor-name 我的声音 --format wav --speed 1.1 --wait --output lines/003.wav
```

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这些配音按字幕时间合成一条干声” | `build`，把整轨和标记点位置告诉你 |
| “后期要 Audacity 标签” | `build` 之后给出 `labels.txt` |
| “标记点按 30 帧、从 10 点整开始” | `build --fps 30 --start-tc 10:00:00:00` |
| “第 3 句重配了，再出一版” | 替换 `lines/003.wav`，重新 `build`，再 `verify` |
| “确认一下标记和声音对得上” | `verify`，只在全部一致时说通过 |

## dry-run 实际输出

```text
$ python3 scripts/stem_handoff.py selftest
selftest ok

$ python3 scripts/stem_handoff.py demo -o demo_stem
wrote demo source.srt and 4 line WAVs to demo_stem (stand-in tones, not speech)

$ python3 scripts/stem_handoff.py build --source demo_stem/source.srt --lines demo_stem/lines -o stem_out
整轨 12.50 秒，4 行；需要留意 2 处
  第 3 行比槽位长 0.80 秒
  第 3 行和第 4 行重叠 0.30 秒
已写入 stem_out/dry_stem.wav、labels.txt、markers.csv、cues.edl、handoff_report.md

$ cat stem_out/handoff_report.md
# 干声交付报告

共 4 行；整轨 12.50 秒；采样率 24000 Hz 单声道 16 位；起始时间码 01:00:00:00，25 fps。

## 需要留意

- 第 3 行比槽位长 0.80 秒
- 第 3 行和第 4 行重叠 0.30 秒

$ cat stem_out/labels.txt
0.500000	2.900000	001
3.500000	5.900000	002
6.500000	10.300000	003
10.000000	11.900000	004

$ cat stem_out/cues.edl
TITLE: dry_stem
FCM: NON-DROP FRAME

001  AX       AA       C        00:00:00:00 00:00:02:10 01:00:00:12 01:00:02:22
* FROM CLIP NAME: 001.wav

002  AX       AA       C        00:00:00:00 00:00:02:10 01:00:03:13 01:00:05:23
* FROM CLIP NAME: 002.wav

003  AX       AA       C        00:00:00:00 00:00:03:20 01:00:06:12 01:00:10:08
* FROM CLIP NAME: 003.wav

004  AX       AA       C        00:00:00:00 00:00:01:23 01:00:10:00 01:00:11:23
* FROM CLIP NAME: 004.wav

$ python3 scripts/stem_handoff.py verify --source demo_stem/source.srt --out stem_out
核对 4 行：全部一致
```

示例用的是合成的替代音（不是人声）：第 3 句比槽位长 0.80 秒并压到第 4 句开头 0.30 秒，报告里已标出。换成自己的文件后结果以你的素材为准。

## 和常见做法的区别

| 对比项 | 在剪辑软件里手动一句句拖 | 用时间轴配音技能一次生成 | 本技能 |
|---|---|---|---|
| 前提 | 无，但每次改稿都要重拖 | 从台词表开始生成 | 已经有逐句 WAV，只做对位 |
| 标记点 | 手动逐个打 | 通常只有 LRC | Audacity 标签、时间码表和 EDL |
| 对位是否可核对 | 靠耳朵抽查 | 有每句是否超时的报告 | `verify` 读回核对三种文件和整轨 |
| 改一句 | 找到位置再替换 | 重新生成 | 换掉一个 WAV 后重新 build |

## 常见问题（FAQ）

**配音干声整轨怎么做？**
准备原片 SRT 和逐句 WAV（001.wav 起），运行 `build --source source.srt --lines lines -o stem_out`，得到 `dry_stem.wav`，每句在字幕起点，整轨里只有人声。

**后期混音需要的干声和标记点怎么一次导出？**
`build` 同时写出 `labels.txt`（Audacity）、`markers.csv`（秒数和时间码）和 `cues.edl`，三份数据来自同一批起点，不会各算各的。

**怎么在 Audacity 里导入标签？**
打开 dry_stem.wav，选“文件，导入，标签”，选 `labels.txt`，每句会在轨道下方出现一个以序号命名的区间。

**EDL 能直接导入剪辑软件吗？**
本技能按常见的 CMX3600 写法输出音频事件，但不同软件的兼容程度不一样，没有在你的软件里测试过。请先导入一条试验，确认时间码对得上再批量使用。

**有两句配音重叠了怎么办？**
报告会写“第 N 行和第 N+1 行重叠多少秒”，整轨里重叠部分会相加。可以提速重配前一句，或在字幕里调开两条的时间后重新 build。

**改了一句配音要全部重来吗？**
不用。只替换对应序号的 WAV，重新 `build` 和 `verify`，其他句子的位置由字幕起点决定，不会变。

**需要 Key 吗？需要显卡吗？哪些 Agent 能用？**
`build` 和 `verify` 不需要 Key，不联网；只有用官方客户端重配某一行时才要 Key，按账号规则计费。不需要显卡，只用 Python 标准库。Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等能运行 Python 的 Agent 都能用。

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

- 只读标准 PCM WAV，每行一个文件，文件名是三位以上的序号加 .wav，整轨统一为 24000 Hz 单声道 16 位。
- 整轨里只有配音，不含音乐、音效和环境声，也不做响度处理。
- 不判断文字和读音对不对，不改变声音；本技能自己不调用任何接口，重配某一行用官方客户端的 `generate`，按账号规则计费。
- EDL 的兼容性因软件而异，使用前请先试验一条。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voice stem handoff**: `stem_handoff.py build --source source.srt --lines lines` places every line WAV at its subtitle start time on one dry vocal track and writes Audacity labels, a marker sheet with seconds and timecode, an audio EDL and a report of lines that run over the slot or overlap. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- `verify` reads the files back and checks the label count, the EDL start timecodes and that every cue start has sound on the track. It does not mix music, change the voice or call the service; try the EDL on one cue in your own software first.

**关键词**：配音干声交付、纯人声整轨导出、配音按字幕时间对轨、后期混音干声、配音导出Audacity标签、配音EDL标记、dry vocal stem export、dialogue stem for mixing、Audacity labels from SRT
