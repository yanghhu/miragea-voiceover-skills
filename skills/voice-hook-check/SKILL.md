---
name: "voice-hook-check"
description: "口播开头钩子检查、配音前查开头三秒的文字技能：给做短视频口播、课程讲解、带货口播和有声内容的人用，解决“稿子开头全是大家好和铺垫，配音出来第一句太长、观众直接划走”的问题；`check` 读台词本（每行一句，可写“角色：台词”），查开头几行有没有大家好、今天我们来聊、随着等套话，按字数和语速估算第一句几秒说完，标出提问、数字、反常识、场景、结果先说五类钩子，输出 hook.csv、report.md 和 ideas.txt；`verify` 核对结果与台词本原文一致。脚本只提示不改写，不听音频，不联网，不调用接口；之后按账号里的角色逐句生成配音才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Check the first three seconds of a voiceover script before generating audio."
version: "1.0.0"
display_name: "口播开头钩子检查｜配音前查开头三秒：套话、第一句时长、提问数字反常识钩子"
display_name_en: "Opening Hook Checker"
description_zh: "口播开头钩子检查：给做短视频口播和课程讲解的人，配音前查开头有没有大家好之类的套话，第一句按字数估算几秒说完，再标出提问、数字、反常识等钩子类型，不改台词，不联网，无需显卡。"
description_en: "Opening hook checker: before generating voiceover, check the first lines of a script for filler greetings, estimate whether the first sentence fits a 3-second budget, and label the hook style (question, number, contrast, scene, result-first). Offline, never rewrites your lines."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["口播开头钩子检查", "短视频黄金三秒口播", "口播开头怎么写", "口播开头套话", "第一句几秒说完", "完播率口播开头", "配音前检查开头", "voiceover opening hook", "first 3 seconds script check", "short video hook checker", "TTS script opening"]
---

# 口播开头钩子检查

![口播开头钩子检查：配音前查开头套话和第一句时长](assets/cover.png)

口播开头钩子检查是配音前的文字技能：给做短视频口播、课程讲解和带货口播的人用，解决稿子开头全是大家好和铺垫、第一句太长观众直接划走的问题，让你给一份台词本，就查出开头套话、按字数估算第一句几秒说完，并标出提问、数字、反常识、场景、结果先说这几类钩子，台词一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

口播开头钩子检查 = 台词本（每行一句）→ `voice_hook.py check` 查开头套话、估算第一句几秒说完、标出钩子类型 → 得到 `hook.csv`、`report.md` 和可尝试的钩子类型 → 你自己改开头 → `verify` 核对结果与原文对得上；脚本本身不联网，也不改写你的台词。

## 为什么配音前要查开头三秒

2026 年 12 月中旬，Tik2Text 发布了一份基于 200 条中英口播开头语料的“黄金 3 秒”实测报告：按常规口播每分钟 220 字估算，3 秒大约只能说 11 个字，中文开头中位长度是 13 个字，提问开场占 38%，纯寒暄的“大家好，今天分享一个好物”在有效开头样本里占比为 0。同一周的多篇口播写作文章也反复强调：第一句别自我介绍，直接给结论、冲突或观众正在纠结的问题。这些都是第三方的统计和经验，本技能只做最朴素的一步：在生成配音之前，把开头几行的套话、第一句字数和钩子类型逐条列出来。它按字数估算，不是实测，也不保证完播率。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做短视频口播的人 | 稿子开头总是“大家好，今天我们来聊”，想先查一遍 |
| 做带货口播的人 | 第一句太长，想压到几秒内说完 |
| 做课程讲解、知识口播的人 | 同一条内容准备几个不同开头，看各自钩子类型 |
| 批量做配音的人 | 配音前一次检查一批稿子的开头 |

和同类技能的分工：voice-colloquial-check 查整篇稿子的书面腔；voice-length-budget 按总时长倒推能写多少字；voice-script-timeline 估算整篇的时间轴。**口播开头钩子检查只看开头几行：套话、第一句时长、钩子类型。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 台词本：每行一句，可写“角色：台词”，空行和 # 开头的行跳过 | `hook.csv`（行号、字数、估算秒数、字数预算、钩子类型、提示、第一句） |
| 可调参数：`--seconds` 目标秒数，默认 3；`--cpm` 估算语速，默认每分钟 220 字；`--lines` 检查开头几行，默认 2 | `report.md`（逐行结果）、`ideas.txt`（已用和可试的钩子类型） |

## 规则说明

1. 开头套话：开头 30 个字内出现大家好、各位朋友、欢迎来到、今天我们来聊、随着、我是、相信大家等，提示。
2. 第一句时长：取第一个句号、问号、感叹号或分号之前的内容，去掉标点后数字数，按 `--cpm` 估算秒数；超过 `--seconds` 对应的字数预算，提示 too_long。
3. 钩子类型：按关键词粗分提问、数字、反常识、场景、结果先说五类，没命中任何一类提示 no_hook_style。
4. 全部是规则提示和字数估算，不是实测，不理解语义；实际时长以生成的音频为准。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_hook.py selftest
python3 scripts/voice_hook.py demo -o hook_demo
python3 scripts/voice_hook.py check hook_demo/script_a.txt -o hook_out
python3 scripts/voice_hook.py verify hook_demo/script_a.txt -o hook_out
cat hook_out/report.md
python3 scripts/voice_hook.py check hook_demo/script_b.txt -o hook_good
cat hook_good/report.md
cat hook_out/ideas.txt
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
python3 scripts/voice_hook.py check 我的台词本.txt -o hook_out --seconds 3 --cpm 250 --lines 3
```

打开 `report.md` 对着改开头，改完重新 `check` 到满意为止；再按账号里的角色逐句生成配音（生成时按账号规则计费），生成后可用 voice-readback-check 回读核对。

## 分步工作流

![口播开头钩子检查工作流](assets/workflow.png)

1. **整理台词本**：每行一句，需要时写成“角色：台词”。
2. **check**：查套话、估算第一句时长、标钩子类型。
3. **看 report.md 和 ideas.txt**：知道哪行太长、还有哪些钩子类型没试过。
4. **自己改开头**：脚本不改。
5. **重新 check 与 verify**：确认结果与原文对得上。
6. **生成配音**：改好的稿子再逐句生成。

## 场景示例

**场景一：典型开头。** `script_a.txt` 第 1 行是“大家好，今天我们来聊一聊……”，`check` 提示套话“大家好/今天我们来聊”，第一句 33 字、约 9 秒，远超 3 秒对应的 11 字预算；第 2 行 10 字、约 2.7 秒，正常。先把第 1 行拆短，再重新检查。

**场景二：改过的开头。** `script_b.txt` 第 1 行“口播开头总被划走？”8 字、约 2.2 秒，标为提问型，没有套话。想比较不同开头时，把每个版本各放一份台词本，分别 `check`，对着 `report.md` 选字数合适、类型不同的几版。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我查查这份口播稿的开头” | 运行 `check`，读 `report.md` 告诉你哪行有套话、哪行太长 |
| “第一句几秒能说完” | 把 `hook.csv` 里的估算秒数和字数预算对给你 |
| “我还能试哪种开头” | 把 `ideas.txt` 里标着“可试”的钩子类型列给你 |
| “确认没有动我的稿子” | 运行 `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_hook.py selftest
已写出示例：/tmp/tmpoi5s218s/script_a.txt、/tmp/tmpoi5s218s/script_b.txt（虚构的口播稿）
核对通过：2 行开头与台词本原文一致，提示与重新检查一致
selftest ok

$ python3 scripts/voice_hook.py demo -o hook_demo
已写出示例：hook_demo/script_a.txt、hook_demo/script_b.txt（虚构的口播稿）

$ python3 scripts/voice_hook.py check hook_demo/script_a.txt -o hook_out
检查开头 2 行，其中 1 行有提示
明细见 hook_out/hook.csv；可尝试的钩子类型见 hook_out/ideas.txt

$ python3 scripts/voice_hook.py verify hook_demo/script_a.txt -o hook_out
核对通过：2 行开头与台词本原文一致，提示与重新检查一致

$ cat hook_out/report.md
# 口播开头钩子检查报告

共检查开头 2 行，目标 3.0 秒内说完第一句（按每分钟 220 字，约 11 字）：

- 第 1 行：33 字，约 9.0 秒，钩子类型 question，提示 filler:大家好/今天我们来聊;too_long：大家好，今天我们来聊一聊，关于新手账号怎样把内容做得更吸引人
- 第 2 行：10 字，约 2.7 秒，钩子类型 number，提示 ok：第一个方法是确定选题。

这是按规则和字数估算的提示，不是实测，也没有改动你的台词。实际时长以生成的音频为准。

$ python3 scripts/voice_hook.py check hook_demo/script_b.txt -o hook_good
检查开头 2 行，其中 0 行有提示
明细见 hook_good/hook.csv；可尝试的钩子类型见 hook_good/ideas.txt

$ cat hook_good/report.md
# 口播开头钩子检查报告

共检查开头 2 行，目标 3.0 秒内说完第一句（按每分钟 220 字，约 11 字）：

- 第 1 行：8 字，约 2.2 秒，钩子类型 question，提示 ok：口播开头总被划走？
- 第 2 行：9 字，约 2.5 秒，钩子类型 number，提示 ok：第一句压短到八个字。

这是按规则和字数估算的提示，不是实测，也没有改动你的台词。实际时长以生成的音频为准。

$ cat hook_out/ideas.txt
已用 提问型：把观众正在纠结的一个具体问题放在第一句
已用 数字型：第一句里放一个具体数字或时长
可试 反常识型：先说一个和直觉相反的判断
可试 场景型：描述观众正在经历的一个具体场景
可试 结果先说型：第一句就说做完之后的结果
```

路径以你运行时的目录为准。示例台词本是虚构的。

## 和常见做法的区别

| 对比项 | 自己默读掐表 | 生成后再听 | 本技能 |
|---|---|---|---|
| 生成前能否发现套话 | 靠感觉，容易漏 | 不能 | 按关键词逐行列出 |
| 是否产生配音费用 | 不涉及 | 会 | 不会，纯文字处理 |
| 是否改动台词 | 不涉及 | 不涉及 | 不改，`verify` 可核对 |
| 能否留下记录 | 不能 | 不能 | `hook.csv` 可追踪 |

## 常见问题（FAQ）

**口播开头黄金三秒能说多少字？**
按每分钟 220 字估算，3 秒约 11 个字；语速快就多一点。本技能默认按这个估算，可用 `--cpm` 调整，实际以你生成的音频为准。

**口播开头怎么写才不会被划走？**
常见做法是第一句直接给结论、问题或冲突，不打招呼、不铺垫。本技能先帮你查出套话和第一句是否过长，再标出已用的钩子类型。

**口播开头能说大家好吗？**
没有硬性规定。很多口播教程建议把问候放到后面或省略；本技能只提示开头出现了问候套话，是否保留由你决定。

**第一句几秒说完怎么算？**
去掉标点和空格数出字数，再按每分钟字数换算秒数。这是估算，不同声音和语速结果不同，请生成后试听。

**提问型、数字型、反常识型开头有什么区别？**
提问型用问题开头，数字型在第一句放数字，反常识型先说与直觉相反的判断。本技能按关键词粗分，只作参考，不判断哪种效果更好。

**会不会自动帮我改开头？**
不会。脚本只提示，不改写，台词一字不动。

**这个技能要 Key 吗？**
`check`、`verify`、`demo` 不需要 Key，不联网；之后逐句生成配音时才需要。

**检查通过就一定能留住观众吗？**
不能保证。它只查套话、字数和关键词，不理解语义，也不预测播放数据。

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

- 写入 hook.csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件把它当公式；report.md 里的特殊符号会加反斜杠转义。
- 只按字符和关键词规则查，不理解语义，不保证效果。
- 英文、数字按字符计数，英文稿的字数估算偏差较大。
- 只检查开头几行（默认 2 行），整篇稿子请配合其他检查技能。
- 示例台词本是虚构的，用于演示流程；文中的统计来自 Tik2Text 公开报告，非本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-colloquial-check：口播稿口语化检查
- voice-length-budget：口播字数计算
- voice-script-timeline：台词本估算时间轴
- voice-script-clean：配音稿清理
- voice-readback-check：配音回读核对

**关键词**：口播开头钩子检查、短视频黄金三秒口播、口播开头怎么写、口播开头套话、第一句几秒说完、voiceover opening hook
