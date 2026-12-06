---
name: "narration-subtitle-sync"
description: "旁白字幕对齐、配音字幕同步、逐句配音生成字幕技能：给做视频旁白、课程讲解、口播的人用，解决配音和字幕对不上、改稿后字幕要重新手拖时间轴的问题；`check` 统计句数、预计字幕条数和估算时长；`build` 调用 Miragea 开放 API，每一句用账号里自己的角色配音，量出每句的真实时长，输出拼好的旁白音频 narration.wav、字幕 subs.srt、表格 subs.csv 和 timeline.json，长句按标点拆成多条字幕；`audit` 检查已有字幕的重叠、显示过短、每秒字数过多和超出音频长度；`shift` 把整份字幕按偏移秒数和拉伸系数整体校准；不做语音识别，不做画面对齐，不生成背景音乐。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Voice a script per sentence and cut SRT subtitles from measured durations."
version: "1.0.0"
display_name: "旁白字幕对齐｜逐句配音·字幕时间轴·改稿重对齐"
display_name_en: "Narration Subtitle Sync · Per-Sentence Voice · SRT"
description_zh: "旁白字幕对齐：把视频旁白稿逐句用你自己的账号角色配音，按每句真实时长生成时间对得上的字幕SRT和音频，还能检查字幕重叠与过快、整体平移校准，改稿只重配改动句，本地无需显卡。"
description_en: "Narration subtitle sync: voice a script sentence by sentence with your own account role, cut SRT cues from the measured length of each sentence, audit overlaps and too-fast cues, and shift a whole file. No GPU, offline dry run."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["旁白字幕对齐", "配音字幕同步", "配音字幕不同步怎么办", "逐句配音生成字幕", "旁白稿转字幕", "字幕时间轴", "AI配音字幕", "改稿重新对齐字幕", "narration subtitle sync", "voiceover subtitle alignment", "TTS to SRT", "subtitle timing audit", "per-sentence voiceover"]
---

# 旁白字幕对齐

![旁白字幕对齐：逐句配音，字幕时间来自每句实测时长](assets/cover.png)

旁白字幕对齐是把一份旁白稿变成音频加字幕的技能：给做视频旁白、课程讲解和口播的人用，解决配音和字幕对不上、改稿后要重新手拖时间轴的问题，每一句单独配音并量出真实时长，字幕的起止时间直接来自这个时长，再附字幕检查和整体校准，本地无需显卡。

## 一句话定义

旁白字幕对齐 = 一份旁白稿 → `narration_sync.py build` 让账号里你自己的角色逐句配音，并量出每句的真实时长 → 输出 `narration.wav` 和时间对得上的 `subs.srt`。字幕时间不是识别出来的，也不是估出来的，而是每一句配音文件的实际长度。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做视频旁白、口播的人 | 稿子写好，配音和字幕一次出，导入剪辑软件直接用 |
| 做课程、微课讲解的人 | 逐页讲稿配音，字幕按讲解节奏出现 |
| 经常改稿的人 | 改了几句，只重配改动的句子，字幕自动顺延 |
| 已经有字幕但对不上的人 | 用 `audit` 找出重叠和过快的条目，用 `shift` 整体校准 |
| 给客户交付配音加字幕的人 | 同时交 `narration.wav`、`subs.srt` 和 `subs.csv` |

本技能只做“旁白稿 → 音频加字幕”和字幕检查：不做语音识别，不做画面对齐，不生成背景音乐。**它负责让字幕的时间和你听到的声音一致。** 和同系列技能的区别：时间轴配音重在把台词压进指定秒数，转写校对重在改识别出的错字，口播改稿补录重在只重配改动句；旁白字幕对齐重在从稿子直接得到对得上的字幕和检查结果。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `check narration.txt` | 屏幕显示句数、预计字幕条数、估算总长 |
| `build narration.txt -o out --voice 我的声音` | `out/narration.wav`、`out/subs.srt`、`out/subs.csv`、`out/timeline.json`；加 `--lrc` 还有 `subs.lrc` |
| `audit subs.srt narration.wav` | 列出重叠、过短、过快、一行过长、超出音频的字幕；有问题时退出码为 1 |
| `shift subs.srt -o fixed.srt --offset 0.3 --scale 1.001` | 整份字幕按偏移和拉伸系数重新计时 |

## 旁白稿怎么写

`examples/narration.txt`：

```text
# 示例旁白稿：空行表示换段，一句一条字幕
大家好，今天用三分钟讲清楚，视频旁白怎么和字幕对齐。

先说结论：字幕的时间不要靠手拖，而要来自每一句配音的真实时长。
每一句单独配音，量出它有多长，再把字幕按这个时长排到时间轴上。

改稿时，只重配改动的那一句，后面的字幕会自动顺延。
最后检查一遍：有没有重叠、有没有读得太快的字幕。
```

- 一句一条配音，句子按。！？；等标点自动切开，太长的句子会在逗号处再切。
- 空行表示换段，段与段之间的停顿比句间停顿更长（`--para-gap`，默认 0.7 秒；句间 `--gap` 默认 0.25 秒）。
- 以 `#` 或 `//` 开头的行是注释。
- 字幕默认去掉每条末尾的标点，想保留加 `--keep-punct`。
- 数字、英文缩写、专有名词的读法，最好先在稿子里写成想要的读法再配音。

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/narration_sync.py selftest
python3 scripts/narration_sync.py check examples/narration.txt
python3 scripts/narration_sync.py build examples/narration.txt -o test/out --dry-run
python3 scripts/narration_sync.py audit test/out/subs.srt test/out/narration.wav
python3 scripts/narration_sync.py shift test/out/subs.srt -o test/shifted.srt --offset 0.3
```

正式配音需要 Miragea 的 API Key 和账号里你自己的角色（https://miragea.ai）：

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

然后指定账号里的角色再生成：

```bash
python3 scripts/narration_sync.py build examples/narration.txt -o out --voice 我的声音 --max-chars 16
python3 scripts/narration_sync.py audit out/subs.srt out/narration.wav
```

`--voice` 是账号里的角色名称，同名角色多于一个时改用 `--actor-id 角色ID`；`--speed` 取 0.25 到 4，`--model` 可选 expressive 或 standard。

## 分步工作流

![旁白字幕对齐工作流](assets/workflow.png)

1. **写旁白稿**：一句一条，先把数字和专名写成想要的读法。
2. **check**：看预计字幕条数，条数太多就调大 `--max-chars` 或精简句子。
3. **build --dry-run**：先离线看字幕切分和时间表。
4. **build**：正式逐句配音；中途断网直接重跑，已生成的句子会复用。
5. **audit**：检查重叠、过快、一行过长和超出音频；有问题改稿或调 `--speed` 重跑。
6. **导入剪辑软件**：把 `narration.wav` 放到音轨，`subs.srt` 作为字幕导入；以后改稿只改稿子再跑 `build`，没改动的句子不会重新调用接口。
7. **整体偏移时用 shift**：如果成片开头多了片头，用 `shift --offset` 整体后移字幕和音频的对应关系。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这段旁白配音，再给我对得上的字幕” | 整理旁白稿，`check` 后用 `--voice` 指定角色再 `build`，最后 `audit` |
| “第三段改了，重新出一版” | 改稿子后重跑 `build`，只有改动的句子重新配音 |
| “字幕老是和声音差一点” | 对已有字幕跑 `audit`，整体偏移的用 `shift` 校准，局部错位的建议用 `build` 重出 |
| “先别调用接口” | 加 `--dry-run` |

## dry-run 实际输出

```text
$ python3 scripts/narration_sync.py selftest
selftest ok

$ python3 scripts/narration_sync.py check examples/narration.txt
5 句，预计 10 条字幕（每条尽量不超过 18 字），按阅读速度估算总长约 29 秒（不含停顿）
最长的一句 31 字：先说结论：字幕的时间不要靠手拖，而要来自每一句配音的真实时长

$ python3 scripts/narration_sync.py build examples/narration.txt -o test/out --dry-run
5 句、10 条字幕、总长 31.4 秒 → test/out/（narration.wav，subs.srt，subs.csv，timeline.json）  [dry-run：占位音频，未调用接口]
  01 00:00:00,000 --> 00:00:02,966  大家好，今天用三分钟讲清楚
  02 00:00:02,966 --> 00:00:05,476  视频旁白怎么和字幕对齐
  03 00:00:06,426 --> 00:00:09,874  先说结论：字幕的时间不要靠手拖
  04 00:00:09,874 --> 00:00:13,093  而要来自每一句配音的真实时长
  05 00:00:13,343 --> 00:00:16,561  每一句单独配音，量出它有多长
  06 00:00:16,561 --> 00:00:20,010  再把字幕按这个时长排到时间轴上
  07 00:00:20,960 --> 00:00:23,920  改稿时，只重配改动的那一句
  08 00:00:23,920 --> 00:00:26,198  后面的字幕会自动顺延
  09 00:00:26,448 --> 00:00:29,175  最后检查一遍：有没有重叠
  10 00:00:29,175 --> 00:00:31,448  有没有读得太快的字幕

$ python3 scripts/narration_sync.py audit test/out/subs.srt test/out/narration.wav
音频 31.45 秒，最后一条字幕结束于 31.45 秒（相差 -0.00 秒）
10 条字幕，没有发现问题

$ python3 scripts/narration_sync.py shift test/out/subs.srt -o test/shifted.srt --offset 0.3
10 条字幕已按 偏移 +0.30 秒、拉伸 x1.0000 处理 → test/shifted.srt
```

## 和常见做法的区别

| 对比项 | 先配整段再手拖字幕 | 对整段音频做语音识别 | 本技能 |
|---|---|---|---|
| 字幕时间从哪来 | 人工拖 | 识别结果的时间戳 | 每一句配音文件的真实长度 |
| 改稿后 | 字幕和音频都要重做 | 重新识别再校对错字 | 只重配改动句，字幕自动顺延 |
| 会不会有错字 | 看人工 | 可能识别错 | 字幕就是稿子原文，不会错字 |
| 能不能检查质量 | 靠肉眼 | 另行处理 | `audit` 查重叠、过快、超出音频 |

## 常见问题（FAQ）

**配音字幕不同步怎么办？**
先分清三种情况：整份字幕统一早了或晚了，用 `shift --offset` 平移；越往后差得越多，用 `shift --scale` 拉伸；局部错位，说明字幕不是按配音时长做的，最稳的是用 `build` 从稿子重新出字幕。

**旁白稿怎么直接生成字幕文件？**
写好旁白稿，运行 `build`，输出里的 `subs.srt` 就是字幕，起止时间来自每句配音的实测长度。

**一条字幕最多放多少个字？**
默认每条尽量不超过 18 个字，用 `--max-chars` 调整；句子里没有标点可断时会在 `--max-chars` 的两倍处硬切，所以最好在稿子里加逗号。

**改了几句稿子要全部重来吗？**
不用。重跑 `build`，内容没变的句子从缓存复用，只有改动的句子调用接口，字幕时间会随新时长自动顺延。

**能检查已有的字幕文件吗？**
可以。`audit 字幕.srt` 检查重叠、显示过短、每秒字数过多和一行过长，再加音频文件还会检查有没有超出音频长度；默认每秒字数上限是 9。

**字幕的时间是怎么算出来的？**
每一句单独配音，量出这句音频的长度；一句被拆成多条字幕时，按各条的字数在这一句的时长内分配。句间停顿也计入时间轴。

**会不会识别出错字？**
不会。本技能不做语音识别，字幕文字就是你的稿子原文。

**能用我自己的声音吗？**
可以，用本人或已获授权的录音在账号里创建角色，再用 `--voice` 指定。不要用他人的声音。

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

- 只做逐句配音、字幕生成、字幕检查和整体校准，不做语音识别，不做画面对齐，不生成背景音乐。
- 一句被拆成多条字幕时，时间按字数分配，是近似值，不是逐字时间戳。
- `shift` 只做整体偏移和线性拉伸，不能修复局部错位。
- `--dry-run` 只生成安静的占位音，用来检查字幕切分和文件结构。
- 输出音频为单声道 16 位 WAV，采样率 24000 Hz，需要其他格式请用剪辑软件或 ffmpeg 转换。
- 旁白里不要放密码、客户隐私等敏感内容。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Narration subtitle sync**: `narration_sync.py build` voices a script sentence by sentence with your own account role, measures every sentence and writes `narration.wav`, `subs.srt`, `subs.csv` and `timeline.json`.
- Long sentences are cut at punctuation into several cues, time shared by character count; edit the script and rerun: unchanged sentences come from the cache.
- `audit` checks overlaps, too-short and too-fast cues and cues past the audio end; `shift` moves a whole SRT by an offset and a stretch factor. No speech recognition, no picture alignment, no music. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：旁白字幕对齐、配音字幕同步、配音字幕不同步怎么办、逐句配音生成字幕、旁白稿转字幕、字幕时间轴、AI配音字幕、narration subtitle sync、TTS to SRT
