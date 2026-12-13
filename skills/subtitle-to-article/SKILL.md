---
name: "subtitle-to-article"
description: "字幕转文字稿、SRT转文章、视频字幕整理成文章技能：给想把视频或录音的字幕变成能直接阅读、发公众号、做笔记的文字稿的人用，解决“SRT 里全是时间轴和一行行碎句，读不下去”“自动字幕里有 [音乐]、（笑）和重复句”“不知道怎么按停顿分段”的问题；`build` 读取 SRT，去掉音效标记和说话人破折号，合并与上一条完全相同的重复条，把字幕文字连成句子，停顿达到设定秒数（默认 2 秒）就另起一段，段落过长时在句末分段，写出 article.md（每段带开始时间，可用 --no-time 去掉）、article.txt（纯文字分段）、paragraphs.csv（每段起止时间、条数、字数）和 build_report.txt（去掉了什么），写出后核对成稿文字与清理后的字幕文字一致。不纠错、不改写、不摘要、不翻译，也不补字幕里没有的标点；`transcribe` 调用官方客户端 recognize 得到 SRT，需要 Key，`--dry-run` 不需要。本地需要 Python 3.9+ 标准库，无需显卡，其余命令不需要 Key、不联网。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Subtitle to article: SRT to readable transcript with paragraphs."
version: "1.0.0"
display_name: "字幕转文字稿｜SRT转文章·去时间轴·自动分段·视频字幕整理"
display_name_en: "Subtitle to Article · SRT to Readable Transcript"
description_zh: "字幕转文字稿：把视频或录音的SRT字幕整理成可读文章，去掉时间轴、音效标记和重复句，按停顿自动分段并标开始时间，导出MD和TXT，适合发公众号做笔记，不改字不改写，本地运行无需显卡。"
description_en: "Subtitle to article: turn a video or audio SRT into a readable transcript with paragraphs and start times. It removes timecodes, sound-effect marks and repeated cues, splits paragraphs at pauses and exports MD and TXT. No rewriting. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕转文字稿", "SRT转文章", "视频字幕整理成文章", "字幕去时间轴", "字幕自动分段", "自动字幕去重", "视频转文字稿", "subtitle to article", "srt to transcript", "srt to text with paragraphs", "remove timestamps from srt", "auto captions to blog post"]
---

# 字幕转文字稿

![字幕转文字稿：去时间轴和重复句，按停顿分段](assets/cover.png)

字幕转文字稿是把视频或录音的 SRT 字幕整理成可读文章的技能：给想把字幕发公众号、做笔记或交给 Agent 改写的人用，解决字幕全是时间轴和碎句、含音效标记和重复句的问题，去掉这些噪声后按停顿自动分段并标开始时间，导出 MD 和 TXT，不改字不改写，本地完成。

## 一句话定义

字幕转文字稿 = 一份 SRT 字幕 → `subtitle_article.py build` 去掉时间轴、音效标记和重复条，把碎句连起来并按停顿分段 → `article.md`（每段带开始时间）和 `article.txt`；只整理，不改字、不改写。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 想把视频发成文章的人 | 视频字幕要变成公众号、博客的初稿，读起来不能是一行行碎句 |
| 做笔记、做课程整理的人 | 课程、讲座的识别字幕整理成可检索的文字稿，段前带时间方便回听 |
| 处理自动字幕的人 | 自动字幕里有 [音乐]、（笑）这类标记，还有滚动出现的重复句 |
| 要交给 Agent 改写、摘要的人 | 先得到干净的整段文字，再让 Agent 做摘要或改写，输入更省 |
| 访谈、播客整理者 | 长录音的识别字幕先分好段，再人工校对 |

和同类技能的分工：字幕格式转换 subtitle-format-convert 把 SRT 变成 ASS、VTT、LRC、TXT 等格式；字幕转配音稿 dub-script-from-srt 整理成适合朗读配音的整句稿；字幕说话人标注 subtitle-speaker-label 标“谁在说”；**字幕转文字稿管“给人读的文章”**，按停顿分段并保留每段开始时间。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 SRT 和 `build` | `article.md`：每段前带开始时间的文字稿（`--no-time` 可去掉） |
| 同样的输入 | `article.txt`：只有段落文字，空行分段 |
| 同样的输入 | `paragraphs.csv`：每段的起止时间、字幕条数、字数 |
| 同样的输入 | `build_report.txt`：去掉了哪些音效条、合并了哪些重复条，以及核对结果 |
| 音视频文件和 `transcribe` | `transcript.srt`：识别接口得到的字幕（需要 Key） |

## 整理规则

- **去掉标记**：方括号、圆括号、全角括号、书名号括号里 20 个字以内的内容，以及 ♪ ♫，都当作音效或标记去掉；整条字幕只剩标记时，这一条被丢弃并记入报告。括号里如果是你要保留的正文，请先改掉括号，或用较短的字幕自行检查报告。
- **去重**：一条字幕的文字与上一条完全相同，就合并成一条，结束时间取较晚的；只在完全相同时才合并，意思相近或部分重复的不会动。
- **说话人破折号**：行首的“- ”去掉，说话人标注请用 subtitle-speaker-label 单独做。
- **连接文字**：中文之间不加空格，英文单词之间加一个空格。
- **分段**：相邻两条字幕之间的停顿达到 `--gap` 秒（默认 2.0）且当前段已有至少 `--min-chars` 字（默认 60）就另起一段；一段达到 `--max-chars` 字（默认 220）后，在下一个句末标点处另起一段。
- **回读核对**：把成稿所有段落的文字连起来，与清理后的字幕文字比较（忽略空白），不一致就停止。
- **不做的事**：不纠错、不改写、不摘要、不翻译，也不补字幕里没有的标点；字幕里没有句末标点时，成稿里也不会有。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_article.py selftest
python3 scripts/subtitle_article.py demo -o article_demo
python3 scripts/subtitle_article.py build article_demo/demo_talk.srt -o article_out
```

换成自己的文件：把示例 SRT 换成你的。需要先从录音得到 SRT 时，用账号里的识别接口（需要 Key）：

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
python3 scripts/subtitle_article.py transcribe 讲座.mp4 -o article_in --dry-run
```

去掉 `--dry-run` 才会真正调用识别并写出 `article_in/transcript.srt`。

## 分步工作流

![字幕转文字稿工作流](assets/workflow.png)

1. **得到字幕**：已有 SRT 就直接用；只有录音时，用 `transcribe` 得到识别字幕。
2. **build**：去标记、去重复、连句子、按停顿分段，生成 `article.md`。
3. **看报告**：打开 `build_report.txt`，确认被去掉的条目确实是噪声。
4. **调整分段**：段落太碎就加大 `--gap`，太长就减小 `--max-chars`，重新 `build`。
5. **人工校对**：识别错字、专有名词需要自己改；改动前后都保留原始 SRT。

命令清单见 `examples/notes.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这个字幕整理成文章” | `build`，交付 `article.md` |
| “不要时间标记” | `build --no-time` |
| “段落太碎了，合并一下” | 加大 `--gap` 重新 `build` |
| “去掉 [音乐] 和（笑）这些” | `build` 默认就会去掉，并在报告里列出 |
| “再帮我写个摘要” | 先 `build`，再由 Agent 基于 `article.txt` 另行摘要（脚本本身不摘要） |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_article.py selftest
selftest ok

$ python3 scripts/subtitle_article.py demo -o article_demo
wrote article_demo/demo_talk.srt（12 条，含音效标记、重复条和 4 秒以上的停顿，仅作演示）

$ python3 scripts/subtitle_article.py build article_demo/demo_talk.srt -o article_out
字幕 12 条 → 清理后 10 条 → 2 段（间隔 2.0 秒分段，每段最少 60 字、满 220 字后在句末分段）
第 1 条（00:00:00）只有音效或标记，已去掉：[音乐]
第 3 条（00:00:06）与上一条完全相同，已合并：大家好，欢迎来到这期分享。
核对：成稿文字与清理后字幕文字一致（忽略空白）
wrote article_out/article.md, article.txt, paragraphs.csv, build_report.txt

$ cat article_out/article.md
**[00:03]** 大家好，欢迎来到这期分享。今天聊一聊怎么把视频字幕整理成文章，这样发公众号或者做笔记都方便。第一步，先把字幕里的音效标记去掉，再把重复出现的句子合并掉，最后按停顿的长短把内容分成段落。

**[00:34]** 说完了流程，我们来看一个具体的例子，拿一段十分钟的访谈字幕来试试。整理完以后每一段前面都带着开始时间。想回听哪一段，直接按时间找就行。

$ cat article_out/paragraphs.csv
﻿段,开始,结束,字幕条数,字数
1,00:03,00:29,6,92
2,00:34,00:52,4,67

$ python3 scripts/subtitle_article.py build article_demo/demo_talk.srt -o article_out2 --no-time --gap 3
字幕 12 条 → 清理后 10 条 → 2 段（间隔 3.0 秒分段，每段最少 60 字、满 220 字后在句末分段）
第 1 条（00:00:00）只有音效或标记，已去掉：[音乐]
第 3 条（00:00:06）与上一条完全相同，已合并：大家好，欢迎来到这期分享。
核对：成稿文字与清理后字幕文字一致（忽略空白）
wrote article_out2/article.md, article.txt, paragraphs.csv, build_report.txt

$ cat article_out2/article.txt
大家好，欢迎来到这期分享。今天聊一聊怎么把视频字幕整理成文章，这样发公众号或者做笔记都方便。第一步，先把字幕里的音效标记去掉，再把重复出现的句子合并掉，最后按停顿的长短把内容分成段落。

说完了流程，我们来看一个具体的例子，拿一段十分钟的访谈字幕来试试。整理完以后每一段前面都带着开始时间。想回听哪一段，直接按时间找就行。
```

示例字幕是脚本生成的，只用来演示流程：第 1 条只有 [音乐]，第 3 条与第 2 条重复，括号里的“（笑）”被去掉，第 29 秒到第 34 秒的停顿让文章分成两段。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 复制字幕里的文字手动整理 | 让大模型直接改写字幕 | 本技能 |
|---|---|---|---|
| 时间轴、序号 | 要手动删 | 一般能去掉 | 自动去掉 |
| 音效标记、重复条 | 容易漏 | 可能顺手改了意思 | 按固定规则去掉并写进报告 |
| 分段依据 | 凭感觉 | 凭语义，不稳定 | 按停顿秒数和字数，可复现 |
| 文字有没有被改动 | 可能手误 | 可能被改写 | 逐条核对，不改字 |
| 每段开始时间 | 没有 | 通常没有 | 默认带开始时间，方便回听 |

## 常见问题（FAQ）

**SRT 字幕怎么转成文章？**
运行 `subtitle_article.py build 你的字幕.srt -o 输出目录`，会得到去掉时间轴、按停顿分好段的 `article.md` 和 `article.txt`。

**怎么去掉 SRT 里的时间轴和序号？**
`build` 只读取字幕文字，输出里不含序号和时间轴；每段前只保留一个开始时间，不需要时加 `--no-time`。

**自动字幕里的 [音乐]、（笑） 和重复句怎么处理？**
括号里 20 个字以内的标记会被去掉，与上一条完全相同的字幕条会合并，被处理的条目都写进 `build_report.txt`。

**段落分得太碎或太长怎么办？**
太碎就加大 `--gap`（停顿多少秒才分段）或 `--min-chars`，太长就减小 `--max-chars`，调整后重新运行即可，原始字幕不会被改动。

**能顺便纠正错别字、加标点吗？**
不能。脚本不纠错、不改写，也不补标点，成稿里的文字就是字幕里的文字；校对请在成稿上人工做，或另用转写校对类技能。

**没有字幕，只有视频或录音怎么办？**
先用 `transcribe` 调用识别接口得到 SRT（需要 Key），再 `build`。

**需要 Key、显卡或 ffmpeg 吗？**
整理字幕本身不需要 Key，不联网，不需要显卡，也不需要 ffmpeg，只用 Python 3.9+ 标准库；只有 `transcribe` 那一步需要 Key。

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

- 分段依据是字幕之间的停顿和字数，不理解内容；分段位置不一定符合你的章节划分，需要自己微调参数或手工修改。
- 字幕本身没有标点或有错字时，成稿也会照旧；请人工校对后再发布。
- 括号里 20 个字以内的内容都会被当作标记去掉，如果正文里有这样的括号，请对照 `build_report.txt` 检查。
- 读取 UTF-8 或 GB18030 编码的 SRT；其他格式请先转成 SRT。
- 处理他人的访谈或课程内容时，请确认已获得授权；AI 识别或生成的内容请按平台要求做好标识。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Subtitle to article**: `subtitle_article.py build` reads an SRT, removes sound-effect marks, speaker dashes and cues that repeat the previous one, joins the text and starts a new paragraph at each pause (default 2 seconds), then writes article.md with start times, article.txt, paragraphs.csv and a report. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It never corrects, rewrites, summarises or translates: the article text is compared with the cleaned cue text after writing.

**关键词**：字幕转文字稿、SRT转文章、视频字幕整理成文章、字幕去时间轴、字幕自动分段、自动字幕去重、subtitle to article、srt to transcript、remove timestamps from srt
