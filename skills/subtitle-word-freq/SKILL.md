---
name: "subtitle-word-freq"
description: "字幕高频词统计、视频字幕词频统计、口头禅统计的文字技能：给做口播、课程、访谈和短视频的人用，解决“整段字幕里哪些词说得最多、自己口头禅说了几次”看不出来的问题；`count` 统计 2 到 4 个字的高频词和短语、英文单词，以及然后、就是说、其实、那个、对吧等口头语每分钟次数，写出 `words.csv`、`habits.csv` 和 `report.md`；`verify` 核对输出与重新计算一致、原字幕没被改。没有用分词器，短语是候选，需人工确认，口头语只数词表里有的；本地只用 Python 3.9+ 标准库，无需显卡，不联网。Count subtitle word frequency."
version: "1.0.0"
display_name: "字幕高频词统计｜词频表和口头语每分钟次数"
display_name_en: "Subtitle Word Frequency"
description_zh: "字幕高频词统计：统计SRT字幕里出现最多的词语和短语，同时数出然后、就是说、其实、对吧等口头语每分钟出现几次，输出词频表、口头语表和报告，不改原字幕，方便写标题、做标签和改口播。"
description_en: "Subtitle word frequency counter for SRT: count the words and phrases a video repeats most, first time each appears, and spoken-habit words per minute (Chinese fillers like 然后, 就是说, 其实), writing words.csv, habits.csv and a report. Rule based with no word segmenter, so results are candidates to review. Read-only: the original subtitle file is never modified. Runs offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕高频词统计", "视频字幕词频统计", "口头禅统计", "字幕提取关键词", "口播口头语每分钟几次", "字幕词频分析", "视频高频词怎么统计", "subtitle word frequency", "SRT word count", "filler word counter for subtitles"]
---

# 字幕高频词统计

![字幕高频词统计：词频表和口头语每分钟次数](assets/cover.png)

字幕高频词统计是给做口播、课程、访谈和短视频的人用的文字技能：解决整段字幕里哪些词说得最多、自己的口头禅一分钟说几次看不出来的问题，读入一份 SRT 或 WebVTT 字幕，统计 2 到 4 个字的高频词和短语、英文单词、最早出现的时间，再数出然后、就是说、其实、那个、对吧等口头语的次数和每分钟次数，输出词频表和口头语表，原字幕不改，没有用分词器，短语是候选，最终以人工确认为准。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。统计本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

字幕高频词统计 = 一份 SRT 或 WebVTT 字幕 + `subtitle_wordfreq.py count` → `words.csv`（高频词和短语，含次数、条数、最早时间）、`habits.csv`（口头语次数和每分钟次数）和 `report.md`；`verify` 核对输出与重新计算一致、原字幕没被改。脚本不联网，不改原字幕。没有用分词器，短语是候选，会有不成词的片段，最终以人工确认为准。

## 视频字幕词频统计能用来做什么

做口播和课程的人常有两个问题：这期视频到底在反复讲什么，适合当标题和标签；自己是不是“然后”“就是说”说得太多。靠听很难数清，把字幕拿来统计一遍就有数了。常见用法：从高频词挑标题和话题标签；对比几期视频的口头语每分钟次数，看有没有改善；整理访谈稿时看哪个概念被反复提到。本技能只数字幕里实际出现的词，不做情感判断，也不联网查任何热度。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做口播短视频的人 | 找出口头禅，下一期录制前有意识地减少 |
| 做课程和讲座的人 | 看哪个概念被反复讲，补充到课程大纲 |
| 做访谈和播客的人 | 从字幕里提取高频词做章节标题和话题标签 |
| 做字幕外包的人 | 交付前给客户一份词频表，方便统一术语 |

和同类技能的分工：subtitle-filler-clean 会清理字幕里的口头语；subtitle-keyword-clips 按你给的关键词找片段；subtitle-name-consistency 找同一名称的不同写法；subtitle-key-lines 挑出重点字幕。**字幕高频词统计解决的是数一数：哪些词最多、口头语每分钟几次，只统计，不改字幕。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕文件 | `words.csv`：高频词和短语、次数、出现在几条字幕、最早时间 |
| 命令：`count`、`verify`、`demo`、`transcribe` | `habits.csv`：口头语、次数、条数、每分钟次数 |
| `--min-count N`：至少出现几次，默认 3；`--top N`：取前几个，默认 30 | `report.md`：汇总和输入文件指纹 |

统计规则：中文按 2 到 4 个字连续出现统计，首尾是“的、了、是、在、我、你”等常用字的片段不计；如果较长的片段和较短片段次数一样，只保留较长的；英文单词转小写后统计，去掉 the、and 等常见词。口头语词表有 14 个：然后、就是说、就是、其实、那个、对吧、所以说、我觉得、怎么说呢、反正、对不对、嗯、呃、啊，每分钟次数按字幕首条开始到末条结束的时长计算。已知限制：没有分词器，短语可能是不成词的片段；只出现 1 到 2 次的词统计不到；词表外的口头语不会统计。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_wordfreq.py selftest
python3 scripts/subtitle_wordfreq.py demo -o wf_demo
python3 scripts/subtitle_wordfreq.py count wf_demo/talk.srt -o wf_out --min-count 3 --top 30
cat wf_out/words.csv
cat wf_out/habits.csv
python3 scripts/subtitle_wordfreq.py verify wf_demo/talk.srt -o wf_out --min-count 3 --top 30
```

示例字幕是虚构的。正式使用换成你自己的文件：

```bash
python3 scripts/subtitle_wordfreq.py count 我的字幕.srt -o wf_out --min-count 3 --top 30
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

字幕如果是用官方客户端从音频识别出来的，识别完成后再统计：

```bash
python3 scripts/miragea_audio.py recognize --file 我的录音.wav --subtitle-format srt --wait --output 识别结果.srt
python3 scripts/subtitle_wordfreq.py count 识别结果.srt -o wf_out --min-count 3 --top 30
```

## 分步工作流

![字幕高频词统计工作流](assets/workflow.png)

1. **准备**：拿到 SRT 或 WebVTT（UTF-8）；没有字幕就先用 `transcribe` 或官方客户端识别。
2. **count 统计**：先用默认的 `--min-count 3`；字幕很长就调大，很短就调小。
3. **看 words.csv**：按次数从高到低看，挑出真正的主题词；不成词的片段直接忽略。
4. **看 habits.csv**：对比口头语每分钟次数，下一期录制前有意识地减少最多的一两个。
5. **需要清理时**：口头语要从字幕里去掉，用 subtitle-filler-clean；本技能只统计。
6. **verify 核对**：确认输出与重新计算一致、原字幕没被改，再留档。

## 场景示例

**场景一：字幕教程口播。** 示例 12 条字幕里，“字幕”出现 9 次排第一，“时间”“然后”各 3 次；口头语里“然后”3 次，每分钟 5.0 次，“其实”“对吧”“就是说”各 2 次。看到“然后”最多，下一期就可以把连接词换成停顿。

**场景二：连续几期访谈。** 每期各跑一次 `count`，把 `habits.csv` 的每分钟次数放在一起比较，看口头语有没有下降；同时把各期 `words.csv` 的前几名列成一张表，统一术语写法。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “统计这份字幕里说得最多的词” | 运行 `count`，汇报前十个词和次数 |
| “我的口头禅是什么，每分钟几次” | 读 `habits.csv`，汇报最多的几个和每分钟次数 |
| “检查统计结果是不是对的” | 运行 `verify`，汇报是否通过 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_wordfreq.py selftest
已写出示例：/tmp/tmpp2eppa6o/talk.srt（虚构，12 条字幕教程口播，反复出现字幕、然后、就是说、其实、对吧）
字幕 12 条，高频词和短语 3 个（至少出现 3 次）
  字幕：9 次，9 条字幕，最早 00:00
  时间：3 次，3 条字幕，最早 00:09
  然后：3 次，3 条字幕，最早 00:03
口头语：然后 3 次（每分钟 5.0），其实 2 次（每分钟 3.3），对吧 2 次（每分钟 3.3），就是说 2 次（每分钟 3.3），那个 1 次（每分钟 1.7）
明细见 /tmp/tmpp2eppa6o/o/words.csv、habits.csv
核对通过：字幕 12 条，高频词 3 个，口头语 5 种，原字幕未被修改（指纹 3befbf99bad6a8eb）
selftest ok

$ python3 scripts/subtitle_wordfreq.py demo -o wf_demo
已写出示例：wf_demo/talk.srt（虚构，12 条字幕教程口播，反复出现字幕、然后、就是说、其实、对吧）

$ python3 scripts/subtitle_wordfreq.py count wf_demo/talk.srt -o wf_out --min-count 3 --top 30
字幕 12 条，高频词和短语 3 个（至少出现 3 次）
  字幕：9 次，9 条字幕，最早 00:00
  时间：3 次，3 条字幕，最早 00:09
  然后：3 次，3 条字幕，最早 00:03
口头语：然后 3 次（每分钟 5.0），其实 2 次（每分钟 3.3），对吧 2 次（每分钟 3.3），就是说 2 次（每分钟 3.3），那个 1 次（每分钟 1.7）
明细见 wf_out/words.csv、habits.csv

$ cat wf_out/words.csv
term,count,cues,first_at
字幕,9,9,00:00
时间,3,3,00:09
然后,3,3,00:03

$ cat wf_out/habits.csv
habit_word,count,cues,per_minute
然后,3,3,5.0
其实,2,2,3.3
对吧,2,2,3.3
就是说,2,2,3.3
那个,1,1,1.7

$ cat wf_out/report.md
# 字幕高频词报告

字幕 12 条（输入指纹 3befbf99bad6a8eb），出现至少 3 次的词语和短语取前 30 个。

高频词：
- 字幕：9 次，9 条字幕，最早 00:00
- 时间：3 次，3 条字幕，最早 00:09
- 然后：3 次，3 条字幕，最早 00:03

口头语：然后 3 次、其实 2 次、对吧 2 次、就是说 2 次、那个 1 次

没有用分词器，短语由 2 到 4 个字连续出现统计得来，会有不成词的片段，也会漏掉只出现一两次的词，请人工确认。

$ python3 scripts/subtitle_wordfreq.py verify wf_demo/talk.srt -o wf_out --min-count 3 --top 30
核对通过：字幕 12 条，高频词 3 个，口头语 5 种，原字幕未被修改（指纹 3befbf99bad6a8eb）

$ python3 scripts/subtitle_wordfreq.py transcribe 我的录音.wav -o wf_in --dry-run
wrote wf_in/recognized.srt（12 条，示例字幕）  [dry-run：未调用接口]
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 凭耳朵听 | 词云工具 | 本技能 |
|---|---|---|---|
| 数得准不准 | 凭印象，容易漏 | 只出图，不给次数 | `words.csv` 逐词给次数和最早时间 |
| 口头语每分钟次数 | 难算 | 一般不涉及 | `habits.csv` 直接给出 |
| 是否需要分词库 | 不涉及 | 常需要 | 不需要，纯标准库 |
| 是否改原字幕 | 不涉及 | 不涉及 | 只读，另写 CSV |

## 常见问题（FAQ）

**字幕高频词统计怎么做？**
准备一份 SRT 字幕，运行 `subtitle_wordfreq.py count 字幕.srt -o wf_out`，打开 `words.csv` 看次数最多的词和短语。

**视频字幕词频统计要装分词库吗？**
不用。本技能只用 Python 标准库，按 2 到 4 个字连续出现统计，所以结果里会有不成词的片段，需要你人工挑选。

**口头禅统计怎么数每分钟几次？**
`habits.csv` 里有每个口头语的总次数和每分钟次数，按字幕首条开始到末条结束的时长计算。

**怎么从字幕里提取关键词做标题？**
看 `words.csv` 前十几名，挑出真正的主题词；出现次数多不等于适合当标题，请自己判断。

**能统计英文字幕吗？**
可以统计英文单词（转小写、去掉 the、and 等常见词），但口头语词表只含中文。

**会改我的字幕吗？**
不会。只读原字幕，另写 `words.csv`、`habits.csv` 和 `report.md`，`verify` 核对原字幕指纹没变。

**要 Key 吗？**
统计不需要 Key、不联网；只有用官方客户端把音频识别成字幕时才需要。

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

- 只统计，不改原字幕；没有分词器，短语可能不成词，最终以人工确认为准。
- 只出现 1 到 2 次的词统计不到；口头语只数词表里的 14 个。
- 次数多只代表说得多，不代表重要，也不是搜索热度。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）。
- 示例字幕是虚构的。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-filler-clean：清理字幕里的口头语
- subtitle-keyword-clips：按关键词找出字幕和片段
- subtitle-name-consistency：找出同一名称的不同写法
- subtitle-key-lines：挑出重点字幕
- subtitle-acceptance-sheet：交付前给字幕做时间码体检

**关键词**：字幕高频词统计、视频字幕词频统计、口头禅统计、字幕提取关键词、subtitle word frequency
