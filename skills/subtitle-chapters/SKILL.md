---
name: "subtitle-chapters"
description: "字幕章节时间戳、视频章节生成、字幕转章节目录的文字技能：给做教程、课程和播客视频的人用，解决“长视频简介里的章节时间戳要一条条手写”的问题；`build` 读入 SRT，按第一步、接下来、最后等转场词和长停顿切章，写出 `chapters_youtube.txt`（0:00 格式）、`chapters.csv` 和 `report.md`；`verify` 核对输出与重新计算一致、原字幕没被改。标题只是字幕原句草稿需人工改写，章节数和切点靠规则判断，不等于内容理解；本地只用 Python 3.9+ 标准库，无需显卡，不联网。Chapter marks from subtitles."
version: "1.0.0"
display_name: "字幕章节时间戳｜字幕生成视频章节草稿"
display_name_en: "Subtitle Chapter Marks"
description_zh: "字幕章节时间戳：把SRT字幕按第一步、接下来、最后等转场词和长停顿切成章节，生成可粘贴到视频简介的00:00格式章节草稿，标题需人工改写，原字幕只读不改，不联网，适合教程和课程视频。"
description_en: "Subtitle chapter marks for SRT: turn a subtitle file into a draft chapter list in the 0:00 format that can be pasted into a video description. Chapters start at transition phrases (第一步, 接下来, 最后) or long pauses, and chapters shorter than a minimum length are merged. Titles are draft cue text for a human to rewrite. Read-only: the subtitle file is never modified. Runs offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕章节时间戳", "视频章节生成", "视频简介时间戳怎么写", "字幕转章节目录", "YouTube章节时间戳", "B站视频分段时间戳", "教程视频章节", "subtitle chapter marks", "generate YouTube chapters from SRT", "video timestamps from captions"]
---

# 字幕章节时间戳

![字幕章节时间戳：字幕生成视频章节草稿](assets/cover.png)

字幕章节时间戳是给做教程、课程和播客视频的人用的文字技能：解决长视频简介里的章节时间戳要一条条手写的问题，读入一份 SRT 或 WebVTT 字幕，按第一步、接下来、最后等转场词和长停顿切成章节，输出可直接粘贴的 0:00 格式章节草稿，原字幕不改，标题是字幕原句草稿，最终以人工改写为准。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。生成章节本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

字幕章节时间戳 = 一份 SRT 或 WebVTT 字幕 + `subtitle_chapters.py build` → `chapters_youtube.txt`（0:00 格式章节草稿）、`chapters.csv` 和 `report.md`；`verify` 核对输出与重新计算一致、原字幕没被改。脚本不联网，不改原字幕。切点靠转场词和停顿规则，标题是字幕原句草稿，最终以人工改写为准。

## 视频简介时间戳怎么写：它解决什么问题

一个二三十分钟的教程视频，要在简介里写章节时间戳，得一边拖进度条一边记时间。字幕其实已经带了时间：讲师说“第一步”“接下来”“最后”的地方，往往就是章节的起点；话说完停顿好几秒，也常是换话题。本技能把这两种线索集中起来，直接给出可粘贴的草稿。它不理解内容，不会替你起好标题，也不联网。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做教程视频的人 | 发布前生成章节草稿，粘贴到简介后只改标题 |
| 做课程录屏的人 | 按讲师的“第一步、第二步”自动得到每节的起点 |
| 做播客视频的人 | 长停顿处切章，再手动补上话题名 |
| 做字幕整理的人 | 给长字幕做目录，方便翻找 |

和同类技能的分工：subtitle-key-lines 挑重点字幕；subtitle-keyword-clips 按关键词找片段；subtitle-to-article 把字幕整理成文章；subtitle-split-merge 按时间拆分合并字幕文件。**字幕章节时间戳解决的是给视频做目录：在哪个时间切章，标题先给草稿。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕文件 | `chapters_youtube.txt`：每行“时间 标题”，第一行 0:00 |
| 命令：`build`、`verify`、`demo`、`transcribe` | `chapters.csv`：章节、时间、条号、切章原因、草稿标题 |
| `--min-len`、`--gap`：最短章节秒数、停顿秒数 | `report.md`：章节数、每章明细、输入文件指纹 |

转场词 14 个：第一步、第二步、第三步、第四步、接下来、下面、然后是、最后、总结一下、首先、其次、再来看、我们来看、说一下；字幕条以这些词开头就切章。已知限制：只认词表里的转场词和停顿；没有转场词、也没有停顿的连续讲述不会被切开；章节太少时需调低 `--min-len` 或 `--gap`，或手动补。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_chapters.py selftest
python3 scripts/subtitle_chapters.py demo -o ch_demo
python3 scripts/subtitle_chapters.py build ch_demo/talk.srt -o ch_out
cat ch_out/chapters_youtube.txt
python3 scripts/subtitle_chapters.py verify ch_demo/talk.srt -o ch_out
```

示例字幕是虚构的。正式使用换成你自己的文件：

```bash
python3 scripts/subtitle_chapters.py build 我的字幕.srt -o ch_out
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

字幕如果是用官方客户端从音频识别出来的，识别完成后再生成章节：

```bash
python3 scripts/miragea_audio.py recognize --file 我的录音.wav --subtitle-format srt --wait --output 识别结果.srt
python3 scripts/subtitle_chapters.py build 识别结果.srt -o ch_out
```

## 分步工作流

![字幕章节时间戳工作流](assets/workflow.png)

1. **准备**：拿到 SRT 或 WebVTT（UTF-8）；没有字幕就先用 `transcribe` 或官方客户端识别。
2. **build 生成**：先用默认参数跑一遍，看章节数是否合适。
3. **调参数**：章节太少就降低 `--min-len` 或 `--gap`，太碎就调高。
4. **改标题**：打开 `chapters_youtube.txt`，把字幕原句草稿改成短标题。
5. **粘贴到简介**：第一行必须是 0:00，章节不少于 3 个，每章不要太短。
6. **verify 核对**：确认输出与重新计算一致、原字幕没被改，再留档。

## 场景示例

**场景一：教程视频。** 示例 10 条字幕、约 2 分钟，生成 5 章：0:00 开头、0:14 第一步、0:40 接下来、1:14 第三步、1:40 最后。其中 1:14 处既有转场词又有停顿，只算一章；把草稿标题改短后就能粘贴。

**场景二：章节太碎。** 课程里讲师常说“首先、其次”，一节课被切成十几章；用 `--min-len 60` 让每章至少一分钟，短章并入上一章，再手动调整。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我给这份字幕生成视频章节时间戳” | 运行 `build`，汇报章节数和每章时间 |
| “章节太碎了，每章至少一分钟” | 加 `--min-len 60` 重新运行 |
| “检查生成结果是不是对的” | 运行 `verify`，汇报是否通过 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_chapters.py selftest
已写出示例：/tmp/tmpkjd57t_n/talk.srt（虚构，10 条字幕教程口播，约 2 分钟）
字幕 10 条，生成 5 个章节草稿
  0:00 大家好，今天讲怎么给视频加字幕（开头）
  0:14 准备好视频和文字稿（转场词：第一步）
  0:40 用工具识别出字幕（转场词：接下来）
  1:14 检查字幕有没有错字（转场词：第三步）
  1:40 导出成片并上传（转场词：最后）
明细见 /tmp/tmpkjd57t_n/o/chapters_youtube.txt、chapters.csv、report.md
核对通过：字幕 10 条，5 个章节，原字幕未被修改（指纹 0306e8a474ec4fbc）
selftest ok

$ python3 scripts/subtitle_chapters.py demo -o ch_demo
已写出示例：ch_demo/talk.srt（虚构，10 条字幕教程口播，约 2 分钟）

$ python3 scripts/subtitle_chapters.py build ch_demo/talk.srt -o ch_out
字幕 10 条，生成 5 个章节草稿
  0:00 大家好，今天讲怎么给视频加字幕（开头）
  0:14 准备好视频和文字稿（转场词：第一步）
  0:40 用工具识别出字幕（转场词：接下来）
  1:14 检查字幕有没有错字（转场词：第三步）
  1:40 导出成片并上传（转场词：最后）
明细见 ch_out/chapters_youtube.txt、chapters.csv、report.md

$ cat ch_out/chapters_youtube.txt
0:00 大家好，今天讲怎么给视频加字幕
0:14 准备好视频和文字稿
0:40 用工具识别出字幕
1:14 检查字幕有没有错字
1:40 导出成片并上传

$ cat ch_out/report.md
# 字幕章节时间戳报告

字幕 10 条（输入指纹 0306e8a474ec4fbc），总长 2:05，生成 5 个章节草稿。

- 第 1 章 0:00（第 1 条，开头）：大家好，今天讲怎么给视频加字幕
- 第 2 章 0:14（第 3 条，转场词：第一步）：准备好视频和文字稿
- 第 3 章 0:40（第 5 条，转场词：接下来）：用工具识别出字幕
- 第 4 章 1:14（第 7 条，转场词：第三步）：检查字幕有没有错字
- 第 5 章 1:40（第 9 条，转场词：最后）：导出成片并上传

标题只是字幕原句草稿，请按内容改成短标题；每章至少 10 秒，第一章从 0:00 开始。脚本只生成草稿，不改字幕。

$ python3 scripts/subtitle_chapters.py build ch_demo/talk.srt -o ch_fine --min-len 8 --gap 2
字幕 10 条，生成 5 个章节草稿
  0:00 大家好，今天讲怎么给视频加字幕（开头）
  0:14 准备好视频和文字稿（转场词：第一步）
  0:40 用工具识别出字幕（转场词：接下来）
  1:14 检查字幕有没有错字（转场词：第三步）
  1:40 导出成片并上传（转场词：最后）
明细见 ch_fine/chapters_youtube.txt、chapters.csv、report.md

$ python3 scripts/subtitle_chapters.py verify ch_demo/talk.srt -o ch_out
核对通过：字幕 10 条，5 个章节，原字幕未被修改（指纹 0306e8a474ec4fbc）

$ python3 scripts/subtitle_chapters.py transcribe 我的录音.wav -o ch_in --dry-run
wrote ch_in/recognized.srt（10 条，示例字幕）  [dry-run：未调用接口]
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 手动拖进度条记时间 | 让通用大模型总结 | 本技能 |
|---|---|---|---|
| 时间是否准确 | 看人 | 容易编时间 | 直接取字幕条的起始时间 |
| 是否联网 | 不涉及 | 要上传字幕 | 不联网 |
| 标题质量 | 人写 | 较好 | 只有原句草稿，需人改 |
| 可重复核对 | 否 | 否 | `verify` 可核对 |
| 是否改原字幕 | 不涉及 | 不涉及 | 只读，另写文件 |

## 常见问题（FAQ）

**字幕章节时间戳怎么做？**
准备一份 SRT 字幕，运行 `subtitle_chapters.py build 字幕.srt -o ch_out`，打开 `chapters_youtube.txt` 改标题后粘贴到简介。

**视频简介的时间戳怎么写才生效？**
常见平台要求第一行是 0:00、至少 3 个章节、每章不要太短；具体以平台当前规则为准。脚本会在章节少于 3 个时提示。

**能自动起好章节标题吗？**
不能。标题是字幕原句去掉转场词后的草稿，需要你改成短标题，脚本不理解内容。

**章节太少或太碎怎么办？**
太少就调低 `--min-len` 或 `--gap`；太碎就调高。也可以生成后手动增删。

**没有“第一步”这类转场词的视频能用吗？**
只能靠停顿切章；连续讲述没有停顿的视频不会被切开，需要手动补切点。

**会改我的字幕吗？**
不会。只读原字幕，另写三个文件，`verify` 核对原字幕指纹没变。

**要 Key 吗？**
生成章节不需要 Key、不联网；只有用官方客户端把音频识别成字幕时才需要。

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

- 只生成草稿，不改原字幕；转场词表有限，连续讲述不会被切开。
- 标题是字幕原句草稿，发布前请人工改写并核对时间。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）。
- 示例字幕是虚构的。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-key-lines：挑出重点字幕
- subtitle-keyword-clips：按关键词找字幕片段
- subtitle-to-article：把字幕整理成文章
- subtitle-split-merge：按时间拆分和合并字幕
- subtitle-acceptance-sheet：交付前给字幕做时间码体检

**关键词**：字幕章节时间戳、视频章节生成、视频简介时间戳怎么写、字幕转章节目录、subtitle chapter marks
