---
name: "voice-cta-check"
description: "口播结尾行动号召检查、配音前查结尾的文字技能：给做短视频口播、课程讲解、带货口播和有声内容的人用，解决“结尾一口气要关注点赞收藏评论转发、最后一句又长又空，观众听完什么也没做”的问题；`check` 读台词本（每行一句，可写“角色：台词”），查最后几行出现了几种动作（关注、点赞、评论、收藏、转发、私信、链接），按字数和语速估算最后一句几秒说完，标出以上就是、综上所述这类收尾套话和求三连，并提示结尾之前的行里有没有提前要动作，输出 cta.csv、report.md 和 ideas.txt；`verify` 核对结果与台词本原文一致。脚本只提示不改写，不听音频，不联网，不调用接口；之后按账号里的角色逐句生成配音才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Check how a voiceover script ends before generating audio."
version: "1.0.0"
display_name: "口播结尾行动号召检查｜配音前查结尾：一次要几个动作、最后一句时长、收尾套话"
display_name_en: "Closing CTA Checker"
description_zh: "口播结尾行动号召检查：给做短视频口播和课程讲解的人，配音前查结尾一口气要了几个动作，最后一句按字数估算几秒说完，再标出以上就是之类的收尾套话，不改台词，不联网，也无需显卡。"
description_en: "Closing call-to-action checker: before generating voiceover, check how a script ends: how many different asks it makes (follow, like, comment, save, share), whether the last sentence fits a short budget, and whether it closes on a summary phrase. Offline, never rewrites your lines."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["口播结尾行动号召检查", "口播结尾怎么写", "短视频结尾引导关注", "口播结尾话术", "视频结尾行动号召", "结尾引导评论", "配音前检查结尾", "voiceover closing call to action", "video script ending check", "short video CTA checker", "TTS script ending"]
---

# 口播结尾行动号召检查

![口播结尾行动号召检查：配音前查结尾动作数量和最后一句时长](assets/cover.png)

口播结尾行动号召检查是配音前的文字技能：给做短视频口播、课程讲解和带货口播的人用，解决结尾一口气要关注点赞收藏评论转发、最后一句又长又空的问题，让你给一份台词本，就查出结尾要了几种动作、按字数估算最后一句几秒说完，并标出以上就是之类的收尾套话，台词一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

口播结尾行动号召检查 = 台词本（每行一句）→ `voice_cta.py check` 查结尾出现了几种动作、估算最后一句几秒说完、标出收尾套话 → 得到 `cta.csv`、`report.md` 和可尝试的收口类型 → 你自己改结尾 → `verify` 核对结果与原文对得上；脚本本身不联网，也不改写你的台词。

## 为什么配音前要查结尾

2026 年 12 月上旬到中旬，多篇口播写作文章不约而同地提到结尾引导：有的建议把行动号召写成一个动作，比如去评论区回一个字、去置顶链接看对照表，并提醒同时要关注、点赞、转发、评论、加微信等于没有动作；有的把片尾收口总结为悬念续集、下期预告、互动提问三种，并强调收口控制在三秒以内、一次只讲一件事；也有文章提醒，结尾不要用总结陈词收场，而要推动下一步动作。这些是第三方的写作经验，不是统计结论。本技能只做最朴素的一步：在生成配音之前，把结尾几行的动作数量、最后一句字数和收尾套话逐条列出来。它按关键词和字数估算，不是实测，也不保证转化。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做短视频口播的人 | 稿子结尾总是“关注点赞收藏评论转发”一口气念完，想先查一遍 |
| 做带货口播的人 | 结尾既要私信又要点链接，想确认只留一个动作 |
| 做课程讲解、知识口播的人 | 结尾是“以上就是今天的内容，谢谢观看”，想换成下期预告 |
| 批量做配音的人 | 配音前一次检查一批稿子的结尾 |

和同类技能的分工：voice-hook-check 只看开头几行；voice-colloquial-check 查整篇稿子的书面腔；voice-script-timeline 估算整篇的时间轴。**口播结尾行动号召检查只看结尾几行：动作数量、最后一句时长、收尾套话。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 台词本：每行一句，可写“角色：台词”，空行和 # 开头的行跳过 | `cta.csv`（行号、最后一句字数、估算秒数、字数预算、动作类型、提示、最后一句） |
| 可调参数：`--seconds` 最后一句目标秒数，默认 5；`--cpm` 估算语速，默认每分钟 220 字；`--lines` 检查结尾几行，默认 2 | `report.md`（逐行结果）、`ideas.txt`（已用和可试的收口类型） |

## 规则说明

1. 动作数量：在检查的结尾几行里，按关键词数出关注、点赞、评论、收藏、转发、私信、链接这几类动作；同一行出现两种提示 two_actions，三种及以上提示 too_many_actions。
2. 最后一句时长：取最后一行的最后一个完整句子，去掉标点后数字数，按 `--cpm` 估算秒数；超过 `--seconds` 对应的字数预算，提示 last_too_long。
3. 收尾套话：最后一行出现以上就是、综上所述、总之、谢谢观看等，提示 summary_ending；出现求三连、求关注等，提示 begging_phrase；最后一行结尾没有标点，提示 no_end_punct。
4. 结尾几行没有任何动作，提示 no_cta；结尾之前的行里出现动作关键词，提示 mid_cta 并列出行号。
5. 全部是规则提示和字数估算，不是实测，不理解语义；实际时长以生成的音频为准。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_cta.py selftest
python3 scripts/voice_cta.py demo -o cta_demo
python3 scripts/voice_cta.py check cta_demo/script_a.txt -o cta_out
python3 scripts/voice_cta.py verify cta_demo/script_a.txt -o cta_out
cat cta_out/report.md
python3 scripts/voice_cta.py check cta_demo/script_b.txt -o cta_good
cat cta_good/report.md
cat cta_out/ideas.txt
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
python3 scripts/voice_cta.py check 我的台词本.txt -o cta_out --seconds 5 --cpm 250 --lines 3
```

打开 `report.md` 对着改结尾，改完重新 `check` 到满意为止；再按账号里的角色逐句生成配音（生成时按账号规则计费），生成后可用 voice-readback-check 回读核对。

## 分步工作流

![口播结尾行动号召检查工作流](assets/workflow.png)

1. **整理台词本**：每行一句，需要时写成“角色：台词”。
2. **check**：查结尾动作数量、估算最后一句时长、标收尾套话。
3. **看 report.md 和 ideas.txt**：知道结尾要了几个动作、还有哪些收口类型没试过。
4. **自己改结尾**：脚本不改。
5. **重新 check 与 verify**：确认结果与原文对得上。
6. **生成配音**：改好的稿子再逐句生成。

## 场景示例

**场景一：典型结尾。** `script_a.txt` 倒数第二行一口气要了关注、点赞、评论、收藏、转发、私信六种动作，还带“求三连”，`check` 提示 too_many_actions 和 begging_phrase；最后一行是“以上就是今天的全部内容，谢谢大家的观看，我们下期再见”，24 字约 6.5 秒，没有句末标点，提示 last_too_long、summary_ending、no_end_punct。先把动作删到一个，再换成下期预告。

**场景二：改过的结尾。** `script_b.txt` 最后一行“下一条贴出检查表，想看的点关注。”14 字约 3.8 秒，只有关注一种动作，没有收尾套话，提示为 ok。想比较不同结尾时，把每个版本各放一份台词本，分别 `check`，对着 `report.md` 选动作单一、字数合适的几版。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我查查这份口播稿的结尾” | 运行 `check`，读 `report.md` 告诉你要了几个动作、最后一句几秒 |
| “结尾是不是要得太多了” | 把 `cta.csv` 里的动作类型和提示对给你 |
| “我还能试哪种收口” | 把 `ideas.txt` 里标着“可试”的收口类型列给你 |
| “确认没有动我的稿子” | 运行 `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_cta.py selftest
已写出示例：/tmp/tmpq6xd5jhu/script_a.txt、/tmp/tmpq6xd5jhu/script_b.txt（虚构的口播稿）
核对通过：2 行结尾与台词本原文一致，提示与重新检查一致
selftest ok

$ python3 scripts/voice_cta.py demo -o cta_demo
已写出示例：cta_demo/script_a.txt、cta_demo/script_b.txt（虚构的口播稿）

$ python3 scripts/voice_cta.py check cta_demo/script_a.txt -o cta_out
检查结尾 2 行，其中 2 行有提示
明细见 cta_out/cta.csv；可尝试的收口类型见 cta_out/ideas.txt

$ python3 scripts/voice_cta.py verify cta_demo/script_a.txt -o cta_out
核对通过：2 行结尾与台词本原文一致，提示与重新检查一致

$ cat cta_out/report.md
# 口播结尾行动号召检查报告

共 3 行台词，检查最后 2 行；结尾最后一句目标 5.0 秒内说完（按每分钟 220 字，约 18 字）：

- 第 2 行：最后一句 30 字，约 8.2 秒，动作 follow;like;comment;save;share;message，提示 too_many_actions;begging_phrase：关注我，点赞，收藏，评论区留言，转发给朋友，还可以私信我领取
- 第 3 行：最后一句 24 字，约 6.5 秒，动作 -，提示 last_too_long;summary_ending;no_end_punct：以上就是今天的全部内容，谢谢大家的观看，我们下期再见

这是按关键词和字数估算的提示，不是实测，也没有改动你的台词。实际时长以生成的音频为准。

$ python3 scripts/voice_cta.py check cta_demo/script_b.txt -o cta_good
检查结尾 2 行，其中 0 行有提示
明细见 cta_good/cta.csv；可尝试的收口类型见 cta_good/ideas.txt

$ cat cta_good/report.md
# 口播结尾行动号召检查报告

共 3 行台词，检查最后 2 行；结尾最后一句目标 5.0 秒内说完（按每分钟 220 字，约 18 字）：

- 第 2 行：最后一句 11 字，约 3.0 秒，动作 -，提示 ok：先把开头压短，再检查结尾。
- 第 3 行：最后一句 14 字，约 3.8 秒，动作 follow，提示 ok：下一条贴出检查表，想看的点关注。

这是按关键词和字数估算的提示，不是实测，也没有改动你的台词。实际时长以生成的音频为准。

$ cat cta_out/ideas.txt
可试 单一动作型：结尾只要一个动作（关注、评论、收藏三选一）
已用 下期预告型：用一句话讲清下期具体讲什么
已用 互动提问型：抛一个有分歧、好回答的问题
已用 动作加理由型：动作后面接一句做了之后能得到什么
```

路径以你运行时的目录为准。示例台词本是虚构的。

## 和常见做法的区别

| 对比项 | 自己默读掐表 | 生成后再听 | 本技能 |
|---|---|---|---|
| 生成前能否发现动作太多 | 靠感觉，容易漏 | 不能 | 按关键词逐类列出 |
| 是否产生配音费用 | 不涉及 | 会 | 不会，纯文字处理 |
| 是否改动台词 | 不涉及 | 不涉及 | 不改，`verify` 可核对 |
| 能否留下记录 | 不能 | 不能 | `cta.csv` 可追踪 |

## 常见问题（FAQ）

**口播结尾一次要几个动作比较好？**
多篇口播写作文章的建议是一次只要一个动作，比如关注、评论、收藏三选一。本技能按关键词数出结尾出现了几种动作，两种以上就提示，是否保留由你决定。

**口播结尾怎么写才不生硬？**
常见做法是动作后面接一句做了之后能得到什么，或者用一句话预告下期具体讲什么。本技能先帮你查出动作数量、最后一句是否过长，再列出还没试过的收口类型。

**短视频结尾引导关注怎么说？**
可以把“关注我”换成“下一条贴出对照表，想看的点关注”这类带理由的说法。本技能只提示，不替你改写。

**口播结尾最后一句几秒说完合适？**
有文章建议收口控制在三秒以内；本技能默认按 5 秒估算最后一句，可用 `--seconds` 改。这是按字数估算，实际以生成的音频为准。

**结尾可以说以上就是今天的内容吗？**
没有硬性规定。有写作文章建议不要以总结陈词收场，而是推动下一步动作；本技能只提示出现了这类套话，是否保留由你决定。

**结尾引导评论和引导关注能同时写吗？**
可以写，但会被提示 two_actions，因为一次只要一个动作更清楚。要不要同时写由你决定。

**会不会自动帮我改结尾？**
不会。脚本只提示，不改写，台词一字不动。

**这个技能要 Key 吗？**
`check`、`verify`、`demo` 不需要 Key，不联网；之后逐句生成配音时才需要。

**检查通过就一定能提高转化吗？**
不能保证。它只查关键词和字数，不理解语义，也不预测互动数据。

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

- 写入 cta.csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件把它当公式；report.md 里的特殊符号会加反斜杠转义。
- 只按字符和关键词规则查，不理解语义，不保证效果。
- 英文、数字按字符计数，英文稿的字数估算偏差较大；动作关键词目前只覆盖中文说法。
- 只检查结尾几行（默认 2 行），整篇稿子请配合其他检查技能。
- 示例台词本是虚构的，用于演示流程；文中提到的写作建议来自第三方公开文章，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-hook-check：口播开头钩子检查
- voice-colloquial-check：口播稿口语化检查
- voice-length-budget：口播字数计算
- voice-script-timeline：台词本估算时间轴
- voice-readback-check：配音回读核对

**关键词**：口播结尾行动号召检查、口播结尾怎么写、短视频结尾引导关注、口播结尾话术、视频结尾行动号召、voiceover closing call to action
