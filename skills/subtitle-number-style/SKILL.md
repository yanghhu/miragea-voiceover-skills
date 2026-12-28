---
name: "subtitle-number-style"
description: "字幕数字写法统一、字幕里百分之三和3%混用怎么改的文字技能：给做口播、课程、财经和视频翻译字幕、想让数字、日期、金额写法前后一致的人用，解决“同一份字幕里一会儿百分之三十五一会儿35%”“全角数字１２３混在半角里”“六十五万和65万并存”的问题；`scan` 统计各种写法并列出会改什么，`fix` 写出统一成阿拉伯数字的 `fixed.srt`、`changes.csv`（改前改后）、`flags.csv`（只标记的口语数量，如十几个、三五个）、`styles.csv` 和 `report.md`；`verify` 重新统一并核对 `fixed.srt`，同时确认每条起止时间没有被改动；没有字幕时 `transcribe` 用官方客户端把音视频识别成 `recognized.srt`（可 `--dry-run` 离线看流程）。只统一写法，不改数值，也不判断数字对不对；“一、两、十几、三五个”可能是口语，所以只标记不修改。原字幕文件不会被修改，本地只用 Python 3.9+ 标准库，无需显卡，统一过程不联网。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Make subtitle number style consistent."
version: "1.0.0"
display_name: "字幕数字写法统一｜百分之三与3%不再混用"
display_name_en: "Subtitle Number Style Fixer"
description_zh: "字幕数字写法统一：把字幕里百分之三十五、第１期、六十五万这类汉字数字、全角数字和阿拉伯数字混用的写法统一成阿拉伯数字，口语数量只标记，时间轴不变，原字幕不改，可不联网离线试跑。"
description_en: "Subtitle number style fixer for SRT: find mixed number writing such as 35% and 百分之三十五, full-width digits and Chinese numerals before units, rewrite them as plain digits in fixed.srt, flag vague counts, keep every timestamp. The input file is never modified; works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕数字写法统一", "字幕数字格式", "字幕百分之三十五改35%", "字幕全角数字转半角", "字幕汉字数字转阿拉伯数字", "字幕数字校对", "subtitle number format", "SRT numbers consistent", "fix mixed digits in subtitles"]
---

# 字幕数字写法统一

![字幕数字写法统一：百分之三与3%不再混用](assets/cover.png)

字幕数字写法统一是校对字幕数字的文字技能：给做口播、课程、财经资讯和视频翻译、想让一份字幕里数字写法前后一致的人用，解决百分之三十五和35%混用、全角数字混在半角里、六十五万和65万并存的麻烦，输出 fixed.srt、changes.csv 改动明细和 flags.csv 标记表，每条起止时间原样保留，原字幕文件一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。统一数字本身不需要 Key。

## 一句话定义

字幕数字写法统一 = 一份 SRT 或 WebVTT 字幕 + `subtitle_numstyle.py fix` → 统一成阿拉伯数字的 `fixed.srt`、改动明细 `changes.csv`、只标记的 `flags.csv`、各种写法计数 `styles.csv` 和汇总 `report.md`。脚本只读原字幕，不修改，不联网，不判断数字对不对，也不翻译。

## 为什么字幕里的数字要先统一

AI 生成或语音识别的字幕，同一份里常常一会儿写“百分之三十五”，一会儿写“35%”，还有全角的“３月”、汉字的“六十五万”。2026 年 12 月 28 日一篇讲 AI 剪片字幕核对的文章提醒：专有名词与数字单位是识别错误高发区，数字要统一写法，“百分之三”还是“3%”最好提前定规则；另一篇多语字幕实测文章也把计量单位前后不一致列为返工集中的地方。这些说法来自第三方文章，不是本技能的实测。

把写法先统一，再去逐条对原声核对数值，会比一边看一边改省事得多。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做口播和课程字幕的人 | 识别出的字幕里数字有汉字、有阿拉伯、有全角，想先统一再人工细校 |
| 做财经、数据类视频字幕的人 | 百分比、金额、期数混着写，想全部写成阿拉伯数字 |
| 做视频翻译的人 | 翻译前先统一数字，译文里数字更容易对上 |
| 接手别人字幕的人 | 多人写的字幕风格不一，先统计各种写法各有几处 |

和同类技能的分工：voice-number-spoken 是配音前把数字写成口语读法；subtitle-glossary-check 查术语译法；subtitle-translation-check 对比原文译文字幕的数字漏译；subtitle-repair 修字幕格式和时间。**字幕数字写法统一只做一件事：把字幕里数字的书写形式统一成阿拉伯数字，数值不动。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕 | `fixed.srt`（统一后的字幕，保留原起止时间） |
| 命令：`scan` 只看、`fix` 写出、`verify` 核对、`demo` 示例、`transcribe` 识别 | `changes.csv`（第几条、改了什么、改前、改后）、`styles.csv`（各种写法计数） |
| 没有字幕时可用 `transcribe` 先识别 | `flags.csv`（十几个、三五个等只标记）和 `report.md` |

规则只有三条：“百分之三十五”写成“35%”；全角数字“１２３”写成半角“123”；汉字数字后面紧跟单位（个、人、年、月、元、万等）时写成阿拉伯数字，如“六十五万”写成“65万”、“一百二十个”写成“120个”。单独一个“一”或“两”、数字逐位念的年份（如二零二六年）、“十几、三五个”这类口语数量不会被改，只在 `flags.csv` 里标记。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_numstyle.py selftest
python3 scripts/subtitle_numstyle.py demo -o num_demo
python3 scripts/subtitle_numstyle.py scan num_demo/raw.srt -o num_scan
python3 scripts/subtitle_numstyle.py fix num_demo/raw.srt -o num_out
python3 scripts/subtitle_numstyle.py verify num_demo/raw.srt -o num_out
cat num_out/fixed.srt
```

示例字幕是虚构的，只用来试跑。正式使用把 `num_demo/raw.srt` 换成你自己的字幕：

```bash
python3 scripts/subtitle_numstyle.py fix 我的字幕.srt -o num_out
```

没有字幕、只有视频或录音时，先识别（需要 Key）：

```bash
python3 scripts/subtitle_numstyle.py transcribe 我的视频.mp4 -o num_in
python3 scripts/subtitle_numstyle.py fix num_in/recognized.srt -o num_out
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

![字幕数字写法统一工作流](assets/workflow.png)

1. **取得字幕**：已有 SRT 或 WebVTT 就直接用；没有就 `transcribe` 识别出 `recognized.srt`。
2. **scan 先看**：看 `styles.csv` 里各种写法各有几处，确认真的混用了，不写字幕。
3. **fix 写出**：得到 `fixed.srt`、`changes.csv`、`flags.csv`。
4. **看 flags.csv**：“十几个、三五个、两、一”只被标记，请自己决定写法。
5. **verify 核对**：确认 `fixed.srt` 与重新统一一致、每条起止时间没变。
6. **对原声核数值**：写法统一不等于数字正确，金额、日期、百分比仍要对着原声看一遍。

## 场景示例

**场景一：财经口播字幕。** 示例字幕 6 条：“增长了百分之三十五”变成“增长了35%”；“每期六十五万”变成“每期65万”；“转化率从12%提到了百分之十五”变成“转化率从12%提到了15%”，同一份字幕里百分比写法一致。

**场景二：课程字幕的期数和月份。** 示例里的“第１期在３月，第二期在6月”变成“第1期在3月，第2期在6月”，全角数字和汉字序号都统一；“大概十几个人参加，三五个人负责接待”两处口语数量只写进 `flags.csv`，不改。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这份字幕的数字写法统一一下” | 运行 `fix`，把 `changes.csv` 的改动摘要告诉你 |
| “先看看哪些数字混着写，别动文件” | 只运行 `scan`，读 `styles.csv` 报告各写法出现次数 |
| “十几个也改成数字” | 说明口语数量脚本只标记；按 `flags.csv` 逐条确认后再手动改 |
| “这个视频没有字幕” | 先 `transcribe` 识别，再 `fix` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_numstyle.py selftest
已写出示例：/tmp/tmpravdrnfd/raw.srt（虚构字幕，数字写法混用）
字幕 6 条，会统一 5 条，另有 2 处只标记
  第 1 条 百分之三十五→35%：这次活动报名人数增长了百分之三十五。 → 这次活动报名人数增长了35%。
  第 2 条 三→3；六十五→65：预算一共两百万，分成三期，每期六十五万。 → 预算一共两百万，分成3期，每期65万。
  第 3 条 全角１→1；全角３→3；二→2：第１期在３月，第二期在6月。 → 第1期在3月，第2期在6月。
  第 4 条 百分之十五→15%：转化率从12%提到了百分之十五。 → 转化率从12%提到了15%。
  第 6 条 一百二十→120：一共有120个名额，已经报了一百二十个。 → 一共有120个名额，已经报了120个。
明细见 /tmp/tmpravdrnfd/o/styles.csv、changes.csv、flags.csv
已写出 /tmp/tmpravdrnfd/o/fixed.srt（6 条）；原文件未改动
核对通过：fixed.srt 共 6 条，与重新统一一致，每条起止时间与原字幕相同
selftest ok

$ python3 scripts/subtitle_numstyle.py transcribe 我的视频.mp4 -o num_in --dry-run
wrote num_in/recognized.srt（6 条，示例字幕）  [dry-run：未调用接口]

$ python3 scripts/subtitle_numstyle.py demo -o num_demo
已写出示例：num_demo/raw.srt（虚构字幕，数字写法混用）

$ python3 scripts/subtitle_numstyle.py scan num_demo/raw.srt -o num_scan
字幕 6 条，会统一 5 条，另有 2 处只标记
  第 1 条 百分之三十五→35%：这次活动报名人数增长了百分之三十五。 → 这次活动报名人数增长了35%。
  第 2 条 三→3；六十五→65：预算一共两百万，分成三期，每期六十五万。 → 预算一共两百万，分成3期，每期65万。
  第 3 条 全角１→1；全角３→3；二→2：第１期在３月，第二期在6月。 → 第1期在3月，第2期在6月。
  第 4 条 百分之十五→15%：转化率从12%提到了百分之十五。 → 转化率从12%提到了15%。
  第 6 条 一百二十→120：一共有120个名额，已经报了一百二十个。 → 一共有120个名额，已经报了120个。
明细见 num_scan/styles.csv、changes.csv、flags.csv

$ python3 scripts/subtitle_numstyle.py fix num_demo/raw.srt -o num_out
字幕 6 条，会统一 5 条，另有 2 处只标记
  第 1 条 百分之三十五→35%：这次活动报名人数增长了百分之三十五。 → 这次活动报名人数增长了35%。
  第 2 条 三→3；六十五→65：预算一共两百万，分成三期，每期六十五万。 → 预算一共两百万，分成3期，每期65万。
  第 3 条 全角１→1；全角３→3；二→2：第１期在３月，第二期在6月。 → 第1期在3月，第2期在6月。
  第 4 条 百分之十五→15%：转化率从12%提到了百分之十五。 → 转化率从12%提到了15%。
  第 6 条 一百二十→120：一共有120个名额，已经报了一百二十个。 → 一共有120个名额，已经报了120个。
明细见 num_out/styles.csv、changes.csv、flags.csv
已写出 num_out/fixed.srt（6 条）；原文件未改动

$ python3 scripts/subtitle_numstyle.py verify num_demo/raw.srt -o num_out
核对通过：fixed.srt 共 6 条，与重新统一一致，每条起止时间与原字幕相同

$ cat num_out/fixed.srt
1
00:00:00,000 --> 00:00:03,000
这次活动报名人数增长了35%。

2
00:00:03,100 --> 00:00:06,000
预算一共两百万，分成3期，每期65万。

3
00:00:06,100 --> 00:00:09,000
第1期在3月，第2期在6月。

4
00:00:09,100 --> 00:00:12,000
转化率从12%提到了15%。

5
00:00:12,100 --> 00:00:15,000
大概十几个人参加，三五个人负责接待。

6
00:00:15,100 --> 00:00:18,000
一共有120个名额，已经报了120个。

$ cat num_out/changes.csv
cue,action,before,after
1,百分之三十五→35%,这次活动报名人数增长了百分之三十五。,这次活动报名人数增长了35%。
2,三→3；六十五→65,预算一共两百万，分成三期，每期六十五万。,预算一共两百万，分成3期，每期65万。
3,全角１→1；全角３→3；二→2,第１期在３月，第二期在6月。,第1期在3月，第2期在6月。
4,百分之十五→15%,转化率从12%提到了百分之十五。,转化率从12%提到了15%。
6,一百二十→120,一共有120个名额，已经报了一百二十个。,一共有120个名额，已经报了120个。

$ cat num_out/flags.csv
cue,text,note
5,十几,模糊或口语数量，不自动改，请自己决定写法
5,三五,模糊或口语数量，不自动改，请自己决定写法

$ cat num_out/styles.csv
style,count
全角数字,2
汉字数字+单位,5
百分之+汉字,2
阿拉伯%,1
阿拉伯数字,5

$ cat num_out/report.md
# 字幕数字写法报告

字幕 6 条；阿拉伯数字 5 处，汉字数字加单位 5 处，百分之加汉字 2 处，全角数字 2 处。
会统一改动 5 条，另有 2 处只标记；存在混用，统一后全部写成阿拉伯数字。

- 第 1 条 百分之三十五→35%：这次活动报名人数增长了百分之三十五。 → 这次活动报名人数增长了35%。
- 第 2 条 三→3；六十五→65：预算一共两百万，分成三期，每期六十五万。 → 预算一共两百万，分成3期，每期65万。
- 第 3 条 全角１→1；全角３→3；二→2：第１期在３月，第二期在6月。 → 第1期在3月，第2期在6月。
- 第 4 条 百分之十五→15%：转化率从12%提到了百分之十五。 → 转化率从12%提到了15%。
- 第 6 条 一百二十→120：一共有120个名额，已经报了一百二十个。 → 一共有120个名额，已经报了120个。
- 第 5 条 标记“十几”：模糊或口语数量，不自动改，请自己决定写法
- 第 5 条 标记“三五”：模糊或口语数量，不自动改，请自己决定写法

只统一写法，不改数值，也不判断数字对不对：请对着 changes.csv 和原声再核对一遍金额、日期、百分比。一、两、十几、三五个这类口语数量只标记。原字幕没有被修改，时间轴原样保留。
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 手工逐条改 | 编辑器查找替换 | 本技能 |
|---|---|---|---|
| 百分之三十五 → 35% | 靠眼睛 | 要写正则 | 内置规则 |
| 全角数字 | 容易漏 | 要逐个数字替换 | 一次转半角 |
| 六十五万 → 65万 | 要自己换算 | 无法换算 | 自动换算汉字数字 |
| 口语数量、年份 | 容易误改 | 容易误改 | 只标记，不修改 |
| 改了什么 | 不留记录 | 不留记录 | `changes.csv` 逐条改前改后 |
| 能核对吗 | 不能 | 不能 | `verify` 重新统一并比对时间 |

## 常见问题（FAQ）

**字幕数字写法统一是什么？**
把字幕里汉字数字、全角数字和阿拉伯数字混用的写法按固定规则统一成阿拉伯数字，数值和时间轴都不动，原文件不改。

**字幕里百分之三十五怎么批量改成35%？**
运行 `fix`，“百分之”加汉字数字会写成阿拉伯数字加百分号；不想直接写文件时先用 `scan` 看会改什么。

**全角数字怎么批量转成半角？**
`fix` 会把全角的０到９转成半角 0 到 9，改动记录在 `changes.csv`。

**为什么“两百万”和“一个人”没有被改？**
“两”和单独的“一”常常是口语，不好断定要不要写成数字，脚本只在能确定时转换，并把可疑的写进 `flags.csv`，请自己判断。

**年份“二零二六年”会被改成2026吗？**
不会，逐位念出的汉字年份会原样保留，需要的话自己改。

**统一后字幕时间会变吗？**
不会，每条保留原来的起止时间，`verify` 会逐条核对。

**会改我的原字幕吗？**
不会，脚本只读原字幕，只写 `fixed.srt`、`changes.csv`、`flags.csv`、`styles.csv` 和 `report.md`。

**这个技能要 Key 吗？**
`demo`、`scan`、`fix`、`verify` 不需要 Key、不联网；只有 `transcribe` 识别音视频才需要。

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

- 这是按固定规则统一书写形式，不是核对数值：不会判断“六十五万”听成“六十万”是否对，请对着原声自己确认。
- 只统一成阿拉伯数字，不支持反向（35% 改回百分之三十五）；只处理汉字数字后紧跟常用单位的情况，其他位置的汉字数字不改。
- “两百万”“一个”“十几个”“三五个”这类口语数量只标记；个别成语和固定说法（如“三年五载”）里的数字如果被转换，请看 `changes.csv` 自己改回。
- 字幕必须是 UTF-8 编码的 SRT 或 WebVTT；多行字幕会被合并成一行输出。
- 示例字幕是虚构的；文中第三方文章来自公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-number-spoken：配音前把数字写成口语读法
- subtitle-translation-check：对比原文和译文字幕的数字漏译
- subtitle-glossary-check：检查术语译法是否统一
- subtitle-repair：修复字幕格式和时间问题
- subtitle-filler-clean：清理字幕里的嗯呃啊和重复口头语

**关键词**：字幕数字写法统一、字幕数字格式、字幕百分之三十五改35%、字幕全角数字转半角、字幕汉字数字转阿拉伯数字、subtitle number format
