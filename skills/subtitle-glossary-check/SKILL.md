---
name: "subtitle-glossary-check"
description: "字幕术语校对、自动字幕专有名词校对技能：给手里有 SRT 字幕（自己识别的或平台自动字幕）、里面的人名、品牌、产品名、专业术语被写错的人用，解决“自动字幕把专有名词听错”“同一个词大小写和全半角写法不统一”“几百条字幕靠肉眼找错词”的问题；你写一份 UTF-8 的词表 CSV（term 正确写法，wrong 可能的错写），`check` 逐条报告列出的错写、写法不统一（大小写、全角、字母间多空格）和没列出的疑似错写，并列出整份字幕里从没出现的术语，`fix` 只替换列出的错写和写法不统一，另存 fixed.srt 与 fix_report.md，回读核对条数、时间轴不变；疑似错写只报告不改。`transcribe` 可用官方客户端的识别能力先出一份 SRT。它不翻译、不改时间轴、不查语法、不猜你想写什么，跨两条字幕的词看不到，相似度阈值是经验值。本地需要 Python 3.9+ 标准库，无需显卡，selftest、check、fix 不需要 Key。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Subtitle glossary check: report and fix wrong spellings of your own terms in an SRT without touching timings."
version: "1.0.0"
display_name: "字幕术语校对｜专有名词词表·错写统一·自动字幕校对"
display_name_en: "Subtitle Glossary Check · Fix Terms in SRT"
description_zh: "字幕术语校对：拿你自己的专有名词词表检查SRT，找出列出的错写、大小写和全半角不统一、疑似错写，只改词表里列出的，时间轴和条数不动；自动字幕校对前先过一遍，无需显卡，可离线运行。"
description_en: "Subtitle glossary check: compare an SRT with your own term list, report listed wrong spellings, case and width variants and near misses, and fix only what you listed. Timings and cue count stay. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕术语校对", "字幕专有名词校对", "自动字幕校对", "字幕错别字批量替换", "字幕词表", "字幕大小写统一", "字幕人名品牌名写错", "subtitle glossary check", "fix proper nouns in subtitles", "custom vocabulary subtitles", "SRT find and replace terms", "auto caption proofreading"]
---

# 字幕术语校对

![字幕术语校对：词表对照字幕，报告错写，只改列出的](assets/cover.png)

字幕术语校对是用你自己的专有名词词表检查 SRT 字幕的技能：给手里有自动字幕或识别字幕、里面的人名、品牌、产品名和专业术语被写错的人用，解决专有名词听错、同一个词写法不统一、靠肉眼逐条找错的问题，先报告再替换，只改你列出的写法，时间轴和条数不动，并回读核对。

## 一句话定义

字幕术语校对 = 一份 SRT + 一份自己写的词表 CSV → `subtitle_glossary.py check` 报告列出的错写、写法不统一和疑似错写 → `fix` 只替换你列出的 → `fixed.srt`（条数、时间轴不变）和 `fix_report.md`，并回读核对。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 口播和课程博主 | 自动字幕把品牌名、产品名、人名听错，发布前统一改一遍 |
| 做会议和访谈字幕的人 | 同一个术语一会儿大写一会儿小写，全角半角混用 |
| 翻配和本地化团队 | 术语表规定的译名，要在多集字幕里保持一致 |
| 用识别接口批量出字幕的人 | 识别后先过一遍词表，再进入人工校对 |
| 不想逐条肉眼找错的人 | 要一份能核对、能复查的错词清单 |

和同类技能的分工：字幕修复技能管文件打不开、编号和时间错乱；转写校对技能偏逐句语义复核；字幕断句技能管每行字数；**字幕术语校对只管一件事：你列出的词，在字幕里写对没有**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| SRT 字幕（UTF-8 或 GB18030） | 屏幕上的逐条报告：第几条、哪种问题、应为什么 |
| 词表 CSV（term,wrong） | 整份字幕里没出现的术语清单（可能是漏词，也可能是词表多余） |
| 以上两者加 `fix` | `fixed.srt`：只替换了列出的写法；`fix_report.md`：改了什么、哪些只报告 |
| 没有字幕、只有音视频 | `transcribe` 用识别接口先出一份 `transcript.srt` |

## 规则说明

- **列出的错写**：词表第二列写的错写，出现就报告，`fix` 替换成第一列的正确写法。
- **写法不统一**：与正确写法只差大小写、全角半角、字母间多出的空格（如 chatgpt、ＳＲＴ、S R T 对 SRT），`check` 报告，`fix` 统一。英文词前后紧挨着其他英文字母时不算，避免误伤长单词。
- **疑似错写**：用 difflib 的相似度（默认 0.75，`--cutoff` 可调，经验值）找出没列进词表但长得很像的写法，只报告，不修改，因为工具不知道你想写什么；词少于 4 个字符不查。
- **没出现的术语**：整份字幕里一次都没写到的词会单独列出，提醒你是漏了还是词表多余。
- **不动时间轴**：`fix` 重写 SRT 时条数和每条时间保持不变，回读核对不一致会报错并以退出码 2 结束。
- **看不到的**：一个词被拆在两条字幕中间，工具看不到；这类请人工处理。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_glossary.py selftest
python3 scripts/subtitle_glossary.py demo -o gloss_demo
python3 scripts/subtitle_glossary.py check gloss_demo/demo.srt gloss_demo/glossary.csv
python3 scripts/subtitle_glossary.py fix gloss_demo/demo.srt gloss_demo/glossary.csv -o gloss_out
```

换成自己的文件：把 `demo.srt` 换成你的字幕，`glossary.csv` 换成你自己的词表（第一行写 `term,wrong`，用 UTF-8 保存）。`check` 和 `fix` 只处理本地文件，不联网；只有 `transcribe` 调用识别接口，需要 Key。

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
python3 scripts/subtitle_glossary.py transcribe 你的视频.mp4 -o gloss_in --dry-run
```

正式识别：`python3 scripts/subtitle_glossary.py transcribe 你的视频.mp4 -o gloss_in`，得到 `gloss_in/transcript.srt`，再交给 `check`。

## 分步工作流

![字幕术语校对工作流](assets/workflow.png)

1. **准备词表**：把人名、品牌、产品名、术语写进 CSV，常见错写写在第二列，用 | 隔开。
2. **transcribe（可选）**：没有字幕时先识别出一份 SRT。
3. **check**：看列出的错写、写法不统一、疑似错写和没出现的术语。
4. **补词表**：疑似错写里确认是错的，把它加进词表第二列。
5. **fix**：只替换列出的写法，另存 `fixed.srt`，读 `fix_report.md` 确认，再通读一遍成片字幕。

示例词表和命令清单见 `examples/glossary.csv` 与 `examples/notes.txt`：

```text
term,wrong
ChatGPT,
Gemini Transcribe,Gemini Transcribs
Quips,快普斯|快普思
SRT,S R T
```

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份字幕里专有名词写错了，帮我查” | 请你给词表，`check` 报告 |
| “把这些错写统一改掉” | `fix` 并读 `fix_report.md` |
| “怎么还有没改的” | 看疑似错写，确认后加进词表第二列再 `fix` |
| “检查太松或太严” | 调 `--cutoff` |
| “先给我识别一份字幕” | `transcribe` 后再 `check` |

## dry-run 实际输出

```text
$ python3 scripts/subtitle_glossary.py selftest
selftest ok

$ python3 scripts/subtitle_glossary.py demo -o gloss_demo
wrote gloss_demo/demo.srt、gloss_demo/glossary.csv（示例字幕和词表）

$ python3 scripts/subtitle_glossary.py check gloss_demo/demo.srt gloss_demo/glossary.csv
读到 5 条字幕、4 个术语
  第 1 条 写法不统一：'chatgpt' 应为 'ChatGPT'
  第 3 条 列出的错写：'快普斯' 应为 'Quips'
  第 3 条 列出的错写：'S R T' 应为 'SRT'
  第 4 条 疑似错写（未列出）：'Ｇemini Transcribs' 应为 'Gemini Transcribe'
  第 4 条 写法不统一：'ＳＲＴ' 应为 'SRT'
共 5 处：可由 fix 改 4 处，只报告 1 处

$ python3 scripts/subtitle_glossary.py fix gloss_demo/demo.srt gloss_demo/glossary.csv -o gloss_out
OK 回读核对：5 条，时间一致；列出的错写和写法不统一剩余 0 处
改动 4 处，疑似错写只报告 1 处
  第 1 条：chatgpt → ChatGPT
  第 3 条：快普斯 → Quips
  第 3 条：S R T → SRT
  第 4 条：ＳＲＴ → SRT
已写入 gloss_out/fixed.srt、gloss_out/fix_report.md

$ cat gloss_out/fixed.srt
1
00:00:00,000 --> 00:00:03,000
今天聊聊 ChatGPT 和 Gemini Transcribe 在字幕里的用法。

2
00:00:03,200 --> 00:00:06,000
把专业词放进词表，比如 Quips 和 SRT。

3
00:00:06,200 --> 00:00:09,000
有人把 Quips 听成了Quips，还有人写成 SRT。

4
00:00:09,200 --> 00:00:12,000
SRT 文件里的 Ｇemini Transcribs 也要统一。

5
00:00:12,200 --> 00:00:15,000
最后用 check 看一遍，再用 fix 改掉列出的错写。

$ cat gloss_out/fix_report.md
# 字幕术语校对报告

5 条字幕，4 个术语，改动 4 处。

## 已改

- 第 1 条：chatgpt → ChatGPT
- 第 3 条：快普斯 → Quips
- 第 3 条：S R T → SRT
- 第 4 条：ＳＲＴ → SRT

## 只报告、没有改（请人工看）

- 第 4 条：'Ｇemini Transcribs' 像是 'Gemini Transcribe'，原文：ＳＲＴ 文件里的 Ｇemini Transcribs 也要统一。

## 整份字幕里没有出现的术语

- 无

$ python3 scripts/subtitle_glossary.py transcribe 你的视频.mp4 -o gloss_in --dry-run
wrote gloss_in/transcript.srt（5 条，示例字幕）  [dry-run：未调用接口]
```

示例字幕和词表只用来演示流程，换成自己的文件后以你的文件为准。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 编辑器里手动查找替换 | 通读字幕 | 本技能 |
|---|---|---|---|
| 一次查多个词 | 一个词一个词查 | 靠肉眼 | 词表一次查完 |
| 大小写、全角、空格不统一 | 要逐种写规则 | 容易漏 | 自动识别并统一 |
| 没列出的疑似错写 | 查不到 | 靠经验 | 相似度报告，不擅自改 |
| 改完是否动了时间轴 | 看不出来 | 看不出来 | 回读核对条数和时间 |

## 常见问题（FAQ）

**自动字幕把专有名词听错了怎么批量改？**
把正确写法和常见错写写进词表 CSV，先 `check` 看清楚每一处，再 `fix` 批量替换。只会替换你列出的写法。

**字幕里同一个词大小写不统一怎么办？**
把正确写法放进词表的 term 列即可。`check` 会报告只差大小写、全角半角或字母间空格的写法，`fix` 统一成词表写法。

**会不会把长单词里的一部分改掉？**
英文词前后紧挨着其他英文字母时不算写法不统一，不会改；列出的错写则是按你写的字符串精确替换，建议错写写得足够具体。

**疑似错写为什么不自动改？**
相似度只能说明长得像，工具不知道你想写什么，自动改可能越改越错。确认是错写后，把它加进词表第二列，再运行 `fix`。

**会改动时间轴或者翻译吗？**
不会。`fix` 保持条数和每条时间不变，回读不一致会报错；也不翻译、不查语法。

**需要 Key 和显卡吗？**
`check`、`fix`、`selftest` 都是本地运行，不需要 Key，也不需要显卡。只有 `transcribe` 用官方客户端的识别能力，需要 Key，按账号规则计费。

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

- 只处理 SRT：编码需为 UTF-8 或 GB18030；词表必须是 UTF-8 的 CSV，第一行为 term,wrong。
- 一个词被拆在两条字幕中间时看不到；相似度阈值是经验值，请按字幕调整。
- 不判断词本身对不对，只按你的词表检查；不翻译、不改时间轴、不查语法。成片发布前请自己通读一遍。AI 生成或识别的字幕请按平台要求做好标识。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Subtitle glossary check**: `subtitle_glossary.py check` compares an SRT with your own term list (term,wrong), reports listed wrong spellings, case and width variants, near misses and terms that never appear; `fix` replaces only what you listed, writes fixed.srt, and re-reads it to confirm the cue count and timings are unchanged. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It does not translate, re-time, or check grammar, and a term split across two cues is not seen.

**关键词**：字幕术语校对、字幕专有名词校对、自动字幕校对、字幕词表、字幕大小写统一、subtitle glossary check、fix proper nouns in subtitles、custom vocabulary subtitles
