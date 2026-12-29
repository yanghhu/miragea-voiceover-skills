---
name: "voice-dual-script"
description: "旁白字幕双栏稿、配音稿和字幕分开写、字幕比旁白精简怎么做的文字技能：给做短视频、课程、讲解和带货视频、希望旁白念完整句、字幕只显示关键短句的人用，解决“字幕和旁白写成一份，字幕太长挤满屏幕”“改了旁白忘了改字幕上的数字”“交给配音的稿子里混着字幕备注”的问题；每行写成 `旁白 || 字幕`，字幕留空就用旁白；`check` 列出字幕偏长、字幕比旁白长、字幕数字旁白里没有的行，`build` 写出 `speak.txt`（纯旁白，一行一句，直接送去配音）、`subtitle.txt`（观众看的字幕）、带编号的 `narration.txt`、`issues.csv` 和 `report.md`；`verify` 重新拆分并核对三份文件行号一一对应；配音用官方客户端把 `speak.txt` 交给账号里自己的角色生成旁白音频。本地只用 Python 3.9+ 标准库，无需显卡，检查与拆分不联网，原稿不会被修改。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Write narration and subtitle columns."
version: "1.0.0"
display_name: "旁白字幕双栏稿｜旁白配音字幕精简两栏对照"
display_name_en: "Narration and Subtitle Two-Column Script"
description_zh: "旁白字幕双栏稿：把短视频配音稿写成“旁白||字幕”两栏，拆出直接送去配音的纯旁白和观众看的精简字幕，检查字幕偏长、比旁白长、数字不一致，改稿后行号一一对应，不改原稿，可离线试跑。"
description_en: "Two-column script for narration and subtitles: write each line as narration || subtitle, split it into plain narration for the voice and shorter on-screen subtitles, and flag subtitles that are empty, too long, longer than the narration, or carry numbers that differ. Local checks, the input file is never modified."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["旁白字幕双栏稿", "配音稿和字幕分开写", "字幕比旁白精简", "旁白和字幕不一致", "字幕太长挤满屏幕", "短视频旁白字幕稿", "视频解说字幕稿格式", "narration and subtitle script", "voiceover script with shorter captions", "script to voiceover and subtitles"]
---

# 旁白字幕双栏稿

![旁白字幕双栏稿：旁白配音字幕精简两栏对照](assets/cover.png)

旁白字幕双栏稿是给短视频、课程、讲解和带货视频写稿用的文字技能：给希望旁白念完整句、字幕只显示关键短句的人用，解决字幕和旁白混写成一份、字幕太长挤满屏幕、改了旁白忘改字幕数字的麻烦，每行写成“旁白 || 字幕”，拆出直接送去配音的 speak.txt 和观众看的 subtitle.txt，检查字幕偏长、比旁白长、数字不一致，原稿一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。写稿、检查和拆分本身不需要 Key，只有最后用角色生成旁白音频时才需要。

## 一句话定义

旁白字幕双栏稿 = 每行 `旁白 || 字幕` 的一份文本 + `voice_dual.py build` → `speak.txt`（纯旁白，一行一句，直接送去配音）、`subtitle.txt`（观众看的字幕）、带编号的 `narration.txt`、问题清单 `issues.csv` 和汇总 `report.md`。脚本只读原稿，不修改，不联网。

## 为什么旁白和字幕要分成两栏写

旁白是用来听的，要把话说完整；字幕是用来看的，要短。2026 年 12 月 28 日一篇 CapCut 教程文章举了个例子：取书短片里配音完整念出柜台的位置，字幕只显示“进门左转，找蓝色布旗”，让观众有时间看清现场地标；文章还提醒，字幕要按每句旁白的实际起讫时间安排。这是第三方文章的说法，不是本技能的实测。

把两份内容混写在一份稿子里，常见三种麻烦：字幕照抄整句旁白太长，挤满屏幕；改了旁白里的价格，字幕上的价格还是旧的；交给配音的文本里混着字幕备注，被一起念出来。双栏稿把它们放在同一行，改一处就能对照另一处。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做短视频和带货视频的人 | 旁白报完整卖点，字幕只留关键短句 |
| 做课程和讲解视频的人 | 旁白讲完整，字幕放要点，改稿时两栏对照 |
| 做操作教程的人 | 旁白说明步骤，字幕只显示按钮名称 |
| 帮别人交付配音和字幕的人 | 一份稿子，一次拆出送配音的文件和送字幕的文件 |

和同类技能的分工：narration-subtitle-sync 在旁白生成后按真实时长量出字幕时间；voice-shot-sheet 按镜头对照台词和镜头秒数；subtitle-reflow 重新断句已有字幕；subtitle-number-style 统一已有字幕里的数字写法。**旁白字幕双栏稿只管配音前的写稿：同一行里旁白和字幕两栏，拆开，检查字数和数字。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 文本，每行 `旁白 \|\| 字幕`；字幕留空用旁白；`#` 开头的行是备注 | `speak.txt`（纯旁白，一行一句，送去配音） |
| 命令：`check` 只检查、`build` 拆分、`verify` 核对、`demo` 示例 | `subtitle.txt`（字幕）和 `narration.txt`（带两位编号，便于对照） |
| 可选参数：`--max-chars` 字幕单行字数上限，默认 16 | `issues.csv`（哪一条、什么问题）和 `report.md` |

检查规则：字幕留空且旁白超过上限，提示写短字幕；字幕比旁白字数还多，提示检查是否写反；字幕超过上限，提示精简或拆两行；字幕里的数字旁白里没有，提示核对改了一边没改另一边；旁白为空的行不送去配音。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_dual.py selftest
python3 scripts/voice_dual.py demo -o dual_demo
cat dual_demo/script.txt
python3 scripts/voice_dual.py check dual_demo/script.txt -o dual_out
python3 scripts/voice_dual.py build dual_demo/script.txt -o dual_out
python3 scripts/voice_dual.py verify dual_demo/script.txt -o dual_out
```

示例稿是虚构的，只用来试跑。正式使用把 `dual_demo/script.txt` 换成你自己的稿子：

```bash
python3 scripts/voice_dual.py build 我的稿子.txt -o dual_out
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

拆分完成后，只把 `speak.txt` 送去配音：

```bash
python3 scripts/miragea_audio.py generate --text-file dual_out/speak.txt --actor-name 角色名称 --wait --output dual_out/narration.wav
```

## 分步工作流

![旁白字幕双栏稿工作流](assets/workflow.png)

1. **写双栏稿**：每行先写旁白，再写 `||`，后面写字幕；字幕和旁白一样就留空。
2. **check 先看**：看哪些行字幕偏长、写反、数字对不上。
3. **改稿**：按 `issues.csv` 逐条改原稿，再重新 `check`。
4. **build 拆分**：得到 `speak.txt`、`subtitle.txt`、`narration.txt`。
5. **verify 核对**：确认三份文件行数一致、行号对应。
6. **配音和排字幕**：`speak.txt` 交给角色生成旁白音频；`subtitle.txt` 的第 N 行对应旁白第 N 句，按这一句实际说话的起止时间排字幕。

## 场景示例

**场景一：书店取书短片。** 示例稿 5 句：第 1 句旁白是一整段取书路线，字幕只写“进门左转，找蓝色布旗”；第 3 句旁白说“满 88 元”，字幕写成“满 99 元”，`check` 提示数字不一致，改一边后再 `build`；第 4 句字幕留空，旁白有 17 个字，提示补一句短字幕；第 5 句字幕写得比旁白长，提示检查是否写反。

**场景二：带货视频改价。** 价格从 88 改成 99 之后，先改双栏稿里旁白那一栏，再 `check`：字幕栏里还是旧数字时会被找出来；改完重新 `build`，只需要把受影响的那一句重新配音。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这份稿子拆成配音稿和字幕稿” | 先转成 `旁白 \|\| 字幕` 格式，运行 `build`，说明各文件用途 |
| “检查字幕是不是太长” | 运行 `check`，按 `issues.csv` 汇报哪几条超过字数上限 |
| “改了价格，看看字幕改全没有” | 运行 `check`，报告数字不一致的条目 |
| “用这个角色配旁白” | 先 `verify`，再把 `speak.txt` 交给官方客户端生成 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_dual.py selftest
已写出示例：/tmp/tmpe6rwve9c/script.txt（虚构双栏稿）
已写出 /tmp/tmpe6rwve9c/o/narration.txt 和 subtitle.txt（5 条），另有 4 处需要看；原稿未改动
核对通过：narration.txt 与 subtitle.txt 都是 5 条，行号一一对应，与重新生成一致
selftest ok

$ python3 scripts/voice_dual.py demo -o dual_demo
已写出示例：dual_demo/script.txt（虚构双栏稿）

$ cat dual_demo/script.txt
# 书店取书短片（虚构）。每行：旁白 || 字幕；字幕留空表示字幕直接用旁白
欢迎来到小书屋，付款成功的顾客请进门后左转，到蓝色布旗下的柜台取书 || 进门左转，找蓝色布旗
取书时请出示手机里的取书码，店员会核对后把书交给您 || 出示取书码
今天下单满 88 元可以免费包书皮 || 满 99 元免费包书皮
我们每天上午十点开门，晚上九点关门 ||
谢谢光临 || 谢谢光临，欢迎下次再来，也欢迎把喜欢的书推荐给朋友

$ python3 scripts/voice_dual.py check dual_demo/script.txt -o dual_out
共 5 条旁白，发现 4 处需要看
  第 3 条 数字不一致 99
  第 4 条 字幕偏长 17字
  第 5 条 字幕比旁白长 字幕25字 旁白4字
  第 5 条 字幕偏长 25字
明细见 dual_out/issues.csv、report.md

$ python3 scripts/voice_dual.py build dual_demo/script.txt -o dual_out
已写出 dual_out/narration.txt 和 subtitle.txt（5 条），另有 4 处需要看；原稿未改动

$ python3 scripts/voice_dual.py verify dual_demo/script.txt -o dual_out
核对通过：narration.txt 与 subtitle.txt 都是 5 条，行号一一对应，与重新生成一致

$ cat dual_out/speak.txt
欢迎来到小书屋，付款成功的顾客请进门后左转，到蓝色布旗下的柜台取书
取书时请出示手机里的取书码，店员会核对后把书交给您
今天下单满 88 元可以免费包书皮
我们每天上午十点开门，晚上九点关门
谢谢光临

$ cat dual_out/subtitle.txt
01 进门左转，找蓝色布旗
02 出示取书码
03 满 99 元免费包书皮
04 我们每天上午十点开门，晚上九点关门
05 谢谢光临，欢迎下次再来，也欢迎把喜欢的书推荐给朋友

$ cat dual_out/report.md
# 旁白字幕双栏稿检查

共 5 行有旁白；发现 4 处需要看。

- 第 3 条（文件第 4 行）数字不一致 99：字幕里的数字 99 旁白里没有，核对是否改了一边没改另一边
- 第 4 条（文件第 5 行）字幕偏长 17字：字幕留空时直接用旁白，共 17 字，超过 16 字，建议写一句短字幕
- 第 5 条（文件第 6 行）字幕比旁白长 字幕25字 旁白4字：字幕应是旁白的精简，检查是否写反
- 第 5 条（文件第 6 行）字幕偏长 25字：超过 16 字，一屏一行可能放不下，建议再精简或拆两行

只按字数和数字做检查，不判断字幕写得好不好。原稿没有被修改。字幕上限默认 16 字。
```

路径以你运行时的目录为准。示例稿是虚构的。

## 和常见做法的区别

| 对比项 | 一份稿子两用 | 旁白和字幕各存一个文件 | 本技能 |
|---|---|---|---|
| 字幕长度 | 照抄旁白，容易太长 | 靠眼睛看 | `check` 按字数上限提示 |
| 改价格、数字 | 容易只改一处 | 要在两个文件里分别找 | 同一行两栏，数字不一致会提示 |
| 送去配音的文本 | 混着字幕备注 | 干净 | `speak.txt` 一行一句，只有旁白 |
| 对应关系 | 无 | 行数对不上要手工数 | 两位编号和 `verify` 核对 |

## 常见问题（FAQ）

**旁白字幕双栏稿是什么？**
每行写“旁白 || 字幕”的配音稿格式，拆出送去配音的纯旁白和观众看的精简字幕，并检查字数和数字是否对得上。

**配音稿和字幕怎么分开写？**
同一行里先写旁白，用 `||` 隔开，再写字幕；字幕和旁白一样就留空。

**字幕比旁白精简要精简到多少字？**
脚本默认单行上限 16 字，可用 `--max-chars` 改；这只是提醒线，不是平台规定，请按你的视频版式调整。

**字幕里的数字和旁白对不上怎么办？**
`check` 会把字幕里旁白没有的数字列进 `issues.csv`，你确认是哪一边写错后改原稿再重新拆分。

**旁白字幕不一致是不是都是错？**
不是。字幕精简本来就和旁白不同；脚本只提醒字数和数字，不判断措辞。

**能直接用拆出来的文件配音吗？**
可以，把 `speak.txt` 交给官方客户端的 `generate`，用账号里自己的角色；需要 Key。

**脚本会改我的原稿吗？**
不会，只读原稿，只写 `speak.txt`、`subtitle.txt`、`narration.txt`、`issues.csv` 和 `report.md`。

**这个技能要 Key 吗？**
写稿、`check`、`build`、`verify` 不需要 Key、不联网；只有最后生成旁白音频需要。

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

- 只按字数和数字检查，不判断字幕写得好不好，也不会替你改写字幕。
- 字数按字符数计算，英文单词和数字也各算字符；不同平台的字幕宽度不同，上限请自己调整。
- 数字检查只比较阿拉伯数字，中文数字（八十八）不会被比对。
- 稿子必须是 UTF-8 编码；一行一句，一句里不要出现 `||`。
- 生成音频不等于字幕时间轴：字幕的起止时间要按实际音频另外排。
- 示例稿是虚构的；文中第三方文章来自公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- narration-subtitle-sync：旁白生成后按每句真实时长量出字幕时间
- voice-shot-sheet：按镜头对照台词和镜头秒数
- voice-length-budget：按总时长倒推稿子字数
- subtitle-number-style：统一字幕里数字的写法
- subtitle-reflow：重新断句并调整字幕长度

**关键词**：旁白字幕双栏稿、配音稿和字幕分开写、字幕比旁白精简、旁白和字幕不一致、字幕太长挤满屏幕、narration and subtitle script
