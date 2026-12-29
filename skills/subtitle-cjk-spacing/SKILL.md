---
name: "subtitle-cjk-spacing"
description: "字幕中英文空格统一、SRT字幕中英文之间加空格、字幕数字和汉字间距怎么统一的文字技能：给做视频剪辑、课程字幕、技术分享和短视频的人用，解决“识别出来的字幕有的写 Premiere剪辑、有的写 Premiere 剪辑”“数字和汉字贴在一起很挤”“汉字之间莫名多了空格”的问题；`scan` 统计汉字与英文数字之间有空格和紧贴各多少处，列出会改的条目；`fix` 按 `--style spaced` 补空格或 `--style tight` 去空格统一，同时清掉汉字之间多余的空格、全角标点旁空格和连续空格，写出 `fixed.srt`；网址和邮箱受保护不改，时间轴原样保留，`verify` 核对输出与重新统一一致。有空格还是紧贴没有统一标准，由你按版式选择；本地只用 Python 3.9+ 标准库，无需显卡，不联网，原字幕不会被修改。Fix spaces between Chinese and English in subtitles."
version: "1.0.0"
display_name: "字幕中英文空格统一｜汉字与英文数字间距一键统一"
display_name_en: "Subtitle CJK Spacing Fix"
description_zh: "字幕中英文空格统一：把SRT字幕里汉字与英文、数字之间的空格统一成补空格或去空格，清掉汉字间多余空格，网址邮箱不动，时间轴原样保留，识别字幕交付前使用，可离线试跑，不用Key。"
description_en: "Subtitle CJK spacing fix: make the gap between Chinese characters and English words or numbers consistent in an SRT file, either one space or none, remove stray spaces between Chinese characters, keep URLs and e-mail addresses untouched and keep every timestamp. Local only, the original file is never modified."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕中英文空格统一", "字幕中英文之间加空格", "字幕数字和汉字间距", "SRT字幕空格", "识别字幕汉字间多余空格", "字幕去掉中英文空格", "Whisper字幕中英文混排", "subtitle CJK spacing", "add space between Chinese and English in SRT", "fix mixed Chinese English subtitles"]
---

# 字幕中英文空格统一

![字幕中英文空格统一：汉字与英文数字间距一键统一](assets/cover.png)

字幕中英文空格统一是给做视频剪辑、课程字幕、技术分享和短视频的人用的文字技能：解决识别字幕里汉字与英文、数字之间有的有空格有的紧贴、汉字之间莫名多出空格的麻烦，把 SRT 或 WebVTT 统一成补空格或去空格其中一种写法，网址邮箱不动，每条时间轴原样保留，原字幕一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。统一空格本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

字幕中英文空格统一 = 一份 SRT（或 WebVTT）+ `subtitle_spacing.py fix` → `fixed.srt`（空格写法一致的字幕）、`changes.csv`（哪一条改了什么）和汇总 `report.md`。脚本只调整空格，不改文字，不联网，网址和邮箱不动。

## 为什么要统一字幕里的中英文空格

语音识别和机器翻译产出的字幕，中英文混排时空格常常不一致：同一份字幕里，前面写“用 Premiere 剪辑”，后面写“用Premiere剪辑”，数字和汉字有时贴着、有时隔着，还可能在两个汉字之间冒出一个多余的空格。2026 年 12 月 28 日一篇本地 AI 字幕全流程文章把“数字和英文混在中文里”列为 Whisper 字幕后处理要解决的问题，并用脚本在中英文之间加空格提升可读性；12 月 27 日一篇字幕制作指南也提到，识别结果里英文单词前后的间距要在断句优化阶段统一。这些是第三方文章的说法，不是本技能的实测。

要不要在中英文之间加空格，没有统一标准：有人按中文排版习惯加空格，有人觉得字幕里空格显得松散想全部去掉。所以本技能不替你定规矩，只负责让整份字幕只用一种写法，写法由 `--style` 选择。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做课程和技术分享字幕的人 | 讲 Excel、Python、剪辑软件的字幕里满是英文术语和数字 |
| 做剪辑和字幕交付的人 | 交付前把识别字幕的空格写法统一成客户要求的一种 |
| 做短视频的人 | 字幕条短，空格多了或少了都很显眼 |
| 接手别人字幕文件的人 | 一份字幕两种写法，先扫一遍知道有多乱 |

和同类技能的分工：subtitle-punct-style 只管标点（句号、全角半角、重复叹号）；subtitle-number-style 管“百分之三十五”与“35%”这类数字写法；subtitle-filler-clean 清理嗯、啊这类口头语；subtitle-repair 修复格式和编号。**字幕中英文空格统一只管汉字与英文、数字之间的空格，以及汉字之间多余的空格。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕文件 | `fixed.srt`：空格写法统一的字幕，时间轴原样 |
| 命令：`scan` 只出报告、`fix` 出报告并写字幕、`verify` 核对、`demo` 示例、`transcribe` 识别 | `changes.csv`：条号、改了什么、改前、改后；`styles.csv`：有空格和紧贴各多少处 |
| 可选：`--style spaced` 补空格（默认）或 `--style tight` 去空格 | `report.md`：当前写法是否混用、会改几条、标记了几处 |

处理规则：汉字之间的空格去掉；全角标点旁的空格去掉；连续空格合并成一个；汉字与英文单词、数字之间按所选风格补一个空格或去掉空格；`https://`、`www.` 开头的网址和邮箱整体保护，内容不改。数字后面带的 %、小数点、冒号、斜线（如 30%、3.5、v2.1、intro.wav）当作一个整体。网址或邮箱直接紧贴汉字时只标记，请自己确认边界。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_spacing.py selftest
python3 scripts/subtitle_spacing.py demo -o sp_demo
python3 scripts/subtitle_spacing.py scan sp_demo/raw.srt -o sp_out
python3 scripts/subtitle_spacing.py fix sp_demo/raw.srt -o sp_out
python3 scripts/subtitle_spacing.py verify sp_demo/raw.srt -o sp_out
cat sp_out/fixed.srt
```

示例字幕是虚构的，故意把空格写法写乱。正式使用把示例换成你自己的字幕文件：

```bash
python3 scripts/subtitle_spacing.py fix 我的字幕.srt -o sp_out
python3 scripts/subtitle_spacing.py fix 我的字幕.srt -o sp_tight --style tight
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

字幕如果是用官方客户端从音频识别出来的，识别完成后再统一：

```bash
python3 scripts/miragea_audio.py recognize --file 我的录音.wav --subtitle-format srt --wait --output 识别结果.srt
python3 scripts/subtitle_spacing.py fix 识别结果.srt -o sp_out
```

## 分步工作流

![字幕中英文空格统一工作流](assets/workflow.png)

1. **定风格**：先问清平台或客户要补空格还是紧贴，没有要求就选一种并在整份字幕里保持。
2. **scan 扫描**：看 `report.md` 里“当前写法”是混用还是全部一致，以及会改几条。
3. **fix 统一**：得到 `fixed.srt` 和 `changes.csv`。
4. **抽看改动**：打开 `changes.csv` 扫一遍，重点看汉字之间被去掉空格的条目，确认原来的空格不是故意隔开两个词。
5. **verify 核对**：确认 `fixed.srt` 与重新统一一致、每条时间轴没变。
6. **交付**：用 `fixed.srt` 替换识别字幕，再导入剪辑软件或平台。

## 场景示例

**场景一：技术课程字幕。** 示例字幕 7 条，`scan` 报出中英数字相邻处有空格 10 处、紧贴 10 处，属于混用，汉字之间多余空格 3 处。按补空格统一后，“今天用Premiere剪辑 3个视频”变成“今天用 Premiere 剪辑 3 个视频”，“你 好，欢迎来到 课堂”变成“你好，欢迎来到课堂”，网址 www.example.com 和邮箱 test@example.com 原样保留，只在它们和汉字之间补了空格。

**场景二：客户要求紧贴写法。** 同一份字幕加 `--style tight`，“用 Premiere 剪 3 个视频”变成“用Premiere剪3个视频”，同样不动网址和邮箱。两种写法各自 `verify` 都通过，说明时间轴没有被改动。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份字幕中英文空格乱了，帮我统一” | 运行 `scan` 汇报当前是否混用，再运行 `fix`，说明用了哪种风格 |
| “字幕里中文和英文之间不要空格” | 运行 `fix --style tight`，汇报改了几条 |
| “数字和汉字之间也加空格” | 运行 `fix`（默认补空格），汇报数字相关的改动 |
| “汉字中间怎么有空格” | 运行 `scan`，列出汉字之间的多余空格，再 `fix` 去掉 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_spacing.py selftest
已写出示例：/tmp/tmptkz5hemv/raw.srt（虚构字幕，中英文数字间空格写法混乱）
字幕 7 条，会调整 5 条，另有 0 处只标记（风格：spaced）
  第 1 条 汉字与英文数字之间补空格 3 处：今天用Premiere剪辑 3个视频 → 今天用 Premiere 剪辑 3 个视频
  第 2 条 汉字与英文数字之间补空格 3 处：导出成MP4格式，分辨率1080p → 导出成 MP4 格式，分辨率 1080p
  第 4 条 汉字与英文数字之间补空格 1 处：版本v2.1 更新了 30% 的速度 → 版本 v2.1 更新了 30% 的速度
  第 5 条 汉字之间多余空格去掉 2 处：你 好，欢迎来到 课堂 → 你好，欢迎来到课堂
  第 7 条 汉字之间多余空格去掉 1 处；汉字与英文数字之间补空格 3 处：第3步 点击 Export 按钮，保存为intro.wav → 第 3 步点击 Export 按钮，保存为 intro.wav
明细见 /tmp/tmptkz5hemv/o/styles.csv、changes.csv、flags.csv
已写出 /tmp/tmptkz5hemv/o/fixed.srt（7 条）；原文件未改动
核对通过：fixed.srt 共 7 条，与重新统一一致，每条起止时间与原字幕相同
selftest ok

$ python3 scripts/subtitle_spacing.py demo -o sp_demo
已写出示例：sp_demo/raw.srt（虚构字幕，中英文数字间空格写法混乱）

$ python3 scripts/subtitle_spacing.py scan sp_demo/raw.srt -o sp_out
字幕 7 条，会调整 5 条，另有 0 处只标记（风格：spaced）
  第 1 条 汉字与英文数字之间补空格 3 处：今天用Premiere剪辑 3个视频 → 今天用 Premiere 剪辑 3 个视频
  第 2 条 汉字与英文数字之间补空格 3 处：导出成MP4格式，分辨率1080p → 导出成 MP4 格式，分辨率 1080p
  第 4 条 汉字与英文数字之间补空格 1 处：版本v2.1 更新了 30% 的速度 → 版本 v2.1 更新了 30% 的速度
  第 5 条 汉字之间多余空格去掉 2 处：你 好，欢迎来到 课堂 → 你好，欢迎来到课堂
  第 7 条 汉字之间多余空格去掉 1 处；汉字与英文数字之间补空格 3 处：第3步 点击 Export 按钮，保存为intro.wav → 第 3 步点击 Export 按钮，保存为 intro.wav
明细见 sp_out/styles.csv、changes.csv、flags.csv

$ python3 scripts/subtitle_spacing.py fix sp_demo/raw.srt -o sp_out
字幕 7 条，会调整 5 条，另有 0 处只标记（风格：spaced）
  第 1 条 汉字与英文数字之间补空格 3 处：今天用Premiere剪辑 3个视频 → 今天用 Premiere 剪辑 3 个视频
  第 2 条 汉字与英文数字之间补空格 3 处：导出成MP4格式，分辨率1080p → 导出成 MP4 格式，分辨率 1080p
  第 4 条 汉字与英文数字之间补空格 1 处：版本v2.1 更新了 30% 的速度 → 版本 v2.1 更新了 30% 的速度
  第 5 条 汉字之间多余空格去掉 2 处：你 好，欢迎来到 课堂 → 你好，欢迎来到课堂
  第 7 条 汉字之间多余空格去掉 1 处；汉字与英文数字之间补空格 3 处：第3步 点击 Export 按钮，保存为intro.wav → 第 3 步点击 Export 按钮，保存为 intro.wav
明细见 sp_out/styles.csv、changes.csv、flags.csv
已写出 sp_out/fixed.srt（7 条）；原文件未改动

$ python3 scripts/subtitle_spacing.py verify sp_demo/raw.srt -o sp_out
核对通过：fixed.srt 共 7 条，与重新统一一致，每条起止时间与原字幕相同

$ python3 scripts/subtitle_spacing.py fix sp_demo/raw.srt -o sp_tight --style tight
字幕 7 条，会调整 6 条，另有 0 处只标记（风格：tight）
  第 1 条 汉字与英文数字之间空格去掉 1 处：今天用Premiere剪辑 3个视频 → 今天用Premiere剪辑3个视频
  第 3 条 汉字与英文数字之间空格去掉 2 处：访问 www.example.com 下载素材 → 访问www.example.com下载素材
  第 4 条 汉字与英文数字之间空格去掉 3 处：版本v2.1 更新了 30% 的速度 → 版本v2.1更新了30%的速度
  第 5 条 汉字之间多余空格去掉 2 处：你 好，欢迎来到 课堂 → 你好，欢迎来到课堂
  第 6 条 汉字与英文数字之间空格去掉 2 处：联系 test@example.com 获取模板 → 联系test@example.com获取模板
  第 7 条 汉字之间多余空格去掉 1 处；汉字与英文数字之间空格去掉 2 处：第3步 点击 Export 按钮，保存为intro.wav → 第3步点击Export按钮，保存为intro.wav
明细见 sp_tight/styles.csv、changes.csv、flags.csv
已写出 sp_tight/fixed.srt（7 条）；原文件未改动

$ cat sp_out/fixed.srt
1
00:00:00,000 --> 00:00:03,000
今天用 Premiere 剪辑 3 个视频

2
00:00:03,100 --> 00:00:06,000
导出成 MP4 格式，分辨率 1080p

3
00:00:06,100 --> 00:00:09,000
访问 www.example.com 下载素材

4
00:00:09,100 --> 00:00:12,000
版本 v2.1 更新了 30% 的速度

5
00:00:12,100 --> 00:00:15,000
你好，欢迎来到课堂

6
00:00:15,100 --> 00:00:18,000
联系 test@example.com 获取模板

7
00:00:18,100 --> 00:00:22,000
第 3 步点击 Export 按钮，保存为 intro.wav

$ cat sp_out/changes.csv
cue,action,before,after
1,汉字与英文数字之间补空格 3 处,今天用Premiere剪辑 3个视频,今天用 Premiere 剪辑 3 个视频
2,汉字与英文数字之间补空格 3 处,导出成MP4格式，分辨率1080p,导出成 MP4 格式，分辨率 1080p
4,汉字与英文数字之间补空格 1 处,版本v2.1 更新了 30% 的速度,版本 v2.1 更新了 30% 的速度
5,汉字之间多余空格去掉 2 处,你 好，欢迎来到 课堂,你好，欢迎来到课堂
7,汉字之间多余空格去掉 1 处；汉字与英文数字之间补空格 3 处,第3步 点击 Export 按钮，保存为intro.wav,第 3 步点击 Export 按钮，保存为 intro.wav

$ cat sp_out/report.md
# 字幕中英文数字空格统一报告

字幕 7 条；中英数字相邻处 有空格 10 处、紧贴 10 处，当前写法：混用；汉字之间多余空格 3 处。
按“补空格”统一，会改 5 条，另有 0 处只标记。

- 第 1 条 汉字与英文数字之间补空格 3 处：今天用Premiere剪辑 3个视频 → 今天用 Premiere 剪辑 3 个视频
- 第 2 条 汉字与英文数字之间补空格 3 处：导出成MP4格式，分辨率1080p → 导出成 MP4 格式，分辨率 1080p
- 第 4 条 汉字与英文数字之间补空格 1 处：版本v2.1 更新了 30% 的速度 → 版本 v2.1 更新了 30% 的速度
- 第 5 条 汉字之间多余空格去掉 2 处：你 好，欢迎来到 课堂 → 你好，欢迎来到课堂
- 第 7 条 汉字之间多余空格去掉 1 处；汉字与英文数字之间补空格 3 处：第3步 点击 Export 按钮，保存为intro.wav → 第 3 步点击 Export 按钮，保存为 intro.wav

只调整空格，不改文字；网址、邮箱受保护。有空格还是紧贴没有统一标准，按你的平台或版式选择 --style。原字幕没有被修改，时间轴原样保留。
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 编辑器里整份查找替换 | 逐条手改 | 本技能 |
|---|---|---|---|
| 汉字与英文数字间距 | 正则写不好会漏或误伤 | 慢，易漏 | 一条命令统一 |
| 网址、邮箱、文件名 | 容易被拆开加空格 | 要小心 | 网址邮箱整体保护，文件名当整体 |
| 改动记录 | 无 | 无 | `changes.csv` 逐条列出 |
| 时间轴 | 可能误改 | 可能误改 | 原样保留并 `verify` |

## 常见问题（FAQ）

**字幕中英文之间要不要加空格？**
没有统一标准。中文排版常见做法是加一个空格，也有很多字幕为了紧凑不加。本技能让你选一种，并保证整份字幕一致。

**字幕里中英文之间怎么批量加空格？**
运行 `fix`，默认就是补空格；脚本会在汉字与英文单词、数字之间补一个空格，并写出 `changes.csv` 供你检查。

**字幕里汉字和数字之间的空格怎么去掉？**
运行 `fix --style tight`，汉字与英文、数字之间的空格都会去掉。

**Whisper 识别的字幕为什么汉字中间有空格？**
识别结果的断词方式不同，可能在汉字之间留下空格。`fix` 会把两个汉字之间的空格去掉；如果原来的空格是故意隔开两个词，请先看 `changes.csv`。

**网址和邮箱会被加空格拆开吗？**
不会。`https://`、`www.` 开头的网址和邮箱整体保护，内容不改；只会在它们与汉字之间按风格补或去空格。

**会改动字幕的时间轴吗？**
不会。每条起止时间原样保留，`verify` 会逐条核对。

**这个技能会改文字或标点吗？**
不会。只调整空格；标点交给 subtitle-punct-style，数字写法交给 subtitle-number-style。

**要 Key 吗？**
统一空格不需要 Key、不联网；只有用官方客户端把音频识别成字幕时才需要。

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

- 只调整空格，不判断字幕内容对不对，不替你改字、改标点或断句。
- 英文单词、数字之间的空格不会动；只处理汉字与英文数字相邻处。
- 汉字之间的空格一律去掉，故意用空格隔开两个词的地方请先看 `changes.csv`，必要时用 `scan` 只看不改。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）。
- 示例字幕是虚构的；文中第三方文章来自公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-punct-style：清理字幕标点，半角转全角、去掉重复叹号
- subtitle-number-style：统一字幕里的数字写法
- subtitle-filler-clean：清理识别字幕里的嗯、啊等口头语
- subtitle-repair：修复字幕格式、编号和时间码语法
- subtitle-noise-clean：删掉整条只有音乐、掌声标记的字幕条目

**关键词**：字幕中英文空格统一、字幕中英文之间加空格、字幕数字和汉字间距、SRT字幕空格、识别字幕汉字间多余空格、subtitle CJK spacing
