---
name: "subtitle-case-unify"
description: "字幕英文大小写统一、识别字幕里ChatGPT大小写不一致怎么改、SRT品牌名缩写统一写法的文字技能：给做口播、教程、产品和课程视频字幕的人用，解决“同一个品牌名在字幕里一会儿chatgpt一会儿ChatGPT”“mp4、Srt、wifi写法五花八门”的返工；`scan` 列出会统一的条目和每个词出现过的写法，`fix` 按脚本内置词表和你自备的术语表把词改成规范写法并写出 `fixed.srt`，所有起止时间不变；整句全大写的英文只写进 `flags.csv`，不替你改；`verify` 核对结果与重新统一一致。只改词表里的词，不是拼写检查，词表外的写法不会被改，品牌名读音错误请用术语核对技能处理；本地只用 Python 3.9+ 标准库，无需显卡，不联网。Unify brand-name and acronym case in subtitles."
version: "1.0.0"
display_name: "字幕英文大小写统一｜识别字幕品牌名缩写写法一键规范"
display_name_en: "Subtitle Case Unify"
description_zh: "字幕英文大小写统一：把识别字幕里chatgpt、Github这类写法不一致的品牌名和缩写按词表改成规范写法，全大写整句只标记，时间轴不变，不改原文件，词表外不改，离线可试跑。"
description_en: "Subtitle English case unify: rewrite brand names and acronyms that speech recognition spells inconsistently (chatgpt, Github, IPHONE, mp4) to one canonical form using a built-in list plus your own terms file, flag all-caps lines, keep every timestamp unchanged, never modify the input file. Not a spell checker. Runs offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕英文大小写统一", "识别字幕ChatGPT大小写不一致怎么改", "SRT品牌名缩写统一写法", "字幕英文专有名词大小写", "字幕术语词表统一", "AI字幕校对品牌名", "语音识别字幕校对", "subtitle brand name capitalization", "fix chatgpt Github case in SRT subtitles", "subtitle glossary case consistency"]
---

# 字幕英文大小写统一

![字幕英文大小写统一：识别字幕品牌名缩写写法一键规范](assets/cover.png)

字幕英文大小写统一是给做口播、教程、产品和课程视频字幕的人用的文字技能：解决语音识别字幕里同一个品牌名或缩写大小写写法不一致的返工，把词表内的词统一成规范写法，整句全大写只标记，时间轴一律不变，原文件一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。统一字幕本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

字幕英文大小写统一 = 一份 SRT 或 WebVTT + 可选术语表 + `subtitle_case.py fix` → `fixed.srt`（词表内的词已统一成规范写法）、`changes.csv`（改了哪几条、改前改后）、`styles.csv`（每个词出现过哪些写法）、`flags.csv`（只标记不改的条目）和汇总 `report.md`。脚本不联网，不改原字幕，不改任何时间，最终以人工通读为准。

## 为什么要单独统一字幕里的英文大小写

语音识别对品牌名和缩写的大小写没有固定习惯：同一条视频里，ChatGPT 可能写成 chatgpt，GitHub 写成 Github，mp4 写成 MP4 又写成 Mp4。2026 年 12 月 20 日 CocoLoop 社区有文章建议给品牌连续做短视频时先维护一份词表，再对照音频校对 SRT；同日一篇韩文文章把“大小写、空格不一致”列为自动字幕的常见麻烦；12 月 19 日一篇豆包粗剪教程把“英文缩写大小写混乱”列为需要批量纠偏的问题，并建议用词边界精准替换以免误伤普通单词。以上是第三方文章的说法，不是本技能的实测。

用编辑器逐个查找替换既慢又容易漏，也容易误伤。本技能用词边界匹配，先 `scan` 给出清单和各词的写法分布，再 `fix` 写到新文件。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做产品和电商短视频的人 | 同一个品牌名连续几十条字幕都拼法不一，先统一写法再压制 |
| 做教程和课程视频的人 | 软件名、文件格式、接口名大小写统一，让观众能直接搜到 |
| 做口播和访谈字幕的人 | 识别结果里 chatgpt、github、iphone 满屏小写，交稿前统一 |
| 维护系列视频的团队 | 用自备术语表固定每个系列的专有名词写法，多人协作时不再各写各的 |

和同类技能的分工：subtitle-glossary-check 查术语是否被识别成了别的词；subtitle-punct-style 统一标点；subtitle-cjk-spacing 统一中英文数字之间的空格；subtitle-number-style 统一数字写法。**字幕英文大小写统一只处理英文词的大小写：把词表里的词统一成规范写法。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕文件，可选术语表 `--terms` | `fixed.srt`：词表内的词统一成规范写法，条数和时间不变 |
| 命令：`scan` 只扫、`fix` 统一、`verify` 核对、`demo` 示例、`transcribe` 识别 | `changes.csv`：第几条、改前、改后；`styles.csv`：每个词出现过的写法和次数 |
| 原字幕不改 | `flags.csv`：整句全大写的条目；`report.md`：汇总 |

处理规则：内置词表只放写法固定、很少与普通英文单词重名的品牌名和缩写；你的术语表每行一个规范写法，以 # 开头的行是注释；匹配不分大小写但要求前后不是字母数字，所以不会改到单词内部；wifi、chat gpt、you tube 这类拆写或连写按内置别名统一。整句只有英文且全部大写的条目只标记，不自动改。词表外的词一律不改，这是已知限制，不是拼写检查。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_case.py selftest
python3 scripts/subtitle_case.py demo -o cs_demo
python3 scripts/subtitle_case.py scan cs_demo/raw.srt -o cs_out --terms cs_demo/terms.txt
python3 scripts/subtitle_case.py fix cs_demo/raw.srt -o cs_out --terms cs_demo/terms.txt
python3 scripts/subtitle_case.py verify cs_demo/raw.srt -o cs_out --terms cs_demo/terms.txt
cat cs_out/styles.csv
```

示例字幕是虚构的：有 chatgpt、github、Github、IPHONE、ipad、mp4、Srt、wifi，还有整句全大写的一条，用来展示统一与只标记。正式使用把示例换成你自己的文件和术语表：

```bash
python3 scripts/subtitle_case.py fix 我的字幕.srt -o cs_out --terms 我的术语表.txt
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
python3 scripts/subtitle_case.py fix 识别结果.srt -o cs_out
```

## 分步工作流

![字幕英文大小写统一工作流](assets/workflow.png)

1. **准备**：拿到字幕 SRT 或 WebVTT，确认是 UTF-8；需要时把本系列的专有名词写成术语表，每行一个。
2. **scan 扫描**：看 `report.md` 和 `styles.csv`，知道有几条要改、每个词出现过哪些写法。
3. **fix 统一**：写出 `fixed.srt`，看 `changes.csv` 确认每处改前改后。
4. **处理标记**：按 `flags.csv` 的条号人工决定全大写整句是否改成正常大小写。
5. **通读抽查**：词表外的词不会被改，通读 `fixed.srt`，把漏掉的新词补进术语表再跑一遍。
6. **verify 核对**：确认 `fixed.srt` 与重新统一一致、所有起止时间不变、词表内的词写法已规范，再随交付留档。

## 场景示例

**场景一：产品视频品牌名统一。** 示例字幕 7 条，`scan` 报告 5 条需要统一：chatgpt→ChatGPT，github 和 Github→GitHub，IPHONE→iPhone，ipad→iPad，mp4→MP4，Srt→SRT，wifi→Wi-Fi；`styles.csv` 显示 ChatGPT 出现了两种写法。`fix` 之后其余条目和全部时间不变。

**场景二：自备术语表与全大写整句。** 术语表里写一行 CapCut，下次字幕里的 capcut 就会统一成 CapCut。第 6 条整句 SUBSCRIBE NOW AND SHARE 是全大写，脚本只写进 `flags.csv`，由你决定是保留强调还是改成正常大小写。这正是本技能说明限制的原因：它帮你省掉大部分机械替换，而不是代替通读。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份字幕里品牌名大小写乱了，帮我统一” | 运行 `fix`，汇报改了几条、标记了几条，并说明词表外的词需要通读 |
| “先看看这份字幕里 ChatGPT 有几种写法” | 运行 `scan`，读 `styles.csv` 汇报各写法的次数 |
| “改完检查一下有没有动时间” | 运行 `verify`，汇报是否通过 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_case.py selftest
已写出示例：/tmp/tmpj9_ss5hr/raw.srt、terms.txt（虚构字幕，英文大小写不统一）
字幕 7 条，可统一写法 5 条，另有 1 处只标记
  第 1 条：今天用 chatgpt 帮忙写口播稿 → 今天用 ChatGPT 帮忙写口播稿
  第 2 条：素材放在 github 上，下载 Github 仓库 → 素材放在 GitHub 上，下载 GitHub 仓库
  第 3 条：手机用 IPHONE 和 ipad 都可以 → 手机用 iPhone 和 iPad 都可以
  第 4 条：导出 mp4 和 Srt 两个文件 → 导出 MP4 和 SRT 两个文件
  第 5 条：家里的 wifi 比较慢 → 家里的 Wi-Fi 比较慢
  标记 第 6 条：整句英文全大写，像是识别出的喊话或标题，是否改成正常大小写请人工确认
明细见 /tmp/tmpj9_ss5hr/o/changes.csv、flags.csv、styles.csv
已写出 /tmp/tmpj9_ss5hr/o/fixed.srt（7 条）；原文件未改动
核对通过：fixed.srt 共 7 条，与重新统一一致，所有起止时间不变，词表内的词写法已规范
selftest ok

$ python3 scripts/subtitle_case.py demo -o cs_demo
已写出示例：cs_demo/raw.srt、terms.txt（虚构字幕，英文大小写不统一）

$ python3 scripts/subtitle_case.py scan cs_demo/raw.srt -o cs_out --terms cs_demo/terms.txt
字幕 7 条，可统一写法 5 条，另有 1 处只标记
  第 1 条：今天用 chatgpt 帮忙写口播稿 → 今天用 ChatGPT 帮忙写口播稿
  第 2 条：素材放在 github 上，下载 Github 仓库 → 素材放在 GitHub 上，下载 GitHub 仓库
  第 3 条：手机用 IPHONE 和 ipad 都可以 → 手机用 iPhone 和 iPad 都可以
  第 4 条：导出 mp4 和 Srt 两个文件 → 导出 MP4 和 SRT 两个文件
  第 5 条：家里的 wifi 比较慢 → 家里的 Wi-Fi 比较慢
  标记 第 6 条：整句英文全大写，像是识别出的喊话或标题，是否改成正常大小写请人工确认
明细见 cs_out/changes.csv、flags.csv、styles.csv

$ python3 scripts/subtitle_case.py fix cs_demo/raw.srt -o cs_out --terms cs_demo/terms.txt
字幕 7 条，可统一写法 5 条，另有 1 处只标记
  第 1 条：今天用 chatgpt 帮忙写口播稿 → 今天用 ChatGPT 帮忙写口播稿
  第 2 条：素材放在 github 上，下载 Github 仓库 → 素材放在 GitHub 上，下载 GitHub 仓库
  第 3 条：手机用 IPHONE 和 ipad 都可以 → 手机用 iPhone 和 iPad 都可以
  第 4 条：导出 mp4 和 Srt 两个文件 → 导出 MP4 和 SRT 两个文件
  第 5 条：家里的 wifi 比较慢 → 家里的 Wi-Fi 比较慢
  标记 第 6 条：整句英文全大写，像是识别出的喊话或标题，是否改成正常大小写请人工确认
明细见 cs_out/changes.csv、flags.csv、styles.csv
已写出 cs_out/fixed.srt（7 条）；原文件未改动

$ python3 scripts/subtitle_case.py verify cs_demo/raw.srt -o cs_out --terms cs_demo/terms.txt
核对通过：fixed.srt 共 7 条，与重新统一一致，所有起止时间不变，词表内的词写法已规范

$ cat cs_out/fixed.srt
1
00:00:00,000 --> 00:00:02,500
今天用 ChatGPT 帮忙写口播稿

2
00:00:02,600 --> 00:00:05,500
素材放在 GitHub 上，下载 GitHub 仓库

3
00:00:05,600 --> 00:00:08,500
手机用 iPhone 和 iPad 都可以

4
00:00:08,600 --> 00:00:12,000
导出 MP4 和 SRT 两个文件

5
00:00:12,100 --> 00:00:15,000
家里的 Wi-Fi 比较慢

6
00:00:15,100 --> 00:00:18,000
SUBSCRIBE NOW AND SHARE

7
00:00:18,100 --> 00:00:21,000
已经是规范的 ChatGPT 写法

$ cat cs_out/changes.csv
cue,action,before,after,reason
1,统一写法,今天用 chatgpt 帮忙写口播稿,今天用 ChatGPT 帮忙写口播稿,chatgpt→ChatGPT
2,统一写法,素材放在 github 上，下载 Github 仓库,素材放在 GitHub 上，下载 GitHub 仓库,github→GitHub；Github→GitHub
3,统一写法,手机用 IPHONE 和 ipad 都可以,手机用 iPhone 和 iPad 都可以,IPHONE→iPhone；ipad→iPad
4,统一写法,导出 mp4 和 Srt 两个文件,导出 MP4 和 SRT 两个文件,mp4→MP4；Srt→SRT
5,统一写法,家里的 wifi 比较慢,家里的 Wi-Fi 比较慢,wifi→Wi-Fi

$ cat cs_out/styles.csv
term,forms_found,status
ChatGPT,ChatGPT×1 / chatgpt×1,写法不一致
GitHub,Github×1 / github×1,写法不一致
MP4,mp4×1,写法不一致
SRT,Srt×1,写法不一致
Wi-Fi,wifi×1,写法不一致
iPad,ipad×1,写法不一致
iPhone,IPHONE×1,写法不一致

$ cat cs_out/flags.csv
cue,text,note
6,SUBSCRIBE NOW AND SHARE,整句英文全大写，像是识别出的喊话或标题，是否改成正常大小写请人工确认

$ cat cs_out/report.md
# 字幕英文大小写统一报告

字幕 7 条；统一写法 5 条；标记 1 处；词表内出现 7 个词。

- 第 1 条：今天用 chatgpt 帮忙写口播稿 → 今天用 ChatGPT 帮忙写口播稿
- 第 2 条：素材放在 github 上，下载 Github 仓库 → 素材放在 GitHub 上，下载 GitHub 仓库
- 第 3 条：手机用 IPHONE 和 ipad 都可以 → 手机用 iPhone 和 iPad 都可以
- 第 4 条：导出 mp4 和 Srt 两个文件 → 导出 MP4 和 SRT 两个文件
- 第 5 条：家里的 wifi 比较慢 → 家里的 Wi-Fi 比较慢
- 第 6 条 标记“SUBSCRIBE NOW AND SHARE”：整句英文全大写，像是识别出的喊话或标题，是否改成正常大小写请人工确认

只改内置词表和你提供的术语表里的词，不是拼写检查，表外的词不会被改。字幕时间不变，原字幕没有被修改。
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 编辑器里逐个查找替换 | 字幕软件的全局替换 | 本技能 |
|---|---|---|---|
| 知道改了哪几条 | 不知道 | 取决于软件 | `changes.csv` 逐条记录改前改后 |
| 写法分布 | 要自己数 | 通常没有 | `styles.csv` 列出每个词的各种写法和次数 |
| 误伤单词内部 | 容易 | 取决于设置 | 词边界匹配，不改单词内部 |
| 时间轴 | 不涉及 | 不涉及 | 一律不变，`verify` 核对 |
| 字幕是否上传 | 本地 | 本地 | 本地运行，不联网 |
| 改动范围 | 取决于你输入的词 | 取决于你输入的词 | 内置词表加自备术语表，表外不改 |

## 常见问题（FAQ）

**识别字幕里 ChatGPT 大小写不一致怎么改？**
把字幕保存成 SRT 或 WebVTT，运行 `fix`。内置词表里的 ChatGPT 会统一成规范写法，改前改后记在 `changes.csv`。你自己的专有名词写进术语表，用 `--terms` 带上。

**SRT 里品牌名缩写统一写法会改时间轴吗？**
不会。`fix` 只改字幕文字，条数和每个起止时间保持不变，`verify` 会逐条核对。

**字幕里英文专有名词大小写能全自动改对吗？**
不能保证。脚本只认内置词表和你的术语表里的词，表外的词不会被改，所以交付前仍要通读或抽查。

**会不会把普通英文单词改错？**
匹配要求前后不是字母数字，不会改到单词内部；内置词表只放很少与普通单词重名的词。你往术语表里加词时请避开 apple、word 这类常见单词。

**整句全大写的英文为什么不自动改？**
全大写可能是刻意强调的标题或喊话，自动改会破坏原意，所以只标记，由你决定。

**品牌名被识别成了别的词怎么办？**
那是识别错误，不是大小写问题，请用 subtitle-glossary-check 这类术语核对技能处理；本技能只统一写法。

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

- 只改内置词表和你的术语表里的词，不是拼写检查，也不会纠正读音识别错误。
- 匹配不分大小写，术语表里的词请写成你想要的规范写法；词边界以字母和数字为准，中文紧挨着英文也会被识别。
- 整句全大写的条目只标记，是否改写由你决定。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）。
- 示例字幕是虚构的；文中第三方文章来自公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-glossary-check：核对字幕术语是否被识别成别的词
- subtitle-punct-style：统一字幕标点和重复符号
- subtitle-cjk-spacing：统一字幕中英文数字之间的空格
- subtitle-number-style：统一字幕里数字的写法
- subtitle-hans-unify：统一字幕里的简繁字形

**关键词**：字幕英文大小写统一、识别字幕ChatGPT大小写不一致怎么改、SRT品牌名缩写统一写法、字幕英文专有名词大小写、subtitle brand name capitalization
