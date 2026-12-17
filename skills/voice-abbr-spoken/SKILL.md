---
name: "voice-abbr-spoken"
description: "配音英文缩写读法、配音稿英文字母读音技能：给要把含英文缩写的中文口播稿、课程稿、科技类解说稿交给 TTS 配音的人用，解决 GPU、API、CEO 这类缩写被配音念成单词或念错的问题；`convert` 把 2 到 6 位全大写缩写改成中文字母读音，你自己的词表（词,读法 两列 CSV）优先；iPhone15、4K、WiFi、单个字母、罗马数字和 NASA 这类按单词读的词只登记到 skipped.csv，不乱改；输出 spoken.txt、original.txt、changes.csv、skipped.csv、terms.csv 读法表和 report.md，`verify` 重新计算并核对。只改文字，不调用接口；改完的稿子再交给官方客户端配音，需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Rewrite all-caps abbreviations into spoken letters before text to speech."
version: "1.0.0"
display_name: "配音英文缩写读法｜GPU·API·CEO字母读音·自定义读法表"
display_name_en: "Voiceover Abbreviation Reader"
description_zh: "配音英文缩写读法：配音前把中文文稿里GPU、API、CEO这类全大写英文缩写改成中文字母读音，自带词表可自定义读法，混写词只登记不乱改，输出读法表并回读核对，本地运行无需显卡。"
description_en: "Voiceover abbreviation reader: before text-to-speech, rewrite all-capital abbreviations such as GPU, API or CEO in a Chinese script into spoken letter names, with your own glossary taking priority. Mixed terms are listed, never guessed. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音英文缩写读法", "配音稿英文字母读音", "AI配音英文缩写", "TTS英文缩写读音", "配音读法表", "文本规范化", "TTS abbreviation pronunciation", "text normalization for TTS", "spell out acronyms for voiceover", "voiceover glossary"]
---

# 配音英文缩写读法

![配音英文缩写读法：缩写改成字母读音](assets/cover.png)

配音英文缩写读法是配音前的文本规范化技能：给要把含 GPU、API、CEO 等英文缩写的中文稿子交给 TTS 的人用，解决缩写被念成单词或念错的问题，把全大写缩写改成中文字母读音，支持自己的读法表，混写词只登记不乱改，并输出读法表和改动清单。

## 一句话定义

配音英文缩写读法 = 一份中文配音稿 → `voice_abbr.py convert` 把 GPU、API、CEO 这类全大写缩写改成中文字母读音，写出 `spoken.txt`、`changes.csv`、`skipped.csv`、`terms.csv`（读法表）和 `report.md` → `verify` 回读核对；只改文字，不调用接口。

## 为什么配音前要处理英文缩写

2026 年 12 月 17 日，清华系聆芯智语的 LingX-TTS 2.0 被报道以“文本规范化”为卖点，能读公式、单位和多音字；同日报道的 Gradium Phonon 用数字、日期、货币、专有名词复杂句的词错误率做评测。模型在补文本规范化，但你手里的稿子谁来负责读对？中文稿里夹着 GPU、API、PPT，有的引擎念字母，有的当单词拼，每次结果不一样。批量配音前把缩写统一成固定读法，同一个词在整部作品里读法一致，也方便之后改一个词重配一句。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 科技、数码类口播博主 | 稿子里满是 AI、GPU、API、CPU |
| 做课程的讲师 | 培训课件讲稿里有 PPT、HR、KPI、OKR |
| 财经、职场类内容作者 | CEO、IPO、GDP、CPI 之类缩写 |
| 做有声书、解说的团队 | 多人多集，要求同一缩写读法一致 |
| 配音前做校对的人 | 想在配音前先列出稿子里所有英文词 |

和同类技能的分工：quips-voice-number-spoken 管日期金额百分比电话；quips-voice-unit-spoken 管单位和数学符号；quips-pronunciation-fix 靠试听挑读法；**配音英文缩写读法只管稿子里的英文缩写**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 文稿，一行一句 | `spoken.txt`（改写后）、`original.txt`（原稿）、`changes.csv`、`skipped.csv`、`terms.csv`、`report.md` |
| 可选词表 CSV：词,读法 | 词表里的词按你的读法替换，优先于内置字母读音 |
| 文稿加输出目录，运行 `verify` | 重新计算并比对，一致则通过 |

## 改写规则

1. 词表里有的词，直接换成你写的读法（区分大小写）。
2. 2 到 6 位全大写字母的缩写，换成中文字母读音：A 诶、B 比、C 西、D 迪、E 伊、F 艾弗、G 吉、H 艾尺、I 爱、J 杰、K 开、L 艾勒、M 艾姆、N 恩、O 欧、P 皮、Q 克由、R 阿、S 艾斯、T 提、U 优、V 维、W 达布流、X 艾克斯、Y 歪、Z 贼。
3. 其余只登记，保持原样：iPhone15、4K、H5 这类字母和数字混写，WiFi、SaaS 这类大小写混合，单个字母，罗马数字，NASA、UNESCO 这类通常按单词读的词，超过 6 位的全大写词。
4. 网址、邮箱、带斜杠或 @ 的片段不处理；要去掉网址和表情请用 quips-voice-script-clean。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_abbr.py selftest
python3 scripts/voice_abbr.py demo -o abbr_demo
python3 scripts/voice_abbr.py scan abbr_demo/script.txt
```

改写并核对（词表可选）：

```bash
python3 scripts/voice_abbr.py convert abbr_demo/script.txt -o abbr_out --glossary abbr_demo/glossary.csv
python3 scripts/voice_abbr.py verify abbr_demo/script.txt abbr_out --glossary abbr_demo/glossary.csv
```

改好的 `spoken.txt` 可以交给官方客户端配音，账号里要有自己的角色，没有就先创建（本人或已获授权的录音）：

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
python3 scripts/miragea_audio.py generate --text-file abbr_out/spoken.txt --actor-name 我的声音 --format wav --wait --output abbr_voice.wav
```

## 分步工作流

![配音英文缩写读法工作流](assets/workflow.png)

1. **scan**：先看稿子里有哪些英文词、哪些会改。
2. **整理词表**：把想自定义读法的词写进 glossary.csv，例如 PPT 想读“幻灯片”。
3. **convert**：写出 spoken.txt 和读法表 terms.csv。
4. **看 skipped.csv**：混写词人工决定读法，补进词表后重跑。
5. **verify 后配音**：核对通过，再把 spoken.txt 交给官方客户端。

命令清单见 `examples/notes.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份稿子里英文缩写帮我先处理” | `convert 稿子`，说明改了几处、几处未改 |
| “PPT 读成幻灯片” | 写入词表，加 `--glossary` 重跑 |
| “有哪些词没改” | 给你看 skipped.csv |
| “改完再核对一遍” | `verify 稿子 输出目录` |
| “改好的稿子配音” | 用官方客户端 `generate` 读 spoken.txt |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_abbr.py selftest
selftest ok

$ python3 scripts/voice_abbr.py demo -o abbr_demo
wrote abbr_demo/script.txt（5 行示例稿）和 glossary.csv

$ python3 scripts/voice_abbr.py scan abbr_demo/script.txt
第2行 [字母] AI -> 诶爱
第2行 [字母] GPU -> 吉皮优
第2行 [字母] API -> 诶皮爱
第3行 [字母] CEO -> 西伊欧
第3行 [字母] PPT -> 皮皮提
第3行 [字母] NBA -> 恩比诶
第6行 [字母] OKR -> 欧开阿
第4行 [跳过] NASA（通常按单词读，保持原样（可在词表里写读法））
第4行 [跳过] iPhone15（字母与数字混写，读法需要人工确认）
第4行 [跳过] WiFi（大小写混合或小写英文词，保持原样）
第5行 [跳过] H5（字母与数字混写，读法需要人工确认）
第5行 [跳过] II（可能是罗马数字，保持原样）
第5行 [跳过] SaaS（大小写混合或小写英文词，保持原样）
共 7 处可改写，6 处未改

$ python3 scripts/voice_abbr.py convert abbr_demo/script.txt -o abbr_out --glossary abbr_demo/glossary.csv
wrote abbr_out/spoken.txt, original.txt, changes.csv, skipped.csv, terms.csv, report.md（改写 8 处，未改 5 处）

$ cat abbr_out/spoken.txt
# 示例稿：每行一句
今天聊聊诶爱和吉皮优的关系，以及诶皮爱怎么调用。
老板是西伊欧，开会用幻灯片，下班后看恩比诶。
他在NASA做过项目，也用过iPhone15和WiFi。
视频支持4K和H5页面，第II章讲萨斯。
公司的产品叫欧开阿助手，缩写读作欧开阿。

$ cat abbr_out/skipped.csv
﻿行号,原文,原因
4,NASA,通常按单词读，保持原样（可在词表里写读法）
4,iPhone15,字母与数字混写，读法需要人工确认
4,WiFi,大小写混合或小写英文词，保持原样
5,H5,字母与数字混写，读法需要人工确认
5,II,可能是罗马数字，保持原样

$ python3 scripts/voice_abbr.py verify abbr_demo/script.txt abbr_out --glossary abbr_demo/glossary.csv
行数 6 / 6，不一致 0 行，残留可改写的全大写缩写 0 处
verify ok：spoken.txt 与重新计算一致，行数相同
```

路径以你运行时的目录为准。示例稿是虚构的。

## 和常见做法的区别

| 对比项 | 直接交给 TTS | 手动查找替换 | 本技能 |
|---|---|---|---|
| 缩写读法 | 取决于引擎，可能不一致 | 逐词手改，容易漏 | 统一规则，整稿一次改完 |
| 自定义读法 | 无 | 手动 | 词表优先，区分大小写 |
| 混写词 | 随机处理 | 容易误替换 | 只登记，不乱改 |
| 改动留痕 | 无 | 无 | changes.csv、terms.csv、report.md |

## 常见问题（FAQ）

**AI 配音把 GPU、API 念错怎么办？**
配音前把缩写改成固定读法，GPU 改成“吉皮优”再交给 TTS；也可以在词表里写成你想要的读法。

**配音稿里的英文缩写怎么处理？**
全大写的 2 到 6 位缩写按字母读音改写，混写词和单词型缩写只登记，由你补词表后重跑。

**PPT 想读成“幻灯片”可以吗？**
可以，在词表 CSV 里写一行 `PPT,幻灯片`，加 `--glossary` 运行，词表优先于字母读音。

**为什么 NASA、iPhone15 没改？**
这类词按单词读、大小写混合或夹着数字，读法有歧义，脚本只登记在 skipped.csv，不替你猜。

**和数字、单位读法技能有什么区别？**
数字日期金额用 quips-voice-number-spoken，单位和数学符号用 quips-voice-unit-spoken，本技能只管英文缩写。

**会改动原稿吗？**
不会，原稿保持不动，结果写进输出目录，另存一份 original.txt。

**英文整句会被改吗？**
会把其中的全大写缩写改成中文读音，普通英文单词保持原样；整段英文请用英文声音单独配音。

**需要 Key、显卡吗？**
改写不需要 Key，不联网，不需要显卡，只用 Python 3.9+ 标准库；配音才需要 Key。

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

- 只改文字，不调用接口；字母读音是通用读法，你的作品有固定叫法时请用词表。
- 不判断缩写含义，不翻译，不处理网址、邮箱。
- 同一个词在不同上下文可能该读不同，词表只能给一种读法。
- 读音汉字只是字母读音的近似写法，实际发音取决于配音引擎，请先试听。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voiceover abbreviation reader**: `voice_abbr.py convert SCRIPT -o OUT` rewrites all-capital abbreviations of 2 to 6 letters into Chinese letter names, with your own glossary first, and writes `spoken.txt`, `terms.csv` and a report; `verify` recomputes the output. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- Mixed-case words, letters with digits, single letters, roman numerals and word-like acronyms are listed in `skipped.csv`, never guessed. Text only, no service call.

**关键词**：配音英文缩写读法、配音稿英文字母读音、AI配音英文缩写、TTS英文缩写读音、配音读法表、文本规范化、TTS abbreviation pronunciation、text normalization for TTS
