---
name: "voice-turn-gap"
description: "对白接话间隔核对、多人对白配音接话节奏检查技能：给做广播剧、短剧配音、有声书对白、视频多角色配音的人用，解决“每句配音都对，合起来却接话太赶像抢答、或者隔很久像冷场、两个人说话重叠”的问题；你把对白时间线写成字幕文件，每条写 `角色：台词`，`check` 逐条量与上一条的间隔（秒，负数是重叠），按你定的阈值列出接得太紧、冷场、抢话、同角色重叠、同一角色连说多条和没写角色的条目，生成 timeline.txt 逐条间隔表、turns.csv、issues.csv、report.md 以及每个角色的说话时长；`verify` 重新计算并回读核对。脚本只量你给的时间，不听音频，不改字幕，不判断戏好不好，不联网、不调用接口；之后生成配音时才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Measure every reply gap in a dialogue timeline before you dub it."
version: "1.0.0"
display_name: "对白接话间隔核对｜多人对白配音接话太紧·冷场·抢话·同角色连说一次看清"
display_name_en: "Dialogue Turn Gap Check"
description_zh: "对白接话间隔核对：给多人对白配音、广播剧和短剧台词的时间线逐条量接话间隔，找出接得太紧、冷场、抢话和同角色连说，并统计每个角色的说话时长，只量你给的时间数字，不联网，不调用接口。"
description_en: "Dialogue turn gap check: measure the gap between every reply in a multi-speaker dubbing timeline, flag replies that come too fast, dead air, interruptions and one role talking too long, and total each role's talk time. Offline measuring only."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["对白接话间隔核对", "多人对白配音接话节奏", "AI配音对话太赶怎么办", "配音抢话冷场检查", "多角色配音时间线检查", "广播剧配音接话停顿", "短剧配音对白间隔", "dialogue dubbing turn taking gap", "multi speaker voiceover timing", "audio drama reply pause", "ai voice dialogue overlap"]
---

# 对白接话间隔核对

![对白接话间隔核对：逐条量接话间隔](assets/cover.png)

对白接话间隔核对是多人对白配音的时间线自查技能：给做广播剧、短剧配音、有声书对白和多角色视频配音的人用，解决每句配音都没问题、合起来却接话太赶像抢答、隔太久像冷场、两个人声音重叠或同一个角色连说很多条的问题，让你把对白时间线写成字幕、逐条量出接话间隔，并给每个角色统计说话时长。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

对白接话间隔核对 = 把对白时间线写成字幕、每条标 `角色：台词` → `voice_turn.py check` 逐条量与上一条的间隔 → 列出接得太紧、冷场、抢话、同角色连说 → 你按提示改时间线 → `verify` 回读确认；脚本本身不联网。

## 为什么要在对口型和合成前量一遍接话间隔

2026 年 12 月 18 日 ElevenLabs 介绍配音翻译方法时提到，一句台词能占多长不只看它自己，还要看原说话者的停顿、反应、被打断，以及另一位说话者什么时候接话（报道见 remio 12 月 19 日《ElevenLabs 将配音时长纳入翻译环节》）；同一天 OpenAI 发布 GPT-Live-1.2，把能同时听和说的全双工语音扩展到视频，模型要自己判断什么时候开口。对做多人对白配音的人来说道理一样：每一句都对，不等于接话节奏对。先把整场的接话间隔量出来，比合成完才听出来“怎么像在抢答”省事。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做广播剧、有声剧的人 | 两三个角色的争执戏，查谁接得太赶、哪里冷场 |
| 做短剧配音的团队 | 一集几十条对白，批量查接话间隔和同一角色连说 |
| 视频多角色配音 | 把各角色的配音按时间线排好后，先量间隔再合成 |
| 有声书对白制作 | 查长对话里是不是一个角色一口气说了太多条 |
| 客服、IVR 对话样例制作 | 问答之间的停顿是否像真人接话 |

和同类技能的分工：voice-gap-check 查整轨配音与字幕之间的空隙；voice-slot-fit 查每句配音是否放得进自己的时间槽；voice-emotion-arc 看情绪强度；quips-dialogue-stems 负责多角色分轨交付；**对白接话间隔核对只看相邻两条、不同角色之间的间隔**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 对白时间线字幕：每条文字写成 `角色：台词` | `timeline.txt` 逐条间隔表、`turns.csv`、`issues.csv`、`report.md`（含每个角色的说话时长） |
| 可选阈值：`--min-reply`、`--max-reply`、`--run` | 按你的阈值列出的问题清单 |

## 规则说明

1. 间隔 = 本条开始时间减上一条结束时间，单位秒，负数表示重叠。
2. 不同角色之间间隔小于 `--min-reply`（默认 0.15 秒）：接得太紧。
3. 不同角色之间间隔大于 `--max-reply`（默认 1.5 秒）：冷场。
4. 不同角色之间出现重叠：抢话，是不是戏需要由你决定，保留即可。
5. 同一角色相邻两条重叠：同角色重叠，通常是时间线写错了。
6. 同一角色连续 `--run`（默认 4）条以上：连说，提示中间可以插入别人的反应。
7. 没有 `角色：` 前缀的条目会被列出来，不参与间隔判断。默认阈值只是起点，按你的片子自己调。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_turn.py selftest
python3 scripts/voice_turn.py demo -o turn_demo
python3 scripts/voice_turn.py check turn_demo/scene.srt -o turn_out
python3 scripts/voice_turn.py check turn_demo/smooth.srt -o turn_smooth
```

调阈值并回读核对：

```bash
python3 scripts/voice_turn.py check turn_demo/scene.srt -o turn_loose --min-reply 0.05 --max-reply 4
python3 scripts/voice_turn.py verify turn_demo/scene.srt -o turn_out
cat turn_out/timeline.txt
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

把自己的时间线字幕放进来，确认没有问题后再去生成每一句配音（生成时按账号规则计费）：

```bash
python3 scripts/voice_turn.py check 我的对白.srt -o turn_out --max-reply 2
```

## 分步工作流

![对白接话间隔核对工作流](assets/workflow.png)

1. **排时间线**：把各角色台词按先后写成字幕，每条 `角色：台词`。
2. **check**：看 `timeline.txt` 的间隔列和 `report.md` 的提示。
3. **定阈值**：按片子的节奏调 `--min-reply`、`--max-reply`、`--run`，再跑一遍。
4. **改时间线**：太紧就把后一条往后挪，冷场就缩短空隙，连说就考虑插入反应句。
5. **verify**：改完字幕后回读，确认 `turns.csv` 与字幕一致。
6. **生成与回听**：时间线定稿后再逐句生成配音，生成后回听被标出的接话处。

命令清单见 `examples/notes.txt`，示例时间线文字见 `examples/scene.txt`（把它另存为 .srt 即可使用）。

## 场景示例

**场景一：楼道争执戏。** `scene.srt` 里 9 条对白：第 2 条只隔 0.10 秒就接话，提示“接得太紧”；第 4 条在第 3 条结束前 0.30 秒开口，提示“抢话”，这是争执戏需要的，保留；第 5 条隔了 3.00 秒，提示“冷场”，编剧把它提前；林夏第 5 到 8 条连说 4 条，提示“连说”，决定在中间插一句老周的反应。

**场景二：快递柜客服对话。** `smooth.srt` 里店员和顾客四条问答，间隔都在 0.5 到 0.6 秒之间，`check` 没有任何提示，可以直接去生成配音；这个样例也可以当作自己的“自然接话”参照。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我看看这段对白接话节奏有没有问题” | 运行 `check`，给出逐条间隔表和提示 |
| “这场戏我想要一点抢话的感觉” | 用 `--min-reply` 放宽后重跑，保留抢话项并说明 |
| “冷场的地方帮我标出来” | 把 `--max-reply` 改成你要的值再 `check`，读 `issues.csv` |
| “改完字幕再核对一遍” | `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_turn.py selftest
已写出示例：/tmp/tmp5cdj_d57/scene.srt（故意带抢话、冷场、连说）、smooth.srt（接话自然的对照）
selftest ok

$ python3 scripts/voice_turn.py demo -o turn_demo
已写出示例：turn_demo/scene.srt（故意带抢话、冷场、连说）、smooth.srt（接话自然的对照）

$ python3 scripts/voice_turn.py check turn_demo/scene.srt -o turn_out
共 9 条，需要看一眼 5 项
[接得太紧] 第 2 条接第 1 条只隔 0.10 秒（低于 0.15）
[抢话] 第 4 条（老周）在第 3 条（林夏）还没说完时开口，重叠 0.30 秒
[冷场] 第 5 条接第 4 条隔了 3.00 秒（高于 1.50）
[没写角色] 第 9 条没有「角色：」前缀：你先进来吧。
[连说] 林夏 从第 5 条到第 8 条连说 4 条，中间没有别人接话
输出：turn_out/report.md、timeline.txt、turns.csv、issues.csv

$ python3 scripts/voice_turn.py check turn_demo/smooth.srt -o turn_smooth
共 4 条，需要看一眼 0 项
输出：turn_smooth/report.md、timeline.txt、turns.csv、issues.csv

$ python3 scripts/voice_turn.py check turn_demo/scene.srt -o turn_loose --min-reply 0.05 --max-reply 4
共 9 条，需要看一眼 3 项
[抢话] 第 4 条（老周）在第 3 条（林夏）还没说完时开口，重叠 0.30 秒
[没写角色] 第 9 条没有「角色：」前缀：你先进来吧。
[连说] 林夏 从第 5 条到第 8 条连说 4 条，中间没有别人接话
输出：turn_loose/report.md、timeline.txt、turns.csv、issues.csv

$ python3 scripts/voice_turn.py verify turn_demo/scene.srt -o turn_out
核对通过：turns.csv 的 9 行与字幕一致

$ cat turn_out/timeline.txt
  1 林夏                   你昨晚去哪儿了？
  2 老周    +0.10 接得太紧     公司加班，手机没电了。
  3 林夏    +0.60          加班到凌晨三点？
  4 老周    -0.30 抢话       项目要上线，你别多想。
  5 林夏    +3.00 冷场       上周你也是这么说的。
  6 林夏    +0.50          我不是查你。
  7 林夏    +0.30          我是怕你出事。
  8 林夏    +0.30          真的。
  9       +0.30          你先进来吧。
```

路径以你运行时的目录为准。示例对白是虚构的。

## 和常见做法的区别

| 对比项 | 合成完凭耳朵听 | 整轨与字幕空隙检查 | 本技能 |
|---|---|---|---|
| 看的对象 | 最终音频 | 配音与字幕的空隙 | 相邻两条对白之间的接话间隔 |
| 输出 | 听感记录 | 空隙清单 | 逐条间隔表、抢话冷场连说清单、角色说话时长 |
| 阈值 | 凭感觉 | 按字幕 | 按你自己的片子调 |
| 脚本是否联网 | 不涉及 | 不涉及 | 不联网，只量时间 |

## 常见问题（FAQ）

**多人对白配音的接话节奏怎么检查？**
把对白按时间先后写成字幕，每条 `角色：台词`，运行 `check`，看逐条间隔和提示；再按片子的节奏调阈值。

**AI配音对话太赶怎么办？**
先看 `timeline.txt` 里哪几处间隔很小或为负，把后一条往后挪，或者把前一条缩短；调完用 `verify` 核对。

**对话配音里的冷场怎么判断？**
没有统一标准，默认把不同角色之间超过 1.5 秒算作冷场，你可以用 `--max-reply` 改成适合自己节奏的值；戏里需要的沉默保留就行。

**广播剧配音的接话停顿多长合适？**
由剧情和角色决定，本技能不给统一数值，只把每一处间隔量出来，方便你对比自己认为自然的参照，例如 `smooth.srt`。

**抢话一定要改掉吗？**
不一定。争吵、打断本来就会重叠，脚本只把它列出来，保留即可。

**一个角色连说很多条算问题吗？**
不一定，独白很正常；`--run` 默认 4 条，只是提醒你看一眼，需要时可以调大。

**这个技能要 Key 吗？**
`check`、`verify`、`demo` 不需要 Key，不联网；只有之后生成配音时才需要 Key。

**和配音时间槽核对有什么区别？**
voice-slot-fit 看每句配音能不能放进自己的字幕时长；本技能看相邻两条、不同角色之间的间隔，二者可以配合使用。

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

- 脚本只量你给的时间，不听音频，不判断声音好不好听，不判断戏是否合理。
- 字幕要用标准 SRT 时间格式（时:分:秒,毫秒）；时间线写错，结果就会跟着错。
- 默认阈值只是起点，要按自己的片子调整。
- 示例台词是虚构的，用于演示流程。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-gap-check：整轨配音与字幕空隙检查
- voice-slot-fit：逐句配音时长对齐检查
- voice-emotion-arc：对白情绪节奏核对
- quips-dialogue-stems：多角色对白分轨交付
- voice-cast-consistency：角色声音档案核对

**关键词**：对白接话间隔核对、多人对白配音接话节奏、AI配音对话太赶怎么办、配音抢话冷场检查、多角色配音时间线检查、dialogue dubbing turn taking gap
