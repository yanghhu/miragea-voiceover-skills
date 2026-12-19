---
name: "voice-emotion-arc"
description: "对白情绪节奏核对、多人对白配音情绪曲线检查技能：给做广播剧、短剧配音、有声书对白和游戏剧情的人用，解决“每句台词都能念对，连起来却像一直在吵、或者一直很平，情绪爆发得太早，后面接不住”的问题；你在剧本里按 `角色：[强度] 台词` 给每句标 1 到 5，`check` 生成 arc.txt 强度条、arc.csv、issues.csv 和 report.md，列出未标强度、峰值过早、相邻句突变、连续同一强度、角色全程一个强度；`plan` 按你的强度映射表（intensity_map.csv）把每个强度对应到 speed 和语气标签，再按角色表写出 jobs.csv 和只写不运行的 generate_arc.sh，`verify` 回读核对。脚本只对你自己标的数字做检查，不判断声音好不好听，不改台词、不联网、不调用接口；生成配音时才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。See a whole scene as one emotion curve before you voice it."
version: "1.0.0"
display_name: "对白情绪节奏核对｜多人对白每句强度1到5·一条曲线看整场·按强度生成配音任务单"
display_name_en: "Dialogue Emotion Arc Check"
description_zh: "对白情绪节奏核对：给多人对白、广播剧和短剧台词逐句标情绪强度，生成前先看整场曲线，查峰值过早、突变和连续一个调，再按强度映射语速与语气标签，只生成任务单，不联网不调用接口。"
description_en: "Dialogue emotion arc check: mark every line of a multi-speaker scene with an intensity from 1 to 5, see the whole curve before generating, catch an early peak, sudden jumps and flat runs, then map each level to a speed and tags. Offline planning only."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["对白情绪节奏核对", "多人对白配音情绪", "AI配音情绪太平怎么办", "广播剧配音情绪曲线", "短剧配音情绪标注", "配音情绪强度怎么控制", "对白配音语气标签", "dialogue voiceover emotion arc", "multi speaker tts emotion control", "audio drama script emotion", "ai voice acting too flat"]
---

# 对白情绪节奏核对

![对白情绪节奏核对：一条曲线看整场戏](assets/cover.png)

对白情绪节奏核对是多人对白配音生成前的自查技能：给做广播剧、短剧配音、有声书对白和游戏剧情的人用，解决每句台词都念得对、连起来却一直很激动或一直很平、情绪在前几句就爆满、后面接不住的问题，让你给每句标 1 到 5 的情绪强度，把整场戏看成一条曲线，再按强度生成带语速和语气标签的配音任务单。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

对白情绪节奏核对 = 剧本里每句标 1 到 5 的强度 → `voice_arc.py check` 画出整场强度条并查峰值过早、突变和连续一个调 → `plan` 按强度映射表给每句配上 speed 和语气标签，写成只写不运行的任务单 → 你确认后再生成；脚本本身不联网。

## 为什么要先看一整场的情绪曲线

2026 年 12 月 18 日语音之家介绍了 AAAI 2027 论文 From Script to Drama，并提到新的评测基准 DRAMA-Eval：现有模型在长对话里常常难以保持角色音色一致，也难以从上下文里把握剧本没有明说的表演要求；一个角色情绪爆发得太早，听众就听不出争执是从哪一句升级的。同一天 ElevenLabs 也在讲配音要贴合原说话者的节奏。落到做对白配音的人手里就是：逐句生成之前，先把每句要多激动写下来，一眼看出整场的起伏对不对，比生成完再一句句返工省事。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做广播剧、有声剧的人 | 一场多人争执戏，先标强度再生成，避免从第一句就吵到最高 |
| 做短剧配音的团队 | 每集若干场对白，按强度表统一语速和语气标签 |
| 有声书对白制作 | 长对话里角色情绪逐步升级，检查有没有突然从 5 掉到 1 |
| 游戏剧情配音 | 对白脚本交给配音前，先发一份强度曲线给策划确认 |
| AI 配音总觉得太平的人 | 查是不是整场都停在同一个强度 |

和同类技能的分工：quips-emotion-tag-voiceover 教怎么给单句加语气标签；voice-cast-consistency 核对角色的声音档案；quips-dialogue-stems 负责多角色分轨交付；**对白情绪节奏核对检查一整场戏每句强度的先后关系，再按强度出任务单**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `scene.txt`：每行 `角色：[强度] 台词`，强度 1 到 5，可附标签，如 `[4 压着火]` | `arc.txt` 每句一条强度条、`arc.csv`、`issues.csv`、`report.md` |
| `intensity_map.csv`（intensity、speed、tags）和 `roles.csv`（role、actor_name、model） | `lines/`、`jobs.csv`、只写不运行的 `generate_arc.sh` |

## 规则说明

1. 强度 1 到 5 由你自己定义，1 最平静，5 最激动；脚本只检查数字之间的关系。
2. 全场最高强度不低于 4，却在前 40%（`--early` 可调）的台词里就出现，提示“峰值过早”。
3. 相邻两句强度跨度大于等于 3（`--max-jump` 可调）提示“突变”，戏剧里需要的突变保留即可。
4. 连续 4 句（`--flat-run` 可调）强度完全一样提示“平”。
5. 一个角色至少 3 句且强度全相同，提示“角色单一”。
6. `intensity_map.csv` 里每个强度对应一个 speed（0.25 到 4）和可选语气标签，具体能用哪些标签以 `capabilities` 实时返回为准。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_arc.py selftest
python3 scripts/voice_arc.py demo -o arc_demo
python3 scripts/voice_arc.py check arc_demo/scene.txt -o arc_out
python3 scripts/voice_arc.py check arc_demo/early_peak.txt -o arc_early
```

按强度生成任务单并核对（只写命令，不运行）：

```bash
python3 scripts/voice_arc.py plan arc_demo/scene.txt arc_demo/intensity_map.csv arc_demo/roles.csv -o arc_plan
python3 scripts/voice_arc.py verify arc_demo/scene.txt arc_demo/intensity_map.csv arc_demo/roles.csv -o arc_plan
cat arc_out/arc.txt
head -n 6 arc_plan/generate_arc.sh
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

把自己的剧本、强度映射表和角色表放进来，`plan` 之后确认 `generate_arc.sh` 里的命令，再自己运行（生成时按账号规则计费）：

```bash
python3 scripts/voice_arc.py check 我的对白.txt -o arc_out --max-jump 3
```

## 分步工作流

![对白情绪节奏核对工作流](assets/workflow.png)

1. **写稿**：每行写成 `角色：台词`，可以先不标强度。
2. **标强度**：逐句补上 `[1]` 到 `[5]`，需要时加标签，如 `[4 压着火]`。
3. **check**：看 `arc.txt` 的强度条和 `report.md` 的提示。
4. **调整**：峰值过早就把前面几句降一档，突变是戏需要就保留，连续同调就拉开层次。
5. **plan 与 verify**：按映射表生成任务单，`verify` 回读确认台词和参数没走样。
6. **生成与回听**：确认命令后自己运行，生成后回听被标出的句子。

命令清单见 `examples/notes.txt`，示例剧本见 `examples/scene.txt`。

## 场景示例

**场景一：楼道争执戏。** 9 句对白，林夏和老周从克制（2）一路升到爆发（5），再突然安静（1）。`check` 的强度条一眼看出前 6 句是逐步升级的，只在第 7 到 8 句提示“突变 5 到 1”，这是剧情需要的，保留；然后 `plan` 给强度 1 配低声、强度 5 配激动，生成任务单。

**场景二：一上来就吵的短剧。** `early_peak.txt` 前 4 句全是强度 5，`check` 提示“峰值过早”和“平”。编剧把前两句降到 2 和 3，让听众先有铺垫，再重新 `check` 确认曲线是往上走的。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我看看这场对白情绪有没有起伏” | 补标强度，运行 `check`，给出强度条和提示 |
| “前面太吵了，帮我降一档” | 按 `report.md` 的提示修改前几句强度，再 `check` |
| “按强度出配音任务单” | `plan` 生成 `generate_arc.sh`，说明要计费，等你确认再运行 |
| “确认任务单和剧本一致” | `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_arc.py selftest
已写出示例：/tmp/tmpqm36pfmt/scene.txt、intensity_map.csv、roles.csv、early_peak.txt（early_peak.txt 故意在开头就推到最高强度）
selftest ok

$ python3 scripts/voice_arc.py demo -o arc_demo
已写出示例：arc_demo/scene.txt、intensity_map.csv、roles.csv、early_peak.txt（early_peak.txt 故意在开头就推到最高强度）

$ python3 scripts/voice_arc.py check arc_demo/scene.txt -o arc_out
共 9 条台词，需要看一眼 1 项
[突变] 第 7 条到第 8 条强度从 5 变到 1，跨度 4
输出：arc_out/report.md、arc.txt、arc.csv、issues.csv

$ python3 scripts/voice_arc.py check arc_demo/early_peak.txt -o arc_early
共 9 条台词，需要看一眼 2 项
[峰值过早] 全场最高强度 5 在第 1 条（共 9 条）就出现，后面只能平着走或往下掉
[平] 第 1 到 4 条连续 4 句都是强度 5
输出：arc_early/report.md、arc.txt、arc.csv、issues.csv

$ python3 scripts/voice_arc.py plan arc_demo/scene.txt arc_demo/intensity_map.csv arc_demo/roles.csv -o arc_plan
共 9 条任务，回读核对通过：台词、角色、speed、tags 与剧本和映射表一致
输出：arc_plan/lines/、jobs.csv、generate_arc.sh（只生成，未运行）

$ python3 scripts/voice_arc.py verify arc_demo/scene.txt arc_demo/intensity_map.csv arc_demo/roles.csv -o arc_plan
核对通过：jobs.csv、lines/、generate_arc.sh 与剧本、映射表一致

$ cat arc_out/arc.txt
  1 林夏     ##    克制
  2 老周     ##    
  3 林夏     ###   
  4 老周     ###   躲闪
  5 林夏     ####  压着火
  6 老周     ##### 
  7 林夏     ##### 
  8 老周     #     突然安静
  9 林夏     ##

$ head -n 6 arc_plan/generate_arc.sh
#!/bin/sh
# 只生成、不运行：确认后再 sh generate_arc.sh；需要 MIRAGEA_API_KEY 和账号里同名角色
mkdir -p audio
python3 scripts/miragea_audio.py generate --text-file lines/001.txt --actor-name '我的女声' --model expressive --speed 0.95 --format wav --wait --output audio/001.wav
python3 scripts/miragea_audio.py generate --text-file lines/002.txt --actor-name '我的男声' --model expressive --speed 0.95 --format wav --wait --output audio/002.wav
python3 scripts/miragea_audio.py generate --text-file lines/003.txt --actor-name '我的女声' --model expressive --speed 1.0 --format wav --wait --output audio/003.wav
```

路径以你运行时的目录为准。示例剧本是虚构的。

## 和常见做法的区别

| 对比项 | 逐句凭感觉生成 | 单句加语气标签 | 本技能 |
|---|---|---|---|
| 视角 | 一句一句看 | 一句一句看 | 整场一条曲线 |
| 输出 | 生成完才发现 | 每句一个标签 | 强度条 + 提示清单 + 任务单 |
| 检查项 | 没有 | 没有 | 峰值过早、突变、连续同调、角色单一 |
| 脚本是否联网 | 不涉及 | 不涉及 | 不联网，只检查数字 |

## 常见问题（FAQ）

**多人对白配音的情绪怎么控制？**
先在剧本里给每句标 1 到 5 的强度，看整场曲线是否有铺垫和升级，再把每个强度对应到 speed 和语气标签生成。本技能把这两步做成命令。

**AI配音情绪太平怎么办？**
先用 `check` 看是不是整场停在同一个强度，或者连续很多句强度一样；再拉开层次，用 `intensity_map.csv` 给高低强度配不同的语速和标签。

**广播剧配音的情绪曲线应该是什么样？**
没有统一标准，由剧情决定。常见做法是先铺垫、再逐步升级、在后段到达峰值；脚本只提示峰值是否出现得太早，不替你判断剧情。

**短剧配音怎么做情绪标注？**
每集一个剧本文件，每行 `角色：[强度] 台词`，需要时加标签说明。同一部剧用同一份 `intensity_map.csv`，各集的强度含义才一致。

**能用哪些语气标签？**
以 `capabilities` 实时返回的语气标签为准；映射表里写的标签必须是接口支持的，本技能不替你判断标签是否可用。

**强度的数字会直接让声音变激动吗？**
不会。强度只是你写给自己的标记，脚本把它映射成 speed 和你填的语气标签；最后的效果要生成后回听确认。

**这个技能要 Key 吗？**
`check`、`plan`、`verify`、`demo` 不需要 Key，不联网；只有你自己运行 `generate_arc.sh` 生成配音时才需要 Key。

**和角色声音档案核对有什么区别？**
voice-cast-consistency 检查每个角色用的声音是否一致；本技能检查一整场里每句的情绪强度先后关系，二者可以配合使用。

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

- 脚本只对你自己标的数字做检查，不判断声音好不好听，不改台词，不判断剧情是否合理。
- 强度和 speed、语气标签的对应关系由你自己的映射表决定；标签是否可用以接口实时返回为准。
- `plan` 只写命令清单，不会运行；运行 `generate_arc.sh` 才会生成配音并计费。
- 示例台词是虚构的，用于演示流程。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- quips-emotion-tag-voiceover：单句语气标签配音
- voice-cast-consistency：角色声音档案核对
- quips-dialogue-stems：多角色对白分轨交付
- voice-audition：配音音色试听对比
- quips-pet-dialogue-dubbing：多角色对白配音

**关键词**：对白情绪节奏核对、多人对白配音情绪、AI配音情绪太平怎么办、广播剧配音情绪曲线、短剧配音情绪标注、dialogue voiceover emotion arc
