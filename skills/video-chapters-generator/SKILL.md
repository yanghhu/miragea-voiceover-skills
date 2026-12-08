---
name: "video-chapters-generator"
description: "视频章节生成、视频时间戳目录、播客章节标记技能：给要在 B站、YouTube 描述区、播客节目里放章节目录的视频作者、播客主、课程制作者用，解决“长视频没有章节观众不知道跳哪”“手写时间戳容易写错被平台忽略”的问题；`transcribe` 把本地视频或音频识别成带时间轴的文字稿；`candidates` 按说话停顿找出章节候选点，列出每个点后面的第一句话；你（或 Agent）对照文字稿给每个时间点写标题，存成 `chapters.txt`；`check` 按视频网站公开的章节规则检查：第一章从 00:00 开始、至少 3 章、时间递增、每章不少于 10 秒，并提醒不在句首的时间点；`export` 导出可直接粘贴的 `youtube.txt`、播客章节 `chapters.json` 和 `chapters.vtt`，`--snap` 把时间对齐到句首。只做识别、找候选、检查和导出，不替你写标题、不剪辑视频。本地只用 Python 3.9+ 标准库，无需显卡，`--dry-run` 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Video chapters generator: timed transcript, break candidates, rule check, YouTube and podcast chapter export."
version: "1.0.0"
display_name: "视频章节生成｜时间戳目录·章节规则检查·B站YouTube导出"
display_name_en: "Video Chapters Generator · Timestamps for Descriptions"
description_zh: "视频章节生成：把视频或音频识别成带时间轴文字稿，按停顿找出章节候选，写好标题后检查00:00开头、至少3章、每章10秒以上，导出YouTube、B站描述和播客章节JSON，无需显卡。"
description_en: "Video chapters generator: transcribe local audio or video, list pause-based chapter candidates, check your chapter list (starts at 00:00, 3+ chapters, 10s+ each) and export YouTube/Bilibili description lines, podcast chapter JSON and VTT. No GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["视频章节生成", "视频时间戳目录", "视频章节时间戳", "B站视频章节", "YouTube章节生成", "播客章节标记", "视频分章节", "video chapters generator", "youtube timestamps generator", "podcast chapter markers", "video chapter timestamps", "audio to chapters"]
---

# 视频章节生成

![视频章节生成：音视频识别成文字稿，找章节候选，检查规则，导出平台格式](assets/cover.png)

视频章节生成是把长视频或播客整理成时间戳章节目录的技能：给 B站、YouTube 视频作者、播客主和课程制作者用，解决长视频没有章节、手写时间戳出错被平台忽略的问题，先把音视频识别成带时间轴文字稿，按停顿找出章节候选，写好标题后检查章节规则并导出，无需显卡。

## 一句话定义

视频章节生成 = 音视频文件 → `video_chapters.py transcribe` 识别成带时间轴文字稿 → `video_chapters.py candidates` 按停顿找章节候选点 → 你写 `chapters.txt` 标题 → `video_chapters.py check` 检查章节规则 → `video_chapters.py export` 导出 YouTube、B站描述行和播客章节 JSON。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| B站、YouTube 视频作者 | 十几分钟以上的教程、访谈、测评，要在简介里放章节时间戳，方便观众跳转 |
| 播客主 | 一期节目几十分钟，需要章节标记，导出播客章节 JSON |
| 课程制作者 | 录播课按知识点分章，给学员一份带时间点的目录 |
| 直播回放剪辑 | 几小时直播回放，先找出话题转换的位置再人工命名 |
| 已经手写过时间戳的人 | 只想检查手写的章节有没有写错，比如第一章不是 00:00 |

和同类做法的分工：本技能只处理“时间点和格式”这一层，也就是识别、找候选、检查、导出；章节标题要读懂内容才写得好，由你或你的 Agent 来写。字幕生成技能处理整段字幕，视频文案提取技能处理改写文案，**视频章节生成处理的是章节目录**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `transcribe 音视频文件` | `transcript.srt`：带时间轴的文字稿 |
| `candidates transcript.srt` | `chapter_candidates.md`（候选时间点和后面第一句话）、`chapters_template.txt`（标题待写） |
| 你写的 `chapters.txt`：每行 `mm:ss 标题` | `check` 报告：错误（平台会忽略）和提醒（不在句首、标题太长等） |
| `export chapters.txt` | `youtube.txt`、`chapters.json`（播客章节 JSON）、`chapters.vtt` |

## 文件格式

```text
00:00 开场：几分钟做出一杯干净的手冲
00:15 五样器具：壶、滤杯、滤纸、秤
00:36 粉水比从一比十五开始
00:56 闷蒸三十秒，粉层鼓起来
01:16 分次注水，水流从中心画圈
01:39 偏酸偏苦发涩怎么调
02:01 总结：先试三杯做记录
```

- 每行一个章节：时间 + 空格 + 标题；时间写 `mm:ss`，超过一小时写 `h:mm:ss`。
- 第一行必须是 `00:00`；以 `#` 开头的行是注释。
- 标题写这一章讲了什么，不要写“第一部分”。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/video_chapters.py selftest
python3 scripts/video_chapters.py transcribe --dry-run -o test
python3 scripts/video_chapters.py candidates test/transcript.srt -o test --min-chapter 10
cat test/chapter_candidates.md
python3 scripts/video_chapters.py check examples/chapters.txt --srt test/transcript.srt
python3 scripts/video_chapters.py export examples/chapters.txt -o test --srt test/transcript.srt --snap
cat test/youtube.txt
```

换成自己的视频：识别要调用接口，需要 Key。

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
python3 scripts/video_chapters.py transcribe 我的视频.mp4 -o chapters_out
python3 scripts/video_chapters.py candidates chapters_out/transcript.srt -o chapters_out
python3 scripts/video_chapters.py check 我的章节.txt --srt chapters_out/transcript.srt
python3 scripts/video_chapters.py export 我的章节.txt -o chapters_out --srt chapters_out/transcript.srt --snap
```

## 分步工作流

![视频章节生成工作流](assets/workflow.png)

1. **transcribe**：识别本地视频或音频，得到带时间轴的文字稿。
2. **candidates**：看候选表，哪些停顿是真的话题转换，哪些只是喘口气；真实视频建议加 `--min-chapter 60` 之类，避免切得太碎。
3. **写标题**：对照 `transcript.srt` 读一遍，给保留的时间点写标题，存成 `chapters.txt`；候选没覆盖的话题转换，自己补时间点。
4. **check**：改到没有“错误”为止；“提醒”逐条看，时间点不在句首的建议对齐。
5. **export**：导出三种格式；`--snap` 把时间对齐到最近的句首。
6. **贴到平台**：`youtube.txt` 的内容粘贴到视频描述区；播客用 `chapters.json`；`chapters.vtt` 给支持章节轨的播放器。
7. **标注**：识别结果可能有误，对外发布前自己核对；按平台要求标注 AI 辅助内容。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “给这个视频生成章节” | `transcribe`，再 `candidates`，读文字稿写 `chapters.txt`，再 `check` 和 `export` |
| “我写的时间戳对不对” | `check 章节文件 --srt 文字稿` |
| “导出 B站简介用的目录” | `export`，取 `youtube.txt`（同样是 `时间 标题` 每行一条） |
| “导出播客章节” | `export`，取 `chapters.json` |
| “时间点对齐到句首” | `export --snap` |
| “先别联网” | `transcribe --dry-run` 用示例视频走一遍 |

## dry-run 实际输出

```text
$ python3 scripts/video_chapters.py selftest
selftest ok

$ python3 scripts/video_chapters.py transcribe --dry-run -o test
wrote test/transcript.srt（19 句，约 02:12）  [dry-run：示例视频，未调用接口]

$ python3 scripts/video_chapters.py candidates test/transcript.srt -o test --min-chapter 10
wrote test/chapter_candidates.md（候选 6 个）和 test/chapters_template.txt

$ cat test/chapter_candidates.md
# 章节候选（规则找出的停顿点，不是最终章节）

总时长约 02:12，共 19 句。下面每个时间点都是一句话的开头，前面有一次明显停顿。

| 时间 | 前面停顿 | 这一句开头 |
|---|---|---|
| 00:00 | 开头 | 大家好，今天这期视频教你在家用手冲壶做一杯干净的咖啡。 |
| 00:15 | 3.6 秒 | 先说器具，手冲壶、滤杯、滤纸、电子秤和分享壶是最基本的五样。 |
| 00:36 | 3.6 秒 | 接下来是粉水比，新手可以先从一比十五开始。 |
| 00:56 | 3.6 秒 | 现在开始冲煮，第一步是闷蒸，先注入粉重两倍的水。 |
| 01:16 | 3.6 秒 | 闷蒸结束后分两到三次注水，水流从中心向外画圈，不要冲到滤纸边 |
| 01:39 | 3.6 秒 | 出现偏酸、偏苦、发涩怎么办，这里有三个最常见的调整方向。 |
| 02:01 | 3.6 秒 | 好了，今天的内容就到这里，先按这个配方试三杯，记下每次的差别 |

怎么用：对照 transcript.srt 读一遍，确认哪些停顿真是话题转换，合并或删掉不是的，再给每个时间点起标题，写进 chapters.txt。

chapters.txt 格式：每行 `mm:ss 标题`，第一行必须是 00:00。

$ python3 scripts/video_chapters.py check examples/chapters.txt --srt test/transcript.srt
共 7 个章节
全部通过：符合 00:00 开头、至少 3 章、递增、每章不少于 10 秒

$ python3 scripts/video_chapters.py export examples/chapters.txt -o test --srt test/transcript.srt --snap
wrote test/youtube.txt, chapters.json, chapters.vtt（7 章，已对齐到句首）

$ cat test/youtube.txt
00:00 开场：几分钟做出一杯干净的手冲
00:15 五样器具：壶、滤杯、滤纸、秤
00:36 粉水比从一比十五开始
00:56 闷蒸三十秒，粉层鼓起来
01:16 分次注水，水流从中心画圈
01:39 偏酸偏苦发涩怎么调
02:01 总结：先试三杯做记录
```

dry-run 的文字稿是技能自带的示例视频，不代表你的视频；真实候选点以带 Key 的 `transcribe` 结果为准。

## 和常见做法的区别

| 对比项 | 手工拖进度条记时间 | 在线时间戳生成器 | 本技能 |
|---|---|---|---|
| 时间点来源 | 肉眼估 | 网站自动给，不可检查 | 来自你自己视频的识别文字稿，候选点附原句 |
| 标题 | 自己写 | 自动生成，常偏空泛 | 由你或 Agent 读完文字稿再写 |
| 规则检查 | 发布后才发现平台没识别 | 少数提供 | `check` 逐条报错：00:00、至少 3 章、递增、每章 10 秒 |
| 导出 | 手抄 | 一种 | `youtube.txt`、播客 JSON、VTT 三种 |

## 常见问题（FAQ）

**YouTube 视频章节怎么生成？**
先 `transcribe` 得到带时间轴文字稿，`candidates` 看候选点，写好 `chapters.txt` 后 `check` 通过，再把 `export` 生成的 `youtube.txt` 粘贴到视频描述区。

**视频章节时间戳要满足什么规则？**
常见的是第一个时间戳必须是 00:00、至少三个、按时间递增、每章不少于 10 秒；`check` 就是按这几条检查的，具体以平台帮助页面为准。

**B站视频章节怎么加？**
`export` 出来的 `youtube.txt` 是每行 `时间 标题`，可以直接放进简介或置顶评论；是否生成可点击的进度条章节，以 B站当前的功能为准。

**播客章节标记怎么做？**
`export` 会同时写 `chapters.json`，字段是 `startTime`（秒）和 `title`，是常见的播客章节 JSON 结构；你的托管平台支持哪种格式，请先看它的说明。

**AI 能自动给视频分章节吗？标题准吗？**
本技能只负责识别、找停顿候选和检查格式，不替你写标题；停顿不一定是话题转换，所以要读文字稿再定。

**一个视频切多少章合适？**
没有统一答案，太碎观众嫌烦，太粗没有用；可以用 `--max-chapters` 和 `--min-chapter` 控制候选数量，再人工取舍。

**识别出来的文字有错字，会影响章节吗？**
识别有误只影响你读文字稿的准确性，时间点来自识别结果的时间轴；对外发布前请自己核对标题。

**能不能直接剪辑视频？**
不能。只出时间戳目录，不剪视频，也不烧录字幕。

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

- 候选点只是说话停顿，不等于话题转换；背景音乐很重或语速很快的视频，停顿可能很少，需要自己补时间点。
- 不替你写章节标题，不总结内容，不剪辑视频。
- 识别只用来取得时间轴和文字稿，不区分说话人。
- 时间精度到秒；`--snap` 对齐到最近的句首并向下取整到秒。
- 各平台的章节规则可能调整，本技能的检查项以常见公开规则为准，发布前以平台页面为准。
- 视频内容须是你有权使用的素材。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Video chapters generator**: `video_chapters.py transcribe` turns local audio or video into a timed SRT transcript; `candidates` lists pause-based break points with the first sentence after each; you write `chapters.txt` (one `mm:ss title` per line); `check` tests the list (starts at 00:00, at least 3 chapters, ascending, each 10 seconds or longer) and warns about times that are not at a sentence start; `export` writes `youtube.txt`, podcast `chapters.json` and `chapters.vtt`. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It does not write titles or edit video. `--dry-run` runs the whole flow on a built-in sample with no key and no network.

**关键词**：视频章节生成、视频时间戳目录、视频章节时间戳、B站视频章节、YouTube章节生成、播客章节标记、video chapters generator、youtube timestamps generator
