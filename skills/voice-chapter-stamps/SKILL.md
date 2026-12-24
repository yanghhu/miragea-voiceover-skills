---
name: "voice-chapter-stamps"
description: "视频章节时间戳生成、字幕转章节列表的文字技能：给做教程、课程、访谈和长视频的人用，解决“章节时间戳靠手动拖进度条记”“写了章节平台却不显示”的问题；`transcribe` 用官方客户端把音视频识别成带时间的 recognized.srt（可 `--dry-run` 离线看流程）；`build` 读你的 SRT 或 WebVTT 字幕和 `chapters.txt`（每行“标题 | 开头关键词”），在字幕里找到每章的第一句，生成可整段粘贴到视频说明的 `chapters_youtube.txt`，再写 `chapters.csv`、`report.md` 和 `ideas.txt`，检查第一个时间戳是不是 00:00、是否至少三个章节、时间是否递增、每章是否至少 10 秒、哪一章的关键词没找到；`verify` 核对列表里的时间与字幕一致。脚本只读文字，不改字幕，不翻译，不看画面；识别时间是估计值，成片剪辑后需用成片重新识别。本地只用 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Make chapter timestamps from subtitles and check them against the chapter rules."
version: "1.0.0"
display_name: "视频章节时间戳生成｜字幕转章节列表"
display_name_en: "Video Chapter Stamps"
description_zh: "视频章节时间戳生成：做教程、课程和长视频的人，用字幕按章节关键句找出每章起点，生成可粘贴到视频说明的章节列表，并查00:00开头、至少3章、每章10秒，脚本不联网、不改字幕。"
description_en: "Video chapter stamps: turn a timed subtitle file and your chapter list into a pasteable chapter list for the video description, and check the first stamp is 00:00, there are at least three chapters and each lasts 10 seconds. Reads files only, never edits subtitle text, works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["视频章节时间戳生成", "字幕转章节", "YouTube章节怎么加", "视频章节时间戳怎么写", "章节不显示", "B站视频章节时间轴", "字幕生成章节列表", "youtube chapters generator", "subtitle to chapters", "video timestamps from subtitles"]
---

# 视频章节时间戳生成

![视频章节时间戳生成：字幕转章节列表](assets/cover.png)

视频章节时间戳生成是处理视频字幕的文字技能：给做教程、课程、访谈和长视频的人用，解决章节时间要手动拖进度条去记、写好了平台却不显示章节的问题，让你用带时间的字幕和一张章节表，按每章的开头关键词找到起点，生成可以整段粘贴到视频说明里的章节列表，并检查 00:00 开头、至少三个章节、每章至少 10 秒，字幕文字一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

视频章节时间戳生成 = 一份带时间的字幕（SRT 或 WebVTT） + 一张章节表（每行“标题 | 这一章开头那句话里的词”） → `voice_chapters.py build` 在字幕里找到每章的第一句，取它的开始时间，生成一行时间加一个标题的章节列表，并检查章节规则；脚本只读文字，不改字幕，也不看画面。

## 为什么章节时间戳值得做对

视频平台的章节让观众直接跳到想看的一段。YouTube 帮助页写明，自己添加章节要在视频说明里写一串时间戳和标题，第一个时间戳必须是 00:00，至少有三个按时间先后排列的时间戳，每个章节至少 10 秒，手动写的章节会替换自动生成的章节。2026 年 12 月多篇教程文章（如 BUBI Productions、YouMind 博客）都把这几条列为章节不显示的第一批排查项，另有文章提醒频道资格也会影响显示。这些来自第三方文章和平台帮助页，不是本技能的结论。

真正费时间的是找每一章从第几秒开始。有了字幕，每个话题的第一句话就有开始时间，本技能把这一步变成一条命令：你告诉它每章开头说了什么词，它去字幕里找。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做教程和课程的人 | 一个步骤一章，观众回看某一步 |
| 做访谈和播客视频的人 | 按话题分章，写进视频说明 |
| 做长视频和直播回放的人 | 几十分钟的内容需要目录 |
| 用 AI 配音做讲解视频的人 | 台词本已经有，配音后识别出字幕就能拿到每章的起点 |

和同类技能的分工：voice-script-timeline 在配音之前按字数估算时间轴；long-audio-transcribe 把长录音识别成字幕；subtitle-reflow 重排字幕断句；subtitle-to-article 把字幕整理成文章。**视频章节时间戳生成只做一件事：从已有字幕里取每一章的起点，并检查章节规则。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 字幕：UTF-8 的 SRT 或 WebVTT（没有就用 `transcribe` 从音视频识别） | `chapters_youtube.txt`（一行一个“时间 标题”，可整段粘贴到视频说明） |
| `chapters.txt`：每行 `标题 \| 开头关键词`，按视频顺序写；不写竖线时用标题本身去找 | `chapters.csv`（序号、时间、秒、标题、命中的字幕条和原文、章节时长） |
| 可选 `--total` 视频总秒数、`--first-zero` 把第一章改成 00:00 | `report.md`、`ideas.txt`（没找到的章节、不足 10 秒的章节、不是 00:00 开头等） |

时间取字幕条的开始时间并去掉小数；视频满一小时时全部写成“时:分:秒”。关键词匹配忽略标点和空格，从上一章命中的那一条字幕之后开始找。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_chapters.py selftest
python3 scripts/voice_chapters.py demo -o chap_demo
python3 scripts/voice_chapters.py build chap_demo/subs.srt chap_demo/chapters.txt -o chap_out
python3 scripts/voice_chapters.py verify chap_demo/subs.srt chap_demo/chapters.txt chap_out
cat chap_out/chapters_youtube.txt
cat chap_out/ideas.txt
```

示例字幕和章节表是虚构的空气炸锅清洁教程，只用来试跑。正式使用先拿到自己视频的字幕。有现成字幕就直接用；没有字幕，用官方客户端识别（需要 Key，会按账号规则计费，先看 `capabilities`）：

```bash
python3 scripts/voice_chapters.py transcribe 我的视频.mp4 -o chap_in --dry-run
python3 scripts/voice_chapters.py transcribe 我的视频.mp4 -o chap_in
```

第一条加 `--dry-run`，离线写出示例字幕，只用来看流程；第二条才会调用接口，需要下面配置好 Key。然后：

```bash
python3 scripts/voice_chapters.py build chap_in/recognized.srt 我的章节表.txt -o chap_out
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

## 分步工作流

![视频章节时间戳生成工作流](assets/workflow.png)

1. **拿到带时间的字幕**：用剪辑软件导出的 SRT，或配音后用 `transcribe` 识别。字幕时间必须对应最终发布的成片，剪辑后时间变了就重新取字幕。
2. **写章节表**：打开视频或台词本，给每一章起一个观众看得懂的标题，再写这一章开头那句话里的几个词，中间用“|”隔开，按顺序一行一章。
3. **build**：看终端提示，再看 `report.md` 和 `ideas.txt`。
4. **按提示处理**：关键词没找到就换一个词；不足 10 秒的章节和相邻章节合并或删掉；第一个章节不是 00:00，把开场也列成一章，或加 `--first-zero`。
5. **verify**：核对列表里的时间与字幕条的开始时间一致；加 `--strict` 时，规则提示也会让它失败，适合上传前做最后检查。
6. **粘贴**：把 `chapters_youtube.txt` 整段复制到视频说明，保存后到播放页点一遍章节。
7. **复核**：平台是否显示章节还取决于频道资格等条件，列表格式正确不等于一定显示。

## 场景示例

**场景一：清洁教程的章节有两处不合格。** 用 `demo` 生成的字幕和章节表，`build` 写入 5 个章节，提示三条：“常见问题”在字幕里没有找到，没有写进列表；“开场”只有 9 秒；最后一章“擦干装回”只有 6 秒。这正是章节不显示的常见原因，也是你在上传前就该发现的。

**场景二：合并之后重新生成。** 把“开场”并进第一步，删掉没有的“常见问题”，用 `examples/chapters_fix.txt` 重新 `build`，加 `--first-zero --total 112`（视频总长按 112 秒计，片尾多一段）。第一章从 00:00 开始，每章都够 10 秒，`verify --strict` 通过。真实视频里请用成片的实际总秒数。

```bash
python3 scripts/voice_chapters.py build chap_demo/subs.srt examples/chapters_fix.txt -o chap_fix --first-zero --total 112
python3 scripts/voice_chapters.py verify chap_demo/subs.srt examples/chapters_fix.txt chap_fix --first-zero --total 112 --strict
cat chap_fix/chapters_youtube.txt
```

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “给这个视频生成章节时间戳” | 先要字幕或用 `transcribe` 识别，再和你一起写章节表，运行 `build` 和 `verify` |
| “章节怎么不显示” | 看 `ideas.txt`：是不是不以 00:00 开头、少于三个、有章节不足 10 秒 |
| “第三章的时间不对” | 看 `chapters.csv` 里命中的字幕原文，换更准的关键词重新 `build` |
| “先别调用接口” | `transcribe` 加 `--dry-run`，或直接用已有字幕 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_chapters.py selftest
wrote /tmp/tmpghxqeair/subs.srt, chapters.txt（10 条字幕、6 个章节，虚构的清洁教程）
字幕 10 条，章节表 6 行，写入 5 个章节，提示 3 条；wrote /tmp/tmpghxqeair/o/chapters_youtube.txt, chapters.csv, report.md, ideas.txt
列表 5 行，字幕里找到 5 个章节
verify ok：列表里的时间与字幕条的开始时间一致
章节规则提示：第 1 章不足 10 秒；第 5 章不足 10 秒
selftest ok

$ python3 scripts/voice_chapters.py transcribe 我的视频.mp4 -o chap_in --dry-run
wrote chap_in/recognized.srt（10 条，示例字幕）  [dry-run：未调用接口]

$ python3 scripts/voice_chapters.py demo -o chap_demo
wrote chap_demo/subs.srt, chapters.txt（10 条字幕、6 个章节，虚构的清洁教程）

$ python3 scripts/voice_chapters.py build chap_demo/subs.srt chap_demo/chapters.txt -o chap_out
字幕 10 条，章节表 6 行，写入 5 个章节，提示 3 条；wrote chap_out/chapters_youtube.txt, chapters.csv, report.md, ideas.txt

$ python3 scripts/voice_chapters.py verify chap_demo/subs.srt chap_demo/chapters.txt chap_out
列表 5 行，字幕里找到 5 个章节
verify ok：列表里的时间与字幕条的开始时间一致
章节规则提示：第 1 章不足 10 秒；第 5 章不足 10 秒

$ cat chap_out/chapters_youtube.txt
00:00 开场
00:09 断电放凉
00:40 拆下内锅
01:01 处理油垢
01:32 擦干装回

$ cat chap_out/ideas.txt
章节「常见问题」：字幕里没有找到「常见问题」（或它出现在上一章之前），没有写进列表。检查查找词，或这一章视频里不存在。
章节「开场」（00:00）只有 9 秒，不足 10 秒：和相邻章节合并，或把这一章删掉。
章节「擦干装回」（01:32）只有 6 秒，不足 10 秒：和相邻章节合并，或把这一章删掉。

$ python3 scripts/voice_chapters.py build chap_demo/subs.srt examples/chapters_fix.txt -o chap_fix --first-zero --total 112
字幕 10 条，章节表 4 行，写入 4 个章节，提示 1 条；wrote chap_fix/chapters_youtube.txt, chapters.csv, report.md, ideas.txt

$ python3 scripts/voice_chapters.py verify chap_demo/subs.srt examples/chapters_fix.txt chap_fix --first-zero --total 112 --strict
列表 4 行，字幕里找到 4 个章节
verify ok：列表里的时间与字幕条的开始时间一致
章节规则检查通过（00:00 开头、至少 3 个、递增、每章至少 10 秒）

$ cat chap_fix/chapters_youtube.txt
00:00 断电放凉
00:40 拆下内锅
01:01 处理油垢
01:32 擦干装回
```

路径以你运行时的目录为准。示例字幕和章节表是虚构的。

## 和常见做法的区别

| 对比项 | 手动拖进度条记时间 | 让大模型直接写时间码 | 本技能 |
|---|---|---|---|
| 时间来源 | 人工看，容易差几秒 | 可能编出不存在的时间 | 取自字幕条的开始时间，`chapters.csv` 里能看到命中的原文 |
| 规则检查 | 上传后才发现不显示 | 不检查 | 00:00、至少三个、递增、每章 10 秒，上传前查 |
| 改一章 | 重新拖一遍 | 重新生成一遍 | 改章节表一行，重新 `build` |
| 是否改字幕 | 不涉及 | 可能改写 | 不改，只读 |

## 常见问题（FAQ）

**视频章节时间戳怎么写？**
每行一个时间加一个标题，第一个时间戳是 00:00，至少三个，时间递增，每章至少 10 秒。本技能的 `build` 帮你从字幕里取时间，并检查这几条。

**YouTube 章节怎么加？**
在 YouTube 工作室里打开视频，把 `chapters_youtube.txt` 的内容粘贴到说明栏并保存。时间戳要放在说明里，不是置顶评论。

**章节为什么不显示？**
先查格式：是不是 00:00 开头、至少三个、每章至少 10 秒。格式没问题还不显示，可能和频道资格等条件有关，以平台帮助页为准。

**怎么用字幕生成章节列表？**
准备 SRT 或 WebVTT 字幕和一张“标题 | 开头关键词”的章节表，运行 `build`。没有字幕可以先用 `transcribe` 识别。

**B站视频章节时间轴能用吗？**
`chapters_youtube.txt` 是“时间 标题”的纯文本，也可以拿去当别的平台简介或分段目录的底稿；各平台的章节规则和入口不同，请以平台说明为准，本技能只检查上面列出的规则。

**字幕里找不到我写的关键词怎么办？**
`ideas.txt` 会列出没找到的章节。换成这一章开头那句话里确实出现的词；识别字幕可能有错字，可以去 `chapters.csv` 的命中原文里对照。

**章节时间会比实际晚或早几秒吗？**
时间取字幕条的开始时间并去掉小数，识别出来的时间本身是估计值。上传后点几个章节听一下，不准就重新识别或调整关键词。

**这个技能要 Key 吗？**
`demo`、`build`、`verify` 不需要 Key、不联网；只有 `transcribe` 识别音视频时才需要。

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

- 只读字幕文字：不改字幕、不翻译、不看画面，也不替你判断哪里该分章。
- 字幕时间必须对应最终成片；成片重新剪辑后要重新取字幕再 `build`。
- 章节表必须按视频顺序写；关键词在上一章命中的字幕条之后才会被找。
- 写入 csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件当公式。
- 平台章节是否显示还取决于频道资格等条件；本技能只检查文中列出的格式规则。
- 示例数据是虚构的；文中提到的平台规则和第三方文章来自其公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- long-audio-transcribe：长录音按停顿分段识别，合并成一份字幕
- voice-script-timeline：配音前按字数和标点估算台词本时间轴
- subtitle-reflow：字幕断句、每行字数和语速检查
- subtitle-to-article：字幕转文字稿，去时间轴自动分段
- subtitle-drift-check：字幕对不上声音时检查整体偏移或逐渐漂移

**关键词**：视频章节时间戳生成、字幕转章节、YouTube章节怎么加、视频章节时间戳怎么写、章节不显示、字幕生成章节列表、youtube chapters generator
