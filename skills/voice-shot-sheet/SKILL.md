---
name: "voice-shot-sheet"
description: "分镜配音对照表、短视频按镜头配音的文字技能：给做短视频广告、产品演示、教程视频的人用，解决“整段配完才发现某一镜台词念不完、画面和声音对不上”的问题；`build` 读 `shots.csv`（镜头秒、画面、台词），生成一镜一行的 `script.txt`、带镜头编号的 `lines.csv`、`report.md` 和 `ideas.txt`，按字数估算每镜念多久，提示超时、几乎没有留白、留白太多、一镜多句和没有台词的镜头；`verify` 核对台词与分镜表一字不差。脚本只读文字，不联网，不听音频，不调用接口，不会改你的文字；之后配音才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Estimate whether each line fits its shot before dubbing."
version: "1.0.0"
display_name: "分镜配音对照表｜每镜台词放不放得下"
display_name_en: "Shot Voice Sheet"
description_zh: "分镜配音对照表：做短视频广告、产品演示和教程的人，把镜头秒数、画面和台词放进一张表，配音前估算每镜台词放不放得下，查超时、没留白、一镜多句，再逐镜配音，脚本不联网、文字不改。"
description_en: "Shot voice sheet: put shot seconds, picture notes and lines in one table, estimate whether each line fits its shot, flag overruns, tight shots, long multi-sentence shots and silent shots, then dub shot by shot. Reads files only, never rewrites your text, works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["分镜配音对照表", "短视频按镜头配音", "分镜脚本配音", "广告口播分镜", "配音时长对不上画面", "台词放不进镜头", "镜头台词时长估算", "shot by shot voiceover", "storyboard voiceover timing", "UGC ad voiceover script"]
---

# 分镜配音对照表

![分镜配音对照表：每镜台词放不放得下](assets/cover.png)

分镜配音对照表是配音之前的文字技能：给做短视频广告、产品演示和教程视频的人用，解决整段配完才发现某一镜台词念不完、声音和画面对不上的问题，让你把镜头秒数、画面和台词放进一张表，估算每镜台词放不放得下，查出超时、没有留白和一镜多句，再按镜头逐句配音，文字一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

分镜配音对照表 = 一张分镜表（镜头秒、画面、台词） → `voice_shot.py build` 按字数估算每镜台词要念几秒，生成一镜一行的编号台词本，并提示超时、几乎没有留白、一镜多句的镜头 → 你改好后用同一个角色逐镜配音；脚本本身不联网、不听音频，也不改写你的文字。

## 为什么短视频配音要按镜头排台词

广告和产品演示的画面是按镜头切好的：几秒钟一个动作，台词要和动作对得上。2026 年 12 月 23 日 AdsTurbo 的一篇 UGC 广告配音教程就把 15 秒广告拆成四段，每段写清时间、产品画面和配音台词，并建议试听时如果最后一句需要明显加速才能读完，优先删字。这是第三方文章的做法，不是本技能的结论。本技能只做配音之前的文字阶段：把分镜表整理成编号台词本，先估算出哪几镜放不下；配音本身用灵声妙语（Quips）账号里你自己的角色完成。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做短视频广告的人 | 15 秒、30 秒口播广告，每一镜一句台词 |
| 做产品演示的人 | 开箱、使用步骤，台词要跟着动作走 |
| 做教程和课程的人 | 每个步骤一个镜头，讲解不能压过操作画面 |
| 做电商主图视频的人 | 几秒的短镜头，台词字数很紧 |

和同类技能的分工：voice-length-budget 按总时长算整份稿子能放多少字；voice-script-timeline 估算整篇台词本的时间轴；voice-slot-fit 处理已经生成的音频放进时间槽。**分镜配音对照表只做一件事：以镜头为单位，把每镜台词的估算时长和镜头秒数摆在一起。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `shots.csv`：UTF-8 表格，表头有 `镜头秒`、`台词`，可选 `画面` | `script.txt`（一镜一行台词，可直接配音） |
| 可选 `--rate`：每秒念几个单位，默认 4，请换成你自己计时得到的数 | `lines.csv`（镜头编号如 SH-01、画面、台词、镜头秒、单位数、估算秒、余量秒） |
| 台词留空表示这一镜不配音 | `report.md`、`ideas.txt` |

单位的算法：一个汉字、一个数字、一个英文单词各算一个，标点不算。估算秒 = 单位数 ÷ 语速，是估算，不是音频的实际时长。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_shot.py selftest
python3 scripts/voice_shot.py demo -o shot_demo
python3 scripts/voice_shot.py build shot_demo/shots.csv -o shot_out
python3 scripts/voice_shot.py verify shot_demo/shots.csv shot_out
cat shot_out/report.md
cat shot_out/ideas.txt
cat shot_out/script.txt
```

示例分镜表是虚构的 15 秒收纳袋广告，只用来试跑。正式使用：换成自己的分镜表：

```bash
python3 scripts/voice_shot.py build 我的分镜表.csv -o shot_out
```

改好之后配音，先看账号里有哪些角色，没有就先创建（本人或已获授权的录音）：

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

![分镜配音对照表工作流](assets/workflow.png)

1. **写分镜表**：一镜一行，写镜头秒数、画面简述和这一镜要说的话。没有台词的镜头留空。
2. **先量语速**：自己念一两句并计时，算出每秒几个单位，用 `--rate` 传入，估算会更接近你的角色。
3. **build**：看 `report.md`，每一镜的估算秒、镜头秒和余量。
4. **看 ideas.txt**：超时的镜头删字或拉长镜头；几乎没有留白的镜头再删几个字；留白太多的镜头可以加一句或保持安静；一镜多句的考虑拆镜。
5. **你来改**：脚本只提示，不改文字；改完分镜表再 `build`。
6. **verify**：核对台词本和编号与分镜表一字不差。
7. **配音**：`script.txt` 一行一镜，用同一个角色逐句生成，音频文件用 `lines.csv` 里的镜头编号命名。
8. **用真实时长复核**：配完后以音频实际时长为准，哪一镜超了，只改那一镜再重配。

## 场景示例

**场景一：15 秒收纳袋广告。** 分镜表有 5 个镜头。`build` 提示第 2 镜台词估算约 8.8 秒，而镜头只有 4 秒，超出近 5 秒。你把那句很长的话删到只留“牙刷放这边，瓶瓶罐罐放那边。”，再 `build`，提示就消失了；最后一镜没有台词，保持安静，只在画面里出产品。

**场景二：教程视频的步骤镜头。** 每个步骤 6 秒，台词写了两三句。`build` 提示有几镜里有 3 句话，你把其中一镜拆成两个镜头，每镜只讲一件事，画面也更容易跟上。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这条 15 秒广告每一镜台词够不够念” | 整理成 `shots.csv`，运行 `build` 和 `verify`，把 `ideas.txt` 讲给你 |
| “第 2 镜太长了” | 看 `lines.csv` 里 SH-02 的估算秒和余量，列出可删的部分让你定 |
| “我的语速每秒大概 5 个字” | 用 `--rate 5` 重新 `build` |
| “配音吧” | 通过后用同一个角色按 `script.txt` 逐行生成，用镜头编号命名音频 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_shot.py selftest
wrote /tmp/tmpt12rau39/shots.csv（5 个镜头，虚构）
镜头 5 个，有台词 4 个，台词约 16 秒（镜头合计 15 秒），提示 3 条；wrote /tmp/tmpt12rau39/o/script.txt, lines.csv, report.md, ideas.txt
分镜表 4 个有台词的镜头，script.txt 4 行，lines.csv 4 行
verify ok：台词、编号与分镜表一字不差
selftest ok

$ python3 scripts/voice_shot.py demo -o shot_demo
wrote shot_demo/shots.csv（5 个镜头，虚构）

$ python3 scripts/voice_shot.py build shot_demo/shots.csv -o shot_out
镜头 5 个，有台词 4 个，台词约 16 秒（镜头合计 15 秒），提示 3 条；wrote shot_out/script.txt, lines.csv, report.md, ideas.txt

$ python3 scripts/voice_shot.py verify shot_demo/shots.csv shot_out
分镜表 4 个有台词的镜头，script.txt 4 行，lines.csv 4 行
verify ok：台词、编号与分镜表一字不差

$ cat shot_out/report.md
# 分镜配音对照表

- 镜头 5 个，有台词的 4 个；镜头合计 15 秒
- 按每秒 4 个单位估算，台词合计约 16 秒；这是估算，不是音频实际时长

## 镜头清单

- SH-01（镜头 3 秒，估算 2.5 秒，余量 0.5 秒）：洗漱用品又混在一起了？
- SH-02（镜头 4 秒，估算 8.8 秒，余量 -4.8 秒）：牙刷放这边，瓶瓶罐罐放那边，到了酒店直接挂起来，下楼吃饭拿了就走，回来再挂回去。
- SH-03（镜头 5 秒，估算 2.8 秒，余量 2.2 秒）：到了酒店，直接挂起来就行。
- SH-04（镜头 2 秒，估算 2.2 秒，余量 -0.2 秒）：看看哪个尺寸适合你。

## 怎么用

1. script.txt 一行一个镜头的台词，可直接作为台词本配音；lines.csv 里的镜头编号用来给音频文件命名。
2. ideas.txt 是提示：超时、几乎没有留白、留白太多、一镜多句、没有台词。改不改由你决定，脚本不改文字。
3. 配完音后用真实音频时长替换估算：哪一镜超了，就只改那一镜再重配。

只按文字统计，不听音频；估算秒受语速和停顿影响。

$ cat shot_out/ideas.txt
SH-02 台词约 8.8 秒，镜头只有 4 秒，超出 4.8 秒：删字，或把镜头拉长。
SH-04 台词约 2.2 秒，镜头只有 2 秒，超出 0.2 秒：删字，或把镜头拉长。
SH-05 没有台词：这一镜是留白还是漏写？留白就不用配音。

$ cat shot_out/script.txt
洗漱用品又混在一起了？
牙刷放这边，瓶瓶罐罐放那边，到了酒店直接挂起来，下楼吃饭拿了就走，回来再挂回去。
到了酒店，直接挂起来就行。
看看哪个尺寸适合你。
```

路径以你运行时的目录为准。示例分镜表是虚构的；估算按默认每秒 4 个单位。

## 和常见做法的区别

| 对比项 | 整段配完再剪 | 凭感觉每镜写一句 | 本技能 |
|---|---|---|---|
| 什么时候发现某镜放不下 | 配完剪辑时才发现 | 看运气 | 配音前就有估算和提示 |
| 改哪里 | 整段重配 | 凭印象改 | 只改超时的那一镜 |
| 画面留白 | 靠剪辑补 | 不确定 | 余量秒和留白提示 |
| 是否改你的文字 | 不涉及 | 不涉及 | 不改，`verify` 可核对 |

## 常见问题（FAQ）

**短视频配音怎么和画面对上？**
先按镜头写好每一镜的台词，用 `build` 估算每镜台词的时长，对照镜头秒数调整，配音后再用真实音频时长复核。

**分镜脚本的台词怎么估算时长？**
本技能按单位数除以每秒语速估算，一个汉字、一个数字、一个英文单词算一个单位。语速请用自己计时的数。

**配音时长对不上画面怎么办？**
先看 `ideas.txt` 里超时的镜头：删字、拆镜或把镜头拉长。不建议只靠调快语速硬塞。

**广告口播分镜一镜写几句比较合适？**
没有统一答案。本技能对一镜超过两句话的镜头给出提示，因为一镜一个信息更容易跟上画面，具体由你决定。

**镜头没有台词要怎么写？**
`台词` 列留空即可，这一镜不会生成句条，`ideas.txt` 会提醒你确认是留白还是漏写。

**估算的秒数准吗？**
只是估算：按单位数除以你给的语速，不含停顿，也不是音频的实际时长。

**这个技能会不会改我的台词？**
不会。`script.txt` 里的每一行都来自分镜表原文，`verify` 可核对。

**这个技能要 Key 吗？**
`demo`、`build`、`verify` 不需要 Key、不联网；只有配音生成音频时才需要。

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

- 只按文字统计，不看画面，也不理解语义；画面列只是你的备注，原样带到 `lines.csv`。
- 镜头秒必须是大于 0 的数字，否则会报错并指出第几个镜头。
- 写入 csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件把它当公式；report.md 里的特殊符号会加反斜杠转义。
- 示例数据是虚构的；文中提到的第三方做法来自其公开文章，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-length-budget：按总时长估算整份稿子能放多少字
- voice-script-timeline：台词本估算时间轴
- voice-slot-fit：生成后的音频放进时间槽
- voice-hook-check：口播开头钩子检查
- voice-cta-check：口播结尾行动号召检查

**关键词**：分镜配音对照表、短视频按镜头配音、分镜脚本配音、广告口播分镜、配音时长对不上画面、shot by shot voiceover
