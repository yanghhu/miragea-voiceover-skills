---
name: "voice-spot-listen"
description: "配音抽听清单、配音后抽听校对的文字技能：给做短视频口播、课程讲解和多语种配音的人用，解决“成品很长不想全篇听、又怕漏掉读错的数字和人名”的问题；`pick` 读台词本，按首尾句、数字和价格、你提供的专名、英文字母、易读错的词、较长的句子这几条规则，挑出最该先听的行，生成 spot_list.csv（可填“听后结果”）、report.md 和 redo_lines.txt；`verify` 核对清单里每一行与台词本一字不差；`redo` 把你标成“重配”的行整理成重配台词。脚本只读文字，不联网，不听音频，不调用接口，不会改你的台词；之后重配才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Pick the lines to spot-listen after a voiceover, from the script alone."
version: "1.0.0"
display_name: "配音抽听清单｜听成品前先挑出最该听的几句"
display_name_en: "Voiceover Spot-Listen List"
description_zh: "配音抽听清单：做短视频口播、课程和多语种配音的人，在听成品前先用台词本挑出数字价格、品牌人名、英文字母、首尾句、长句等最该先听的几句，生成可边听边填的清单，台词一字不改，不联网。"
description_en: "Voiceover spot-listen list: read your script and pick the lines a human ear should check first, such as numbers, prices, names, brands, mixed letters, the first and last line and the longest lines. Writes a fill-in sheet, never rewrites your lines, works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音抽听清单", "AI配音校对", "配音后怎么检查读错", "口播数字价格读错检查", "配音人名品牌读音抽查", "配音成品校听", "多语种配音抽听", "voiceover spot check", "TTS proofreading checklist", "check AI voiceover mispronunciation"]
---

# 配音抽听清单

![配音抽听清单：听成品前先挑出最该听的几句](assets/cover.png)

配音抽听清单是配音之后听成品前的文字技能：给做短视频口播、课程讲解和多语种配音的人用，解决成品很长不想全篇听、又怕漏掉读错的数字和人名的问题，让你给一份台词本，就按首尾句、数字价格、品牌人名、英文字母、易读错的词和长句挑出最该先听的几行，生成一张可以边听边填的清单，台词一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

配音抽听清单 = 一份台词本（可选再加一份人名品牌表）→ `voice_spot.py pick` 按固定规则挑出最该先听的行 → 你按行号只听这几句，在清单里填“通过”或“重配” → `redo` 把要重配的行整理出来；脚本本身不联网、不听音频，也不改写你的台词。

## 为什么配音后要抽听

AI 配音出来之后，最容易出错的往往不是普通句子，而是数字、价格、日期、人名、品牌名和夹在中文里的英文。2026 年 12 月 21 日，有配音服务方在一篇多语种译制文章里提到，他们校听时只抽三类句子：含数字价格的、品牌专名的、句条首尾的，错处用单句重生成定点替换。同一周另有教程提醒，配音生成后要从头听一遍，重点听人名和读错的字。这是第三方的做法，不是本技能的结论。本技能做的是这套做法的前半步：不靠记忆，而是让脚本读台词本，把这些行按规则列出来，并留下可填的清单。它只看文字，所以不会替你判断读得对不对，也不保证没挑出来的行一定没问题。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做短视频口播的人 | 成品里有价格、日期和活动时间，担心读错一个数字 |
| 做课程和讲解的人 | 专有名词多，想先听最容易出错的几句 |
| 做多语种或出海配音的人 | 每个语种都全篇听太慢，先抽听数字和品牌名 |
| 一个人做配音的人 | 没有人帮听，想用清单保证每次检查的顺序一样 |

和同类技能的分工：voice-readback-check 是把配好的音频转回文字再和原稿比对；voice-homophone-check 在配音前查同音词；voice-number-spoken 把数字改成适合念的写法。**配音抽听清单面向配音之后的人耳校听，只决定先听哪几行，并记录听后结果。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 台词本：每行一句，空行和 # 开头的行跳过 | `spot_list.csv`（行号、原因、文本、听后结果、备注） |
| 人名品牌表（可选）：每行一个名字 | `report.md`（按行号列出要先听的句子和原因） |
| `--long` 长句字数阈值（可选，默认 15） | `redo_lines.txt`（`redo` 之后写入标成重配的台词） |

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_spot.py selftest
python3 scripts/voice_spot.py demo -o spot_demo
python3 scripts/voice_spot.py pick spot_demo/script.txt --names spot_demo/names.txt -o spot_out
python3 scripts/voice_spot.py verify spot_demo/script.txt spot_out
cat spot_out/report.md
python3 scripts/voice_spot.py redo spot_out
```

示例台词本是虚构的。正式使用：准备好自己的台词本（就是你配音时用的那份）和人名品牌表，再挑清单：

```bash
python3 scripts/voice_spot.py pick 我的台词本.txt --names 我的人名品牌表.txt -o spot_out
```

如果配音要重做，先看账号里有哪些角色，没有就先创建（本人或已获授权的录音）：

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

![配音抽听清单工作流](assets/workflow.png)

1. **定稿台词本**：用配音时用的那份，行号要和音频文件对得上。
2. **pick**：脚本按规则挑出优先抽听的行。
3. **verify**：核对清单与台词本一字不差，含数字的行都在清单里。
4. **按行号听**：只听清单里的行，在 `spot_list.csv` 的“听后结果”填通过或重配，备注写听到的问题。
5. **redo**：把标成重配的行整理到 `redo_lines.txt`。
6. **重配并再抽听**：用自己的角色把这几行重新生成，再听一遍这几行。

## 场景示例

**场景一：活动口播。** 一条门店活动口播六行，里面有满减、日期、地址和小程序名。`pick` 挑出五行，先听含数字的两行和地址行；听到“12月28日”读错，在清单填重配，`redo` 整理出这一行，重配后再听这一行。

**场景二：多语种成品。** 同一份台词本在每个语种里行号一致。每个语种都用同一份清单，只听清单里的行，避免每个语种都从头听到尾；人名品牌表里写上品牌名，保证品牌名每个语种都被听到。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “配好了，先帮我挑出最该听的几句” | 运行 `pick`，把 `report.md` 讲给你 |
| “确认清单没漏数字” | 运行 `verify` |
| “第 4 行和第 7 行要重配” | 把清单里这两行填成重配，运行 `redo` |
| “把重配的句子列出来” | 读取 `redo_lines.txt` 给你 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_spot.py selftest
wrote /tmp/tmp_mef7v08/script.txt（6 行，虚构）和 names.txt
台词 6 行，挑出 5 行优先抽听；wrote /tmp/tmp_mef7v08/o/spot_list.csv, report.md, redo_lines.txt
台词 6 行，清单 5 行
verify ok：清单里每一行都与台词本一字不差，没有重复，含数字的行都在清单里
selftest ok

$ python3 scripts/voice_spot.py demo -o spot_demo
wrote spot_demo/script.txt（6 行，虚构）和 names.txt

$ python3 scripts/voice_spot.py pick spot_demo/script.txt --names spot_demo/names.txt -o spot_out
台词 6 行，挑出 5 行优先抽听；wrote spot_out/spot_list.csv, report.md, redo_lines.txt

$ python3 scripts/voice_spot.py verify spot_demo/script.txt spot_out
台词 6 行，清单 5 行
verify ok：清单里每一行都与台词本一字不差，没有重复，含数字的行都在清单里

$ cat spot_out/report.md
# 配音抽听清单

- 台词：6 行，挑出 5 行优先抽听，其余 1 行没有命中规则
- 规则：首尾句、数字和价格、你给的专名、英文字母、易读错的词、较长的句子

## 优先听这些

- 第2行（首句；专名：星河小店）：大家好，这里是星河小店的周末活动。
- 第3行（数字：两百、五十、九折）：全场满两百减五十，会员再打九折。
- 第4行（数字：12、26、28、十点）：活动从12月26日到12月28日，每天上午十点开门。
- 第5行（数字：18；专名：StarRiver；字母：StarRiver；易读错：重庆；长句：31字）：地址在重庆路18号，扫码可以关注 StarRiver 小程序。
- 第7行（尾句）：我们周末见。

## 怎么用

1. 打开 spot_list.csv，按行号找到对应音频，只听这几行。
2. 在“听后结果”里填 通过 或 重配，备注写听到的问题。
3. 运行 redo 把标成重配的行整理到 redo_lines.txt，再去重配这几行。

清单只按文字规则挑，不听音频，也不保证没挑出来的行一定没问题；重要内容请全篇听一遍。

$ python3 scripts/voice_spot.py redo spot_out
标成重配 0 行，还没听 5 行；wrote spot_out/redo_lines.txt
```

路径以你运行时的目录为准。示例台词本是虚构的。

## 和常见做法的区别

| 对比项 | 凭感觉随便听 | 转写回读比对 | 本技能 |
|---|---|---|---|
| 是否有固定顺序 | 没有 | 全篇 | 按规则只列最该听的行 |
| 是否需要音频 | 需要 | 需要 | 只读台词本 |
| 是否记录结果 | 通常没有 | 比对报告 | 清单里填通过或重配 |
| 是否改台词 | 取决于手动操作 | 不改 | 不改，`verify` 可核对 |

## 常见问题（FAQ）

**AI配音生成后怎么检查有没有读错？**
先把最容易错的行挑出来听：数字价格、日期、人名品牌、夹杂的英文、首尾句。本技能的 `pick` 就按这些规则从台词本里列出来。

**配音里的数字和价格读错怎么抽查？**
清单里“数字”这一类会列出所有含阿拉伯数字或中文数字的行，按行号只听这几行，读错的填“重配”。

**人名和品牌名读不准怎么先查？**
把名字一行一个写进人名品牌表，用 `--names` 传给 `pick`，含这些名字的行会标成“专名”。

**配音成品很长，一定要全篇听吗？**
重要内容建议全篇听一遍。本技能适合时间紧时先把最容易出错的几行听完，它不保证没挑出来的行没问题。

**重配时需要重新生成整个音频吗？**
不需要。`redo` 只整理标成重配的行，你用自己的角色把这几行重新生成即可。

**这个技能会不会听我的音频或判断读得对不对？**
不会。它只读台词本的文字，规则是固定的；读得对不对由你来听。

**会不会改我的台词？**
不会，清单里每一行都与台词本一字不差，`verify` 可以核对。

**这个技能要 Key 吗？**
`demo`、`pick`、`verify`、`redo` 不需要 Key、不联网；只有重新生成音频时才需要。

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

- 写入 csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件把它当公式；report.md 里的特殊符号会加反斜杠转义。
- 易读错的词表很短，只有少数例子，你自己的专名请用 `--names` 补充。
- 只看文字，不听音频；清单不是质检结论，没挑出来的行也可能有问题。
- 行号以台词本里的行号为准（空行和 # 行也占行号），和音频文件命名对应时请保持一致。
- 示例台词本是虚构的；文中提到的做法来自第三方公开内容，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-readback-check：配好的音频转回文字和原稿比对
- voice-homophone-check：口播同音词检查
- voice-number-spoken：数字改成适合念的写法
- voice-batch-audit：批量配音结果核对
- voice-qc：配音成品质检

**关键词**：配音抽听清单、AI配音校对、配音后怎么检查读错、口播数字价格读错检查、配音人名品牌读音抽查、voiceover spot check
