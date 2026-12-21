---
name: "voice-colloquial-check"
description: "口播稿口语化检查、配音前查书面腔的文字技能：给做短视频口播、课程讲解、对白和有声内容的人用，解决“稿子写出来读着顺，配音出来却生硬、像在念文章”的问题；`check` 读台词本（每行一句，可写“角色：台词”），查出过长的句子、因此/然而/此外等书面连接词、一个短句里堆了三个以上的“的”、分号和括号旁白，输出 review.csv、report.md 和 suggestions.txt（每处给一个口语说法）；`verify` 核对提示都对得上台词本原文。脚本只提示不改写，不听音频，不联网，不调用接口；之后按账号里的角色逐句生成配音才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Check a voiceover script for stiff written wording before generating audio."
version: "1.0.0"
display_name: "口播稿口语化检查｜配音前查书面腔：句子太长、因此然而此外、的字串、分号和括号"
display_name_en: "Spoken Style Checker"
description_zh: "口播稿口语化检查：给做短视频口播、课程讲解和配音的人，配音前查出稿子里过长的句子、因此然而此外这类书面词、的字串、分号和括号旁白，逐条给口语说法，不改台词，不联网，无需显卡。"
description_en: "Spoken style checker: before generating voiceover, scan a script for sentences that are too long, written-style connectives, stacked particles, semicolons and bracketed asides, and list a plainer spoken wording for each. Offline, never rewrites your lines."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["口播稿口语化检查", "配音稿口语化", "口播稿太书面怎么改", "配音读起来像念文章", "稿子太长怎么拆句配音", "书面语改口语", "配音前检查稿子", "make script sound spoken", "voiceover script too formal", "written to spoken style check", "TTS script readability"]
---

# 口播稿口语化检查

![口播稿口语化检查：配音前查出稿子里的书面腔并给口语说法](assets/cover.png)

口播稿口语化检查是配音前的文字技能：给做短视频口播、课程讲解和有声内容的人用，解决稿子读着顺、配音出来却像在念文章的问题，让你给一份台词本，就查出过长的句子、因此然而此外这类书面连接词、的字串、分号和括号旁白，并逐条给出口语说法，台词一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

口播稿口语化检查 = 台词本（每行一句）→ `voice_colloq.py check` 查出过长句、书面连接词、“的”字串、分号和括号旁白 → 得到 `review.csv`、`report.md` 和每处的口语说法 → 你自己改稿 → `verify` 核对提示与原文对得上；脚本本身不联网，也不改写你的台词。

## 为什么配音前要查书面腔

2026 年 12 月 18 日 ElevenLabs 介绍 Dubbing v2.5 的翻译方法时强调，配音的译文既要放得进原有的时间，又要听起来是自然口语，不能让对白显得仓促；同一周 Gradium 的全双工对话模型也在讲，逐句合成再拼接的对话容易像两个人轮流念稿。不管用哪家声音，稿子本身写得像文章，配音出来就会像念文章。本技能只做最朴素的一步：在生成之前，把稿子里最容易“读着顺、听着硬”的写法逐条列出来，并给一个口语说法。它不理解语义，也不是对任何厂商功能的复刻，结果只是提示。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做短视频口播的人 | 稿子从文章改来的，配音前先查一遍书面腔 |
| 做课程讲解的人 | 讲义直接转配音，句子太长太绕 |
| 做对白、广播剧的人 | 角色台词写得像公文，要改回说话的样子 |
| 做翻译配音的人 | 译文读起来别扭，先找出书面词再请人润色 |

和同类技能的分工：voice-script-clean 清理表情符号、网址和标记；voice-script-split 把长文案拆成逐行文本；voice-length-budget 按时长倒推能写多少字。**口播稿口语化检查只看“说出来顺不顺”：过长的句子、书面词、的字串、分号和括号。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 台词本：每行一句，可写“角色：台词”，空行和 # 开头的行跳过 | `review.csv`（行号、类型、命中内容、建议、原文） |
| 可调参数：`--max-chars` 单句字数上限，默认 40 | `report.md`（各类数量、问题最多的 3 行）、`suggestions.txt`（逐条建议） |

## 规则说明

1. 过长的句子：去掉空格和标点后，字数超过 `--max-chars` 就提示拆句。
2. 书面连接词：因此、然而、此外、并且、鉴于、旨在、以便、从而、予以、进行、与此同时、综上所述、之所以、不仅如此、该、其，各给一个口语说法。
3. “的”字串：一个逗号分隔的短句里“的”出现 3 次及以上，提示拆开。
4. 分号：口播里听不出来，提示改成句号另起一句。
5. 括号旁白：括号里的话朗读时会被念出来，提示删掉或并进句子。
6. 全部是规则提示，不是实测，也不判断语义；建议只给一个常见说法，是否采用由你决定。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_colloq.py selftest
python3 scripts/voice_colloq.py demo -o colloq_demo
python3 scripts/voice_colloq.py check colloq_demo/script.txt -o colloq_out
python3 scripts/voice_colloq.py verify colloq_demo/script.txt -o colloq_out
cat colloq_out/report.md
cat colloq_out/suggestions.txt
```

示例台词本是虚构的。正式使用：先看账号里有哪些角色，没有就先创建（本人或已获授权的录音）：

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

把自己的台词本准备好，再检查：

```bash
python3 scripts/voice_colloq.py check 我的台词本.txt -o colloq_out --max-chars 35
```

打开 `suggestions.txt` 对着改稿，改完重新 `check` 到满意为止；再按账号里的角色逐句生成配音（生成时按账号规则计费），生成后可用 voice-readback-check 回读核对。

## 分步工作流

![口播稿口语化检查工作流](assets/workflow.png)

1. **整理台词本**：每行一句，需要时写成“角色：台词”。
2. **check**：查出五类书面腔。
3. **看 report.md**：先改问题最多的几行。
4. **按 suggestions.txt 改稿**：自己改，脚本不改。
5. **重新 check 与 verify**：确认提示与原文对得上。
6. **生成配音**：改好的稿子再逐句生成。

## 场景示例

**场景一：文章改口播。** `script.txt` 是 4 行虚构口播稿，`check` 查出 9 处：第 1 行 47 字过长且有“的”字串，第 2 行有因此、然而和分号，第 3 行有旨在、进行、该和括号。先改第 3 行，再拆第 1 行。

**场景二：课程讲义转配音。** 讲义里常有“进行讲解”“予以说明”“如下”这类写法。把单句上限调到 35 再检查，`review.csv` 里按类型筛选“written_word”，一次性把“进行”改成具体动词，改完重新检查。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份口播稿读起来太书面，帮我查查” | 运行 `check`，读 `report.md` 告诉你问题最多的行 |
| “哪些句子太长” | 把 `review.csv` 里 long_sentence 的行列给你 |
| “给我口语说法” | 把 `suggestions.txt` 逐条交给你，由你决定改不改 |
| “确认没有动我的稿子” | 运行 `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_colloq.py selftest
已写出示例：/tmp/tmpgdhnrkgs/script.txt（虚构的口播稿）
核对通过：9 条提示都对得上台词本原文，数量与重新检查一致
selftest ok

$ python3 scripts/voice_colloq.py demo -o colloq_demo
已写出示例：colloq_demo/script.txt（虚构的口播稿）

$ python3 scripts/voice_colloq.py check colloq_demo/script.txt -o colloq_out
共 4 行，发现 9 处书面腔，涉及 3 行
明细见 colloq_out/review.csv；建议见 colloq_out/suggestions.txt

$ python3 scripts/voice_colloq.py verify colloq_demo/script.txt -o colloq_out
核对通过：9 条提示都对得上台词本原文，数量与重新检查一致

$ cat colloq_out/report.md
# 口播稿口语化检查报告

共 4 行，发现 9 处书面腔：

- 过长的句子：1 处
- 书面连接词：5 处
- “的”字串：1 处
- 分号：1 处
- 括号旁白：1 处

问题最多的行：

- 第 3 行（4 处）：该方法旨在帮助你进行高效的内容规划（以下简称规划法）。
- 第 2 行（3 处）：因此，第一步是确定选题；然而，很多人忽略了这一点。
- 第 1 行（2 处）：大家好，今天我们来聊一聊，关于如何在短视频平台上做好新手账号

这是按规则查出的提示，不是实测，也没有改动你的台词。是否修改由你决定，改完再检查一次。

$ cat colloq_out/suggestions.txt
第1行 [long_sentence] 47 字：拆成两三句短句，每句一个意思
第1行 [de_chain] 关于如何在短视频平台上做好新手账号的内容：一个短句里“的”出现 3 次，拆开或改成动词说法
第2行 [written_word] 因此：口语可说：所以
第2行 [written_word] 然而：口语可说：可是
第2行 [semicolon] ；：口播里分号听不出来，改成句号另起一句
第3行 [written_word] 旨在：口语可说：想要
第3行 [written_word] 进行：口语可说：做
第3行 [written_word] 该：口语可说：这个
第3行 [bracket] （以下简称规划法）：括号里的话朗读时会被念出来，要么删掉要么并进句子
```

路径以你运行时的目录为准。示例台词本是虚构的。

## 和常见做法的区别

| 对比项 | 自己默读 | 生成后再听 | 本技能 |
|---|---|---|---|
| 生成前能否发现书面腔 | 靠感觉，容易漏 | 不能 | 按规则逐行列出 |
| 是否产生配音费用 | 不涉及 | 会 | 不会，纯文字处理 |
| 是否改动台词 | 不涉及 | 不涉及 | 不改，`verify` 可核对 |
| 能否留下记录 | 不能 | 不能 | `review.csv` 可追踪 |

## 常见问题（FAQ）

**口播稿太书面怎么改成口语？**
先运行 `check` 找出书面连接词和过长的句子，再按 `suggestions.txt` 把“因此”改成“所以”、“进行”换成具体动词、长句拆成短句。

**配音读起来像念文章是什么原因？**
常见原因是句子太长、书面连接词多、一个短句里“的”太多，还有括号和分号这类只有看得见的写法；本技能把这些逐条列出来。

**一句话多少字适合口播？**
没有统一标准，默认上限 40 字只是起点；用你自己的声音生成一小段，听着吃力就把 `--max-chars` 调小再检查。

**括号里的内容配音会读出来吗？**
通常会按文字读出来，所以本技能提示你删掉或并进句子；具体读法以你生成的音频为准，请实际试听。

**会不会自动帮我改稿？**
不会。脚本只提示，不改写，台词一字不动；改不改、怎么改由你决定。

**分号在配音里有什么问题？**
口播听不出分号，只能靠停顿区分，改成句号另起一句更清楚；这是写作建议，不是硬规则。

**这个技能要 Key 吗？**
`check`、`verify`、`demo` 不需要 Key，不联网；之后逐句生成配音时才需要。

**检查通过就一定读得顺吗？**
不能保证。它只按规则查五类写法，不理解语义也不听音频，生成后请试听。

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

- 写入 review.csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件把它当公式；report.md 里的特殊符号会加反斜杠转义。
- 只按字符规则查，不理解语义；“该”“其”之类的词有时是正常用法，请自行判断。
- 英文、数字按字符计数，字数判断偏差较大。
- 每行必须是一句或一小段，整段长文请先用 voice-script-split 拆开。
- 示例台词本是虚构的，用于演示流程。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-script-clean：配音稿清理
- voice-script-split：配音文案分句
- voice-length-budget：口播字数计算
- voice-script-timeline：台词本估算时间轴
- voice-readback-check：配音回读核对

**关键词**：口播稿口语化检查、配音稿口语化、口播稿太书面怎么改、配音读起来像念文章、书面语改口语、make script sound spoken
