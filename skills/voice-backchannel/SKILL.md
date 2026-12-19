---
name: "voice-backchannel"
description: "对白附和语规划、AI配音对话更像真人聊天的技能：给做多人对白配音、AI播客、广播剧、短剧台词的人用，解决“两个人轮流念稿、一个人一口气说一大段、另一个人全程没有反应”听起来像读稿的问题；台词本每行写 `角色：台词`，`check` 按字数找出一个角色连续说太久的段落，在句末标点处给出附和点建议；`plan` 把短附和（嗯、是吗、然后呢，可用自己的 REACTIONS.txt）作为独立短行插入，输出 with_reactions.txt、jobs.csv、逐行文本和只列出不运行的 generate_jobs.sh；`verify` 去掉插入行并合并拆开的行，核对原台词一字未改。脚本只做文字处理，不听音频，不联网、不调用接口；之后逐行生成配音时才需要 Key 和账号里的角色。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Plan short listener reactions for long monologues in a dialogue script."
version: "1.0.0"
display_name: "对白附和语规划｜AI配音一个人说太久没人接话·在句末插入嗯是吗然后呢听起来更像真聊天"
display_name_en: "Dialogue Backchannel Planner"
description_zh: "对白附和语规划：给多人对白配音、AI播客和广播剧的台词本找出一个角色连说太久、没人接话的地方，在句末建议并插入嗯、是吗、然后呢这类短附和，原台词保持不变，不联网，不调用接口。"
description_en: "Dialogue backchannel planner: find stretches where one role talks too long with nobody answering, propose short listener reactions at sentence ends, write a new script with them inserted and prove the original lines are untouched. Offline text work only."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["对白附和语规划", "AI配音对话像读稿怎么办", "多人对白配音自然接话", "AI播客对话更自然", "配音插入嗯是吗然后呢", "广播剧对白附和", "短剧配音对白台词优化", "ai dialogue backchannel", "natural two host podcast script", "multi speaker voiceover monologue", "ai voice conversation sounds scripted"]
---

# 对白附和语规划

![对白附和语规划：在连说太久的地方插入短附和](assets/cover.png)

对白附和语规划是多人对白台词的文字处理技能：给做 AI 播客、广播剧、短剧配音和多角色视频配音的人用，解决一个角色一口气说一大段、另一个角色全程没有任何反应，合成出来像两个人轮流念稿、不像真聊天的问题，让你按字数找出连说太久的地方，在句末插入嗯、是吗、然后呢这样的短附和，并确认原台词一字未改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

对白附和语规划 = 台词本每行写 `角色：台词` → `voice_backchannel.py check` 按字数找出一个角色连说太久、没人接话的段落 → `plan` 在句末插入嗯、是吗、然后呢这类短附和 → `verify` 确认原台词一字未改 → 再逐行生成配音；脚本本身不联网。

## 为什么要在生成前给长段对白加附和语

2026 年 12 月 19 日 Gradium 发布全双工文字转语音，介绍里说以前常见的 AI 播客是把每句话单独合成再按顺序拼起来，句子之间没人插嘴、没人附和，听久了像两个人轮流念稿；真人聊天会在对方说话时“嗯”一声（报道见 XiaoHu.AI 12 月 19 日）。同一周的 AAAI 2027 论文 From Script to Drama 也在讨论多人对白怎样才像一场戏。我们的接口按句生成配音，没有“边听边插话”的模型，但你可以在台词本里把附和写成独立的短行，由对方角色单独生成，效果就是长段中间有人接一声。先在文字阶段规划好，比合成完再补要省事。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做 AI 播客的人 | 主持人讲一大段，嘉宾全程不出声，想让嘉宾适当接一句 |
| 做广播剧、有声剧的人 | 角色回忆、讲故事的长段，想在中间加听者的反应 |
| 做短剧配音的团队 | 一集台词里有大段独白，插入对手角色的短反应 |
| 视频多角色配音 | 讲解员与搭档的双人讲解，想显得更像对话 |
| 客服、教学对话样例 | 老师一口气讲完，学生没有任何回应，想补上 |

和同类技能的分工：voice-turn-gap 量时间线里相邻两条的间隔；voice-emotion-arc 看情绪强度；ai-podcast-voiceover 负责双人播客成稿和生成；dialogue-stems 负责多角色分轨交付；**对白附和语规划只在文字阶段处理“一个人说太久没人接话”**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 台词本：每行 `角色：台词`（全角或半角冒号） | `report.md`、`stretches.csv`（每段连续发言的字数）、`points.csv`（附和点建议） |
| 可选：`--max-chars`、`--listener`、`--reactions REACTIONS.txt` | `with_reactions.txt`、`jobs.csv`、`lines/` 逐行文本、只列出不运行的 `generate_jobs.sh` |

## 规则说明

1. 同一角色的连续几行算一段发言，字数不计标点，超过 `--max-chars`（默认 60）才处理。
2. 附和点只放在句末标点（句号、感叹号、问号、分号）之后；一段发言的最后一句后面不加。
3. 每两个附和点之间、以及附和点之后剩下的内容，都尽量不超过 `--max-chars`，太短的尾巴不再拆。
4. 说附和语的角色：`--listener` 指定的人；不指定时是最近说过话的另一个角色。
5. 附和语来自 `--reactions` 文件（每行一条）或内置的几条，按顺序轮流使用；插入的行末尾标 `〔插入〕`，方便你一眼找出。
6. 原台词只会在附和点处拆成两行，文字不增不减；`verify` 会证明这一点。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_backchannel.py selftest
python3 scripts/voice_backchannel.py demo -o bc_demo
python3 scripts/voice_backchannel.py check bc_demo/talk.txt -o bc_out
python3 scripts/voice_backchannel.py check bc_demo/balanced.txt -o bc_balanced
```

生成带附和语的新台词本，并核对原台词没变：

```bash
python3 scripts/voice_backchannel.py plan bc_demo/talk.txt -o bc_plan --max-chars 40 --reactions bc_demo/reactions.txt
python3 scripts/voice_backchannel.py verify bc_demo/talk.txt -o bc_plan --max-chars 40 --reactions bc_demo/reactions.txt
cat bc_plan/with_reactions.txt
```

示例台词是虚构的。正式使用：先看账号里有哪些角色，没有就先创建（本人或已获授权的录音）：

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

把自己的台词本放进来；角色名要和账号里的角色名一致，才能直接使用 `generate_jobs.sh`：

```bash
python3 scripts/voice_backchannel.py plan 我的对白.txt -o bc_plan --max-chars 50
```

确认附和语合适后，再运行 `generate_jobs.sh` 逐行生成（生成时按账号规则计费），并用 `miragea_audio.py` 现有的子命令查看任务。

## 分步工作流

![对白附和语规划工作流](assets/workflow.png)

1. **写台词本**：每行 `角色：台词`，同一角色可以连写几行。
2. **check**：看 `report.md`，哪一段连说太久，建议在哪里接话。
3. **选附和语**：准备自己的 `REACTIONS.txt`，按角色性格写几句短的，疑问句和肯定句都要有。
4. **plan**：生成 `with_reactions.txt`，读一遍，不合适的行直接删掉或改字。
5. **verify**：确认原台词一字未改，再逐行生成。
6. **回听**：生成后回听附和处，必要时用时间线检查技能量一下接话间隔。

命令清单见 `examples/notes.txt`，示例台词见 `examples/talk.txt`。

## 场景示例

**场景一：社区活动讲述。** `talk.txt` 里老周先后两段共几十字不间断地讲活动经过，林夏全程没有开口。`check` 找出老周第 1 到 2 行连说超过 40 字，在几处句末标点后给出附和点（默认 60 字时是 2 处，调成 40 字时是 3 处）；`plan` 用 `reactions.txt` 里的“嗯嗯。”“真的吗？”“接着说。”轮流生成新台词本，原台词只是在这些位置被拆开。

**场景二：快递柜问答。** `balanced.txt` 的店员和顾客一问一答，每段都很短，`check` 显示 0 个附和点，不需要任何处理，可以直接去生成配音。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这段对白一个人说太久了，帮我加几句对方的反应” | 运行 `check` 和 `plan`，把 `with_reactions.txt` 交给你确认 |
| “附和语换成我自己的口头禅” | 把口头禅写进 REACTIONS.txt，用 `--reactions` 重新 `plan` |
| “只让嘉宾接话” | 用 `--listener 嘉宾名` |
| “确认没改我的原话” | `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_backchannel.py selftest
已写出示例：/tmp/tmp5wb62he2/talk.txt（老周一口气讲很久）、balanced.txt（来回自然的对照）、reactions.txt（自定义附和语）
共 5 行，1 段超过 60 字，建议 2 个附和点
第 1 行「早上七点我就到了活动…」之后：林夏 说「嗯。」
第 2 行「医生说老人最怕在楼道…」之后：林夏 说「是吗？」
输出：/tmp/tmp5wb62he2/o/report.md、stretches.csv、points.csv
输出：/tmp/tmp5wb62he2/o/with_reactions.txt、jobs.csv、lines/、generate_jobs.sh（只列出，未运行）
核对通过：原台词 5 行完整保留，插入 2 个附和行
selftest ok

$ python3 scripts/voice_backchannel.py demo -o bc_demo
已写出示例：bc_demo/talk.txt（老周一口气讲很久）、balanced.txt（来回自然的对照）、reactions.txt（自定义附和语）

$ python3 scripts/voice_backchannel.py check bc_demo/talk.txt -o bc_out
共 5 行，1 段超过 60 字，建议 2 个附和点
第 1 行「早上七点我就到了活动…」之后：林夏 说「嗯。」
第 2 行「医生说老人最怕在楼道…」之后：林夏 说「是吗？」
输出：bc_out/report.md、stretches.csv、points.csv

$ python3 scripts/voice_backchannel.py check bc_demo/balanced.txt -o bc_balanced
共 5 行，0 段超过 60 字，建议 0 个附和点
输出：bc_balanced/report.md、stretches.csv、points.csv

$ python3 scripts/voice_backchannel.py plan bc_demo/talk.txt -o bc_plan --max-chars 40 --reactions bc_demo/reactions.txt
共 5 行，1 段超过 40 字，建议 3 个附和点
第 1 行「早上七点我就到了活动…」之后：林夏 说「嗯嗯。」
第 2 行「九点开始讲座，讲的是…」之后：林夏 说「真的吗？」
第 2 行「医生说老人最怕在楼道…」之后：林夏 说「接着说。」
输出：bc_plan/report.md、stretches.csv、points.csv
输出：bc_plan/with_reactions.txt、jobs.csv、lines/、generate_jobs.sh（只列出，未运行）

$ python3 scripts/voice_backchannel.py verify bc_demo/talk.txt -o bc_plan --max-chars 40 --reactions bc_demo/reactions.txt
核对通过：原台词 5 行完整保留，插入 3 个附和行

$ cat bc_plan/with_reactions.txt
老周：我给你讲讲昨天社区活动的事。早上七点我就到了活动室，桌椅还没摆，我和小陈一起搬了二十多张。
林夏：嗯嗯。〔插入〕
老周：八点居民陆续来了，先签到，再领一个小布袋。
老周：九点开始讲座，讲的是冬天怎么防滑。
林夏：真的吗？〔插入〕
老周：医生说老人最怕在楼道里摔倒，鞋底要选有纹路的，出门前先把楼梯扫干净。
林夏：接着说。〔插入〕
老周：后面还有一个小游戏，答对的人能拿一个暖手宝。
林夏：听起来挺热闹的。
老周：热闹是热闹，就是最后收拾花了一个多钟头。
林夏：辛苦了，下次我也去帮忙。
```

路径以你运行时的目录为准。示例对白是虚构的。

## 和常见做法的区别

| 对比项 | 全部逐句合成再拼接 | 合成后手动补一声“嗯” | 本技能 |
|---|---|---|---|
| 处理阶段 | 无 | 音频阶段 | 台词文字阶段 |
| 找位置 | 凭感觉 | 靠听 | 按字数和句末标点给出建议 |
| 原台词是否保证不变 | 不涉及 | 不涉及 | `verify` 核对一字未改 |
| 脚本是否联网 | 不涉及 | 不涉及 | 不联网，只处理文字 |

## 常见问题（FAQ）

**AI配音的对话像读稿怎么办？**
先看是不是一个人说得太长、另一个人完全没反应。用 `check` 找出连说太久的段落，再用 `plan` 在句末插入短附和，让对方角色接一声。

**AI播客怎么让对话更自然？**
长段发言中间加短附和，附和语不要全是同一个词；准备自己的 REACTIONS.txt，疑问句和肯定句混用。

**多人对白配音里的“嗯”“是吗”要单独生成吗？**
本技能的做法是把附和写成独立的短行，由说附和的角色单独生成一句，再放进时间线。接口按句生成，不会自己在别人说话时插话。

**插入的附和语会改我的原台词吗？**
不会增删原台词的文字，只在附和点把一行拆成两行；`verify` 去掉插入行并合并后与原稿逐字对照。

**广播剧里附和语加多少合适？**
没有统一标准，默认只在超过 60 字的连续发言里按句末标点建议，你可以用 `--max-chars` 调整，也可以删掉不想要的行。

**附和语会不会盖住对方的话？**
本技能只写台词文字，不处理时间线；排进时间线之后，可以用 voice-turn-gap 量一下接话间隔。

**这个技能要 Key 吗？**
`check`、`plan`、`verify`、`demo` 不需要 Key，不联网；只有之后运行 `generate_jobs.sh` 时才需要 Key。

**和对白接话间隔核对有什么区别？**
接话间隔核对量的是时间线上的秒数；本技能在文字阶段处理“一个人说太久”，二者可以先后使用。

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

- 位置只按字数和句末标点判断，不理解剧情，不判断谁适合接话，要不要加由你决定。
- 附和语很短，生成时的语气未必贴合上下文，建议回听后再定稿。
- 台词本每行必须有「角色：」前缀，否则会提示出错行号。
- 示例台词是虚构的，用于演示流程。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-turn-gap：对白接话间隔核对
- voice-emotion-arc：对白情绪节奏核对
- ai-podcast-voiceover：AI播客双人对谈生成
- dialogue-stems：多角色对白分轨交付
- voice-cast-consistency：角色声音档案核对

**关键词**：对白附和语规划、AI配音对话像读稿怎么办、多人对白配音自然接话、AI播客对话更自然、配音插入嗯是吗然后呢、ai dialogue backchannel
