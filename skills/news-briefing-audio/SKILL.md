---
name: "news-briefing-audio"
description: "新闻播报、语音简报、资讯早报音频技能：给社区号、公司内刊、行业资讯和自媒体用，把每天写好的资讯文字稿（一个栏目名、一个日期、若干条“标题加正文”）配成一份语音简报；`check` 先查稿子里不适合念出来的地方——过长的句子、五位以上的数字、英文单词、网址、括号、重复标题、条数太多；`build` 用 Miragea 账号里你自己的角色，自动加开场（栏目名、日期、条数）和结束语，逐条播报，日期、钟点、百分数先转成口语读法再配音，`--lexicon` 读音表修正声音读错的名字，`--numbered` 报“第几条”，`--split` 每条另存一个文件，并输出 briefing.wav、chapters.txt 章节时间轴、briefing.srt 字幕和 transcript.txt。不改写、不摘要、不抓取新闻，稿子由你或 Agent 写。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。News briefing audio, audio digest, daily news voiceover, chapters and subtitles."
version: "1.0.0"
display_name: "新闻播报｜语音简报·资讯早报音频·读音表"
display_name_en: "News Briefing Audio · Audio Digest · Pronunciation List"
description_zh: "新闻播报语音简报：把每天的资讯文字稿一键配成语音简报，自动加开场和结束语，日期、时间、百分数转成口语读法，用账号里你自己的角色逐条配音，输出章节时间轴和字幕，本地无需显卡可离线试跑。"
description_en: "Turn a daily text digest into a spoken news briefing: intro and outro, items voiced one by one with your own account role, dates, clock times and percentages read the spoken way, a pronunciation list for misread names, chapters and subtitles."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["新闻播报", "语音简报", "资讯早报", "新闻播报配音", "资讯播报音频", "文字转新闻播报", "AI新闻播报", "每日语音简报", "播报稿", "读音表", "章节时间轴", "AI配音", "声音克隆", "news briefing audio", "audio digest", "daily news voiceover", "text to news broadcast", "voice cloning"]
---

# 新闻播报

![新闻播报：资讯文字稿一键配成语音简报](assets/cover.png)

新闻播报是把一份资讯文字稿变成语音简报的 Agent 技能：给社区号、公司内刊、行业资讯和自媒体用，先检查稿子哪里不适合念，再自动加开场和结束语、逐条配音，输出章节时间轴和字幕，本地无需显卡。

## 一句话定义

新闻播报 = 一份资讯文字稿（`# 栏目名`、`@日期`、若干条 `## 标题` 加正文）→ `news_brief.py check` 查哪里不适合念 → `news_brief.py build 简报.txt --voice 角色名` 用你账号里的角色加开场、逐条播报、加结束语 → `briefing.wav`（整期）、`chapters.txt`（章节时间轴）、`briefing.srt`（字幕）、`transcript.txt`（文字稿）。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 社区、园区、学校的公众号运营 | 每天的通知和天气整理成两三分钟的语音简报，方便不爱看字的人听 |
| 公司内刊和行政 | 周报、公告、制度更新做成“每周一听” |
| 行业资讯和自媒体 | 把当天几条要闻配成早报音频，发到音频平台或视频号 |
| 做播客或有声日报的人 | 固定栏目名、固定开场，每期只换稿子 |
| 给长辈、通勤和不方便看屏幕的人做内容 | 用耳朵接收的资讯，章节时间轴方便跳到某一条 |

本技能只负责“稿子 → 语音简报”这一步：不抓取新闻，不改写，不做摘要，稿子由你或你的 Agent 写，内容是否准确、是否可以转载由你负责。和同系列技能的分工：文章转语音处理一篇长文章；年会主持串词处理多人主持环节；**新闻播报处理“一期多条”的短资讯，并给出开场、条目章节和字幕**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `简报.txt`：第一行 `# 栏目名`；可选一行 `@日期 2026年12月3日 星期四`；每条以 `## 标题` 开头，下面是正文；`[停顿 1.5]` 单独一行加停顿；`//` 开头为注释 | `check`：逐条列出字数和估算时长，并给出提醒，只打印，不改文件 |
| 同一份稿子 + `--voice 角色名` 或 `--actor-id` | `build`：`briefing.wav`、`chapters.txt`、`briefing.srt`、`transcript.txt`、`lexicon_used.txt` |
| `--lexicon 读音表.txt`（每行 原词=读法） | 配音前把原词换成读法；字幕和文字稿保留你写的原文 |
| `--numbered`、`--split`、`--only`、`--intro`、`--outro` | 报“第几条”；每条另存 `items/NN.wav`；只重做指定条目；自定义开场白和结束语（可用 `{name}` `{date}` `{n}`） |

## 检查规则（固定、可查）

| 规则 | 提示什么 |
|---|---|
| 长句 | 单句超过 `--max-chars`（默认 25 字）：听的人容易跟丢，建议拆成短句 |
| 五位以上数字 | 建议改成“几万”“几亿”这样的说法 |
| 英文单词 | 先试听读音，读错就写进读音表 |
| 网址 | 念出来没人记得住，改成“详见文字版” |
| 括号 | 括号里的内容会被一并读出来，最好改成正文或删掉 |
| 重复标题、没有正文 | 标出是第几条 |
| 条数 | 超过 `--max-items`（默认 15 条）：一期太长，建议拆分 |
| 没有栏目名或日期 | 开场白会省略对应部分 |

这些都是简单的字面规则，不是语言模型判断；25 字、15 条是本技能自定的提醒线，不是行业标准，可用参数调整。

## 日期、钟点、百分数怎么读（build 固定规则）

| 稿子里写 | 配音前读成 |
|---|---|
| `2026年` | 二零二六年（年份按位读） |
| `12月3日`、`5号` | 十二月三日、五号 |
| `8:30`、`16:00` | 八点三十分、十六点 |
| `12.5%` | 百分之十二点五 |
| 其他数字、英文 | 原样交给声音读；读错的名字用读音表处理 |

`transcript.txt` 和 `briefing.srt` 保留你写的原文，不写转换后的读法。

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/news_brief.py selftest
python3 scripts/news_brief.py check examples/brief_sample.txt --lexicon examples/lexicon.txt
python3 scripts/news_brief.py build examples/brief_sample.txt -o test/out --lexicon examples/lexicon.txt --numbered --split --dry-run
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
python3 scripts/news_brief.py build 我的简报.txt -o out --voice 我的声音 --lexicon 读音表.txt --numbered
python3 scripts/news_brief.py build 我的简报.txt -o out --voice 我的声音 --lexicon 读音表.txt --only 2,3
```

## 分步工作流

![新闻播报工作流](assets/workflow.png)

1. **写简报**：第一行 `# 栏目名`，加一行 `@日期`，每条 `## 标题` 加两三句正文；一句话只放一个信息点。
2. **检查**：`check` 看提醒，改长句、大数字、网址和括号。
3. **读音表**：先用 `--dry-run` 看文字稿，再正式试听第一期，把读错的名字写进读音表（原词=读法，写成同音字或更常见的说法）。
4. **配音**：`build --voice 角色名 --numbered`；想要每条单独发布就加 `--split`。
5. **改稿重做**：只改了某几条，用 `--only 2,3`；已生成的句子按内容缓存，重跑不重复生成。
6. **交付**：`briefing.wav` 发布，`chapters.txt` 贴进简介做章节，`briefing.srt` 做视频字幕；成品按平台要求标注 AI 生成内容。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把今天这几条资讯做成语音简报” | 整理成简报格式，`check`，再 `build` |
| “这期稿子有没有不好念的地方” | 只跑 `check`，解释每条提醒 |
| “某某地名读错了” | 写进读音表，`build --only` 重做所在条目 |
| “每条单独发一个文件” | `build --split` |
| “先别调用接口” | 加 `--dry-run`，只看章节和文字稿 |

## dry-run 实际输出

```text
$ python3 scripts/news_brief.py selftest
2 条 → /tmp/tmpksf85h98/o/briefing.wav（20.5 秒）+ chapters.txt + briefing.srt + transcript.txt  [dry-run：占位音频，未调用接口]
selftest ok

$ python3 scripts/news_brief.py check examples/brief_sample.txt --lexicon examples/lexicon.txt
 1  今天最低气温降到3度        45 字  约  13 秒
 2  社区图书角周六开放         56 字  约  15 秒
 3  垃圾分类新增一个投放点       57 字  约  16 秒
共 3 条，全程约 0.7 分钟（按平均语速粗估，实际以 build 结果为准）
简报检查：无提醒

$ python3 scripts/news_brief.py check examples/brief_long.txt
 1  中文标题 ABC          83 字  约  18 秒
 2  中文标题 ABC           0 字  约   2 秒
共 2 条，全程约 0.3 分钟（按平均语速粗估，实际以 build 结果为准）
提醒：第 1 条有一句 82 字，超过 25 字，听的人容易跟丢：这是一条故意写得很长很长……
提醒：第 1 条出现英文“ABC”：先试听读音，读错就写进读音表
提醒：第 1 条有五位以上的数字：改成“几万”“几亿”这样的说法，听的人才记得住
提醒：第 1 条含网址：网址念出来没人记得住，改成“详见文字版”
提醒：第 2 条《中文标题 ABC》没有正文
提醒：第 2 条出现英文“ABC”：先试听读音，读错就写进读音表
提醒：第 2 条与第 1 条标题重复
提醒：没有日期（写一行 @日期 2026年12月3日），开场白会省略日期
简报检查：8 条提醒（只是建议，不影响 build）

$ python3 scripts/news_brief.py build examples/brief_sample.txt -o test/out --lexicon examples/lexicon.txt --numbered --split --dry-run
3 条 → test/out/briefing.wav（60.8 秒）+ chapters.txt + briefing.srt + transcript.txt  [dry-run：占位音频，未调用接口]

$ cat test/out/chapters.txt
00:00 开场
00:06 1. 今天最低气温降到3度
00:21 2. 社区图书角周六开放
00:38 3. 垃圾分类新增一个投放点

$ cat test/out/transcript.txt
== 开场
早安社区播报，2026年12月3日 星期四。今天共3条。

== 1 今天最低气温降到3度
【今天最低气温降到3度】
今天白天晴到多云，最高气温12度。
夜间起风，最低气温3度，比昨天低5度。
出门请加一件外套。

== 2 社区图书角周六开放
【社区图书角周六开放】
图书角本周六上午9:00开放，到下午4:30结束。
借阅需要带身份证。
活动由桥头圩社区服务中心组织，详情见公告栏。

== 3 垃圾分类新增一个投放点
【垃圾分类新增一个投放点】
东门新增一个投放点，12月5日起启用。
投放时间是每天早上6:30到晚上8:00。
有问题可以问现场志愿者，每天两人。

== 结束语
以上就是今天的早安社区播报，感谢收听。

$ cat test/out/lexicon_used.txt
圩=围
```

## 示例稿（examples/）

`examples/brief_sample.txt`，内容虚构，只演示格式：

```text
// 示例：本地资讯早报（内容虚构，仅演示格式）
# 早安社区播报
@日期 2026年12月3日 星期四

## 今天最低气温降到3度
今天白天晴到多云，最高气温12度。
夜间起风，最低气温3度，比昨天低5度。
出门请加一件外套。

## 社区图书角周六开放
图书角本周六上午9:00开放，到下午4:30结束。
借阅需要带身份证。
活动由桥头圩社区服务中心组织，详情见公告栏。

## 垃圾分类新增一个投放点
东门新增一个投放点，12月5日起启用。
投放时间是每天早上6:30到晚上8:00。
有问题可以问现场志愿者，每天两人。
```

`examples/lexicon.txt` 是读音表示例，`examples/brief_long.txt` 是故意写得不好念的反例，用来演示 `check` 的提醒。

## 和常见做法的区别

| 对比项 | 通用文字转语音 | 手动录音剪辑 | 本技能 |
|---|---|---|---|
| 一期多条 | 自己逐条粘贴 | 逐条录 | 一份稿子一次配完，条与条自动留白 |
| 开场和结束语 | 自己加 | 每期重录 | 栏目名、日期、条数自动生成开场 |
| 日期钟点读法 | 看引擎 | 自己念 | 固定转成口语读法，字幕保留原文 |
| 读错的名字 | 反复试 | 重录 | 读音表一处修改，处处生效 |
| 章节和字幕 | 另做 | 另做 | 同时输出 chapters.txt 和 briefing.srt |

## 常见问题（FAQ）

**新闻播报怎么做成语音？**
把资讯整理成简报格式（栏目名、日期、每条标题加正文），先 `check`，再 `build --voice 角色名`，得到整期 `briefing.wav`、章节时间轴和字幕。

**资讯早报语音怎么自动生成？**
本技能负责稿子到音频这一步。每天自动执行需要你的 Agent 或定时工具来调用命令，脚本本身不联网抓新闻、不定时运行。

**新闻播报稿怎么写才好听？**
一句话只放一个信息点，数字写成口语说法，少用括号和网址。`check` 会按固定规则提醒；25 字的句长线是自定的提醒线，不是标准。

**语音简报怎么加章节？**
`build` 自动写 `chapters.txt`（分:秒 加条目标题），可贴进音频平台的简介；每条的字幕在 `briefing.srt`。

**AI播报把地名读错了怎么办？**
把原词写进读音表，例如 `圩=围`，用 `--lexicon` 重新生成所在条目；用过的词会记在 `lexicon_used.txt`。

**一期放多少条合适？**
没有固定标准。`check` 默认超过 15 条提醒一次，可用 `--max-items` 调整；你可以按听众的耐心拆成两期。

**能直接粘贴新闻链接吗？**
不能。本技能不抓取链接，只处理你给出的文字稿；转载他人稿件需要取得授权。

**会改我的稿子吗？**
不会。`check` 只打印，`build` 只读稿子，读音表只在配音前替换，文字稿保留原文。

**需要显卡吗？哪些 Agent 能用？**
不需要显卡，只跑 Python 标准库。Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等能运行 Python 的 Agent 都能用。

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

- 不抓取新闻、不改写、不做摘要，不核实事实；内容准确性和转载授权由你负责。
- 检查和读法转换是固定的字面规则，会有漏报和误报；成品务必先听一遍，尤其是人名、地名和数字。
- 只做数字、日期、钟点和百分数的口语转换，不处理英文缩写的读法，请用读音表。
- `--dry-run` 输出占位音频，只用于检查章节、字幕和文字稿的结构。
- 单次请求的字数上限以 `capabilities` 为准，过长的句子会在标点处自动切开。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **News briefing audio**: `news_brief.py check brief.txt` flags what reads badly aloud (long sentences, five-digit numbers, Latin words, URLs, brackets, duplicate titles, too many items); `build brief.txt --voice RoleName` voices an intro, each item and an outro with your own account role.
- Dates, clock times and percentages are turned into spoken Chinese before voicing; `--lexicon` fixes misread names with `word=reading` lines. It writes `briefing.wav`, `chapters.txt`, `briefing.srt`, `transcript.txt` and, with `--split`, one file per item.
- It does not fetch news, rewrite or summarise; you write the digest. Rules are simple literal checks. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：新闻播报、语音简报、资讯早报、新闻播报配音、资讯播报音频、播报稿、读音表、章节时间轴、AI配音、声音克隆、news briefing audio、audio digest、daily news voiceover
