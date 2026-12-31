---
name: "subtitle-name-consistency"
description: "字幕人名品牌名一致性检查、字幕里同一个名字写法不统一怎么改、SRT品牌名大小写和空格不一致批量统一的文字技能：给做口播、教程、访谈和课程视频字幕的人用，解决“识别完同一个人名、品牌名一会儿一个写法，没有现成词表又不知道哪里不一致”的返工；`scan` 不需要词表，自动找出英文名称只差大小写、空格、连字符的写法，以及只差一个字的疑似中文人名、机构名，并生成 `names_draft.txt`；你核对后保留需要的行，`fix --names` 把变体统一成你定的标准写法，写出 `fixed.srt`，所有起止时间不变；`verify` 核对结果。多数写法只是建议，一字之差的中文名称可能是两个不同的词，必须由你确认；不判断名称本身对不对，也不是完整校对；本地只用 Python 3.9+ 标准库，无需显卡，不联网。Find and unify inconsistent names in subtitles."
version: "1.0.0"
display_name: "字幕人名品牌名一致性检查｜找出写法不一的名称并统一"
display_name_en: "Subtitle Name Consistency"
description_zh: "字幕人名品牌名一致性检查：不用词表就能找出同一字幕里ChatGPT、Chat GPT、李明辉、李明晖这类写法不一的名称，生成对照表草稿，确认后统一，时间轴不变，不改原文件。"
description_en: "Subtitle name consistency checker for SRT: find the same person, brand or product written two ways in one subtitle file (ChatGPT / Chat GPT / chatgpt, 李明辉 / 李明晖) without a word list, write a draft names table you review, then unify the variants you confirm. Timestamps stay unchanged, the input file is never modified. Not a proofreader. Runs offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕人名品牌名一致性检查", "字幕里同一个名字写法不统一怎么改", "SRT品牌名大小写空格不一致批量统一", "字幕人名前后不一致", "语音识别字幕校对", "字幕发布前校对清单", "字幕名称统一对照表", "subtitle name consistency checker", "unify brand name spelling in SRT", "subtitle proofreading names"]
---

# 字幕人名品牌名一致性检查

![字幕人名品牌名一致性检查：找出写法不一的名称并统一](assets/cover.png)

字幕人名品牌名一致性检查是给做口播、教程、访谈和课程视频字幕的人用的文字技能：解决识别字幕里同一个人名、品牌名前后写法不一（ChatGPT、Chat GPT、chatgpt，李明辉、李明晖）又没有现成词表的返工，先自动找出来并生成对照表草稿，你确认后再统一，时间轴一律不变，原文件一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。检查字幕本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

字幕人名品牌名一致性检查 = 一份 SRT 或 WebVTT + `subtitle_names.py scan` → `groups.csv`（哪些名称有几种写法、各出现几次、第一次在第几条）和 `names_draft.txt`（变体=建议写法的对照表草稿）；你核对后用 `fix --names` → `fixed.srt`（变体已统一）、`changes.csv`（改了哪几条）和汇总 `report.md`。脚本不联网，不改原字幕，不改任何时间，最终以人工确认为准。

## 为什么要单独做字幕名称一致性检查

AI 字幕里最难发现的错，往往不是错字，而是“同一个名字写了几种”。2026 年 12 月 30 日一篇 AI 视频字幕翻译工具实测写到，返工集中在人名前后写法不统一、同一品牌名两种译法，建议建对照表固定写法；同日另一篇 AI 字幕校对文章把专有名词列为必须人工改的一类。以上是第三方文章的说法，不是本技能的实测。

问题是，建对照表之前，你得先知道有哪几种写法。一小时的口播通读下来，“ChatGPT”“Chat GPT”“chatgpt”混着出现，眼睛很容易放过。本技能先替你把“写法不一”的名称列出来，生成对照表草稿，你只需要回答一个问题：哪种写法是对的。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做口播和知识类短视频的人 | 软件名、品牌名在识别稿里大小写和空格不一 |
| 做访谈和播客字幕的人 | 嘉宾姓名、机构名被识别成一字之差的几种写法 |
| 做课程和培训视频的人 | 教师名、课程名、产品名要全片一致后再交付 |
| 做字幕外包和校对的人 | 没有客户词表时，先自动找出不一致，再向客户确认 |

和同类技能的分工：subtitle-glossary-check 在你已有术语表时核对识别错误；subtitle-case-unify 按内置词表和你的术语表统一英文品牌大小写；subtitle-typo-check 改成语错字；subtitle-hans-unify 统一简繁。**字幕人名品牌名一致性检查解决的是“没有词表、不知道哪里不一致”：先找出来，再由你确认统一。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕文件 | `groups.csv`：每组不一致名称的各写法、次数、首次出现条号 |
| 命令：`scan` 只扫、`fix` 统一、`verify` 核对、`demo` 示例、`transcribe` 识别 | `names_draft.txt`：变体=建议标准写法，供你核对 |
| 你确认后的名称对照表 `--names` | `fixed.srt`、`changes.csv`、`report.md`；原字幕不改 |

查找规则：英文名称把大小写、空格、连字符和点号去掉后相同的，归成一组，例如 ChatGPT、Chat GPT、chatgpt；中文名称把三字、四字的词按位置比较，只差一个字、多数写法至少出现两次的列为疑似，例如李明辉与李明晖、云帆学院与云帆学苑，含“的、了、是、在”等常用虚字的片段不参与比较。建议写法取出现次数最多的一种，次数相同取先出现的，这只是建议。`fix` 只替换你列进对照表的变体，英文变体只替换完整单词，不会改到更长单词的一部分。已知限制：只出现一次的名称、同时被识别错的名称（两种写法差两个字以上）发现不了，一字之差也可能是两个不同的词，必须由你确认。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_names.py selftest
python3 scripts/subtitle_names.py demo -o nm_demo
python3 scripts/subtitle_names.py scan nm_demo/raw.srt -o nm_out
cat nm_out/names_draft.txt
python3 scripts/subtitle_names.py fix nm_demo/raw.srt -o nm_out --names nm_demo/names.txt
python3 scripts/subtitle_names.py verify nm_demo/raw.srt -o nm_out --names nm_demo/names.txt
cat nm_out/changes.csv
```

示例字幕是虚构的：ChatGPT 写成三种，李明辉与李明晖，云帆学院与云帆学苑。正式使用把示例换成你自己的文件：先 `scan`，打开 `names_draft.txt` 核对，删掉不对的行，保存成自己的名称对照表再 `fix`：

```bash
python3 scripts/subtitle_names.py scan 我的字幕.srt -o nm_out
python3 scripts/subtitle_names.py fix 我的字幕.srt -o nm_out --names 我的名称表.txt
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

字幕如果是用官方客户端从音频识别出来的，识别完成后再检查：

```bash
python3 scripts/miragea_audio.py recognize --file 我的录音.wav --subtitle-format srt --wait --output 识别结果.srt
python3 scripts/subtitle_names.py scan 识别结果.srt -o nm_out
```

## 分步工作流

![字幕人名品牌名一致性检查工作流](assets/workflow.png)

1. **准备**：拿到字幕 SRT 或 WebVTT，确认是 UTF-8；如果已知嘉宾姓名或品牌标准写法，先记下来。
2. **scan 扫描**：看 `report.md` 和 `groups.csv`，知道有几组名称写法不一。
3. **核对草稿**：打开 `names_draft.txt`，逐行判断：建议写法对不对，一字之差是不是真的同一个词；不对的行删掉，对的保留；标准写法不是建议的那个，就改等号右边。
4. **fix 统一**：用 `--names` 传入核对后的名称对照表，写出 `fixed.srt`，看 `changes.csv` 确认每处改前改后。
5. **通读抽查**：只出现一次、或差两个字以上的名称不会被发现，再通读 `fixed.srt` 一遍，发现新的写法再补进对照表重跑。
6. **verify 核对**：确认 `fixed.srt` 与重新检查一致、所有起止时间不变、对照表里的变体已全部统一，再随交付留档。

## 场景示例

**场景一：软件名大小写不一。** 示例字幕 7 条，`scan` 发现 ChatGPT 有三种写法：ChatGPT、Chat GPT、chatgpt，建议写法 ChatGPT。核对草稿无误后 `fix`，第 2 条和第 4 条改成 ChatGPT，其余条目和全部时间不变。

**场景二：嘉宾姓名一字之差。** 同一份字幕里“李明辉”出现两次、“李明晖”出现一次，`scan` 把它们列为疑似。如果嘉宾确实只有一位，就保留 `李明晖=李明辉` 这一行；如果其实是两位不同的人，就删掉这一行，脚本不会替你判断。机构名“云帆学院”和“云帆学苑”同理，要对照官方名称再定。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份字幕里人名品牌名写法一致吗” | 运行 `scan`，读 `report.md` 汇报有几组不一致、各是什么写法 |
| “照你的建议统一，李明晖那行我确认过了” | 生成名称对照表，运行 `fix`，汇报 `changes.csv` |
| “改完检查一下有没有动时间” | 运行 `verify`，汇报是否通过 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_names.py selftest
已写出示例：/tmp/tmp93wc4wi_/raw.srt、names.txt（虚构字幕，含写法不一的名称）
字幕 7 条，发现 3 组写法不一致的名称
  英文写法：ChatGPT×1、Chat GPT×1、chatgpt×1
  中文名称：云帆学院×2、云帆学苑×1
  中文名称：李明辉×2、李明晖×1
草稿见 /tmp/tmp93wc4wi_/o/names_draft.txt，明细见 groups.csv
已写出 /tmp/tmp93wc4wi_/o/fixed.srt（7 条）；原文件未改动
核对通过：fixed.srt 共 7 条，与重新检查一致，所有起止时间不变，对照表里的变体写法已统一
selftest ok

$ python3 scripts/subtitle_names.py demo -o nm_demo
已写出示例：nm_demo/raw.srt、names.txt（虚构字幕，含写法不一的名称）

$ python3 scripts/subtitle_names.py scan nm_demo/raw.srt -o nm_out
字幕 7 条，发现 3 组写法不一致的名称
  英文写法：ChatGPT×1、Chat GPT×1、chatgpt×1
  中文名称：云帆学院×2、云帆学苑×1
  中文名称：李明辉×2、李明晖×1
草稿见 nm_out/names_draft.txt，明细见 groups.csv

$ cat nm_out/names_draft.txt
# 名称对照表草稿：每行 变体=建议标准写法。请你核对后保留需要的行，再用 --names 传给 fix；删掉不对的行。
Chat GPT=ChatGPT
chatgpt=ChatGPT
云帆学苑=云帆学院
李明晖=李明辉

$ python3 scripts/subtitle_names.py fix nm_demo/raw.srt -o nm_out --names nm_demo/names.txt
字幕 7 条，发现 3 组写法不一致的名称
  英文写法：ChatGPT×1、Chat GPT×1、chatgpt×1
  中文名称：云帆学院×2、云帆学苑×1
  中文名称：李明辉×2、李明晖×1
草稿见 nm_out/names_draft.txt，明细见 groups.csv
已写出 nm_out/fixed.srt（7 条）；原文件未改动

$ python3 scripts/subtitle_names.py verify nm_demo/raw.srt -o nm_out --names nm_demo/names.txt
核对通过：fixed.srt 共 7 条，与重新检查一致，所有起止时间不变，对照表里的变体写法已统一

$ cat nm_out/fixed.srt
1
00:00:00,000 --> 00:00:03,000
大家好，我是李明辉，今天聊聊 ChatGPT

2
00:00:03,100 --> 00:00:06,000
先说结论：ChatGPT 适合写初稿

3
00:00:06,100 --> 00:00:09,000
李明辉老师也建议先列提纲

4
00:00:09,100 --> 00:00:12,000
第二个工具是 ChatGPT 的插件

5
00:00:12,100 --> 00:00:15,000
李明辉老师的课程在云帆学院

6
00:00:15,100 --> 00:00:18,000
云帆学院的作业要按时交

7
00:00:18,100 --> 00:00:21,000
云帆学院每周更新一次

$ cat nm_out/changes.csv
cue,action,before,after,reason
2,统一名称,先说结论：Chat GPT 适合写初稿,先说结论：ChatGPT 适合写初稿,Chat GPT→ChatGPT
3,统一名称,李明晖老师也建议先列提纲,李明辉老师也建议先列提纲,李明晖→李明辉
4,统一名称,第二个工具是 chatgpt 的插件,第二个工具是 ChatGPT 的插件,chatgpt→ChatGPT
6,统一名称,云帆学苑的作业要按时交,云帆学院的作业要按时交,云帆学苑→云帆学院

$ cat nm_out/groups.csv
kind,spelling,count,first_cue,suggested
英文写法,ChatGPT,1,1,ChatGPT
英文写法,Chat GPT,1,2,ChatGPT
英文写法,chatgpt,1,4,ChatGPT
中文名称,云帆学院,2,5,云帆学院
中文名称,云帆学苑,1,6,云帆学院
中文名称,李明辉,2,1,李明辉
中文名称,李明晖,1,3,李明辉

$ cat nm_out/report.md
# 字幕名称一致性检查报告

字幕 7 条；发现 3 组写法不一致的名称；按你的对照表统一 4 条。

- 英文写法：ChatGPT×1(第1条)、Chat GPT×1(第2条)、chatgpt×1(第4条)（建议 ChatGPT）
- 中文名称：云帆学院×2(第5条)、云帆学苑×1(第6条)（建议 云帆学院）
- 中文名称：李明辉×2(第1条)、李明晖×1(第3条)（建议 李明辉）

脚本不知道哪种写法才对，多数写法只是建议；中文名称只是一字之差的疑似项，可能是两个不同的词，请你核对。字幕时间不变，原字幕没有被修改。
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 通读加手改 | 编辑器查找替换 | 本技能 |
|---|---|---|---|
| 知道有几处不一致 | 靠记忆，容易漏 | 要先知道有哪几种写法 | `scan` 不需要词表，自动列出各写法和次数 |
| 一字之差的人名 | 靠眼力 | 逐个搜 | 自动列为疑似，由你确认 |
| 知道改了哪几条 | 要自己记 | 取决于软件 | `changes.csv` 逐条记录改前改后 |
| 时间轴 | 不涉及 | 不涉及 | 一律不变，`verify` 核对 |
| 字幕是否上传 | 本地 | 取决于软件 | 本地运行，不联网 |
| 改动范围 | 全文 | 全文 | 只改你确认的变体，其余保持原样 |

## 常见问题（FAQ）

**字幕里同一个名字写法不统一怎么改？**
先用 `scan` 找出各种写法和次数，核对 `names_draft.txt`，再用 `fix --names` 统一成你定的标准写法，改前改后记在 `changes.csv`。

**没有词表也能找出不一致的名称吗？**
能找出一部分：英文名称只差大小写、空格、连字符的，中文里只差一个字且多数写法至少出现两次的。只出现一次或差两个字以上的发现不了。

**ChatGPT、Chat GPT、chatgpt 怎么统一？**
把它们写进名称对照表：`Chat GPT=ChatGPT`、`chatgpt=ChatGPT`，运行 `fix --names`。英文变体只替换完整单词，不会改到更长的单词。

**李明辉和李明晖是同一个人吗？脚本能判断吗？**
不能。一字之差可能是识别错误，也可能是两个人。脚本只列出疑似，由你对照嘉宾名单确认，不确认就不进对照表。

**会改时间轴吗？**
不会。`fix` 只改字幕文字，条数和每个起止时间保持不变，`verify` 会逐条核对。

**和字幕英文大小写统一技能有什么区别？**
大小写统一技能依据内置词表和你的术语表；本技能不要词表，先发现不一致，并能处理中文人名和机构名。

**要 Key 吗？**
检查字幕不需要 Key、不联网；只有用官方客户端把音频识别成字幕时才需要。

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

- 只发现同一份字幕内部写法不一的名称，不判断名称本身对不对，也不核对外部资料。
- 只出现一次的名称、同时被识别错成差两个字以上的名称发现不了；这不是完整校对。
- 中文一字之差的疑似项可能是两个不同的词，必须由你确认后再放进对照表。
- 建议写法只是出现次数最多的一种，次数不代表正确。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）。
- 示例字幕是虚构的；文中第三方文章来自公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-glossary-check：核对字幕术语是否被识别成别的词
- subtitle-case-unify：统一字幕里的英文大小写
- subtitle-typo-check：改正字幕里的成语错字
- subtitle-hans-unify：统一字幕里的简繁字形
- transcript-proofread：整篇文字稿通读校对

**关键词**：字幕人名品牌名一致性检查、字幕里同一个名字写法不统一怎么改、SRT品牌名大小写空格不一致批量统一、字幕人名前后不一致、subtitle name consistency checker
