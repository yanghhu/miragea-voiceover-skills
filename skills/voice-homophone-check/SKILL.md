---
name: "voice-homophone-check"
description: "口播同音词检查、配音前查听感易混词的文字技能：给做短视频口播、课程讲解、带货口播和有声内容的人用，解决“稿子写得没错，配音一念观众却听成另一个词”的问题；`check` 读台词本（每行一句，可写“角色：台词”），按内置词表找出公示和公式、权利和权力、反映和反应这类读音相同或接近的词，输出每处的行号、上下文，并标出同一份稿子里两个词都出现的情况，生成 homo.csv、report.md 和 ideas.txt；`--extra` 可加自己的词组；`verify` 核对结果与台词本原文一致。脚本只提示不改写，不听音频，不联网，不调用接口；之后按账号里的角色逐句生成配音才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Find confusable homophones in a voiceover script before generating audio."
version: "1.0.0"
display_name: "口播同音词检查｜配音前查公示公式、权利权力这类听起来一样的词"
display_name_en: "Homophone Checker"
description_zh: "口播同音词检查：给做短视频口播和课程讲解的人，配音前在台词本里找公示公式、权利权力、反映反应这类听起来一样的词，标出行号，两个词同稿出现的单独提示，不改台词，不联网，无需显卡。"
description_en: "Homophone checker for voiceover scripts: before generating audio, find words that sound the same as another common word (for example 公示 and 公式) and list them with line numbers and context. Offline, never rewrites your lines."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["口播同音词检查", "配音同音字听错", "口播稿同音词", "AI配音读错字怎么办", "配音前检查错别字", "口播稿听感检查", "同音词容易听混", "voiceover homophone check", "TTS script homophones", "script check before text to speech"]
---

# 口播同音词检查

![口播同音词检查：配音前查听起来一样的词](assets/cover.png)

口播同音词检查是配音前的文字技能：给做短视频口播、课程讲解和带货口播的人用，解决稿子写得没错、配音一念观众却听成另一个词的问题，让你给一份台词本，就按内置词表找出公示和公式、权利和权力这类听起来一样的词，并给出行号和上下文，台词一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

口播同音词检查 = 台词本（每行一句）→ `voice_homo.py check` 按内置词表找出读音相同或接近的词，列出行号和上下文，并标出同一份稿子里两个词都出现的情况 → 你自己决定加限定词、换说法还是配字幕 → `verify` 核对结果与原文对得上；脚本本身不联网，也不改写你的台词。

## 为什么配音前要查同音词

文字稿可以靠字形分辨公示和公式，听众只听一遍音频，看不到字。2026 年 12 月中下旬，多篇 AI 口播制作教程都建议成片前把配音从头听一遍，专门听人名和读错的字，发现问题再只重配那一句；Artificial Analysis 12 月 21 日公布 Seed TTS 3.0 评测时也提示，盲评分数不能直接换算成专名或编号读得准不准，建议拿自己的稿子验收。这些是第三方的经验和评测，不是本技能的结论。本技能做最朴素的一步：在生成配音之前，把稿子里读音相同或接近的词先列出来，哪些要加限定词、哪些要换说法，由你自己决定。它按内置词表匹配，不理解语义，不能替代听一遍成品。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做短视频口播的人 | 稿子里同时讲公示和公式，担心观众听混，想先查一遍 |
| 做课程讲解、知识口播的人 | 讲权利和权力、反映和反应，想在配音前列出要加解释的词 |
| 做财经、法律类口播的人 | 复利和福利、期中和期终这类词，想提前标出来 |
| 批量做配音的人 | 配音前一次检查一批稿子 |

和同类技能的分工：pronunciation-fix 处理多音字和专名的读法；voice-abbr-spoken 处理缩写怎么念；voice-readback-check 在生成后回读核对。**口播同音词检查只在生成前，找读音相同或接近的词。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 台词本：每行一句，可写“角色：台词”，空行和 # 开头的行跳过 | `homo.csv`（行号、词、听起来像的词、提示、上下文） |
| 可选：`--extra` 指定自己的词组文件，每行一组，用斜杠分隔，如 公示/公式 | `report.md`（逐处结果）、`ideas.txt`（让词在听觉上更清楚的办法） |

## 规则说明

1. 内置词表：`list` 可以看到，目前是 18 组常见的读音相同或接近的词，例如公示和公式、权利和权力、反映和反应。
2. 每个命中的词都会记一行；同一份稿子里另一个词也出现，提示 both_in_script，这是最容易听混的情况；只出现一个，提示 homophone_risk。
3. `--extra` 可以补充自己领域的词组，不会覆盖内置词表。
4. 全部是词表匹配，不理解语义，不知道你写的是哪个意思；词表也不可能覆盖所有同音词。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_homo.py selftest
python3 scripts/voice_homo.py list
python3 scripts/voice_homo.py demo -o homo_demo
python3 scripts/voice_homo.py check homo_demo/script_a.txt -o homo_out
python3 scripts/voice_homo.py verify homo_demo/script_a.txt -o homo_out
cat homo_out/report.md
python3 scripts/voice_homo.py check homo_demo/script_b.txt -o homo_good
cat homo_out/ideas.txt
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
python3 scripts/voice_homo.py check 我的台词本.txt -o homo_out
```

打开 `report.md` 对着改稿，改完重新 `check` 到满意为止；再按账号里的角色逐句生成配音（生成时按账号规则计费），生成后可用 voice-readback-check 回读核对。

## 分步工作流

![口播同音词检查工作流](assets/workflow.png)

1. **整理台词本**：每行一句，需要时写成“角色：台词”。
2. **check**：按词表找出听感易混的词。
3. **看 report.md 和 ideas.txt**：知道哪几行有风险、有哪些处理办法。
4. **自己改稿**：加限定词、换说法或准备字幕，脚本不改。
5. **重新 check 与 verify**：确认结果与原文对得上。
6. **生成配音并听一遍**：改好的稿子再逐句生成，成品仍要自己听。

## 场景示例

**场景一：知识口播。** `script_a.txt` 前两行同时出现公示和公式，后两行出现权利和权力、反映和反应，`check` 找到 6 处，且每组两个词在同一份稿子里都出现，提示 both_in_script。先在第一次出现处加限定词，比如公开张贴的公示、数学公式，再重新检查。

**场景二：已经换过说法。** `script_b.txt` 把公示改成公开张贴的公告、公式改成数学算式、权利权力换成合法资格和职权，`check` 找到 0 处。想自己加词组时，写一个 more.txt，每行一组，如 报告/抱告，再加 `--extra more.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我查查这份口播稿有没有容易听混的词” | 运行 `check`，读 `report.md` 告诉你哪几行有风险 |
| “哪些词同一篇里两个都出现了” | 把 `homo.csv` 里提示为 both_in_script 的行列给你 |
| “我想怎么让听众听清楚” | 把 `ideas.txt` 里的办法列给你 |
| “确认没有动我的稿子” | 运行 `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_homo.py selftest
已写出示例：/tmp/tmpluc9hue6/script_a.txt、/tmp/tmpluc9hue6/script_b.txt（虚构的口播稿）
核对通过：6 处结果与台词本原文一致
selftest ok

$ python3 scripts/voice_homo.py list
公示 / 公式
权利 / 权力
反映 / 反应
必须 / 必需
以至 / 以致
再现 / 在现
登录 / 登陆
经历 / 精力
评价 / 平价
技术 / 计数
转化 / 转换
复利 / 福利
公里 / 公理
化妆 / 化装
期中 / 期终
制定 / 指定
即时 / 及时
主义 / 主意

$ python3 scripts/voice_homo.py demo -o homo_demo
已写出示例：homo_demo/script_a.txt、homo_demo/script_b.txt（虚构的口播稿）

$ python3 scripts/voice_homo.py check homo_demo/script_a.txt -o homo_out
检查 4 行，找到 6 处听感易混的词
明细见 homo_out/homo.csv；可试的处理办法见 homo_out/ideas.txt

$ python3 scripts/voice_homo.py verify homo_demo/script_a.txt -o homo_out
核对通过：6 处结果与台词本原文一致

$ cat homo_out/report.md
# 口播同音词检查报告

共 4 行台词，找到 6 处听感易混的词（其中同稿里两个词都出现的 6 处）：

- 第 1 行：公示（听起来像 公式），提示 both_in_script：小技巧，先看公示怎么贴出来。
- 第 2 行：公式（听起来像 公示），提示 both_in_script：下面这个公式很简单，把总
- 第 3 行：权利（听起来像 权力），提示 both_in_script：人都有自己的权利，但不能滥用
- 第 3 行：权力（听起来像 权利），提示 both_in_script：，但不能滥用权力。
- 第 4 行：反映（听起来像 反应），提示 both_in_script：这个数据反映了真实情况，
- 第 4 行：反应（听起来像 反映），提示 both_in_script：情况，大家的反应也很热烈。

这是按内置词表匹配的提示，不理解语义，也没有改动你的台词。是否会听混取决于上下文，请自己判断。

$ python3 scripts/voice_homo.py check homo_demo/script_b.txt -o homo_good
检查 3 行，找到 0 处听感易混的词
明细见 homo_good/homo.csv；可试的处理办法见 homo_good/ideas.txt

$ cat homo_out/ideas.txt
可试 加限定词：公示改成公开张贴的公示，公式改成数学公式，让上下文把词定住
可试 换同义词：权力可以换成职权，权利可以换成应有的资格，换成不易混的说法
可试 口头拆字：第一次出现时补一句“公示的示，是出示的示”
可试 屏幕字幕辅助：视频里在该词出现时打出字幕，听不清时可以看
```

路径以你运行时的目录为准。示例台词本是虚构的。

## 和常见做法的区别

| 对比项 | 生成后自己听 | 只靠错别字检查 | 本技能 |
|---|---|---|---|
| 生成前能否发现听感易混 | 不能 | 查不出，字都没写错 | 按词表列出行号和上下文 |
| 是否产生配音费用 | 会 | 不涉及 | 不会，纯文字处理 |
| 是否改动台词 | 不涉及 | 可能直接改字 | 不改，`verify` 可核对 |
| 能否留下记录 | 不能 | 不一定 | `homo.csv` 可追踪 |

## 常见问题（FAQ）

**配音读错字怎么办？**
读错字和听混是两件事：读错字多是多音字或专名，可以用 pronunciation-fix 处理；听混是字没读错，但同音词让听众误解。本技能处理后一种，在生成前列出风险词。

**AI配音里同音词听不清怎么处理？**
常见做法是第一次出现时加限定词，或者换成不容易混的说法，也可以在视频里同步打出字幕。本技能的 `ideas.txt` 把这几种办法列出来，由你选。

**口播稿里哪些词容易听混？**
内置了 18 组，如公示和公式、权利和权力、反映和反应、复利和福利、期中和期终，用 `list` 可以看到全部。你所在领域的词可以用 `--extra` 补充。

**同音词一定要改吗？**
不一定。上下文足够清楚时不用改；本技能只提示，不替你判断。同一份稿子里两个词都出现时风险更高，所以单独标出来。

**配音前怎么检查稿子的错别字和听感？**
错别字可以用常规校对工具；听感方面，可以先用本技能查同音词，再用口语化检查技能查句子是否太书面，生成后仍然建议自己从头听一遍。

**会不会自动帮我改词？**
不会。脚本只提示，不改写，台词一字不动。

**这个技能要 Key 吗？**
`check`、`verify`、`list`、`demo` 不需要 Key，不联网；之后逐句生成配音时才需要。

**词表没有我要的词怎么办？**
写一个文本文件，每行一组，用斜杠分隔，再加 `--extra` 参数；词表只是匹配，不理解语义。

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

- 写入 homo.csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件把它当公式；report.md 里的特殊符号会加反斜杠转义。
- 只按词表匹配，不理解语义，不判断你写的是哪个意思，也不保证效果。
- 内置词表只有 18 组，不可能覆盖所有同音词，也不涉及方言。
- 成品是否听得清，以生成的音频为准，请自己听一遍。
- 示例台词本是虚构的，用于演示流程；文中提到的教程和评测来自第三方公开文章，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- pronunciation-fix：多音字和专名读法修正
- voice-abbr-spoken：缩写怎么念
- voice-colloquial-check：口播稿口语化检查
- voice-number-spoken：数字口语化
- voice-readback-check：配音回读核对

**关键词**：口播同音词检查、配音同音字听错、口播稿同音词、AI配音读错字怎么办、配音前检查错别字、voiceover homophone check
