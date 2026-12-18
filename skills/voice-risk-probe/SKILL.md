---
name: "voice-risk-probe"
description: "配音发音风险抽查、配音读错检查技能：给做口播、视频配音、有声内容的人用，解决“整篇稿子配完才发现英文缩写、长数字、日期、单位、多音词读错，整稿回听又太慢”的问题；`scan` 从稿子里挑出最容易读错的片段（英文、长数字、日期时间、数字加单位、重庆银行这类多音词，可用 `--extra-words` 补充自己的词），各切成带前后文的短探测句，写出 probes.csv、probe_sentences.txt 和只列不运行的生成与识别命令 probe_jobs.sh；你用账号里自己的角色配好探测句、识别成文字后，`compare` 逐条判断识别文本里有没有该片段，列出“请回听”清单；`verify` 重新对照核对报告。脚本只读写文本文件，不联网、不调用接口，命中只表示识别结果听到了该片段，不等于音色满意；生成与识别才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Probe risky spans before a full voiceover."
version: "1.0.0"
display_name: "配音发音风险抽查｜英文缩写·长数字·日期单位·多音词读错提前发现"
display_name_en: "Voiceover Pronunciation Probe"
description_zh: "配音发音风险抽查：配音前从稿子里挑出英文缩写、长数字、日期、单位和多音词，切成短探测句并列好生成与识别命令，配音后对照识别文本，找出读错的片段，不用整稿回听，不自动调用接口。"
description_en: "Voiceover pronunciation probe: pick the risky spans out of a script (acronyms, long digit strings, dates, units, polyphonic words), cut them into short probe sentences, list the generate and recognize commands, then compare what was heard. Offline, read-only."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音发音风险抽查", "配音读错检查", "AI配音英文缩写读错", "AI配音数字读错怎么办", "文字转语音读错多音字", "配音前试读抽查", "AI配音校对", "voiceover pronunciation check", "text to speech mispronounce numbers", "tts acronym pronunciation test", "spot check tts before full script"]
---

# 配音发音风险抽查

![配音发音风险抽查：从稿子里挑出最容易读错的片段](assets/cover.png)

配音发音风险抽查是配音前后的抽样自查技能：给做口播、视频配音和有声内容的人用，解决整篇稿子配完才发现英文缩写、长数字、日期、单位、多音词读错，而整稿回听又太费时间的问题，先从稿子里挑出最容易读错的片段，切成短探测句，配音识别后逐条对照，只回听没对上的那几条。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

配音发音风险抽查 = 配音稿 → `voice_probe.py scan` 挑出英文、长数字、日期、单位、多音词并切成短探测句 → 用账号里你自己的角色配好探测句并识别成文字 → `compare` 对照识别文本 → 只回听“请回听”清单里的几条；脚本本身只读写文本文件，不联网。

## 为什么要先抽查，而不是整篇回听

2026 年 12 月 16 日聆芯智语发布 LingX-TTS 2.0，主打朗读数学公式、单位和复杂文本；12 月 18 日 Artificial Analysis 公布 MOSS-TTS-2.0-Pro-Preview 的发音稳健性细分，其中就有缩写展开、保留确切数字序列和独立术语这几类。说明业界评价语音合成，已经把“缩写、数字、术语读得对不对”单独拿出来测。你自己的稿子同样如此：一篇三千字的口播，真正容易出错的往往只有十几个片段。本技能把这十几个片段挑出来单独试读，比整篇回听省时间，也比配完交付后才被听众发现更稳妥。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做产品发布、企业宣传口播的人 | 稿子里有型号、功耗、热线电话、发布日期，配之前先试读这些片段 |
| 做视频配音的剪辑师 | 中英混杂的稿子，先确认英文缩写是不是被读成了乱码 |
| 做课件、培训音频的老师 | 数字、单位、年份多，抽查比整篇回听快 |
| 做有声内容的博主 | 地名、公司名里有多音字，先抽查再整篇生成 |
| 交付前做质检的人 | 留一份“抽了哪些、哪些没对上”的记录 |

和同类技能的分工：voice-abbr-spoken、voice-number-spoken、voice-unit-spoken 在配音前**改写**稿子；voice-readback-check 把整篇配音识别后与全文对照；**配音发音风险抽查只挑最容易读错的片段做小样试读，用识别结果判断有没有读对**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 配音稿 `script.txt`（UTF-8，一行一段；空行和以 # 开头的行忽略） | `probes.csv`、`probe_sentences.txt`、`probe_jobs.sh`（只列命令）、`report.md` |
| 抽查目录和识别文本目录 `heard/probe_001.txt …` | `compare.csv`、`report.md`，终端列出“请回听”的几条 |

## 规则说明

1. 挑选的片段类别：日期时间（2026年12月18日、10:30）、数字加单位（35%、450W、20ms）、长数字（5 位以上，如电话）、英文（缩写和单词）、多音词（内置重庆、银行、行业等短表）、自定义词（`--extra-words`）。
2. 同一个片段只抽一次；每个片段取所在分句做探测句，分句太长时只保留前后各约 10 个字。
3. `--max` 控制抽查条数（默认 24），超出时按数字单位、日期、长数字、英文、多音词的顺序保留。
4. `compare` 对照时去掉标点和空格、忽略大小写；数字类片段另认逐位中文读法（4008123456 读成“四零零八一二三四五六”也算命中）。
5. 命中只表示识别结果里出现了该片段；“35%”读成“百分之三十五”这类正常读法，对不上字面也会标“请回听”，由你回听确认，脚本不替你判断。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_probe.py selftest
python3 scripts/voice_probe.py demo -o probe_demo
python3 scripts/voice_probe.py scan probe_demo/script.txt -o probe_out --voice 我的声音
python3 scripts/voice_probe.py compare probe_out probe_demo/heard_ok -o probe_ok
python3 scripts/voice_probe.py compare probe_out probe_demo/heard_bad -o probe_report
python3 scripts/voice_probe.py verify probe_out probe_demo/heard_bad probe_report
```

看清单和报告：

```bash
head -n 6 probe_out/probe_jobs.sh
cat probe_report/report.md
```

示例里的识别文本是模拟的，只用来演示流程。正式使用：先看账号里有哪些角色，没有就先创建（本人或已获授权的录音）：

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

把自己的稿子放进来抽查，探测句用 `probe_jobs.sh` 里的命令生成并识别（每条会按账号规则计费，先少量抽查）：

```bash
python3 scripts/voice_probe.py scan 我的稿子.txt -o probe_out --max 12 --voice 我的声音
sh probe_out/probe_jobs.sh
python3 scripts/voice_probe.py compare probe_out heard -o probe_report
```

## 分步工作流

![配音发音风险抽查工作流](assets/workflow.png)

1. **准备**：定稿的配音稿，确认账号里有要用的角色。
2. **scan**：挑出风险片段，生成探测句和命令清单。
3. **试读**：按 `probe_jobs.sh` 逐条生成探测句，并识别成文字，放进 `heard/`。
4. **compare**：看“请回听”清单，回听对应的音频。
5. **处理**：读错的片段回稿子里改写（缩写写成字母读音、数字写成汉字、多音词换写法），也可以用同系列的改写技能批量处理。
6. **整篇生成**：改完后再整篇配音，必要时对改过的句子再抽查一次。

命令清单见 `examples/notes.txt`，示例稿见 `examples/script.txt`。

## 场景示例

**场景一：新品发布会口播。** 稿子里有“2026年12月18日上午10:30”“450W”“热线4008123456”“GPU”“API”和“重庆”。`scan` 抽出 13 条探测句，试读识别后 `compare` 报 4 条请回听：“重庆”“450W”“API”“Wi-Fi”。回听发现 API 被读成了一个词，回稿子里把它写成字母读音再重配。

**场景二：公司培训课件。** 课件里有大量年份、百分比和 Excel、PPT 之类的词，用 `--extra-words 行长,行业` 补上自己常用的多音词，`--max 12` 只抽最关键的 12 条，试读十几秒就能确认问题集中在哪几类，再决定要不要整篇改写。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “配音之前帮我抽查一下哪些词容易读错” | `scan` 稿子，给出探测句和命令清单 |
| “把这些探测句配出来再识别” | 按清单用官方客户端逐条生成和识别（会先说明要计费） |
| “看看哪几条没读对” | `compare`，列出请回听清单 |
| “改完稿子再抽查一遍” | 重新 `scan` 和 `compare`，再 `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_probe.py selftest
selftest ok

$ python3 scripts/voice_probe.py demo -o probe_demo
wrote probe_demo/script.txt 和 heard_ok/、heard_bad/（模拟的识别文本，不是真实识别结果）

$ python3 scripts/voice_probe.py scan probe_demo/script.txt -o probe_out --voice 我的声音
抽出 13 条探测句，写入 probe_out（probes.csv、probe_sentences.txt、probe_jobs.sh、report.md）
  多音词：3
  数字单位：3
  日期时间：2
  英文：4
  长数字：1

$ python3 scripts/voice_probe.py compare probe_out probe_demo/heard_ok -o probe_ok
共 13 条，命中 13，请回听/缺文本 0，报告在 probe_ok

$ python3 scripts/voice_probe.py compare probe_out probe_demo/heard_bad -o probe_report
共 13 条，命中 9，请回听/缺文本 4，报告在 probe_report
  请回听 3：重庆（识别文本里没找到该片段，请回听这一条）
  请回听 6：450W（识别文本里没找到该片段，请回听这一条）
  请回听 9：API（识别文本里没找到该片段，请回听这一条）
  请回听 12：Wi-Fi（识别文本里没找到该片段，请回听这一条）

$ python3 scripts/voice_probe.py verify probe_out probe_demo/heard_bad probe_report
核对通过：13 条与重新对照一致。

$ head -n 6 probe_out/probe_jobs.sh
#!/bin/sh
# 只列命令，本脚本不会运行它们。先 export MIRAGEA_API_KEY，并确认角色名称。每条生成会按账号规则计费，先少量抽查。
mkdir -p audio heard
python3 scripts/miragea_audio.py generate --text '2026年12月18日上午10:30。' --actor-name '我的声音' --format wav --wait --output audio/probe_001.wav
python3 scripts/miragea_audio.py recognize --file audio/probe_001.wav --subtitle-format txt --wait --output heard/probe_001.txt
python3 scripts/miragea_audio.py generate --text '2026年12月18日上午10:30。' --actor-name '我的声音' --format wav --wait --output audio/probe_002.wav

$ cat probe_report/report.md
# 发音抽查对照

共 13 条，命中 9 条，需要回听或补齐 4 条。

命中只表示识别结果里听到了该片段，不代表音色和语气没有问题。

| 序号 | 类别 | 片段 | 结果 | 说明 |
|---|---|---|---|---|
| 1 | 日期时间 | 2026年12月18日 | 命中 | 识别文本里出现了该片段 |
| 2 | 日期时间 | 10:30 | 命中 | 识别文本里出现了该片段 |
| 3 | 多音词 | 重庆 | 请回听 | 识别文本里没找到该片段，请回听这一条 |
| 4 | 英文 | GPU | 命中 | 识别文本里出现了该片段 |
| 5 | 数字单位 | 35% | 命中 | 识别文本里出现了该片段 |
| 6 | 数字单位 | 450W | 请回听 | 识别文本里没找到该片段，请回听这一条 |
| 7 | 长数字 | 4008123456 | 命中 | 识别文本里出现了该片段 |
| 8 | 多音词 | 银行 | 命中 | 识别文本里出现了该片段 |
| 9 | 英文 | API | 请回听 | 识别文本里没找到该片段，请回听这一条 |
| 10 | 多音词 | 行业 | 命中 | 识别文本里出现了该片段 |
| 11 | 英文 | CEO | 命中 | 识别文本里出现了该片段 |
| 12 | 英文 | Wi-Fi | 请回听 | 识别文本里没找到该片段，请回听这一条 |
| 13 | 数字单位 | 20ms | 命中 | 识别文本里出现了该片段 |
```

路径以你运行时的目录为准。示例识别文本是模拟的，不是真实识别结果。

## 和常见做法的区别

| 对比项 | 整篇配完回听 | 整篇识别后全文对照 | 本技能 |
|---|---|---|---|
| 检查时机 | 交付前才发现 | 整篇配完之后 | 整篇配音之前、先抽小样 |
| 要听多少 | 全部 | 全部识别、逐句对照 | 只听没对上的那几条 |
| 针对什么 | 凭耳朵 | 全文差异 | 英文、数字、日期、单位、多音词 |
| 脚本是否联网 | 不涉及 | 不联网 | 不联网，命令由你决定是否运行 |

## 常见问题（FAQ）

**AI配音英文缩写读错怎么办？**
先用 `scan` 把稿子里的英文挑出来试读，读错的缩写在稿子里写成字母读音或你想要的读法，再整篇配音；批量处理可用 voice-abbr-spoken。

**AI配音数字读错怎么办？**
长数字、电话号码、小数、百分比最容易出问题：`scan` 会把它们单独抽出来试读，`compare` 认字面和逐位中文读法两种；读法不对的改写成汉字再配，批量改写可用 voice-number-spoken。

**文字转语音读错多音字怎么处理？**
内置短表包含重庆、银行、行业等常见多音词，可用 `--extra-words` 加上你自己的词；读错后在稿子里换成不会歧义的写法，也可以参考 quips-pronunciation-fix。

**配音前试读抽查一般抽多少条？**
默认最多 24 条，可用 `--max` 调整；每条生成按账号规则计费，建议先抽最关键的十几条，没问题再整篇生成。

**命中就说明读对了吗？**
不是。命中只说明识别结果里出现了该片段；音色、语气、停顿仍然要靠耳朵，抽查只是缩小回听范围。

**“35%”读成百分之三十五，为什么还是请回听？**
脚本只比较字面和逐位中文读法，不做中文数字换算，所以这类正常读法会标“请回听”，你回听确认即可。

**这个技能要 Key 吗？**
`scan`、`compare`、`verify` 不需要 Key，不联网；只有按清单生成和识别探测句才需要 Key，且命令由你自己决定是否运行。

**和整篇回读检查有什么区别？**
整篇回读检查是配完整篇再识别、全文对照；本技能是配音之前先挑风险片段做小样试读，发现问题就能先改稿再整篇生成。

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

- 脚本只读写文本文件，不生成音频、不识别音频，也不替你判断读音是否正确；对照依据是识别文本，识别本身可能出错。
- 多音词表很短，只收录常见几个；你自己的词用 `--extra-words` 补充。
- 识别文本放进 `heard/probe_001.txt` 这样的文件，编号与 `probes.csv` 的序号一致；缺文件会标“缺识别文本”。
- 探测句是从稿子里截取的短句，不改动原稿。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-readback-check：整篇配音识别后与全文对照
- voice-abbr-spoken：英文缩写改成字母读音
- voice-number-spoken：数字改成口语读法
- voice-unit-spoken：单位和符号改成口语读法
- quips-pronunciation-fix：多音字和读音纠正

## English Summary

- **Voiceover pronunciation probe**: `voice_probe.py scan SCRIPT.txt -o OUT` picks the spans text-to-speech most often misreads (acronyms, long digit strings, dates, numbers with units, polyphonic words), cuts each into a short probe sentence and lists the generate and recognize commands; `compare` then checks the recognized text for each span. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It reads and writes text files only: no service call, no key, no edits to your script; the generate and recognize commands are only listed for you to run.

**关键词**：配音发音风险抽查、配音读错检查、AI配音英文缩写读错、AI配音数字读错怎么办、文字转语音读错多音字、配音前试读抽查、voiceover pronunciation check
