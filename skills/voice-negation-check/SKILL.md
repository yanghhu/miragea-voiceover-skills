---
name: "voice-negation-check"
description: "口播否定词检查、配音前找容易听反的句子的文字技能：给做短视频口播、社区和门店通知、课程讲解的人用，解决“稿子写得对，但配成声音后听众把不少于听成不多于、把双重否定听成否定”的问题；`check` 读台词本，按双重否定、一行三个以上否定词、不少于/不超过等界限词加数字、没有/未/无/非加数字这几条规则，列出需要留意的行，生成 neg_list.csv、report.md 和 ideas.txt（只给改写思路）；`verify` 核对清单里每一行与台词本一字不差。脚本只读文字，不联网，不听音频，不调用接口，不会改你的台词；之后配音才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Find easy-to-mishear negatives in a voiceover script before dubbing."
version: "1.0.0"
display_name: "口播否定词检查｜配音前找出容易听反的句子"
display_name_en: "Voiceover Negation Check"
description_zh: "口播否定词检查：做短视频口播、通知公告和课程配音的人，在配音前用台词本找出双重否定、一行多个否定词、不少于不超过加数字这类容易听反的句子，生成清单和改写思路，台词一字不改，不联网。"
description_en: "Voiceover negation check: read your script before dubbing and list the lines where a negative is easy to hear wrongly, such as double negatives, three or more negatives in one line, and limit words like not less than or not more than next to a number. Writes a report, never rewrites your lines, works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["口播否定词检查", "配音稿双重否定", "不少于不超过口播怎么读", "配音前检查口播稿", "口播数字界限词改写", "通知口播容易听错", "AI配音稿校对", "voiceover script negation check", "TTS double negative", "check voiceover script before dubbing"]
---

# 口播否定词检查

![口播否定词检查：配音前找出容易听反的句子](assets/cover.png)

口播否定词检查是配音之前的文字技能：给做短视频口播、通知公告和课程讲解的人用，解决稿子读起来没问题、配成声音后听众却把不少于听成不多于或把双重否定听反的问题，让你给一份台词本，就按双重否定、一行多个否定词和界限词加数字列出需要留意的行，并给出可参考的改写思路，台词一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

口播否定词检查 = 一份台词本 → `voice_neg.py check` 按固定规则列出双重否定、否定词偏多、“不少于/不超过”加数字等容易听反的行 → 你决定要不要改写（`ideas.txt` 给参考写法）→ 改完再配音；脚本本身不联网、不听音频，也不改写你的台词。

## 为什么配音前要查否定词

文字稿里的“不少于 30 人”一眼能看懂，变成声音以后，听众只能听一遍，“不少于”和“不多于”只差一个字，数字又紧跟在后面，最容易听反。2026 年 12 月 20 日一篇短视频配音与字幕制作的文章提醒，生成字幕后逐句校对要重点核对否定词、数字、单位和专有名词；同一周另一篇口播检查文章也提到数字和量词容易顺耳滑过去。这是第三方的做法，不是本技能的结论。本技能做的是把这一步前移：在配音之前，让脚本读台词本，把否定词容易出问题的行按规则列出来。它只看文字，不理解语义，不保证没列出的行不会被听错。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做短视频口播的人 | 活动规则里有“不少于”“不超过”“没有……不能……” |
| 做社区、门店、学校通知的人 | 报名条件和入场要求，听错会引起误会 |
| 做课程和讲解的人 | 一句话里叠了几个“不”，学员要反应一下才懂 |
| 一个人做配音的人 | 没人帮听，想在配音前先把容易说反的句子找出来 |

和同类技能的分工：voice-colloquial-check 查书面腔和长句；voice-number-spoken 把数字改成适合念的写法；voice-ad-wordcheck 查广告用语。**口播否定词检查只盯否定词和界限词，决定哪些句子要在配音前改写或配后重点听。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 台词本：每行一句，空行和 # 开头的行跳过 | `neg_list.csv`（行号、类型、命中、文本、听后确认、备注） |
| 无其他必填参数 | `report.md`（按行号列出要留意的句子和原因） |
| 无 | `ideas.txt`（每种类型一条改写思路，只是参考） |

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_neg.py selftest
python3 scripts/voice_neg.py demo -o neg_demo
python3 scripts/voice_neg.py check neg_demo/script.txt -o neg_out
python3 scripts/voice_neg.py verify neg_demo/script.txt neg_out
cat neg_out/report.md
cat neg_out/ideas.txt
```

示例台词本是虚构的。正式使用：准备好自己的台词本（就是你配音时要用的那份），再检查：

```bash
python3 scripts/voice_neg.py check 我的台词本.txt -o neg_out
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

![口播否定词检查工作流](assets/workflow.png)

1. **定稿台词本**：一行一句，行号以后要和音频文件对得上。
2. **check**：脚本列出双重否定、否定词偏多、界限词加数字的行。
3. **verify**：核对清单与台词本一字不差，命中规则的行都在清单里。
4. **你来改写**：对照 `ideas.txt`，把“不少于 30 人”改成“至少 30 人”之类，自己改台词本。
5. **再 check**：改完再跑一遍，看清单是否变短。
6. **配音并重点听**：用自己的角色生成，再重点听清单里涉及的几行。

## 场景示例

**场景一：社区活动通知。** 一段通知里有“名额不少于 30 人才会开课”“每户不超过 2 个名额”。`check` 把这两行列为“界限+数字”，你改成“至少 30 人报名才开课”“每户最多 2 个名额”，数字前面的歧义就没有了。

**场景二：规则说明。** “没有带证件、没有预约、没有登记的，请先到服务台。”一行三个“没有”。`check` 标成“否定词偏多”，你拆成“请先带好证件、完成预约和登记，没带的到服务台办理”，句子更容易一遍听懂。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “配音前帮我看看这份稿子哪里容易听反” | 运行 `check`，把 `report.md` 讲给你 |
| “确认清单和台词本一致” | 运行 `verify` |
| “把不少于都换成至少，我自己改完你再查” | 你改台词本，再运行 `check` |
| “给我一点改写思路” | 读取 `ideas.txt` 给你 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_neg.py selftest
wrote /tmp/tmpqmvgtizo/script.txt（6 行，虚构）
台词 6 行，8 处需要留意；wrote /tmp/tmpqmvgtizo/o/neg_list.csv, report.md, ideas.txt
台词 6 行，清单 8 条
verify ok：清单里每一行都与台词本一字不差，没有重复，命中规则的行都在清单里
selftest ok

$ python3 scripts/voice_neg.py demo -o neg_demo
wrote neg_demo/script.txt（6 行，虚构）

$ python3 scripts/voice_neg.py check neg_demo/script.txt -o neg_out
台词 6 行，8 处需要留意；wrote neg_out/neg_list.csv, report.md, ideas.txt

$ python3 scripts/voice_neg.py verify neg_demo/script.txt neg_out
台词 6 行，清单 8 条
verify ok：清单里每一行都与台词本一字不差，没有重复，命中规则的行都在清单里

$ cat neg_out/report.md
# 口播否定词检查

- 台词：6 行，8 处需要留意（同一行可能命中多种）
- 规则：双重否定、一行三个以上否定词、不少于/不超过等界限词加数字、没未无非加数字

## 需要留意的行

- 第3行（双重否定：不得不）：本次报名不得不提前，名额不少于30人才会开课。
- 第3行（否定词偏多：3个）：本次报名不得不提前，名额不少于30人才会开课。
- 第3行（界限+数字：不少于）：本次报名不得不提前，名额不少于30人才会开课。
- 第4行（否定词偏多：3个）：每户不超过2个名额，没有预约的居民不能入场。
- 第4行（界限+数字：不超过）：每户不超过2个名额，没有预约的居民不能入场。
- 第5行（双重否定：不是不）：活动并非免费，但也不是不能退，开课前一天都可以取消。
- 第5行（否定词偏多：3个）：活动并非免费，但也不是不能退，开课前一天都可以取消。
- 第6行（否定词偏多：3个）：没有带证件、没有预约、没有登记的，请先到服务台。

## 怎么用

1. 逐行看上面的句子，决定要不要改写；脚本不会替你改。
2. 改写建议见 ideas.txt，只是写法参考。
3. 改完台词再配音；配完后重点听这几行。

脚本只按文字规则找，不理解语义，也不保证没命中的行不会被听错。

$ cat neg_out/ideas.txt
双重否定：说成肯定句更好听：不得不→只能；无不→都
否定词偏多：拆成两句，每句最多一个否定词
界限+数字：把“不少于10”改写成“至少10”，“不超过5”改写成“最多5”
```

路径以你运行时的目录为准。示例台词本是虚构的。

## 和常见做法的区别

| 对比项 | 凭感觉通读 | 配音后全篇听 | 本技能 |
|---|---|---|---|
| 是否有固定规则 | 没有 | 没有 | 按规则列出否定词隐患 |
| 是否需要音频 | 不需要 | 需要 | 只读台词本 |
| 发现问题的时间 | 看运气 | 配音之后 | 配音之前 |
| 是否改台词 | 取决于手动操作 | 取决于手动操作 | 不改，`verify` 可核对 |

## 常见问题（FAQ）

**配音稿里的双重否定会不会被听反？**
会有这个风险。“不得不”“不是不能”这类写法，文字上能看懂，声音里要听众多转一下。`check` 会把它们列出来，建议改成肯定句。

**“不少于”和“不超过”口播怎么读才不会听错？**
可以直接改写成“至少”和“最多”，字数更少、方向更明确。`ideas.txt` 里有这条参考写法。

**口播稿里一句话里有好几个“没有”怎么办？**
一行出现三个以上否定词会被标成“否定词偏多”，建议拆成两句，每句最多一个否定词。

**配音前需要检查哪些地方？**
常见的有否定词、数字、同音词、长句和结尾收口。本技能只负责否定词和界限词这一项。

**这个技能会不会改我的台词？**
不会，清单里每一行都与台词本一字不差，`verify` 可以核对。改不改由你决定。

**它能判断句子的意思吗？**
不能。它只按文字规则找，不理解语义，列出来的行不一定有问题，没列出来的也不保证没有问题。

**这个技能要 Key 吗？**
`demo`、`check`、`verify` 不需要 Key、不联网；只有配音生成音频时才需要。

**英文或其他语言的稿子能用吗？**
这一版规则只针对中文否定词。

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

- 规则只覆盖常见的中文否定词和界限词，不覆盖所有说法；同一行可能命中多种类型，会列多条。
- 写入 csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件把它当公式；report.md 里的特殊符号会加反斜杠转义。
- 只看文字，不听音频；改写思路只是参考，不是结论。
- 行号以台词本里的行号为准（空行和 # 行也占行号）。
- 示例台词本是虚构的；文中提到的做法来自第三方公开内容，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-colloquial-check：口播稿口语化检查
- voice-number-spoken：数字改成适合念的写法
- voice-homophone-check：口播同音词检查
- voice-ad-wordcheck：广告用语检查
- voice-spot-listen：配音抽听清单

**关键词**：口播否定词检查、配音稿双重否定、不少于不超过口播怎么读、配音前检查口播稿、口播数字界限词改写、voiceover script negation check
