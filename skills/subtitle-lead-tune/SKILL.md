---
name: "subtitle-lead-tune"
description: "字幕提前量调整、字幕早出现晚消失的文字技能：给做口播、教程、视频翻译和配音视频的人用，解决“字幕和声音同时出现，眼睛总慢半拍”“字幕提前了却和上一句叠在一起”“一句话闪一下就没了”的问题；`transcribe` 用官方客户端把配音或视频识别成带时间的 recognized.srt（可 `--dry-run` 离线看流程）；`check` 只检查 SRT 或 WebVTT 字幕里的时间重叠、显示太短、每秒字数太多；`tune` 把每句开始时间提前 `--lead` 秒、结束时间延后 `--hold` 秒（默认各 0.15 秒），保持前后两句至少相隔 `--min-gap` 秒，不够移动的句子只移动能移动的部分并写进 `ideas.txt`，生成 `tuned.srt`、`changes.csv` 和 `report.md`；`verify` 核对文字一字未改、时间只在范围内移动、没有新增叠在一起的字幕。提前量没有统一标准，先小后大试。脚本只改时间，不改字幕文字，也不重新识别。本地只用 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Shift subtitle in and out times without touching the text."
version: "1.0.0"
display_name: "字幕提前量调整｜字幕早出现一点、晚消失一点"
display_name_en: "Subtitle Lead Tuner"
description_zh: "字幕提前量调整：让每句字幕比声音早出现0.1到0.2秒、读完再多停一会儿，自动避开前后两句不叠在一起，并找出每秒字数过多的句子，脚本只改时间不改字，不联网、无需显卡，可离线试跑。"
description_en: "Subtitle lead tuner: show each subtitle a little before the voice starts and keep it a little after the voice ends, without overlapping its neighbours. Reads SRT or WebVTT, writes tuned.srt, flags cues that are too short or too fast to read. Changes times only, never the text; works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕提前量调整", "字幕比声音提前出现", "字幕提前0.2秒怎么调", "SRT字幕整体提前", "字幕重叠怎么处理", "字幕一闪而过怎么办", "字幕每秒字数太多", "subtitle lead time", "show subtitles before audio", "SRT subtitle timing offset"]
---

# 字幕提前量调整

![字幕提前量调整：字幕早出现一点、晚消失一点](assets/cover.png)

字幕提前量调整是给 SRT 或 WebVTT 字幕统一设置“早出现、晚消失”的文字技能：给做口播、教程、视频翻译和配音视频、想让观众读字幕更舒服的创作者用，解决字幕和声音同一时刻出现导致眼睛慢半拍、整体平移又让前后两句叠在一起的麻烦，让每句字幕比声音早出现一点点、读完再多停一会儿，同时保证相邻两句至少相隔你设定的秒数，并指出显示太短或每秒字数太多的句子，字幕文字一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

字幕提前量调整 = 一份带时间的字幕（SRT 或 WebVTT） + 提前量、延后量、最小间隔三个秒数 → `subtitle_lead.py tune` 把每句字幕的开始时间提前、结束时间延后，遇到前后两句贴得太近就少移一点，生成 `tuned.srt`；脚本只改时间，不改字幕文字，不听声音，也不重新识别。

## 为什么要给字幕留提前量

2026 年 12 月有多篇视频翻译、字幕本地化的教程提到同一件小事：人眼比耳朵快，字幕比语音早出现约 0.1 到 0.2 秒、比语音多停留约 0.1 到 0.2 秒，读起来更舒服，也避免最后一眨眼屏幕就空了；另一篇字幕校对教程建议先用一分钟样片，用开头、中间、结尾三处核对时间码。这些来自第三方文章，不是本技能的结论，提前量多少也因平台和观众而异。

问题是识别出来的字幕通常是“声音一出现字幕就出现”。整体平移 0.15 秒看似简单，但两句之间本来只隔 0.05 秒时，提前后就会和上一句叠在一起，部分播放器会把两句同时显示出来。本技能把“提前多少、延后多少、两句至少隔多少”交给脚本逐句算，算不开的地方少移一点并告诉你。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做口播和知识视频的人 | AI 配音后识别出字幕，想让字幕比声音早一点出现 |
| 做视频翻译和双语字幕的人 | 译文字幕要比原声稍早亮起，读完再消失 |
| 做教程和课件视频的人 | 一句话闪一下就没了，先找出哪几句显示太短 |
| 剪辑师和字幕校对 | 交付前统一做一次时间微调，并留下逐条变化表 |

和同类技能的分工：subtitle-drift-check 检查字幕和音频是否整体错位；subtitle-reflow 重新断句和换行；subtitle-repair 修复格式和时间错误。**字幕提前量调整只做一件事：在不改文字的前提下，给每句字幕统一加上“早出现、晚消失”，并保证相邻两句不叠。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 字幕：UTF-8 的 SRT 或 WebVTT（没有就用 `transcribe` 从音视频识别） | `tuned.srt`（调整后的字幕，文字与原字幕逐条一致） |
| 三个秒数：`--lead` 提前量、`--hold` 延后量、`--min-gap` 两句最小间隔（默认 0.15、0.15、0.08） | `changes.csv`（每条的新旧开始和结束、提前秒、延后秒、每秒字数） |
| `--max-cps`：每秒字数提示线（默认 8，由你自己定，不是标准） | `report.md`、`ideas.txt`（提前量没能用满、延后量没能用满、调整后仍偏快） |

移动规则：开始时间不会早于 0，也不会早于上一句新结束时间加最小间隔；结束时间不会晚于下一句新开始时间减最小间隔。没法完整移动的句子只移动能移动的部分，并在 `ideas.txt` 里列出句号。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_lead.py selftest
python3 scripts/subtitle_lead.py demo -o lead_demo
python3 scripts/subtitle_lead.py check lead_demo/subs.srt
python3 scripts/subtitle_lead.py tune lead_demo/subs.srt -o lead_out --lead 0.15 --hold 0.15
python3 scripts/subtitle_lead.py verify lead_demo/subs.srt lead_out --lead 0.15 --hold 0.15
cat lead_out/ideas.txt
cat lead_out/changes.csv
```

示例字幕是虚构的字幕教程，只用来试跑。正式使用先拿到自己视频的字幕。有现成字幕就直接用；没有字幕，用官方客户端识别（需要 Key，会按账号规则计费，先看 `capabilities`）：

```bash
python3 scripts/subtitle_lead.py transcribe 我的视频.mp4 -o lead_in --dry-run
python3 scripts/subtitle_lead.py transcribe 我的视频.mp4 -o lead_in
```

第一条加 `--dry-run`，离线写出示例字幕，只用来看流程；第二条才会调用接口，需要下面配置好 Key。然后：

```bash
python3 scripts/subtitle_lead.py tune lead_in/recognized.srt -o lead_out
```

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

![字幕提前量调整工作流](assets/workflow.png)

1. **拿到带时间的字幕**：配音或剪辑定稿后导出 SRT，或用 `transcribe` 识别。字幕要对应最终的成片版本。
2. **check 先看问题**：时间重叠、显示太短、每秒字数太多，先知道有几处，不改文件。
3. **tune 设三个秒数**：先用默认的提前 0.15、延后 0.15、间隔 0.08 试；偏好不同就改，提前量太大会让字幕剧透。
4. **看 ideas.txt**：提前量没用满的句子，说明前后两句本来就贴得很近；调整后仍偏快的句子，要拆句或延长显示，这一步需要你判断。
5. **verify**：确认文字一字未改、时间只在范围内移动、没有新增叠在一起的字幕；加 `--strict` 时有任何提示也会失败。
6. **抽看三处再交付**：把 `tuned.srt` 导入剪辑软件，抽看开头、中间、结尾三处，再整条过一遍。

## 场景示例

**场景一：默认参数调一遍。** 用 `demo` 的 8 条字幕，`tune` 调整 6 条；第 5 句和第 7 句前面有空隙，完整提前 0.15 秒；第 1 句在 0 秒开始，无处可提；第 2、3、4 句与上一句只隔零点零几秒，提前量被限制。`ideas.txt` 写出这些句号，并指出第 6 句只显示约 1.15 秒却有二十多个字，要拆句或延长，脚本不替你拆。

**场景二：想要更早一点。** 把提前量改成 0.3、延后量 0.2、最小间隔 0.05，重新 `tune` 并 `verify`，对照 `report.md` 看有多少句没能用满。提前量越大，贴得近的句子越多，通常先小后大试。

```bash
python3 scripts/subtitle_lead.py tune lead_demo/subs.srt -o lead_wide --lead 0.3 --hold 0.2 --min-gap 0.05
python3 scripts/subtitle_lead.py verify lead_demo/subs.srt lead_wide --lead 0.3 --hold 0.2 --min-gap 0.05
cat lead_wide/report.md
```

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “字幕想比声音早出现一点” | 要字幕或用 `transcribe` 识别，运行 `check`、`tune` 和 `verify` |
| “字幕提前 0.2 秒会不会叠在一起” | 先 `check` 看现有间隔，再用 `--lead 0.2` 运行 `tune`，看 `ideas.txt` |
| “哪几句字幕太短、太快” | 运行 `check`，给出句号、时间和每秒字数 |
| “先别调用接口” | `transcribe` 加 `--dry-run`，或直接用已有字幕 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_lead.py selftest
wrote /tmp/tmplah_7qrk/subs.srt（8 条字幕，虚构的字幕教程）
字幕 8 条，调整 6 条，提示 3 条；wrote /tmp/tmplah_7qrk/o/tuned.srt, changes.csv, report.md, ideas.txt
原 8 条，调整后 8 条
verify ok：文字一致，时间只在范围内移动，没有新增叠在一起的字幕
提示 3 条（见 ideas.txt）
selftest ok

$ python3 scripts/subtitle_lead.py transcribe 我的视频.mp4 -o lead_in --dry-run
wrote lead_in/recognized.srt（8 条，示例字幕）  [dry-run：未调用接口]

$ python3 scripts/subtitle_lead.py demo -o lead_demo
wrote lead_demo/subs.srt（8 条字幕，虚构的字幕教程）

$ python3 scripts/subtitle_lead.py check lead_demo/subs.srt
字幕 8 条，发现 1 个问题
- 第 6 句每秒 22.6 个字，高于 8.0（00:13.15），观众可能读不完，考虑拆句或延长。

$ python3 scripts/subtitle_lead.py tune lead_demo/subs.srt -o lead_out --lead 0.15 --hold 0.15
字幕 8 条，调整 6 条，提示 3 条；wrote lead_out/tuned.srt, changes.csv, report.md, ideas.txt

$ python3 scripts/subtitle_lead.py verify lead_demo/subs.srt lead_out --lead 0.15 --hold 0.15
原 8 条，调整后 8 条
verify ok：文字一致，时间只在范围内移动，没有新增叠在一起的字幕
提示 3 条（见 ideas.txt）

$ cat lead_out/ideas.txt
第 1、2、3、4、6、8 句的提前量没能用满 0.15 秒（前一句离得太近或已在开头），只移动了能移动的部分。
第 1、2、3、5、7 句的延后量没能用满 0.15 秒（后一句离得太近），只延后了能延后的部分。
第 6 句调整后仍是每秒 20.0 个字，高于 8.0，延长显示不够，考虑拆句。

$ cat lead_out/changes.csv
﻿序号,原开始,新开始,提前秒,原结束,新结束,延后秒,每秒字数(新),字幕原文
1,"00:00:00,000","00:00:00,000",0.00,"00:00:02,600","00:00:02,600",0.00,7.7,大家好，今天讲怎么给视频字幕设置提前量。
2,"00:00:02,700","00:00:02,680",0.02,"00:00:05,200","00:00:05,200",0.00,7.5,字幕比声音早出现一点点，眼睛会更舒服。
3,"00:00:05,250","00:00:05,250",0.00,"00:00:07,000","00:00:07,000",0.00,6.9,又不能太早，不然会剧透。
4,"00:00:07,050","00:00:07,050",0.00,"00:00:08,200","00:00:08,350",0.15,2.3,好的。
5,"00:00:09,400","00:00:09,250",0.15,"00:00:13,100","00:00:13,100",0.00,4.9,第一步，先把识别出来的字幕导出成文件。
6,"00:00:13,150","00:00:13,150",0.00,"00:00:14,300","00:00:14,450",0.15,20.0,第二步，运行提前量调整，这一句比较长所以读起来很赶。
7,"00:00:16,000","00:00:15,850",0.15,"00:00:19,500","00:00:19,500",0.00,5.2,第三步，核对前后两条字幕没有叠在一起。
8,"00:00:19,550","00:00:19,550",0.00,"00:00:22,000","00:00:22,150",0.15,4.6,最后一步，导入剪辑软件。

$ python3 scripts/subtitle_lead.py tune lead_demo/subs.srt -o lead_wide --lead 0.3 --hold 0.2 --min-gap 0.05
字幕 8 条，调整 6 条，提示 3 条；wrote lead_wide/tuned.srt, changes.csv, report.md, ideas.txt

$ python3 scripts/subtitle_lead.py verify lead_demo/subs.srt lead_wide --lead 0.3 --hold 0.2 --min-gap 0.05
原 8 条，调整后 8 条
verify ok：文字一致，时间只在范围内移动，没有新增叠在一起的字幕
提示 3 条（见 ideas.txt）

$ cat lead_wide/report.md
# 字幕提前量调整报告

- 字幕 8 条，调整了 6 条；提前 0.30 秒、延后 0.20 秒、最小间隔 0.05 秒
- 提前量没用满：6 条；延后量没用满：5 条
- 调整后仍偏快（每秒超过 8.0 字）：1 条

## 怎么用

1. tuned.srt 是调整后的字幕，文字与原字幕逐条一致；导入剪辑软件前先抽看开头、中间、结尾三处。
2. changes.csv 逐条列出新旧时间和每秒字数；ideas.txt 列出需要你判断的地方。
3. 提前量是个人或平台偏好，不是标准；先用 0.1 到 0.2 秒试，再按成片观感微调。

脚本只改时间，不改字幕文字，也不重新识别。
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 剪辑软件里整体平移 | 让大模型改时间码 | 本技能 |
|---|---|---|---|
| 前后两句会不会叠 | 间隔小的地方会叠 | 可能算错 | 逐句保持最小间隔，不够就少移并提示 |
| 字幕文字 | 不涉及 | 可能顺手改写 | 不改，`verify` 逐条核对 |
| 结束时间 | 只能整体移 | 不固定 | 开始和结束分开设，延后量也受下一句限制 |
| 能追溯吗 | 难 | 难 | `changes.csv` 逐条列新旧时间 |

## 常见问题（FAQ）

**字幕提前量调整是什么？**
给每句字幕的开始时间往前挪一点、结束时间往后留一点，让观众先看到字再听到声音。本技能用脚本逐句完成，并保证相邻两句不叠。

**字幕比声音提前出现多少秒合适？**
第三方教程常提 0.1 到 0.2 秒，但这不是标准。本技能默认 0.15 秒，你可以用 `--lead` 改；先用小值，在成片里抽看开头、中间、结尾三处再决定。

**字幕提前后和上一句叠在一起怎么办？**
`tune` 会让每句开始时间不早于上一句新结束时间加 `--min-gap`；贴得太近的句子少移一点，并在 `ideas.txt` 里写出句号。想要更多提前量，先看是否能延长两句之间的空隙。

**SRT 字幕整体提前怎么做？**
整体平移用剪辑软件即可。如果担心叠句、想同时设置延后量并保留逐条变化表，用 `tune`；它按逐句计算，不是整体平移。

**字幕一闪而过、每秒字数太多怎么办？**
`check` 和 `tune` 会把低于 `--min-dur` 或高于 `--max-cps` 的句子列出来。延后量能延长一点显示时间，但根本办法是拆句或精简文字，脚本不替你改字。

**会改我的字幕文字吗？**
不会。只改时间；`verify` 会逐条核对文字，有任何一句不同都会失败。

**支持 WebVTT 吗？**
读取支持 SRT 和 WebVTT，输出统一写成 SRT；需要其他格式时用 subtitle-format-convert。

**这个技能要 Key 吗？**
`demo`、`check`、`tune`、`verify` 不需要 Key、不联网；只有 `transcribe` 识别音视频时才需要。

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

- 只改时间：不改字幕文字、不翻译、不重新断句，也不判断哪句该拆。
- 提前量和最小间隔是偏好值，没有统一标准，平台和观众习惯不同；每秒字数提示线也由你自己设。
- 字幕必须对应你要交付的成片；剪辑后时间变了，要用成片重新取字幕。
- 读不出来的字幕文件会给出清楚的中文提示，不会静默丢条。
- 写入 csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件当公式。
- 示例数据是虚构的；文中提到的第三方文章来自其公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-drift-check：字幕与音频是否整体错位检查
- subtitle-reflow：字幕重新断句和换行
- subtitle-repair：字幕格式和时间错误修复
- subtitle-format-convert：SRT、WebVTT 等字幕格式转换
- voice-cue-sheet：先配音后排画面，字幕对到秒、帧号和时间码

**关键词**：字幕提前量调整、字幕比声音提前出现、字幕提前0.2秒怎么调、SRT字幕整体提前、字幕重叠怎么处理、字幕一闪而过怎么办、subtitle lead time
