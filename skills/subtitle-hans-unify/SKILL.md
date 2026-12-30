---
name: "subtitle-hans-unify"
description: "字幕简繁统一、Whisper字幕繁体变简体怎么转、识别字幕简繁混杂处理的文字技能：给做口播、课程、会议和采访视频字幕的人用，解决“语音识别输出的中文字幕一半简体一半繁体”“交稿前要统一成简体又怕批量替换误改”的问题；`scan` 列出含繁体字的条目和简体专用字条目，判断是否简繁混用，`fix` 按脚本内置的一对一对照表把繁体字转成简体并写出 `fixed.srt`，所有起止时间不变；“乾”“著”这类一个字对应多个读法的字、日文和韩文条目只写进 `flags.csv`，不替你转换；`verify` 核对结果与重新转换一致。对照表只覆盖常见字，不是完整的繁简转换器，表外的繁体字不会转换，最终以人工通读为准；本地只用 Python 3.9+ 标准库，无需显卡，不联网。Convert stray traditional characters in subtitles."
version: "1.0.0"
display_name: "字幕简繁统一｜识别字幕简体里夹繁体一键转成简体"
display_name_en: "Subtitle Hans Unify"
description_zh: "字幕简繁统一：把简体字幕里夹杂的繁体字条目找出来，按内置一对一对照表转成简体，一字多读的字、日文韩文条目只标记，时间轴不变，不改原文件，表外繁体字需通读，可离线试跑无需Key。"
description_en: "Subtitle script unify: list cues in a simplified-Chinese subtitle file that contain stray traditional characters, convert only the characters in a built-in one-to-one table, flag ambiguous characters and Japanese or Korean cues, and keep every timestamp unchanged. The input file is never modified. Runs offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕简繁统一", "Whisper字幕繁体变简体怎么转", "识别字幕简繁混杂", "字幕繁体转简体", "SRT繁体转简体", "字幕简繁混用检查", "语音识别字幕校对", "subtitle traditional to simplified Chinese", "Whisper Chinese subtitles traditional simplified mix", "convert SRT traditional to simplified"]
---

# 字幕简繁统一

![字幕简繁统一：识别字幕简体里夹繁体一键转成简体](assets/cover.png)

字幕简繁统一是给做口播、课程、会议和采访视频字幕的人用的文字技能：解决语音识别输出的中文字幕里简体和繁体混在一起的麻烦，把含繁体字的条目找出来，按内置的一对一对照表转成简体，一字多读的字和日文韩文条目只标记，时间轴一律不变，原文件一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。统一字幕本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

字幕简繁统一 = 一份 SRT 或 WebVTT + `subtitle_hans.py fix` → `fixed.srt`（对照表内的繁体字已转成简体）、`changes.csv`（改了哪几条、改前改后）、`flags.csv`（只标记不转换的条目）和汇总 `report.md`。脚本不联网，不改原字幕，不改任何时间，最终以人工通读为准。

## 为什么要单独统一字幕里的简繁

中文语音识别模型的训练数据里简体和繁体都有，所以输出常见一句话前半段是简体、后半段是繁体，或者整份字幕里零星冒出几个繁体字。2026 年 12 月 29 日有文章把“简繁混杂”列为中文转写的高频问题之一，建议交稿前再做一次简繁转换；12 月 30 日另一篇本地 Whisper 入门文章也把“中文输出成了繁体字”列为常见问题。以上是第三方文章的说法，不是本技能的实测。

用编辑器全文替换既慢又容易漏字，而且一次替换整份文件会让你无从知道到底改了哪几条。本技能先 `scan` 给出清单，再 `fix` 写到新文件，每一处改动都记在 `changes.csv`。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做口播和教程视频的人 | Whisper 一类识别结果里夹了几个繁体字，交稿前统一成简体 |
| 做会议和采访字幕的人 | 一份字幕里有的条目是简体有的是繁体，先查清混了多少条 |
| 做课程字幕交付的人 | 交付前统一字形，并附上 `changes.csv` 作为处理记录 |
| 处理多来源字幕的人 | 合并不同人整理的字幕前，先看每份是不是简繁混用 |

和同类技能的分工：subtitle-punct-style 统一标点；subtitle-cjk-spacing 统一中英文数字之间的空格；subtitle-number-style 统一数字写法；subtitle-repair 修格式和时间轴错误。**字幕简繁统一只处理汉字字形：把繁体字转成简体，并判断是否简繁混用。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕文件 | `fixed.srt`：对照表内的繁体字转成简体后的字幕，条数和时间不变 |
| 命令：`scan` 只扫、`fix` 转换、`verify` 核对、`demo` 示例、`transcribe` 识别 | `changes.csv`：第几条、改前、改后、转换了哪些字 |
| 原字幕不改 | `flags.csv`：一字多读的字、日文韩文条目；`report.md`：汇总和简繁混用判断 |

处理规则：只转换脚本内置对照表里一对一的常见繁体字；“乾”“著”“徵”“於”这类一个繁体字对应多个简体读法的字，整条只标记，不自动转换；含日文假名或韩文的条目整条不动，只标记。对照表之外的繁体字不会被转换，这是已知限制，不是完整的繁简转换器。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_hans.py selftest
python3 scripts/subtitle_hans.py demo -o hs_demo
python3 scripts/subtitle_hans.py scan hs_demo/raw.srt -o hs_out
python3 scripts/subtitle_hans.py fix hs_demo/raw.srt -o hs_out
python3 scripts/subtitle_hans.py verify hs_demo/raw.srt -o hs_out
cat hs_out/flags.csv
```

示例字幕是虚构的：有纯简体条目，有整条繁体的“這個軟體可以自動產生字幕”，还有含“乾”的一句，用来展示一字多读只标记不转换。正式使用把示例换成你自己的文件：

```bash
python3 scripts/subtitle_hans.py fix 我的字幕.srt -o hs_out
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

字幕如果是用官方客户端从音频识别出来的，识别完成后再统一：

```bash
python3 scripts/miragea_audio.py recognize --file 我的录音.wav --subtitle-format srt --wait --output 识别结果.srt
python3 scripts/subtitle_hans.py fix 识别结果.srt -o hs_out
```

## 分步工作流

![字幕简繁统一工作流](assets/workflow.png)

1. **准备**：拿到字幕 SRT 或 WebVTT，确认是 UTF-8。
2. **scan 扫描**：看 `report.md`，知道有几条含繁体字、有几条含简体专用字、是不是简繁混用。
3. **fix 转换**：写出 `fixed.srt`，看 `changes.csv` 确认每处改前改后。
4. **处理标记**：按 `flags.csv` 的条号人工决定一字多读的字该写成哪个简体、日文韩文条目是否保留。
5. **通读抽查**：对照表之外的繁体字不会被转换，通读 `fixed.srt` 或搜索常见繁体字补漏。
6. **verify 核对**：确认 `fixed.srt` 与重新转换一致、所有起止时间不变、表内繁体字已清零，再随交付留档。

## 场景示例

**场景一：识别字幕简繁混杂。** 示例字幕 7 条，其中第 2、4 条整条是繁体，第 6 条含“乾”。`scan` 报告含繁体字 3 条、含简体专用字 4 条，提示这份字幕简繁混用；`fix` 把第 2、4 条转成“这个软体可以自动产生字幕”“点击设定页面，选择输出格式”，其余条目和全部时间不变。

**场景二：一字多读与表外字。** 第 6 条“乾淨的錄音更容易識別”里的“乾”可能读 gān 也可能读 qián，脚本不自动转换，只写进 `flags.csv`；同一条里的“淨”“別”不在对照表内，转换后仍是繁体，需要你通读时手工改掉。这正是本技能说明限制的原因：它帮你省掉大部分机械替换，而不是代替通读。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份字幕简体繁体混在一起，帮我统一成简体” | 运行 `fix`，汇报转换了几条、标记了几条，并说明表外繁体字需要通读 |
| “先看看这份字幕混了多少繁体” | 运行 `scan`，汇报含繁体字和简体专用字的条数 |
| “转完检查一下有没有动时间” | 运行 `verify`，汇报是否通过 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_hans.py selftest
已写出示例：/tmp/tmp589mglh2/raw.srt（虚构字幕，简繁混用）
字幕 7 条，含繁体字 3 条、含简体专用字 4 条，可转换 3 条，另有 1 处只标记
  第 2 条 繁转简：這個軟體可以自動產生字幕 → 这个软体可以自动产生字幕
  第 4 条 繁转简：點擊設定頁面，選擇輸出格式 → 点击设定页面，选择输出格式
  第 6 条 繁转简：乾淨的錄音更容易識別 → 乾淨的录音更容易识別
  标记 第 6 条：含 乾：一个繁体字对应多个简体读法，没有自动转换，请人工确认
明细见 /tmp/tmp589mglh2/o/changes.csv、flags.csv
已写出 /tmp/tmp589mglh2/o/fixed.srt（7 条）；原文件未改动
核对通过：fixed.srt 共 7 条，与重新转换一致，所有起止时间不变，表内繁体字已清零
selftest ok

$ python3 scripts/subtitle_hans.py demo -o hs_demo
已写出示例：hs_demo/raw.srt（虚构字幕，简繁混用）

$ python3 scripts/subtitle_hans.py scan hs_demo/raw.srt -o hs_out
字幕 7 条，含繁体字 3 条、含简体专用字 4 条，可转换 3 条，另有 1 处只标记
  第 2 条 繁转简：這個軟體可以自動產生字幕 → 这个软体可以自动产生字幕
  第 4 条 繁转简：點擊設定頁面，選擇輸出格式 → 点击设定页面，选择输出格式
  第 6 条 繁转简：乾淨的錄音更容易識別 → 乾淨的录音更容易识別
  标记 第 6 条：含 乾：一个繁体字对应多个简体读法，没有自动转换，请人工确认
明细见 hs_out/changes.csv、flags.csv

$ python3 scripts/subtitle_hans.py fix hs_demo/raw.srt -o hs_out
字幕 7 条，含繁体字 3 条、含简体专用字 4 条，可转换 3 条，另有 1 处只标记
  第 2 条 繁转简：這個軟體可以自動產生字幕 → 这个软体可以自动产生字幕
  第 4 条 繁转简：點擊設定頁面，選擇輸出格式 → 点击设定页面，选择输出格式
  第 6 条 繁转简：乾淨的錄音更容易識別 → 乾淨的录音更容易识別
  标记 第 6 条：含 乾：一个繁体字对应多个简体读法，没有自动转换，请人工确认
明细见 hs_out/changes.csv、flags.csv
已写出 hs_out/fixed.srt（7 条）；原文件未改动

$ python3 scripts/subtitle_hans.py verify hs_demo/raw.srt -o hs_out
核对通过：fixed.srt 共 7 条，与重新转换一致，所有起止时间不变，表内繁体字已清零

$ cat hs_out/fixed.srt
1
00:00:00,000 --> 00:00:02,500
大家好，欢迎来到今天的教程。

2
00:00:02,600 --> 00:00:05,500
这个软体可以自动产生字幕

3
00:00:05,600 --> 00:00:08,500
导出之前请检查时间轴。

4
00:00:08,600 --> 00:00:12,000
点击设定页面，选择输出格式

5
00:00:12,100 --> 00:00:15,000
最后保存文件，谢谢大家

6
00:00:15,100 --> 00:00:18,000
乾淨的录音更容易识別

7
00:00:18,100 --> 00:00:21,000
这一条只有简体字

$ cat hs_out/changes.csv
cue,action,before,after,reason
2,繁转简,這個軟體可以自動產生字幕,这个软体可以自动产生字幕,转换 6 种繁体字：個動產軟這體
4,繁转简,點擊設定頁面，選擇輸出格式,点击设定页面，选择输出格式,转换 7 种繁体字：擇擊設輸選頁點
6,繁转简,乾淨的錄音更容易識別,乾淨的录音更容易识別,转换 2 种繁体字：識錄

$ cat hs_out/flags.csv
cue,text,note
6,乾淨的錄音更容易識別,含 乾：一个繁体字对应多个简体读法，没有自动转换，请人工确认

$ cat hs_out/report.md
# 字幕简繁统一报告

字幕 7 条；含繁体字的 3 条，含简体专用字的 4 条；转换 3 条，另有 1 处只标记。

这份字幕简繁混用：既有繁体字条目，也有简体专用字条目。

- 第 2 条 繁转简：這個軟體可以自動產生字幕 → 这个软体可以自动产生字幕
- 第 4 条 繁转简：點擊設定頁面，選擇輸出格式 → 点击设定页面，选择输出格式
- 第 6 条 繁转简：乾淨的錄音更容易識別 → 乾淨的录音更容易识別
- 第 6 条 标记“乾淨的錄音更容易識別”：含 乾：一个繁体字对应多个简体读法，没有自动转换，请人工确认

只转换内置对照表里一对一的常见繁体字，不是完整的繁简转换器；表外的繁体字不会被转换，一字多读的字、日文和韩文条目只标记。字幕时间不变，原字幕没有被修改。
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 编辑器里全文替换 | 在线繁简转换器 | 本技能 |
|---|---|---|---|
| 知道改了哪几条 | 不知道 | 不知道 | `changes.csv` 逐条记录改前改后 |
| 一字多读的字 | 一律替换，可能改错 | 按词典猜 | 只标记，由你决定 |
| 时间轴 | 不涉及，但复制粘贴时易出错 | 通常要整段粘贴 | 一律不变，`verify` 核对 |
| 字幕是否上传 | 本地 | 通常要上传文字 | 本地运行，不联网 |
| 转换范围 | 取决于你的替换表 | 较完整 | 只覆盖内置常见字，表外需通读 |

## 常见问题（FAQ）

**Whisper 字幕繁体变简体怎么转？**
把字幕保存成 SRT 或 WebVTT，运行 `fix`。对照表内的繁体字会转成简体并写到 `fixed.srt`，改前改后记在 `changes.csv`；表外的繁体字需要通读补漏。

**识别字幕为什么会简繁混杂？**
识别模型训练数据里两种字形都有，输出的字形并不稳定，同一句话里也可能前后不一致。本技能先 `scan` 告诉你混了多少条，再统一。

**SRT 繁体转简体会改时间轴吗？**
不会。`fix` 只改字幕文字，条数和每个起止时间保持不变，`verify` 会逐条核对。

**字幕简繁混用检查能查出所有繁体字吗？**
不能保证。脚本只认内置对照表里的常见字，表外的繁体字不会被识别和转换，所以交付前仍要通读或抽查。

**“乾”“著”这类字为什么不自动转？**
一个繁体字对应多个简体读法，自动转换可能改错，所以整条只标记，由你根据上下文决定。

**日文或韩文字幕能用吗？**
含日文假名或韩文的条目整条不动，只标记；本技能只处理中文字幕的字形。

**要 Key 吗？**
统一字幕不需要 Key、不联网；只有用官方客户端把音频识别成字幕时才需要。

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

- 只转换内置对照表里一对一的常见繁体字，不是完整的繁简转换器，也不处理两岸用词差异。
- 一字多读的字、日文和韩文条目只标记，是否改写由你决定。
- 简体字形和繁体字形相同的字无法区分，`scan` 的“含简体专用字”只统计明显的简体字。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）。
- 示例字幕是虚构的；文中第三方文章来自公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-punct-style：统一字幕标点和重复符号
- subtitle-cjk-spacing：统一字幕中英文数字之间的空格
- subtitle-number-style：统一字幕里数字的写法
- subtitle-repair：修复字幕格式和时间轴错误
- subtitle-translation-check：翻译字幕与原文对照核对

**关键词**：字幕简繁统一、Whisper字幕繁体变简体怎么转、识别字幕简繁混杂、字幕繁体转简体、SRT繁体转简体、subtitle traditional to simplified Chinese
