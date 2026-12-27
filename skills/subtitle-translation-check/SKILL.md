---
name: "subtitle-translation-check"
description: "字幕翻译错位检查、原文译文字幕逐条对比的文字技能：给做视频翻译、双语字幕、课程出海和字幕校对的人用，解决“译文条数对得上，读起来却错位”“一句英文被拆成两条字幕，中文各译各的”“数字漏译、某条译文是空的、译文太长来不及读”的问题；`check` 读取原文字幕和译文字幕（SRT 或 WebVTT），逐条检查条数是否相同、起止时间是否一致（容差 `--tol`）、译文是否为空、原文这一条没说完而下一条接着说（原句跨条）、原文里的数字在译文里有没有出现、译文每秒字数是否超过 `--max-cps`、译文是原文的几倍长，结果写入 `issues.csv`、对照表 `pairs.csv` 和 `report.md`；`verify` 重新检查并确认结果与文件一致。没有原文字幕时，`transcribe` 用官方客户端把音视频识别成 `recognized.srt`（可 `--dry-run` 离线看流程）。检查按条数、时间、标点和数字的规则进行，不是翻译质量评分，“原句跨条”和“数字未出现”只是提醒，请自己对照判断。脚本不修改任何字幕文件，本地只用 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Check translated subtitles against the original."
version: "1.0.0"
display_name: "字幕翻译错位检查｜原文译文逐条对比"
display_name_en: "Subtitle Translation Check"
description_zh: "字幕翻译错位检查：把原文字幕和译文字幕逐条对比，找出条数不同、时间对不上、译文为空、一句话被拆成两条、数字漏译、译文太长读不完的地方，只出报告不改字幕，不联网、无需显卡，可离线试跑。"
description_en: "Subtitle translation alignment checker: compare an original SRT with its translated SRT cue by cue and find different cue counts, shifted times, empty translations, sentences split across two cues, numbers that did not carry over and translations too long to read. Report only; works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕翻译错位检查", "字幕翻译对不上怎么办", "双语字幕错位", "译文字幕条数不一致", "一句话拆成两条字幕怎么翻译", "字幕翻译数字漏译", "SRT字幕翻译校对", "subtitle translation alignment check", "translated SRT out of sync", "compare original and translated subtitles"]
---

# 字幕翻译错位检查

![字幕翻译错位检查：原文译文逐条对比](assets/cover.png)

字幕翻译错位检查是把原文字幕和译文字幕逐条对比的文字技能：给做视频翻译、双语字幕、课程出海和字幕校对、想在发布前找出译文错位的人用，解决条数对得上却读起来错位、一句话被拆成两条字幕各译各的、数字漏译、译文为空、译文太长来不及读的麻烦，输出 issues.csv 问题清单和 pairs.csv 对照表，两个字幕文件一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

字幕翻译错位检查 = 原文字幕（SRT 或 WebVTT） + 译文字幕 + `subtitle_align.py check` → 问题清单 `issues.csv`（哪一条、什么问题）、对照表 `pairs.csv`（原文译文并排）和汇总 `report.md`。脚本只读两个字幕文件，不修改，不联网，不做翻译，也不给翻译质量打分。

## 为什么条数对得上，译文还是会错位

给视频做翻译字幕，和翻译一篇文章不一样：原文在第几秒出现、停多久，译文也得跟得上。2026 年 12 月有一篇介绍字幕校对软件的文章举了个例子：12 条字幕全部翻译成功，读到第 9 条，中文里却多出了一个“国家”，原因是英文在 all Western 处断成两条，译文把后一条的意思提前译进了前一条。单看这一条，中文很顺口，要等看到下一条才发现错。同一篇文章还提到，AI 翻译按批处理字幕时，模型可能擅自合并或拆分字幕，造成后面的译文依次落到错误的画面上。这些来自第三方文章，不是本技能的实测。

另一类常见问题是长度：另一篇视频本地化文章提醒，中文口播信息密度高，同样的时长翻成英文往往读不完，反过来中文译文也可能比原文长很多。

这些问题都可以先用规则筛一遍：条数是否相同、时间是否一致、是否有空条、原文是否没说完、数字有没有带过去、每秒字数是否过高。本技能做的就是这一遍筛查，把最该先看的地方列出来，最终怎么改由你决定。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做视频翻译和双语字幕的人 | AI 翻完的 SRT 交付前，先查条数、时间和空条 |
| 做课程出海、教程翻译的人 | 英文课程字幕按条拆开，查哪些句子被拆在两条里 |
| 做字幕校对的人 | 拿到一份译文，先看 pairs.csv 并排对照，再重点校对 issues.csv 里的条 |
| 做配音视频的人 | 译文要拿去配音，先查太长读不完的条，再用 voice-translation-fit 缩短 |

和同类技能的分工：subtitle-translate-sheet 把字幕导出成翻译表再导回；subtitle-bilingual-merge 把两份字幕合成双语字幕；subtitle-drift-check 查整体时间漂移；subtitle-glossary-check 查术语一致；voice-translation-fit 查译文配音放不放得下。**字幕翻译错位检查只做一件事：把原文和译文逐条对比，列出错位的地方。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 原文字幕、译文字幕，SRT 或 WebVTT，UTF-8，条目一一对应 | `issues.csv`（条号、问题类型、说明） |
| 可选参数：`--tol` 时间容差（默认 0.05 秒）、`--max-cps` 每秒字数上限（默认 9）、`--max-ratio` 译文原文字数倍数上限（默认 3） | `pairs.csv`（条号、起止时间、原文、译文） |
| 命令：`check` 检查、`verify` 核对 | `report.md`（各类问题数量和前 20 条） |

检查的问题类型：条数不同、时间不一致、译文为空、原句跨条、译文提前收句、数字未出现、译文太长、长度悬殊。每秒字数按去掉空格的字符数除以译文显示秒数计算，`--max-cps` 是你自己定的阈值，不是行业标准。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_align.py selftest
python3 scripts/subtitle_align.py demo -o align_demo
python3 scripts/subtitle_align.py check align_demo/orig.srt align_demo/trans.srt -o align_out
python3 scripts/subtitle_align.py verify align_demo/orig.srt align_demo/trans.srt -o align_out
cat align_out/issues.csv
cat align_out/report.md
```

示例字幕是虚构的英译中片段，只用来试跑。正式使用把你的两份字幕放在同一目录再运行 `check`。如果只有视频，没有原文字幕，先识别（需要 Key，会按账号规则计费，先看 `capabilities`）：

```bash
python3 scripts/miragea_audio.py recognize --file 我的视频.mp4 --wait --subtitle-format srt --output recognized.srt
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

![字幕翻译错位检查工作流](assets/workflow.png)

1. **备好两份字幕**：原文字幕和译文字幕都存成 UTF-8 的 SRT 或 WebVTT；没有原文字幕就用 `recognize` 或 `transcribe` 得到。
2. **check 逐条对比**：得到 `issues.csv`、`pairs.csv` 和 `report.md`。
3. **先看条数和时间**：条数不同时，后面的问题多半由某处合并或拆分引起，先找到那一处再改。
4. **再看原句跨条和空条**：用 `pairs.csv` 并排看，一句话被拆成两条时，按整句重译，再回到两条各放一半。
5. **数字和长度**：数字未出现要自己判断是不是写成了汉字数字；太长的条缩短或延长显示时间。
6. **verify 核对并复查**：改完译文字幕后重新 `check`，直到剩下的都是你确认可以保留的。

## 场景示例

**场景一：英文课程的中文字幕。** 示例原文字幕 6 条，译文字幕 6 条。结果：第 1 条数字 12 在译文里没出现；第 1、2 条原句跨条，英文 all Western / industrial societies 分在两条里，需要整句核对；第 4 条译文时间比原文长 0.4 秒且每秒 13.8 字，太长；第 5 条译文为空。第 6 条一切正常，不会出现在清单里。

**场景二：条数不同。** 译文字幕被翻译工具合并掉两条时，`issues.csv` 第一行会写明“原文 N 条，译文 M 条”，后面的逐条对比只比较前面共同的条数；先把条数对齐，再重新检查，不要在错位的清单上逐条改。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我看看这份译文字幕有没有错位” | 运行 `check`，按类型汇总 `issues.csv` |
| “哪几条译文是空的” | 给出 `issues.csv` 中类型为译文为空的条号 |
| “一句话拆成两条的有哪些” | 给出类型为原句跨条的条号，并附 `pairs.csv` 对应行 |
| “先别联网，也别改字幕” | 只运行 `check` 和 `verify`，不运行 `transcribe` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_align.py selftest
已写出示例：/tmp/tmpeq849xv9/orig.srt、/tmp/tmpeq849xv9/trans.srt（虚构的英译中字幕）
原文 6 条，译文 6 条，发现 6 处需要看一眼
  第 1 条 原句跨条：原文这一条没说完，下一条接着说；译文请按整句核对，不要各译各的
  第 1 条 数字未出现：原文数字 12 在译文里没找到（译文写成汉字数字时会误报，请自己看）
  第 2 条 原句跨条：原文这一条没说完，下一条接着说；译文请按整句核对，不要各译各的
  第 4 条 时间不一致：原文 8.50-11.00，译文 8.50-11.40（容差 0.05 秒）
  第 4 条 译文太长：每秒 13.8 字，超过 9.0；译文 40 字，显示 2.9 秒
  第 5 条 译文为空：原文：Press it twice.
明细见 /tmp/tmpeq849xv9/o/issues.csv，对照表见 /tmp/tmpeq849xv9/o/pairs.csv
核对通过：issues.csv 6 条与重新检查一致；原文 6 条、译文 6 条，两个文件未被改动
selftest ok

$ python3 scripts/subtitle_align.py transcribe 我的视频.mp4 -o align_in --dry-run
wrote align_in/recognized.srt（6 条，示例字幕）  [dry-run：未调用接口]

$ python3 scripts/subtitle_align.py demo -o align_demo
已写出示例：align_demo/orig.srt、align_demo/trans.srt（虚构的英译中字幕）

$ python3 scripts/subtitle_align.py check align_demo/orig.srt align_demo/trans.srt -o align_out
原文 6 条，译文 6 条，发现 6 处需要看一眼
  第 1 条 原句跨条：原文这一条没说完，下一条接着说；译文请按整句核对，不要各译各的
  第 1 条 数字未出现：原文数字 12 在译文里没找到（译文写成汉字数字时会误报，请自己看）
  第 2 条 原句跨条：原文这一条没说完，下一条接着说；译文请按整句核对，不要各译各的
  第 4 条 时间不一致：原文 8.50-11.00，译文 8.50-11.40（容差 0.05 秒）
  第 4 条 译文太长：每秒 13.8 字，超过 9.0；译文 40 字，显示 2.9 秒
  第 5 条 译文为空：原文：Press it twice.
明细见 align_out/issues.csv，对照表见 align_out/pairs.csv

$ python3 scripts/subtitle_align.py verify align_demo/orig.srt align_demo/trans.srt -o align_out
核对通过：issues.csv 6 条与重新检查一致；原文 6 条、译文 6 条，两个文件未被改动

$ cat align_out/issues.csv
cue,type,detail
1,原句跨条,原文这一条没说完，下一条接着说；译文请按整句核对，不要各译各的
1,数字未出现,原文数字 12 在译文里没找到（译文写成汉字数字时会误报，请自己看）
2,原句跨条,原文这一条没说完，下一条接着说；译文请按整句核对，不要各译各的
4,时间不一致,原文 8.50-11.00，译文 8.50-11.40（容差 0.05 秒）
4,译文太长,每秒 13.8 字，超过 9.0；译文 40 字，显示 2.9 秒
5,译文为空,原文：Press it twice.

$ cat align_out/pairs.csv
cue,start,end,original,translation
1,0.00,3.00,"In 2025 we shipped 12 updates to the editor,",2025 年我们给编辑器发布了更新，
2,3.10,5.50,and all Western,所有西方国家的官方教条
3,5.60,8.00,industrial societies now use it.,工业社会
4,8.50,11.00,The export button is in the top right corner.,导出按钮在右上角，点击它之后会弹出一个很长很长的设置窗口，请逐项确认每一个选项。
5,11.20,13.00,Press it twice.,
6,13.50,16.00,"Thanks for watching, see you next week.",感谢观看，下周见。

$ cat align_out/report.md
# 字幕译文对齐检查报告

原文 6 条，译文 6 条，共发现 6 处需要看一眼的地方。

- 原句跨条：2 处
- 数字未出现：1 处
- 时间不一致：1 处
- 译文太长：1 处
- 译文为空：1 处

- 第 1 条 原句跨条：原文这一条没说完，下一条接着说；译文请按整句核对，不要各译各的
- 第 1 条 数字未出现：原文数字 12 在译文里没找到（译文写成汉字数字时会误报，请自己看）
- 第 2 条 原句跨条：原文这一条没说完，下一条接着说；译文请按整句核对，不要各译各的
- 第 4 条 时间不一致：原文 8.50-11.00，译文 8.50-11.40（容差 0.05 秒）
- 第 4 条 译文太长：每秒 13.8 字，超过 9.0；译文 40 字，显示 2.9 秒
- 第 5 条 译文为空：原文：Press it twice.

这是按条数、时间、标点和数字做的规则检查，不是翻译质量评分；“原句跨条”“数字未出现”只是提醒，请对着 pairs.csv 自己判断。两个文件都没有被修改。
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 播放器里逐条看 | 只对比条数 | 本技能 |
|---|---|---|---|
| 条数和时间 | 看不出来 | 只查条数 | 条数、起止时间都查 |
| 一句话拆成两条 | 靠人发现 | 查不出 | 标出原句跨条 |
| 数字漏译、空条 | 容易漏 | 空条可能查不出 | 数字和空条逐条列出 |
| 能核对吗 | 难 | 难 | `verify` 重新检查对比 |

## 常见问题（FAQ）

**字幕翻译错位检查是什么？**
把原文字幕和译文字幕逐条对比，列出条数不同、时间对不上、译文为空、一句话被拆成两条、数字漏译和译文太长的地方，只出报告，不改字幕。

**字幕翻译对不上怎么办？**
先看条数是否相同，条数不同就先找到合并或拆分的那一处；条数相同再看原句跨条和时间不一致的条，用 `pairs.csv` 并排对着改。

**双语字幕错位怎么查？**
先分别检查原文字幕和译文字幕条数、时间是否一致，再用 `check` 看原句跨条；确认一致后再合成双语字幕。

**一句话拆成两条字幕怎么翻译？**
按整句理解后翻译，再把译文按两条的时间分成前后两半，不要每条各译各的。脚本只负责找出这种条，不替你翻译。

**数字漏译怎么发现？**
`check` 会比较原文和译文里的阿拉伯数字，译文里没出现就列出。译文写成汉字数字或单位换算时会误报，需要你自己判断。

**译文太长读不完怎么办？**
看 `issues.csv` 里“译文太长”的条，缩短译文，或在允许时延长显示时间；每秒字数的上限由 `--max-cps` 自己定，不是行业标准。

**会改我的字幕文件吗？**
不会，脚本只读两个字幕文件，只写 `issues.csv`、`pairs.csv`、`report.md`。

**这个技能要 Key 吗？**
`demo`、`check`、`verify` 不需要 Key、不联网；只有用 `transcribe` 或 `recognize` 识别音视频才需要。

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

- 这是规则检查，不是翻译质量评分，也不能判断译得对不对；“原句跨条”和“数字未出现”只是提醒。
- 原句跨条靠标点和下一条是否小写开头判断，主要适用于英文等使用大小写的原文，中文原文不适用。
- 数字比较只看阿拉伯数字，汉字数字、单位换算和日期格式变化会被当成未出现。
- 两份字幕按条号一一对应比较；条数不同时只比较前面共同的条数。
- 写入 csv 的文字若以 = + - @ 开头，请在表格软件里按文本打开；示例数据是虚构的，文中第三方文章来自公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-translate-sheet：把字幕导出成翻译表再导回
- subtitle-bilingual-merge：合成双语字幕
- subtitle-drift-check：查字幕整体时间漂移
- subtitle-glossary-check：查术语是否一致
- voice-translation-fit：查译文配音放不放得下

**关键词**：字幕翻译错位检查、字幕翻译对不上怎么办、双语字幕错位、译文字幕条数不一致、一句话拆成两条字幕怎么翻译、subtitle translation alignment check
