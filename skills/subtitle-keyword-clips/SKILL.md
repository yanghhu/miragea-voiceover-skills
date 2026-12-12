---
name: "subtitle-keyword-clips"
description: "字幕关键词切片、按字幕搜词剪视频技能：给手里有整期视频和 SRT 字幕、想把讲到某个词的地方单独剪出来的人用，解决“一小时的视频里找某句话要拖进度条”“同一个话题讲了好几处想一次全剪出来”“剪切点靠手记”的问题；`find` 在字幕里按关键词（逗号分隔或每行一个词的文本文件，可选正则）逐条匹配，忽略大小写和全半角，给每处命中前后留白，把相隔很近的命中合成一个片段，超长片段按上限拆开，输出 clips.csv、clips.md 片段清单和 cut.sh（只生成，不自动运行）；`cut` 读 clips.csv 调用本机 ffmpeg 逐个切出视频，默认重新编码保证起点准确，`--copy` 按关键帧切、更快但起点可能提前，并检查每个输出文件都生成。`transcribe` 可用官方客户端的识别能力先出一份 SRT。它不判断哪一段精彩、不加字幕、不改画面，命中依据只是字幕文字，识别有错字的词会漏。本地需要 Python 3.9+ 标准库，切片需要 ffmpeg，无需显卡，selftest、demo、find 不需要 Key。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Subtitle keyword clips: find words in an SRT and cut the matching moments from the video with ffmpeg."
version: "1.0.0"
display_name: "字幕关键词切片｜按字幕搜词剪出片段·批量导出·ffmpeg"
display_name_en: "Subtitle Keyword Clips · Cut Video by SRT"
description_zh: "字幕关键词切片：在SRT字幕里搜关键词，按命中的时间点前后留白、合并相邻命中，批量生成片段清单和ffmpeg切片命令，需要时直接切出视频；先出清单再动手，无需显卡，可离线运行。"
description_en: "Subtitle keyword clips: search an SRT for words, pad and merge nearby hits into a clip list, then cut the video with ffmpeg. The list comes first, nothing is cut until you say so. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕关键词切片", "按字幕搜词剪视频", "SRT关键词剪辑", "视频片段批量导出", "字幕定位视频片段", "ffmpeg按字幕切片", "访谈视频找金句切片", "subtitle keyword clips", "cut video by subtitle keyword", "SRT search and clip", "extract clips from video using subtitles", "ffmpeg clips from srt"]
---

# 字幕关键词切片

![字幕关键词切片：搜关键词，合并相邻命中，再用 ffmpeg 切出片段](assets/cover.png)

字幕关键词切片是在 SRT 字幕里搜关键词、再把命中的时刻从视频里剪出来的技能：给手里有整期视频和字幕、想把讲到某个词的地方单独剪出来的人用，解决长视频里找一句话要拖进度条、同一话题分散在多处想一次剪出、剪切点靠手记的问题，先出片段清单（前后留白、相邻命中合并）再用 ffmpeg 切片，本地完成。

## 一句话定义

字幕关键词切片 = 一份 SRT + 几个关键词 → `subtitle_clip.py find` 找出命中的字幕、前后留白、合并相邻命中 → `clips.csv`、`clips.md` 和 `cut.sh` → 确认后 `cut` 调用 ffmpeg 切出 `clip_01.mp4`、`clip_02.mp4`……

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 访谈和播客视频的剪辑 | 一小时的素材里，把讲到某个人名或某个话题的地方都剪出来 |
| 课程和直播回放的运营 | 按“优惠”“报名”“作业”这类词，剪出可单独发的短片段 |
| 短视频切条的人 | 先用关键词圈出候选，再人工挑要哪几段 |
| 做素材库的人 | 给每个关键词导出一批片段，片段清单留档备查 |
| 不想拖进度条找话的人 | 搜字幕比看视频快，命中点直接给出时间 |

和同类技能的分工：粗剪技能管去停顿和口癖；章节技能管把整期视频分成几章；字幕烧录管把字幕画进画面；**字幕关键词切片只管一件事：你要的词，在视频的哪几个时间段，并把它们剪出来**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| SRT 字幕（UTF-8 或 GB18030） | 屏幕上的命中汇总：每个关键词命中几条字幕 |
| 关键词（逗号分隔，或每行一个词的文本文件） | `clips.csv`：片段名、开始、结束、时长、命中的词、字幕条号、文字 |
| 以上两者加 `find` | `clips.md`：给人看的片段表；`cut.sh`：每个片段一条 ffmpeg 命令，只生成，不自动运行 |
| 视频文件加 `clips.csv` 加 `cut` | `clip_01.mp4` 等片段文件，逐个检查是否生成 |
| 没有字幕、只有音视频 | `transcribe` 用识别接口先出一份 `transcript.srt` |

## 规则说明

- **匹配方式**：默认按字面匹配，忽略大小写和全角半角（ＡＢＣ 与 abc 算同一个词）；加 `--regex` 时每个关键词按正则表达式处理。
- **前后留白**：每处命中向前 `--before` 秒（默认 1.0）、向后 `--after` 秒（默认 1.5），起点不会小于 0，终点不会超过字幕末尾。
- **合并相邻命中**：两处命中之间相隔不超过 `--gap` 秒（默认 2.0）就合成一个片段，避免切成碎片。
- **长度上限**：合成后的片段超过 `--max-len` 秒（默认 90）会按上限拆成几段。
- **cut 的两种方式**：默认重新编码（libx264 加 aac），起点准确；`--copy` 不重新编码，速度快，但只能从关键帧开始，片段起点可能比清单更早。
- **看不到的**：只看字幕文字。识别把关键词听错了，这一处就搜不到，可以先用字幕术语校对类技能处理，或把常见错写也加进关键词。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_clip.py selftest
python3 scripts/subtitle_clip.py demo -o clip_demo
python3 scripts/subtitle_clip.py find clip_demo/demo.srt clip_demo/keywords.txt -o clip_out --video 你的视频.mp4
cat clip_out/clips.md
```

换成自己的文件：把 `demo.srt` 换成你的字幕，关键词换成你要找的词（逗号分隔写在命令里，或写进文本文件）。`find` 只处理本地文件，不联网，不动视频；只有 `transcribe` 调用识别接口，需要 Key。

确认 `clips.md` 里的片段没问题，再切视频（需要本机已装 ffmpeg，下面是用 100 秒合成测试视频和上面的示例清单跑出的真实输出，路径以你运行时的目录为准）：

```text
$ python3 scripts/subtitle_clip.py cut 你的视频.mp4 clip_out/clips.csv -o clip_out/clips
  clip_01.mp4 完成（00:00:07.200 → 00:00:17.500）
  clip_02.mp4 完成（00:00:39.000 → 00:00:45.500）
  clip_03.mp4 完成（00:00:59.000 → 00:01:09.500）
共 3 个片段，成功 3 个，失败 0 个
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

```bash
python3 scripts/miragea_audio.py capabilities
python3 scripts/subtitle_clip.py transcribe 你的视频.mp4 -o clip_in --dry-run
```

正式识别：`python3 scripts/subtitle_clip.py transcribe 你的视频.mp4 -o clip_in`，得到 `clip_in/transcript.srt`，再交给 `find`。

## 分步工作流

![字幕关键词切片工作流](assets/workflow.png)

1. **transcribe（可选）**：没有字幕时先识别出一份 SRT。
2. **定关键词**：写下要找的词，常见错写也一起写上。
3. **find**：看每个词命中几条、合成几个片段，读 `clips.md`。
4. **调参数**：片段太碎就加大 `--gap`，片段太短就加大 `--before` 和 `--after`。
5. **cut**：确认后切出视频，逐个检查输出文件，再人工挑选要用的片段。

示例关键词和命令清单见 `examples/keywords.txt` 与 `examples/notes.txt`：

```text
转场
关键词
```

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把视频里讲到转场的地方都剪出来” | `find` 出清单，给你看 `clips.md`，确认后 `cut` |
| “片段太碎了” | 加大 `--gap` 重新 `find` |
| “片段开头太突然” | 加大 `--before` 重新 `find` |
| “要快一点，不在乎起点准不准” | `cut` 加 `--copy` |
| “先给我识别一份字幕” | `transcribe` 后再 `find` |

## dry-run 实际输出

```text
$ python3 scripts/subtitle_clip.py selftest
selftest ok

$ python3 scripts/subtitle_clip.py demo -o clip_demo
wrote clip_demo/demo.srt、clip_demo/keywords.txt（示例字幕和关键词）

$ python3 scripts/subtitle_clip.py find clip_demo/demo.srt clip_demo/keywords.txt -o clip_out --video 你的视频.mp4
读到 9 条字幕、2 个关键词，命中 5 条字幕，合成 3 个片段
  转场：3 条字幕
  关键词：2 条字幕
  片段 1：00:00:07.200 → 00:00:17.500（10.3 秒）关键词 关键词、转场，字幕第 3,4 条
  片段 2：00:00:39.000 → 00:00:45.500（6.5 秒）关键词 关键词，字幕第 6 条
  片段 3：00:00:59.000 → 00:01:09.500（10.5 秒）关键词 转场，字幕第 7,8 条
wrote clip_out/clips.csv、clip_out/clips.md、clip_out/cut.sh

$ cat clip_out/clips.md
# 关键词片段清单

字幕：demo.srt；关键词：转场、关键词；前留 1.0 秒、后留 1.5 秒、合并间隔 2.0 秒

| 片段 | 开始 | 结束 | 时长（秒） | 关键词 | 字幕条号 |
|---|---|---|---|---|---|
| clip_01.mp4 | 00:00:07.200 | 00:00:17.500 | 10.3 | 关键词、转场 | 3 4 |
| clip_02.mp4 | 00:00:39.000 | 00:00:45.500 | 6.5 | 关键词 | 6 |
| clip_03.mp4 | 00:00:59.000 | 00:01:09.500 | 10.5 | 转场 | 7 8 |

没有命中的关键词：无

$ head -n 4 clip_out/cut.sh
#!/bin/sh
# 只生成、不自动运行；确认 clips.md 后再执行
mkdir -p clips
ffmpeg -y -hide_banner -loglevel error -i '你的视频.mp4' -ss 7.200 -to 17.500 -c:v libx264 -preset veryfast -crf 20 -c:a aac -movflags +faststart clips/clip_01.mp4

$ python3 scripts/subtitle_clip.py transcribe 你的视频.mp4 -o clip_in --dry-run
wrote clip_in/transcript.srt（9 条，示例字幕）  [dry-run：未调用接口]
```

示例字幕只用来演示流程，换成自己的文件后以你的文件为准。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 拖进度条手动找 | 剪辑软件里逐段标记 | 本技能 |
|---|---|---|---|
| 一次找多个词 | 一个词一个词找 | 靠人记 | 关键词一次查完 |
| 挨得近的命中 | 要自己合并 | 要自己合并 | 按间隔自动合并 |
| 留底备查 | 没有 | 工程文件里 | clips.csv 和 clips.md |
| 是否动原视频 | 看工具 | 看工具 | 不动，只输出新片段 |

## 常见问题（FAQ）

**怎么按字幕里的关键词把视频剪成片段？**
先用 `find` 在 SRT 里搜关键词，得到 `clips.csv` 和 `clips.md`，确认后用 `cut` 调用 ffmpeg 切出每个片段。

**关键词搜不到怎么办？**
先看汇总里这个词命中几条。识别有错字时，把常见错写也加进关键词；需要灵活匹配时加 `--regex`。

**切出来的片段开头为什么比清单早？**
用了 `--copy` 时只能从关键帧开始。需要起点准确就去掉 `--copy`，让 `cut` 重新编码。

**两处命中隔得很近会切成两段吗？**
不会。相隔不超过 `--gap` 秒的命中合成一个片段，想合得更狠就加大 `--gap`。

**会改原视频或者加字幕吗？**
不会。`find` 不碰视频，`cut` 只输出新文件；也不加字幕、不改画面。

**需要 Key、显卡和 ffmpeg 吗？**
`selftest`、`demo`、`find` 不需要 Key，也不需要显卡；`cut` 需要本机有 ffmpeg；只有 `transcribe` 用官方客户端的识别能力，需要 Key，按账号规则计费。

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

- 只处理 SRT：编码需为 UTF-8 或 GB18030；`cut` 需要本机 ffmpeg，输出为 mp4（视频流 libx264、音频 aac，`--copy` 时沿用原编码）。
- 命中依据只是字幕文字；不判断哪一段精彩，不做语义理解，识别错字会漏。切出的片段发布前请自己看一遍。
- 剪取他人视频请先确认有授权。AI 生成或识别的字幕、配音请按平台要求做好标识。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Subtitle keyword clips**: `subtitle_clip.py find` searches an SRT for your keywords, pads each hit, merges nearby hits and writes clips.csv, clips.md and cut.sh; `cut` then runs ffmpeg once per row and checks every output file exists. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It does not judge which moment is good, add captions or change the picture, and a word the recognizer misspelled is not found.

**关键词**：字幕关键词切片、按字幕搜词剪视频、SRT关键词剪辑、视频片段批量导出、subtitle keyword clips、cut video by subtitle keyword、SRT search and clip、ffmpeg clips from srt
