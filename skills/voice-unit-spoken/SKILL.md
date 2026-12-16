---
name: "voice-unit-spoken"
description: "配音单位符号读法、配音稿单位转口语、数学公式配音技能：给要把含单位和公式的稿子交给 AI 配音的人用，解决 km/h 被念成字母、m² 的小 2 被忽略、-5℃ 被念成减五、x²+y²=z² 读不通顺的问题；`convert` 把数字后面的单位改成中文读法（千米每小时、平方米、摄氏度、吉字节等），把 ±、×、÷、≥、≤、² 等符号和简单公式改成口语，不认识的单位（如 5G、3A）只登记不乱改，输出 spoken.txt、original.txt、changes.csv、skipped.csv 和 report.md，`verify` 重新计算并核对。只改文字，不调用接口，数字本身的读法交给数字口语读法技能；配音用官方客户端，需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Rewrite units and math symbols into spoken wording before TTS."
version: "1.0.0"
display_name: "配音单位符号读法｜千米每小时·平方米·摄氏度·公式读法"
display_name_en: "Voice Unit Spoken"
description_zh: "配音单位符号读法：配音之前把稿子里的km/h、m²、℃、GB等单位和±、×、÷、x²、简单公式改成中文口语读法，未登记的单位只列出不乱改，输出改写清单并可重新核对，本地运行。"
description_en: "Voice unit spoken: before text-to-speech, rewrite units such as km/h, m2, degrees C and GB, plus symbols and simple formulas, into spoken Chinese wording, list unknown units instead of guessing, and verify the result. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音单位符号读法", "配音稿单位转口语", "数学公式配音", "km/h怎么读配音", "AI配音平方米摄氏度读法", "配音稿符号处理", "TTS unit normalization", "text to speech read units correctly", "TTS math formula reading", "spoken form of units before TTS"]
---

# 配音单位符号读法

![配音单位符号读法：把单位和公式改成人会说的读法](assets/cover.png)

配音单位符号读法是配音前的文稿处理技能：给要把含单位、符号和简单公式的稿子交给 AI 配音的人用，解决 km/h 被念成字母、平方米的上标被忽略、零下温度被念成减号、公式读不通顺的问题，把它们改成人会说的中文读法，不认识的单位只登记不乱改，改完可以重新核对。

## 一句话定义

配音单位符号读法 = 一份每行一句的配音稿 → `voice_units.py convert` 先改数字后面的单位（350km/h → 350千米每小时），再改 ± × ÷ ≥ ≤ ² ³ 等符号和 `a=b+c` 这类简单公式 → 写出 `spoken.txt`（交给配音的版本）、`original.txt`、`changes.csv`、`skipped.csv`、`report.md` → `verify` 重新计算并核对；只改文字，不认识的单位只登记，不调用接口。

## 为什么配音前要改单位和符号

2026 年 12 月 16 日，聆芯智语发布 LingX-TTS 2.0，公开材料里把“文本规范化”列为能力，提到能朗读数学公式、物理单位和多音字；同一天 IT之家报道的开源语音模型 Phonon，评测也专门用数字、日期、货币、专有名词等复杂句。说明单位和符号读得对不对，已经是语音合成关注的细节。稿子里写的是 `km/h`、`m²`、`℃`，嘴里要说的是“千米每小时”“平方米”“摄氏度”；配音前先把它们改成口语写法，不依赖模型自己猜，试听时也就少一轮返工。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做科普、知识类口播的人 | 稿子里有速度、温度、面积、容量，想一次改成口语再配音 |
| 做课件、网课配音的人 | 数学、物理讲解稿里有平方、公式和单位 |
| 做数码测评的人 | 稿子里有 GB、TB、Mbps、Hz、W 等参数 |
| 做运动、健身、出行类内容的人 | 配速、里程、体重、气温 |
| 写自动化流水线的人 | 在逐句生成前加一步文字规范化，并留下改写记录 |

和同类技能的分工：quips-voice-number-spoken 处理年份、日期、金额、百分比、电话等数字读法；quips-voice-pause-tune 调停顿；**配音单位符号读法只处理数字后面的单位、数学符号和简单公式**，两者可以先后使用：先本技能，再数字口语读法。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `script.txt`（UTF-8）：每行一句，空行和以 # 开头的行原样保留 | `spoken.txt`（改写后的稿子）、`original.txt`（原稿副本）、`changes.csv`（行号、类型、原文、读法）、`skipped.csv`（未登记的单位）、`report.md` |
| 同上，运行 `verify` | 重新计算并与 `spoken.txt` 比对，一致则通过 |

## 改写规则

- **数字 + 单位**：单位必须紧跟数字（允许一个空格），后面不能再连着字母。支持复合单位，例如 `350km/h` → `350千米每小时`，`6min/km` → `6分钟每千米`，`28m²` 或 `28m2` → `28平方米`，`36.5°C` → `36.5摄氏度`。
- **零下**：`-5℃` 这类负的温度读作 `零下5摄氏度`；其他负数不动。
- **符号**：± 正负，× 乘，÷ 除以，≥ 大于等于，≤ 小于等于，≠ 不等于，≈ 约等于，√ 根号，π 派，² 的平方，³ 的立方，`^n` 的 n 次方。
- **简单公式**：用 = + × ÷ * 连起来的一串式子（如 `5×3=15`、`x²+y²=z²`），其中的 - 和 / 读作减和除以。日期 `2026-12-16`、网址、路径因为没有这些运算符，不会被动。
- **不改的**：数字本身（`350` 仍是 350）、`5G`、`4K`、`3A` 这类单个大写字母或有歧义的写法、字母数字混写的型号。它们会列在 `skipped.csv`，由你决定怎么读。
- 内置单位覆盖长度、重量、体积、时间、频率、功率、电压电流、压强、温度、存储容量、网速等常见写法，不在表里的一律只登记。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_units.py selftest
python3 scripts/voice_units.py demo -o units_demo
```

换成自己的稿子：把 `units_demo/script.txt` 换成自己的文件。改好的 `spoken.txt` 交给官方客户端配音，账号里要有自己的角色，没有就先创建（本人或已获授权的录音）：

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

```bash
python3 scripts/miragea_audio.py capabilities
python3 scripts/miragea_audio.py generate --text "动车时速三百五十千米每小时。" --actor-name 我的声音 --format wav --wait --output unit_test.wav
```

改写并核对：

```bash
python3 scripts/voice_units.py scan units_demo/script.txt
python3 scripts/voice_units.py convert units_demo/script.txt -o units_out
python3 scripts/voice_units.py verify units_demo/script.txt units_out
```

## 分步工作流

![配音单位符号读法工作流](assets/workflow.png)

1. **准备稿子**：每行一句，UTF-8。
2. **scan**：先看哪些地方会被改写，终端逐行列出，不写文件。
3. **convert**：写出 `spoken.txt` 和记录；先看 `report.md` 的改写清单，再看 `skipped.csv` 里没有处理的单位。
4. **复核**：对 skipped 里的内容人工决定读法，直接改 `spoken.txt`；需要的话先试听一两句。
5. **verify**：确认 `spoken.txt` 与规则重新计算的结果一致（人工改过的行会提示不一致，属正常，改完最后一次再核对原稿即可）。然后用官方客户端逐句配音，成片按平台要求标注 AI 生成内容。

命令清单见 `examples/notes.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这篇稿子里的单位帮我改成能读的” | `convert 稿子 -o 目录`，交付 spoken.txt 和 report.md |
| “先看看会改哪些” | `scan 稿子` |
| “有哪些没处理的” | 读出 `skipped.csv`，逐条问你怎么读 |
| “改完再确认一遍” | `verify 稿子 目录` |
| “日期和金额也一起处理” | 再对 spoken.txt 运行数字口语读法技能 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_units.py selftest
selftest ok

$ python3 scripts/voice_units.py demo -o units_demo
wrote units_demo/script.txt（8 行示例稿）

$ python3 scripts/voice_units.py scan units_demo/script.txt
第2行 [单位] 350km/h -> 350千米每小时
第2行 [单位] 4.5h -> 4.5小时
第3行 [单位] -5℃ -> 零下5摄氏度
第3行 [单位] 36.5°C -> 36.5摄氏度
第4行 [单位] 28m² -> 28平方米
第4行 [单位] 2.8m -> 2.8米
第4行 [符号] ± -> 正负
第5行 [公式] x²+y²=z² -> x²加y²等于z²
第5行 [公式] E=mc² -> E等于mc²
第5行 [乘方] x² -> x的平方
第6行 [单位] 2TB -> 2太字节
第6行 [单位] 500Mbps -> 500兆比特每秒
第6行 [单位] 16GB -> 16吉字节
第7行 [公式] 5×3=15 -> 5乘3等于15
第7行 [公式] 20÷4=5 -> 20除以4等于5
第7行 [公式] 8-3=5 -> 8减3等于5
第8行 [单位] 10km -> 10千米
第8行 [单位] 6min/km -> 6分钟每千米
第9行 [跳过] 5G（未登记的单位或有歧义，保持原样）
第9行 [跳过] 4K（未登记的单位或有歧义，保持原样）
第9行 [跳过] 3A（未登记的单位或有歧义，保持原样）
共 18 处可改写，3 处未登记

$ python3 scripts/voice_units.py convert units_demo/script.txt -o units_out
wrote units_out/spoken.txt, original.txt, changes.csv, skipped.csv, report.md（改写 18 处，未登记 3 处）

$ cat units_out/spoken.txt
# 示例稿：每行一句
动车时速350千米每小时，全程约4.5小时。
今天气温零下5摄氏度，体感36.5摄氏度的地方也有。
客厅面积28平方米，层高2.8米，误差正负3%。
勾股定理是x的平方加y的平方等于z的平方，质能方程是E等于mc的平方。
这块硬盘2太字节，网速500兆比特每秒，内存16吉字节。
5乘3等于15，20除以4等于5，8减3等于5。
他每天跑10千米，配速6分钟每千米。
新手机支持5G和4K录像，续航3A。

$ cat units_out/skipped.csv
﻿行号,原文,原因
9,5G,未登记的单位或有歧义，保持原样
9,4K,未登记的单位或有歧义，保持原样
9,3A,未登记的单位或有歧义，保持原样

$ python3 scripts/voice_units.py verify units_demo/script.txt units_out
行数 9 / 9，不一致 0 行，残留可改写的单位 0 处
verify ok：spoken.txt 与重新计算一致，行数相同
```

示例稿的最后一行放了 5G、4K、3A，`convert` 没有擅自改动，而是写进了 `skipped.csv`。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 直接把原稿交给配音 | 手工逐个替换 | 本技能 |
|---|---|---|---|
| 单位读法 | 取决于模型，可能念字母 | 靠记忆，易漏 | 按固定对照表统一改写 |
| 平方、零下、公式 | 容易读错或忽略 | 要逐条想 | 规则化处理 |
| 拿不准的写法 | 悄悄读错 | 容易漏掉 | 单独登记，不乱改 |
| 留记录 | 无 | 无 | `changes.csv` 与 `report.md` |
| 会不会改原稿 | — | 会 | 不会，另存 spoken.txt |

## 常见问题（FAQ）

**配音稿里的 km/h 怎么让 AI 读成千米每小时？**
配音前用 `convert` 把它改成文字写法，再把 `spoken.txt` 交给配音，不用依赖模型自己判断。

**AI 配音会把 m² 读成什么？**
取决于模型，可能忽略上标。本技能先改成“平方米”，读法就固定下来了。

**零下温度怎么配音才读对？**
`-5℃` 会改成“零下5摄氏度”，避免被读成“减五摄氏度”。

**数学公式 x²+y²=z² 怎么让配音读出来？**
`convert` 会把它改成“x的平方加y的平方等于z的平方”。复杂公式（分式、根式嵌套）建议人工写成口语。

**5G、4K、3A 这种怎么处理？**
它们有歧义（5G 是网络，3A 可能是电流或游戏），所以只登记在 `skipped.csv`，由你决定读法。

**数字和日期也能一起改吗？**
本技能不改数字本身；年份、日期、金额、电话请用数字口语读法技能，对 `spoken.txt` 再处理一遍。

**会修改我的原稿吗？**
不会，原稿保持不变，结果另存到输出目录。

**需要 Key、显卡吗？**
改写不需要 Key，不联网，不需要显卡，只用 Python 3.9+ 标准库；只有配音生成时需要 Key。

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

- 只处理 UTF-8 文本稿；单位表有限，不在表里的写法只登记，不猜。
- 简单公式只支持由字母、数字和 = + × ÷ * - / ^ 组成的一串式子，分式、根式嵌套、矩阵等请人工改写。
- 只把单位改成中文读法，不翻译、不润色、不判断数值对不对。
- 配音合成的声音是 AI 生成内容，请按平台要求做好标识；使用他人声音必须先取得本人授权。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voice unit spoken**: `voice_units.py convert script.txt -o OUT` rewrites units after numbers (350km/h, 28m², -5℃, 16GB), symbols (± × ÷ ≥ ≤ ² ³) and simple formulas into spoken Chinese wording before text-to-speech, writes `spoken.txt`, `changes.csv`, `skipped.csv` and `report.md`, and `verify` recomputes the result. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- Unknown or ambiguous units (5G, 3A) are only listed, never guessed. It edits text only and never calls the service.

**关键词**：配音单位符号读法、配音稿单位转口语、数学公式配音、km/h怎么读配音、AI配音平方米摄氏度读法、配音稿符号处理、TTS unit normalization、text to speech read units correctly
