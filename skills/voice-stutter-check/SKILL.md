---
name: "voice-stutter-check"
description: "口播连读卡顿检查、配音前查读卡位置的文字技能：给做短视频口播、课程讲解、带货口播和有声内容的人用，解决“稿子没写错，AI配音一念却在某个词上卡一下”的问题；`check` 读台词本（每行一句，可写“角色：台词”），找出相邻叠字（如在库库存）、三连同字、词语连续重复和超过指定字数没有标点的长串，输出每处的行号和上下文，生成 stutter.csv、report.md 和 ideas.txt；`--allow` 加自己允许的叠字词，`--max-run` 调整长串字数；`verify` 核对结果与台词本原文一致。脚本只提示不改写，不听音频，不联网，不调用接口；之后按账号里的角色逐句生成配音才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Find doubled characters and unpunctuated runs in a voiceover script before generating audio."
version: "1.0.0"
display_name: "口播连读卡顿检查｜配音前查在库库存这类叠字、连读和无标点长串"
display_name_en: "Stutter Risk Checker"
description_zh: "口播连读卡顿检查：给做短视频口播和课程讲解的人，配音前在台词本里找在库库存这类叠字、看看看连读、词语重复和不带标点的长串，标出行号和上下文，台词一字不改，不联网，无需显卡。"
description_en: "Stutter-risk checker for voiceover scripts: before generating audio, find doubled characters, repeated words and long runs without punctuation that text to speech tends to read with a hitch, and list them with line numbers. Offline, never rewrites your lines."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["口播连读卡顿检查", "AI配音卡顿怎么办", "配音叠字读不顺", "AI配音读得卡一下", "口播稿叠字检查", "配音前检查口播稿", "口播长句无标点", "voiceover stutter check", "TTS script repeated characters", "script check before text to speech"]
---

# 口播连读卡顿检查

![口播连读卡顿检查：配音前查叠字和无标点长串](assets/cover.png)

口播连读卡顿检查是配音前的文字技能：给做短视频口播、课程讲解和带货口播的人用，解决稿子没写错、AI配音一念却在某个词上卡一下的问题，让你给一份台词本，就找出在库库存这类相邻叠字、看看看这类连读、研究研究研究这类重复和没有标点的长串，给出行号和上下文，台词一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

口播连读卡顿检查 = 台词本（每行一句）→ `voice_stutter.py check` 找出相邻叠字、三连同字、词语连续重复和没有标点的长串，列出行号和上下文 → 你自己决定换输入文字、加标点还是换说法 → `verify` 核对结果与原文对得上；脚本本身不联网，也不改写你的台词。

## 为什么配音前要查读卡位置

文字稿里“在库库存”四个字没有任何错误，但有创作者在 2026 年 12 月 21 日的一篇复盘里写到，配音模型整句朗读时把中间两个相同的字合成一个拉长的音再停一下，连听四次都卡；他的解决办法是朗读用的文字换成发音相近的字，画面字幕仍写原字，再挑选试听。另一篇 12 月 20 日的开发者文章也提到，写给配音的文字里有些写法会让引擎插入奇怪的停顿。这些是第三方的个例，不是本技能的结论，也不代表所有角色都会读卡。本技能做最朴素的一步：在生成配音之前，把稿子里容易出这类问题的位置先列出来，由你决定怎么处理。它按规则匹配，不听音频，不能替代试听。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做短视频口播的人 | 稿子里有“在库库存”“看看看”这类写法，担心配音读卡 |
| 做课程讲解、知识口播的人 | 一整行写了五十个字没有标点，想先找出来拆开 |
| 做电商、仓储类口播的人 | 叠字词和重复词多，想在生成前列出来 |
| 批量做配音的人 | 配音前一次检查一批稿子 |

和同类技能的分工：voice-homophone-check 查读音相同的词；voice-punct-fix 处理标点符号的读法；voice-colloquial-check 查句子是否太书面。**口播连读卡顿检查只在生成前，找叠字、重复和无标点长串。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 台词本：每行一句，可写“角色：台词”，空行和 # 开头的行跳过 | `stutter.csv`（行号、文字、类型、建议、上下文） |
| 可选：`--allow` 允许的叠字词，`--max-run` 无标点长串的字数 | `report.md`（逐处结果）、`ideas.txt`（避免读卡的办法） |

## 规则说明

1. 相邻叠字：同一个字连着出现两次，如“库库”；内置了妈妈、谢谢、看看这类自然的叠字词，不会提示，可用 `--allow` 再加。
2. 三连同字：同一个字连着三次或更多，如“大大大”“看看看”。
3. 词语连续重复：两三个字的词连着重复，如“研究研究”。
4. 长串无标点：两个标点之间超过 `--max-run` 个字（默认 28）。
5. 全部是规则匹配，不理解语义，也不知道你的角色会不会真的读卡。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_stutter.py selftest
python3 scripts/voice_stutter.py demo -o stutter_demo
python3 scripts/voice_stutter.py check stutter_demo/script_a.txt -o stutter_out
python3 scripts/voice_stutter.py verify stutter_demo/script_a.txt -o stutter_out
cat stutter_out/report.md
python3 scripts/voice_stutter.py check stutter_demo/script_b.txt -o stutter_good
cat stutter_out/ideas.txt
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
python3 scripts/voice_stutter.py check 我的台词本.txt -o stutter_out
```

打开 `report.md` 对着改稿，改完重新 `check` 到满意为止；再按账号里的角色逐句生成配音（生成时按账号规则计费），生成后可用 voice-readback-check 回读核对。

## 分步工作流

![口播连读卡顿检查工作流](assets/workflow.png)

1. **整理台词本**：每行一句，需要时写成“角色：台词”。
2. **check**：找出叠字、重复和无标点长串。
3. **看 report.md 和 ideas.txt**：知道哪几行有风险、有哪些处理办法。
4. **自己改稿**：朗读文本换字、加标点或换说法，脚本不改。
5. **重新 check 与 verify**：确认结果与原文对得上。
6. **生成配音并听一遍**：改好的稿子再逐句生成，成品仍要自己听。

## 场景示例

**场景一：仓储口播。** `script_a.txt` 里有“在库库存”“大大大于”“看看看”“研究研究研究”和一行 51 个字没有标点的长句，`check` 找到 5 处。先把长句拆成三句，再把朗读文本里的“在库库存”换成“现有库存”，重新检查。

**场景二：已经改过写法。** `script_b.txt` 把叠字改成了“现有库存”“明显高于”，长句拆成三个短句，`check` 找到 0 处。要放行自己的叠字词，用 `--allow 宝宝,星星` 加进去。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我查查这份口播稿有没有容易读卡的地方” | 运行 `check`，读 `report.md` 告诉你哪几行有风险 |
| “哪几行没有标点太长了” | 把 `stutter.csv` 里类型为 long_run 的行列给你 |
| “怎么避免读卡” | 把 `ideas.txt` 里的办法列给你 |
| “确认没有动我的稿子” | 运行 `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_stutter.py selftest
已写出示例：/tmp/tmp5tmmhk7r/script_a.txt、/tmp/tmp5tmmhk7r/script_b.txt（虚构的口播稿）
核对通过：5 处结果与台词本原文一致
selftest ok

$ python3 scripts/voice_stutter.py demo -o stutter_demo
已写出示例：stutter_demo/script_a.txt、stutter_demo/script_b.txt（虚构的口播稿）

$ python3 scripts/voice_stutter.py check stutter_demo/script_a.txt -o stutter_out
检查 4 行，找到 5 处可能读卡的位置
明细见 stutter_out/stutter.csv；可试的处理办法见 stutter_out/ideas.txt

$ python3 scripts/voice_stutter.py verify stutter_demo/script_a.txt -o stutter_out
核对通过：5 处结果与台词本原文一致

$ cat stutter_out/report.md
# 口播连读卡顿检查报告

共 4 行台词，找到 5 处可能读卡的位置：

- 第 1 行：库库（相邻叠字）：仓库里的在库库存和在途库
- 第 2 行：大大大（三连同字）：这个数字大大大于预期，大
- 第 3 行：看看看（三连同字）：我们一起看看看这张表，研
- 第 3 行：研究研究（词语连续重复）：看这张表，研究研究研究一下。
- 第 4 行：51字无标点（长串无标点）：本期内容主要分三步第一步…

这是按规则匹配的提示，不听音频，也没有改动你的台词。是否真的读卡取决于所用角色和上下文，请自己试听确认。

$ python3 scripts/voice_stutter.py check stutter_demo/script_b.txt -o stutter_good
检查 4 行，找到 0 处可能读卡的位置
明细见 stutter_good/stutter.csv；可试的处理办法见 stutter_good/ideas.txt

$ cat stutter_out/ideas.txt
可试 换输入不换字幕：朗读文本里把叠在一起的字换成同音常见字（如 在酷库存），画面字幕仍写原字
可试 加一个短停顿或拆成两个词：在叠字之间改写成不连在一起的说法
可试 换说法：把叠字词换成同义词，把 ABAB 重复改成一次加强调语
可试 长串加标点：在意思转弯处加逗号，或拆成两句，让配音有换气点
```

路径以你运行时的目录为准。示例台词本是虚构的。

## 和常见做法的区别

| 对比项 | 生成后自己听 | 只靠错别字检查 | 本技能 |
|---|---|---|---|
| 生成前能否发现读卡风险 | 不能 | 查不出，字都没写错 | 按规则列出行号和上下文 |
| 是否产生配音费用 | 会 | 不涉及 | 不会，纯文字处理 |
| 是否改动台词 | 不涉及 | 可能直接改字 | 不改，`verify` 可核对 |
| 能否留下记录 | 不能 | 不一定 | `stutter.csv` 可追踪 |

## 常见问题（FAQ）

**AI配音卡顿怎么办？**
先分清是整句卡，还是某个词卡。某个词卡，常见办法是把朗读文本里的字换成发音相近的字，画面字幕保留原字，再试听；整句卡，多半是句子太长没有标点。本技能在生成前把这两类位置列出来。

**配音叠字读不顺怎么处理？**
可以拆成两个词、换同义词，或者朗读文本里换同音字。`ideas.txt` 把这些办法列出来，由你选，脚本不替你改。

**AI配音读得卡一下是模型的问题还是稿子的问题？**
两者都有可能，和所用角色也有关。本技能只能提示稿子里常见的风险写法，不保证改完一定不卡，仍需要试听。

**一行写多少字不加标点比较合适？**
没有统一标准。本技能默认超过 28 个字提示，你可以用 `--max-run` 调整；朗读时需要换气的地方，一般加个逗号更稳。

**妈妈、谢谢这类叠字词也会提示吗？**
不会，内置了一批自然的叠字词；其它词用 `--allow` 加进去。

**配音前怎么检查口播稿？**
可以按顺序：先用口语化检查技能查句子是否太书面，再用同音词检查，再用本技能查叠字和长串，最后生成并从头听一遍。

**会不会自动帮我改词？**
不会。脚本只提示，不改写，台词一字不动。

**这个技能要 Key 吗？**
`check`、`verify`、`demo` 不需要 Key，不联网；之后逐句生成配音时才需要。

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

- 写入 stutter.csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件把它当公式；report.md 里的特殊符号会加反斜杠转义。
- 只按规则匹配，不理解语义，不听音频，不保证效果。
- 内置的自然叠字词只有一小批，不可能覆盖所有词，用 `--allow` 补充。
- 是否真的读卡以生成的音频为准，请自己听一遍。
- 示例台词本是虚构的，用于演示流程；文中提到的文章来自第三方公开内容，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-homophone-check：口播同音词检查
- voice-punct-fix：标点读法修正
- voice-colloquial-check：口播稿口语化检查
- voice-number-spoken：数字口语化
- voice-readback-check：配音回读核对

**关键词**：口播连读卡顿检查、AI配音卡顿怎么办、配音叠字读不顺、AI配音读得卡一下、配音前检查口播稿、voiceover stutter check
