---
name: "voice-keyword-emphasis"
description: "口播关键词重点标注、口播关键词检查的文字技能：给做短视频口播、社区和门店通知、课程讲解的人用，解决“该让观众记住的词有没有说到、说得够不够早、是不是只说了一次”的问题；`check` 读台词本和关键词表，逐个关键词统计是否出现、出现几次、首次出现在稿内多少百分比处，生成 `emphasis.csv`、用【】标出重点的 `marked.txt`、`report.md` 和 `ideas.txt`；`verify` 核对去掉标记后每一行与台词本一字不差。脚本只读文字，不联网，不听音频，不调用接口，不会改你的台词；之后配音才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Check where your must-say keywords land in a voiceover script and mark them for emphasis."
version: "1.0.0"
display_name: "口播关键词重点标注｜查位置次数并标出重点"
display_name_en: "Voiceover Keyword Emphasis Check"
description_zh: "口播关键词重点标注：做短视频口播、通知公告和课程配音的人，在配音前检查必说的关键词有没有说到、说了几次、第一次出现得早不早，并用标记标出重点位置，脚本不联网，台词一字不改。"
description_en: "Voiceover keyword emphasis check: before dubbing, see whether each must-say keyword appears, how often, how early it first lands, and which lines to slow down or enlarge in captions. Reads files only, never rewrites your lines, works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["口播关键词重点标注", "口播关键词检查", "口播重点词怎么强调", "配音稿关键词位置", "字幕关键词放大", "短视频口播重点词", "口播稿核心卖点出现几次", "voiceover keyword emphasis", "highlight keywords in voiceover script", "keyword caption emphasis"]
---

# 口播关键词重点标注

![口播关键词重点标注：查位置次数并标出重点](assets/cover.png)

口播关键词重点标注是配音之前的文字技能：给做短视频口播、通知公告和课程讲解的人用，解决想让观众记住的词有没有说到、说得够不够早、是不是只说了一次的问题，让你拿台词本和关键词表，逐个看出现几次、第一次在哪、哪些行是重点行，并用标记标出来，台词一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

口播关键词重点标注 = 台词本加关键词表 → `voice_kw.py check` 逐个关键词统计是否出现、出现几次、首次在稿内多少百分比处 → 生成用【】标出重点的 `marked.txt` 和提示清单 → 你决定哪里放慢、哪里在字幕里放大；脚本本身不联网、不听音频，也不改写你的台词。

## 为什么要在配音前查关键词

短视频的口播和字幕越来越讲究“重点词”：2026 年 12 月 20 日 Eddie AI 的更新说明里，就有按指定关键词把每处出现拆成独立字幕卡片并自动放大的功能。这是第三方产品的做法，不是本技能的结论。不管用什么工具放大字幕，前提都是稿子里真的把这个词说到了、说在了靠前的位置。本技能只做配音之前的这一步：你列出必说的词，脚本告诉你它们在台词本里的情况，并把每处位置标出来，方便你配音时放慢、剪辑时加强调。它按文字匹配，不听音频，位置按字数估算。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做短视频口播的人 | 卖点、活动名、优惠截止时间必须说到，且最好早点说 |
| 做社区、门店、学校通知的人 | 时间、地点、联系方式不能漏 |
| 做课程和讲解的人 | 每一页的核心概念要在讲解里出现 |
| 做字幕的人 | 想知道哪些行里有重点词，方便统一放大或加色 |

和同类技能的分工：voice-hook-check 查开头钩子；voice-cta-check 查结尾行动号召；voice-colloquial-check 查口语化。**口播关键词重点标注只做一件事：查你指定的关键词在整份台词本里的出现情况，并标出位置。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `script.txt`：台词本，一行一句，空行和 # 开头的行会跳过 | `emphasis.csv`（每处命中：行号、关键词、第几次、行内字位置、稿内百分比、原文） |
| `keywords.txt`：关键词表，一行一个，重要的放前面 | `marked.txt`（每处关键词用【】标出）、`report.md`、`ideas.txt` |

单位的算法：一个汉字、一个数字、一个英文单词各算一个，标点不算。英文关键词不区分大小写；两个关键词重叠时，取更长的那个。台词里如果已经有【或】，脚本会提示先去掉。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_kw.py selftest
python3 scripts/voice_kw.py demo -o kw_demo
python3 scripts/voice_kw.py check kw_demo/script.txt kw_demo/keywords.txt -o kw_out
python3 scripts/voice_kw.py verify kw_demo/script.txt kw_out
cat kw_out/report.md
cat kw_out/ideas.txt
cat kw_out/marked.txt
```

示例台词本和关键词表都是虚构的，只用来试跑。正式使用：换成自己的台词本和必说的词：

```bash
python3 scripts/voice_kw.py check 我的台词本.txt 我的关键词.txt -o kw_out
```

改好台词之后配音，先看账号里有哪些角色，没有就先创建（本人或已获授权的录音）：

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

## 分步工作流

![口播关键词重点标注工作流](assets/workflow.png)

1. **列关键词**：把观众必须记住的词写进 `keywords.txt`，一行一个，最重要的放最前面，不要超过十个。
2. **check**：看 `report.md`，每个词出现几次、第一次在稿内多少百分比处。
3. **看 ideas.txt**：没出现的词要补；只说一次的词可以结尾再点一次；首次出现太晚的词考虑提前；出现太多的词适当删减。
4. **看 marked.txt**：【】里就是重点位置，配音时可以在这里放慢，剪辑时给字幕加大加色。
5. **你来改**：脚本只提示，不改台词；改完再 `check`。
6. **verify 与配音**：`verify` 核对标注文件与台词本一致，再去配音。

## 场景示例

**场景一：社区手机课通知。** 关键词表写“手机使用课、周六上午九点、一楼服务台、免费”。`check` 发现“免费”没有出现、“一楼服务台”到稿子约 69% 处才第一次出现。你在开头加上一句“免费的手机使用课”，把报名地点提前，再 `check` 一次，提示就少了。

**场景二：门店活动口播。** 活动名和截止日期是必说词。`marked.txt` 显示活动名出现在第 2、5 行，截止日期只在最后一行出现一次。你决定在第 3 行再提一次，并在剪辑时给这几处字幕加大。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份口播稿里的卖点有没有都说到” | 把卖点写进 `keywords.txt`，运行 `check`，把 `report.md` 讲给你 |
| “哪几行是重点，我想给字幕放大” | 运行 `check`，把 `marked.txt` 里带【】的行列给你 |
| “关键词是不是说得太晚了” | 看 `report.md` 里的首次出现百分比和 `ideas.txt` |
| “确认标注文件和台词本一致” | 运行 `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_kw.py selftest
wrote /tmp/tmp1i8pbav_/script.txt（7 行，虚构）和 keywords.txt（5 个，虚构）
台词 7 行，关键词 5 个，命中 6 处，需要关注 3 个；wrote /tmp/tmp1i8pbav_/o/emphasis.csv, marked.txt, report.md, ideas.txt
台词 7 行，标注 6 处，清单 6 行
verify ok：去掉标记后每一行都与台词本一字不差，标注数与清单一致
selftest ok

$ python3 scripts/voice_kw.py demo -o kw_demo
wrote kw_demo/script.txt（7 行，虚构）和 keywords.txt（5 个，虚构）

$ python3 scripts/voice_kw.py check kw_demo/script.txt kw_demo/keywords.txt -o kw_out
台词 7 行，关键词 5 个，命中 6 处，需要关注 3 个；wrote kw_out/emphasis.csv, marked.txt, report.md, ideas.txt

$ python3 scripts/voice_kw.py verify kw_demo/script.txt kw_out
台词 7 行，标注 6 处，清单 6 行
verify ok：去掉标记后每一行都与台词本一字不差，标注数与清单一致

$ cat kw_out/report.md
# 口播关键词重点标注

- 台词 7 行，共 154 个单位；关键词 5 个

## 逐个关键词

- 手机使用课：出现 2 次，首次在第 3 行（稿内约 19% 处）
- 周六上午九点：出现 2 次，首次在第 3 行（稿内约 10% 处）
- 一楼服务台：出现 1 次，首次在第 6 行（稿内约 69% 处）（只说了一次，首次出现偏晚）
- 免费：台词里没有出现
- 诈骗短信：出现 1 次，首次在第 4 行（稿内约 46% 处）（只说了一次，首次出现偏晚）

## 哪些行有重点词

- 第3行：本【周六上午九点】，社区活动室开设【手机使用课】，适合第一次用智能手机的居民。
- 第4行：课程分三个部分：打电话和发消息、拍照和分享、识别常见的【诈骗短信】。
- 第6行：报名请到【一楼服务台】登记姓名和电话，名额有限，先到先得。
- 第7行：再说一遍，【手机使用课】，本【周六上午九点】，社区活动室。

## 怎么用

1. marked.txt 里用【】标出了每处关键词，配音时这些位置可以放慢一点，字幕里可以放大或加色。
2. ideas.txt 是提示，改不改由你决定；脚本不会改台词。
3. 改完台词再 check，最后用 verify 核对标注文件与台词本一致。

关键词按文字匹配，不理解同义词；位置按字数估算，不是音频里的真实时间。

$ cat kw_out/ideas.txt
“一楼服务台”只说了一次：重要的词可以在结尾再点一次，或放到字幕里强调。
“一楼服务台”第一次出现在稿内约 69% 处：重要的词尽量早点说。
“免费”没有出现：想让观众记住它，就要在稿子里至少说一次。
“诈骗短信”只说了一次：重要的词可以在结尾再点一次，或放到字幕里强调。
“诈骗短信”第一次出现在稿内约 46% 处：重要的词尽量早点说。

$ cat kw_out/marked.txt
大家好，这里是青禾社区的周末通知。
本【周六上午九点】，社区活动室开设【手机使用课】，适合第一次用智能手机的居民。
课程分三个部分：打电话和发消息、拍照和分享、识别常见的【诈骗短信】。
请带上自己的手机和充电器，课程大约一小时，中间有十分钟休息。
报名请到【一楼服务台】登记姓名和电话，名额有限，先到先得。
再说一遍，【手机使用课】，本【周六上午九点】，社区活动室。
谢谢大家，周六见。
```

路径以你运行时的目录为准。示例台词本和关键词表都是虚构的。

## 和常见做法的区别

| 对比项 | 凭感觉通读 | 配音后才发现漏词 | 本技能 |
|---|---|---|---|
| 是否逐个词统计 | 没有 | 靠听 | 逐个统计出现次数和位置 |
| 是否需要音频 | 不需要 | 需要 | 只读文字 |
| 发现漏词的时间 | 看运气 | 配音之后 | 配音之前 |
| 是否改台词 | 取决于手动操作 | 取决于手动操作 | 不改，`verify` 可核对 |

## 常见问题（FAQ）

**口播的关键词要说几次？**
没有统一答案。重要的词至少说一次，常见做法是开头靠前说一次、结尾再点一次；本技能只统计，不替你定次数。

**怎么检查口播稿里有没有漏说重点词？**
把必说的词写进 `keywords.txt`，运行 `check`，`report.md` 会写明哪些词台词里没有出现。

**口播重点词怎么强调？**
配音时在 `marked.txt` 标出的位置放慢一点，剪辑时给这些字幕加大或加色。脚本只负责标出位置。

**字幕关键词放大要先做什么？**
先知道关键词在哪几行。`emphasis.csv` 列出每处命中的行号，可以直接交给剪辑或字幕工具。

**关键词的位置是真实的时间吗？**
不是。位置是按字数算的稿内百分比，不含停顿和画面时间；想要时间，可以配合台词本估算时间轴的技能。

**能识别同义词吗？**
不能。它只按文字匹配，同义词请都写进关键词表。

**这个技能会不会改我的台词？**
不会。`marked.txt` 只是加了【】的副本，去掉标记后与台词本一字不差，`verify` 可核对。

**这个技能要 Key 吗？**
`demo`、`check`、`verify` 不需要 Key、不联网；只有配音生成音频时才需要。

**英文关键词区分大小写吗？**
不区分。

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

- 只按文字匹配，不理解语义和同义词；位置按字数估算，不是音频里的真实时间。
- 两个关键词重叠时只标更长的那个；台词里已经有【或】时，脚本会提示先去掉。
- 写入 csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件把它当公式；report.md 里的特殊符号会加反斜杠转义。
- 示例数据是虚构的；文中提到的第三方产品功能来自其公开更新说明，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-hook-check：口播开头钩子检查
- voice-cta-check：口播结尾行动号召检查
- voice-colloquial-check：口播稿口语化检查
- voice-spot-listen：配音抽听清单
- voice-rate-calibrate：口播语速校准

**关键词**：口播关键词重点标注、口播关键词检查、口播重点词怎么强调、配音稿关键词位置、字幕关键词放大、voiceover keyword emphasis
