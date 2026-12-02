---
name: "article-to-audio"
description: "文章转语音、公众号文章转音频、文章朗读音频制作技能：把 Markdown 或 TXT 文章（`#` 标题分节）用 Miragea 账号里你自己的角色配成音频；配音前先清理链接、图片、代码块、HTML 标签和表情，把数字、百分比、小数、年月日、时间、手机号、范围和常见单位改写成读法，再用你自己的读音表（词=读法）纠正人名、多音字和英文缩写；`preview` 先看实际要读的文字，`check` 估算时长，`build` 逐节输出 `01_标题.wav`，同时输出整篇 article.wav、article.srt 字幕、chapters.txt 章节时间点、spoken_text.txt 和 items.csv，`--only 2` 只重做第 2 节，`--ai-label` 结尾加一句 AI 合成说明。适用于公众号运营者、博客作者、新闻稿和通知播报、学习资料整理者。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Article to audio, pronunciation table, section subtitles."
version: "1.0.0"
display_name: "文章转语音｜公众号文章转音频·多音字读音纠正·分节字幕"
display_name_en: "Article to Audio · Pronunciation Fix · Sections and SRT"
description_zh: "文章转语音工具：把公众号文章、Markdown或TXT文稿转成配音音频，自动清理链接图片、把数字百分比日期改成读法，读音表纠正多音字，按小节输出音频、字幕和章节，本地无需显卡运行。"
description_en: "Article to audio maker: a Markdown or TXT article is cleaned of links and images, numbers, percentages and dates are written out as they are read, and your own pronunciation table fixes names and polyphonic words; one audio per section plus a full audio, subtitles, chapters and the exact text read aloud."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["文章转语音", "公众号文章转音频", "文章朗读", "多音字读音纠正", "数字读法", "新闻播报配音", "通知播报", "文章转音频分节字幕", "AI配音", "声音克隆", "article to audio", "article to speech", "pronunciation lexicon", "markdown to audio", "voice cloning"]
---

# 文章转语音

![文章转语音：读法校对与分节音频](assets/cover.png)

文章转语音是一个把整篇文章配成音频的 Agent 技能：给公众号运营者、博客作者和做通知播报、资料朗读的人用，先清理链接图片、把数字百分比日期改成读法，再用自己的读音表纠正多音字和人名，按小节输出音频、字幕和章节时间点，本地无需显卡。

## 一句话定义

文章转语音 = 一篇 Markdown 或 TXT 文章 → `article_audio.py build 文章.md --voice 角色名 --lexicon 读音表.txt` → 先清理链接图片、把数字百分比日期改成读法、套用读音表，再逐节配音，得到 `sections/01_标题.wav` 分节音频，另有 `article.wav` 整篇音频、`article.srt` 字幕、`chapters.txt` 章节时间点、`spoken_text.txt`（实际朗读的文字）和 `items.csv` 清单。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 公众号运营者 | 把已发布的文章做成音频版，放进文末或同步到音频平台 |
| 博客、专栏作者 | 长文转成通勤时能听的音频，章节时间点方便跳转 |
| 学校、社区、企业行政 | 把通知、公告、制度播报成音频，数字和时间不会读错 |
| 做资料整理的人 | 把学习笔记、报告摘要整理成可以听的版本 |
| 视频作者 | 用整篇文章生成旁白底稿和字幕，再进剪辑软件 |

本技能只朗读你提供的文本：你自己的原创、已获授权的文章或公开通知。它不抓取链接、不翻译、不改写、不总结。和同系列技能的分工：文字转语音是单段文本转换；AI有声书面向长篇小说的章节和角色；**文章转语音专做“带格式的文章”：清理格式、校对读法、分节输出**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `文章.md` 或 `文章.txt`：`#` 开头的行为小节标题，空行分段；链接、图片、代码块、表格会被清理或改成可读句子 | `sections/01_标题.wav` 等：每节一个音频，标题可朗读 |
| `--voice` 或 `--actor-id`：账号里的角色 | `article.wav`：整篇音频；`article.srt`：按句字幕；`chapters.txt`：每节的起始时间 |
| `--lexicon 读音表.txt`：每行 `词=读法` | `spoken_text.txt`：实际朗读的文字；`items.csv`：序号、标题、文件、时长 |
| `--intro` `--outro` `--ai-label`：开场白、结束语、AI 合成说明 | `cache/`：按句缓存，改一节只重配改过的句子 |

## 能力一览

| 项目 | 说明 |
|---|---|
| 格式清理 | 去掉图片、链接地址（保留链接文字）、代码块、HTML 标签、注释和表情；列表符号和引用符号去掉；表格每行改成用逗号连起来的一句话 |
| 数字读法 | 年份逐位读（2026年→二零二六年）；日期、整数、小数（12.5→十二点五）、百分比（30%→百分之三十）、时间（9:30→九点三十分）、手机号逐位读、范围（3~5→三到五）、常见单位（kg、km、cm、GB、℃ 等）；`--no-normalize` 可关闭 |
| 读音表 | `词=读法`，在改写数字之前套用，长词优先；用同音字或汉字写出想要的读法，如 `银行=银杭`，英文缩写和人名同理 |
| 预览 | `preview` 打印改写后的文字并统计改动处数；`check` 逐节统计段数、句数、字数和预估时长 |
| 分节 | `#` 标题分节，标题前的文字归入第 1 节；`--no-title` 不朗读标题；`--only 2` 只重做指定节 |
| 开场结尾 | `--intro` 放在第一节之前，`--outro` 放在最后一节之后，`--ai-label` 追加“本音频由人工智能合成。” |
| 语速与模型 | `--speed` 0.25–4；`--model expressive\|standard`；`--language` 为语言提示；停顿可用 `--sentence-gap`、`--para-gap`、`--section-gap` 调整 |
| 本地依赖 | Python 3.9+ 标准库，无需显卡；输出单声道 WAV |

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/article_audio.py selftest
python3 scripts/article_audio.py check examples/article.md --lexicon examples/lexicon.txt
python3 scripts/article_audio.py preview examples/article.md --lexicon examples/lexicon.txt
python3 scripts/article_audio.py build examples/article.md -o test --voice 我的声音 --lexicon examples/lexicon.txt --dry-run
```

正式生成需要 Miragea 的 API Key 和账号里你自己的角色（https://miragea.ai）：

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
python3 scripts/article_audio.py build 我的文章.md -o out --voice 我的声音 --lexicon 读音表.txt --ai-label
python3 scripts/article_audio.py build 我的文章.md -o out --voice 我的声音 --lexicon 读音表.txt --only 2
```

## 分步工作流

![文章转语音工作流](assets/workflow.png)

1. **整理文章**：存成 UTF-8 的 `.md` 或 `.txt`；用 `#` 或 `##` 标出小节标题，段落之间空一行。
2. **预览读法**：`preview 文章.md`，看数字、日期、百分比、单位被改成了什么，找出人名、地名和多音字。
3. **写读音表**：把容易读错的词写进 `读音表.txt`，一行 `词=读法`，再 `preview` 确认文字已变。
4. **试听一节**：先 `build --only 1` 生成第一节，听一遍音色、语速和读法；读错的词继续加进读音表。
5. **整篇生成**：`build 文章.md -o out --voice 角色名 --lexicon 读音表.txt`。
6. **交付**：整篇用 `article.wav`，分节用 `sections/`，字幕用 `article.srt`，章节跳转用 `chapters.txt`；按平台要求标注 AI 生成。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这篇公众号文章转成语音” | 先把正文存成 `.md`，`check` → `preview` → `build --voice 我的声音` |
| “‘银行’老是读错，怎么改” | 在读音表里加一行 `银行=银杭`，`preview` 确认后重新 `build` |
| “数字和日期别读错” | 默认已改成读法，用 `preview` 核对；不想改写就加 `--no-normalize` |
| “只重做第二节” | 改稿后 `build --only 2` |
| “开头加一句欢迎语，结尾说明是 AI 合成” | `--intro 欢迎收听。 --ai-label` |
| “要字幕和章节时间点” | 成品里的 `article.srt` 和 `chapters.txt` |

## dry-run 实际输出

```text
$ python3 scripts/article_audio.py selftest
2 节 → /tmp/tmpfc9zie4a/o/（sections/ 每节一个音频 / article.wav / article.srt / chapters.txt / spoken_text.txt / items.csv）全文约 0.3 分钟，读法改动 1 处  [dry-run：占位音频，未调用接口]
selftest ok

$ python3 scripts/article_audio.py check examples/article.md --lexicon examples/lexicon.txt
01  社区图书馆冬季开放通知（示例文章）  1 段  2 句  58 字  约 18 秒
02  借阅规则  2 段  4 句  75 字  约 20 秒
03  活动预告  1 段  2 句  74 字  约 18 秒
共 3 节，全文约 0.9 分钟（粗估，以 build 实际结果为准）
读法改动：时间 2 处、年份 1 处、整数 8 处、手机号 1 处、范围 1 处、百分比 1 处、读音表 2 处、单位 1 处、小数 1 处（用 preview 查看改后的文字）

$ python3 scripts/article_audio.py preview examples/article.md --lexicon examples/lexicon.txt
== 01 社区图书馆冬季开放通知（示例文章）
本馆自二零二六年十二月五日起执行冬季开放时间，周二至周日九点三十分开门，二十点三十分闭馆，周一闭馆维护。详情见官网公告。

== 02 借阅规则
每位读者最多同时借阅八册图书，借期三十天，可续借一次。逾期未还请联系前台，电话一三八零零一三八零零零。

办理读者证需带身份证。少儿图书借期为十四到二十一天

== 03 活动预告
十二月二十日下午举办读书分享会，限五十人，到场率去年达到百分之九十二点五。银杭从业者和教师可优先报名，现场提供二点五千克的暖冬书袋，馆内已开通无线网络。

改动统计：时间 2 处、年份 1 处、整数 8 处、手机号 1 处、范围 1 处、百分比 1 处、读音表 2 处、单位 1 处、小数 1 处

$ python3 scripts/article_audio.py build examples/article.md -o test --voice 我的声音 --lexicon examples/lexicon.txt --intro 欢迎收听本期通知。 --ai-label --dry-run
3 节 → test/（sections/ 每节一个音频 / article.wav / article.srt / chapters.txt / spoken_text.txt / items.csv）全文约 1.2 分钟，读法改动 18 处  [dry-run：占位音频，未调用接口]

$ cat test/chapters.txt
00:00 社区图书馆冬季开放通知（示例文章）
00:24 借阅规则
00:47 活动预告

$ cat test/items.csv
no,title,file,seconds
1,社区图书馆冬季开放通知（示例文章）,01_社区图书馆冬季开放通知（示例文章）.wav,22.3
2,借阅规则,02_借阅规则.wav,21.7
3,活动预告,03_活动预告.wav,23.2
```

## 示例文章与读音表（examples/）

```text
# 社区图书馆冬季开放通知（示例文章）

本馆自2026年12月5日起执行冬季开放时间，周二至周日9:30开门，20:30闭馆，周一闭馆维护。详情见[官网公告](https://example.com/notice)。

![馆内照片](hall.png)

## 借阅规则
每位读者最多同时借阅8册图书，借期30天，可续借1次。逾期未还请联系前台，电话13800138000。

- 办理读者证需带身份证
- 少儿图书借期为14~21天

## 活动预告
12月20日下午举办读书分享会，限50人，到场率去年达到92.5%。银行从业者和教师可优先报名，现场提供2.5kg的暖冬书袋，馆内已开通Wi-Fi。
```

读音表示例 `examples/lexicon.txt` 里只有两行：`银行=银杭`、`Wi-Fi=无线网络`。具体怎么写才读对，取决于所选角色，请以试听为准。

## 和常见做法的区别

| 对比项 | 网页里粘贴整篇转换 | 手动逐段录音 | 本技能 |
|---|---|---|---|
| 格式杂质 | 链接地址、图片说明可能被一起读出 | 靠人跳过 | 先清理再朗读 |
| 数字、日期、百分比 | 读法由引擎决定，改不了 | 靠录音者 | 先改写成读法，`preview` 可核对 |
| 多音字、人名 | 读错只能整段重来 | 重录 | 读音表一次写好，反复使用 |
| 长文分节 | 一个大文件 | 手动拆分 | 按标题分节，章节时间点和字幕自动生成 |
| 改一节 | 整篇重做 | 重录 | `--only` 只重做这一节，句子按缓存复用 |
| 声音 | 通用音色 | 录音者本人 | 账号里你自己的角色 |

## 常见问题（FAQ）

**公众号文章怎么转成语音或音频？**
把文章正文复制成 `.md` 或 `.txt`（本技能不抓取公众号链接），用 `#` 标出小节标题，然后运行 `build 文章.md --voice 角色名`；先加 `--dry-run` 离线试跑。

**AI配音多音字读错怎么纠正？**
在读音表里加一行 `词=读法`，例如 `银行=银杭`，用 `preview` 看改写后的文字，再 `build --only 1` 试听确认。读法是否生效取决于所选角色，需要以试听为准。

**数字、百分比、日期AI会读错吗？怎么处理？**
本技能在配音前先把它们改写成读法：2026年读成二零二六年，30%读成百分之三十，9:30读成九点三十分。`preview` 能看到改写结果；特殊读法（比如把 110 读成幺幺零）请用读音表覆盖。

**长文章可以一次转成语音吗？**
可以。文章按 `#` 标题分节，句子逐句生成并缓存；中途断网重跑同一条命令即可续做。单句字数上限以 `capabilities` 实时返回为准，超长句会在标点处自动切短。

**文章朗读能同时生成字幕和章节吗？**
可以。`article.srt` 是按句字幕，`chapters.txt` 是每一节的起始时间，`items.csv` 记录每节文件和时长。字幕时间按实际生成的音频长度累计。

**能直接输入文章链接吗？**
不能。本技能只处理你提供的本地文本文件，不抓取网页，也不改写或翻译内容。

**需要显卡吗？哪些 Agent 能用？**
不需要显卡，只跑 Python 标准库。Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等能运行 Python 的 Agent 都能用。

**需要在文末说明是 AI 合成吗？**
按《人工智能生成合成内容标识办法》和各平台规则，需要标注的场合请标注；`--ai-label` 可在音频结尾加一句“本音频由人工智能合成。”。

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

- 只朗读你提供的文本，不抓取链接、不翻译、不改写、不总结。
- 数字规则覆盖常见写法：年份、日期、时间、百分比、小数、整数、手机号、范围和少量单位；英文单词、字母缩写、罗马数字、分数、公式不做改写，需要时写进读音表。
- 读音表是文字替换，读法是否正确取决于所选角色，请试听确认；替换只作用在朗读文字上，字幕仍显示原文。
- 多人对话、角色分配请用 AI有声书、AI播客等技能。
- 时长按字数粗估，以 `build` 实际结果和 `items.csv` 为准。
- `--dry-run` 输出占位音频，只用于检查结构、停顿和文件名。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Article to audio**: a Markdown or TXT article (`#` headings = sections) → `article_audio.py build article.md --voice RoleName --lexicon lexicon.txt` → links, images and code are stripped, numbers, percentages, dates and times are written out as they are read, and your own `word=reading` table fixes names and polyphonic words before voicing.
- **Outputs**: `sections/01_title.wav` per section, `article.wav`, `article.srt`, `chapters.txt`, `spoken_text.txt` (the exact text read aloud) and `items.csv`; `preview` shows the text first, `--only 2` re-voices one section, `--ai-label` appends an AI-synthesis notice.
- Uses roles from your own account. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：文章转语音、公众号文章转音频、文章朗读、多音字读音纠正、数字读法、新闻播报配音、通知播报、AI配音、article to audio、article to speech、pronunciation lexicon
