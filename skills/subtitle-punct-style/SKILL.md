---
name: "subtitle-punct-style"
description: "字幕标点清理、字幕句末去掉句号怎么批量改的文字技能：给做口播、课程、短视频和视频翻译字幕、想让字幕标点前后统一的人用，解决“每条字幕末尾挂着句号”“半角逗号句号混在中文里”“！！！和......重复标点”的问题；`scan` 统计各类标点问题并列出会改什么，`fix` 写出清理后的 `fixed.srt`、`changes.csv`（改前改后）、`flags.csv`（句中冒号、超过20字没有标点的长句，只标记）、`styles.csv` 和 `report.md`；`verify` 重新清理并核对 `fixed.srt`，同时确认每条起止时间没有被改动；没有字幕时 `transcribe` 用官方客户端把音视频识别成 `recognized.srt`（可 `--dry-run` 离线看流程）。只清理标点写法，不改文字，也不替你加标点或断句；问号、叹号和句中逗号保留。原字幕文件不会被修改，本地只用 Python 3.9+ 标准库，无需显卡，清理过程不联网。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Clean subtitle punctuation."
version: "1.0.0"
display_name: "字幕标点清理｜去掉句末句号并统一全角标点"
display_name_en: "Subtitle Punctuation Cleaner"
description_zh: "字幕标点清理：把字幕每条末尾多余的句号逗号去掉，半角逗号句号换成全角，重复的感叹号和省略号合并成一个，保留问号叹号和句中逗号不动，时间轴不变，原字幕不改，可不联网离线试跑。"
description_en: "Subtitle punctuation cleaner for SRT: drop the trailing full stop and comma of every cue, turn half-width , . ? ! after Chinese text into full-width, collapse repeated marks and dotted ellipses, keep question and exclamation marks, keep every timestamp. The input file is never modified; works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕标点清理", "字幕句末去掉句号", "字幕标点规范", "字幕半角标点转全角", "字幕感叹号重复合并", "字幕省略号统一", "subtitle punctuation cleanup", "SRT remove trailing period", "subtitle full-width punctuation"]
---

# 字幕标点清理

![字幕标点清理：去掉句末句号并统一全角标点](assets/cover.png)

字幕标点清理是整理字幕标点的文字技能：给做口播、课程、短视频和视频翻译、想让一份字幕标点规范一致的人用，解决每条末尾挂句号、半角逗号句号混在中文里、感叹号和省略号重复的麻烦，输出 fixed.srt、changes.csv 改动明细和 flags.csv 标记表，每条起止时间原样保留，原字幕文件一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。清理标点本身不需要 Key。

## 一句话定义

字幕标点清理 = 一份 SRT 或 WebVTT 字幕 + `subtitle_punct.py fix` → 去掉句末句号逗号、统一全角标点的 `fixed.srt`、改动明细 `changes.csv`、只标记的 `flags.csv`、各类问题计数 `styles.csv` 和汇总 `report.md`。脚本只读原字幕，不修改，不联网，不改文字，也不替你断句。

## 为什么字幕标点要先清理

中文字幕通常一屏一行、句末不带句号，句中的逗号保留，问号和叹号保留。2026 年 12 月下旬的几篇公开资料都提到这一点：一个字幕烧录项目的 issue 说字幕末尾的句号看起来“浮”在画面上，想统一去掉；一份 AI 字幕校对要点写的是“中文字幕常省略句末句号，同一个视频里保持一致”；一篇本地字幕全流程笔记提到识别结果里逗号句号常是半角，烧进视频间距很挤。这些说法来自第三方文章，不是本技能的实测。

识别和翻译出来的字幕往往标点不一致，先用脚本统一，再人工校对文字，会省不少逐条修改的时间。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做口播和课程字幕的人 | 识别出的字幕每条末尾都有句号，想批量去掉 |
| 做短视频字幕的人 | 烧录前把半角逗号句号、重复感叹号、点点点统一 |
| 做视频翻译的人 | 译文字幕里中英文标点混用，先统一再交付 |
| 接手别人字幕的人 | 多人写的字幕标点风格不一，先统计各种问题有几处 |

和同类技能的分工：voice-punct-fix 清理的是配音文稿里影响朗读的标点；subtitle-reflow 重新断句；subtitle-number-style 统一数字写法；subtitle-repair 修字幕格式和时间。**字幕标点清理只做一件事：整理字幕文字里标点的写法，文字和时间都不动。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕 | `fixed.srt`（清理后的字幕，保留原起止时间） |
| 命令：`scan` 只看、`fix` 写出、`verify` 核对、`demo` 示例、`transcribe` 识别 | `changes.csv`（第几条、改了什么、改前、改后）、`styles.csv`（各类问题计数） |
| 没有字幕时可用 `transcribe` 先识别 | `flags.csv`（句中冒号、长句无标点只标记）和 `report.md` |

规则只有几条：每条末尾的句号、逗号、顿号、分号去掉；汉字后面的半角逗号、句号、问号、叹号、分号、冒号换成全角；重复的 ！！ 、 。。 合并成一个；`......` 或 `。。。` 统一成 `…`。行末的问号和叹号、句中的逗号保留，小数点（如 3.5）不会被改。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_punct.py selftest
python3 scripts/subtitle_punct.py demo -o pu_demo
python3 scripts/subtitle_punct.py scan pu_demo/raw.srt -o pu_scan
python3 scripts/subtitle_punct.py fix pu_demo/raw.srt -o pu_out
python3 scripts/subtitle_punct.py verify pu_demo/raw.srt -o pu_out
cat pu_out/fixed.srt
```

示例字幕是虚构的，只用来试跑。正式使用把 `pu_demo/raw.srt` 换成你自己的字幕：

```bash
python3 scripts/subtitle_punct.py fix 我的字幕.srt -o pu_out
```

没有字幕、只有视频或录音时，先识别（需要 Key）：

```bash
python3 scripts/subtitle_punct.py transcribe 我的视频.mp4 -o pu_in
python3 scripts/subtitle_punct.py fix pu_in/recognized.srt -o pu_out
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

![字幕标点清理工作流](assets/workflow.png)

1. **取得字幕**：已有 SRT 或 WebVTT 就直接用；没有就 `transcribe` 识别出 `recognized.srt`。
2. **scan 先看**：看 `styles.csv` 里各类问题各有几处，不写字幕。
3. **fix 写出**：得到 `fixed.srt`、`changes.csv`、`flags.csv`。
4. **看 flags.csv**：句中冒号和超过20字没有标点的长句只被标记，请自己决定怎么处理。
5. **verify 核对**：确认 `fixed.srt` 与重新清理一致、每条起止时间没变。
6. **播放抽查**：把 `fixed.srt` 配上视频看几条，确认读起来顺。

## 场景示例

**场景一：口播字幕去句号。** 示例字幕 7 条：“大家好，今天讲一下字幕标点。”变成“大家好，今天讲一下字幕标点”；“最后导出，谢谢大家！”保留叹号不动；“第二步，检查时间轴；”去掉末尾分号。

**场景二：识别字幕的半角和重复标点。** “先看第一步,打开文件.然后保存”里的半角逗号、句号换成全角；“太好了！！！真的吗？？”合并成“太好了！真的吗？”；“等一下......我再想想。。”变成“等一下…我再想想”。最后一条“注意：……”里的冒号和过长无标点的句子只写进 `flags.csv`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这份字幕每条末尾的句号去掉” | 运行 `fix`，把 `changes.csv` 的改动摘要告诉你 |
| “先看看标点有哪些问题，别动文件” | 只运行 `scan`，读 `styles.csv` 报告各类问题出现次数 |
| “这句太长没标点，帮我加上” | 说明脚本只标记；按 `flags.csv` 逐条确认后再手动改或另行断句 |
| “这个视频没有字幕” | 先 `transcribe` 识别，再 `fix` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_punct.py selftest
已写出示例：/tmp/tmpn3mxquhs/raw.srt（虚构字幕，标点写法混乱）
字幕 7 条，会清理 5 条，另有 2 处只标记
  第 1 条 行末去掉。：大家好，今天讲一下字幕标点。 → 大家好，今天讲一下字幕标点
  第 2 条 半角,→全角，；半角.→全角。：先看第一步,打开文件.然后保存 → 先看第一步，打开文件。然后保存
  第 3 条 重复！→单个；重复？→单个：太好了！！！真的吗？？ → 太好了！真的吗？
  第 4 条 省略号统一→…；重复。→单个；行末去掉。：等一下......我再想想。。 → 等一下…我再想想
  第 5 条 行末去掉；：第二步，检查时间轴； → 第二步，检查时间轴
明细见 /tmp/tmpn3mxquhs/o/styles.csv、changes.csv、flags.csv
已写出 /tmp/tmpn3mxquhs/o/fixed.srt（7 条）；原文件未改动
核对通过：fixed.srt 共 7 条，与重新统一一致，每条起止时间与原字幕相同
selftest ok

$ python3 scripts/subtitle_punct.py transcribe 我的视频.mp4 -o pu_in --dry-run
wrote pu_in/recognized.srt（7 条，示例字幕）  [dry-run：未调用接口]

$ python3 scripts/subtitle_punct.py demo -o pu_demo
已写出示例：pu_demo/raw.srt（虚构字幕，标点写法混乱）

$ python3 scripts/subtitle_punct.py scan pu_demo/raw.srt -o pu_scan
字幕 7 条，会清理 5 条，另有 2 处只标记
  第 1 条 行末去掉。：大家好，今天讲一下字幕标点。 → 大家好，今天讲一下字幕标点
  第 2 条 半角,→全角，；半角.→全角。：先看第一步,打开文件.然后保存 → 先看第一步，打开文件。然后保存
  第 3 条 重复！→单个；重复？→单个：太好了！！！真的吗？？ → 太好了！真的吗？
  第 4 条 省略号统一→…；重复。→单个；行末去掉。：等一下......我再想想。。 → 等一下…我再想想
  第 5 条 行末去掉；：第二步，检查时间轴； → 第二步，检查时间轴
明细见 pu_scan/styles.csv、changes.csv、flags.csv

$ python3 scripts/subtitle_punct.py fix pu_demo/raw.srt -o pu_out
字幕 7 条，会清理 5 条，另有 2 处只标记
  第 1 条 行末去掉。：大家好，今天讲一下字幕标点。 → 大家好，今天讲一下字幕标点
  第 2 条 半角,→全角，；半角.→全角。：先看第一步,打开文件.然后保存 → 先看第一步，打开文件。然后保存
  第 3 条 重复！→单个；重复？→单个：太好了！！！真的吗？？ → 太好了！真的吗？
  第 4 条 省略号统一→…；重复。→单个；行末去掉。：等一下......我再想想。。 → 等一下…我再想想
  第 5 条 行末去掉；：第二步，检查时间轴； → 第二步，检查时间轴
明细见 pu_out/styles.csv、changes.csv、flags.csv
已写出 pu_out/fixed.srt（7 条）；原文件未改动

$ python3 scripts/subtitle_punct.py verify pu_demo/raw.srt -o pu_out
核对通过：fixed.srt 共 7 条，与重新统一一致，每条起止时间与原字幕相同

$ cat pu_out/fixed.srt
1
00:00:00,000 --> 00:00:03,000
大家好，今天讲一下字幕标点

2
00:00:03,100 --> 00:00:06,000
先看第一步，打开文件。然后保存

3
00:00:06,100 --> 00:00:09,000
太好了！真的吗？

4
00:00:09,100 --> 00:00:12,000
等一下…我再想想

5
00:00:12,100 --> 00:00:15,000
第二步，检查时间轴

6
00:00:15,100 --> 00:00:18,000
最后导出，谢谢大家！

7
00:00:18,100 --> 00:00:22,000
注意：下面这句话特别长而且完全没有任何标点读起来很吃力

$ cat pu_out/changes.csv
cue,action,before,after
1,行末去掉。,大家好，今天讲一下字幕标点。,大家好，今天讲一下字幕标点
2,"半角,→全角，；半角.→全角。","先看第一步,打开文件.然后保存",先看第一步，打开文件。然后保存
3,重复！→单个；重复？→单个,太好了！！！真的吗？？,太好了！真的吗？
4,省略号统一→…；重复。→单个；行末去掉。,等一下......我再想想。。,等一下…我再想想
5,行末去掉；,第二步，检查时间轴；,第二步，检查时间轴

$ cat pu_out/flags.csv
cue,text,note
7,：,句中冒号不自动改，请自己决定是否保留
7,注意：下面这句话特别长而…,超过20字且没有任何标点，只标记，不替你加标点

$ cat pu_out/styles.csv
style,count
半角标点,3
省略号,1
行末句号逗号,3
行末问号叹号,2
重复标点,3

$ cat pu_out/report.md
# 字幕标点清理报告

字幕 7 条；行末带句号逗号 3 条，半角标点 3 处，重复标点 3 处，省略号 1 处，行末问号叹号 2 条。
会清理 5 条，另有 2 处只标记。

- 第 1 条 行末去掉。：大家好，今天讲一下字幕标点。 → 大家好，今天讲一下字幕标点
- 第 2 条 半角,→全角，；半角.→全角。：先看第一步,打开文件.然后保存 → 先看第一步，打开文件。然后保存
- 第 3 条 重复！→单个；重复？→单个：太好了！！！真的吗？？ → 太好了！真的吗？
- 第 4 条 省略号统一→…；重复。→单个；行末去掉。：等一下......我再想想。。 → 等一下…我再想想
- 第 5 条 行末去掉；：第二步，检查时间轴； → 第二步，检查时间轴
- 第 7 条 标记“：”：句中冒号不自动改，请自己决定是否保留
- 第 7 条 标记“注意：下面这句话特别长而…”：超过20字且没有任何标点，只标记，不替你加标点

只清理标点写法，不改文字，也不替你加标点或断句。行末的问号、叹号保留；句中的逗号保留。原字幕没有被修改，时间轴原样保留。
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 手工逐条改 | 编辑器查找替换 | 本技能 |
|---|---|---|---|
| 每条末尾句号 | 靠眼睛 | 要写正则 | 内置规则，问号叹号保留 |
| 半角逗号句号 | 容易漏 | 会误伤小数点 | 只处理汉字后面的 |
| 重复 ！！！ 和 ...... | 逐个改 | 要多条规则 | 一次合并 |
| 改了什么 | 不留记录 | 不留记录 | `changes.csv` 逐条改前改后 |
| 能核对吗 | 不能 | 不能 | `verify` 重新清理并比对时间 |

## 常见问题（FAQ）

**字幕标点清理是什么？**
把字幕里句末多余的句号逗号去掉，半角标点换成全角，重复标点合并，文字和时间轴都不动，原文件不改。

**字幕每条末尾的句号怎么批量去掉？**
运行 `fix`，每条末尾的句号、逗号、顿号、分号会被去掉，问号和叹号保留；不想直接写文件时先用 `scan` 看会改什么。

**字幕里半角逗号怎么批量换成全角？**
`fix` 会把汉字后面的半角逗号、句号、问号、叹号、分号、冒号换成全角，改动记录在 `changes.csv`；数字里的小数点不会被改。

**为什么句中的逗号没有被去掉？**
句中逗号帮助断句阅读，脚本不替你判断哪里该留哪里该删，只处理每条末尾的标点；想把句中逗号换成空格需要自己处理。

**感叹号、问号会被去掉吗？**
不会，行末的问号叹号保留，重复的会合并成一个。

**清理后字幕时间会变吗？**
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

- 这是按固定规则整理标点写法，不是校对文字：不会判断字对不对，也不会替没有标点的长句加标点或断句。
- 只处理每条末尾和汉字后面的半角标点；英文句子里的标点、网址和小数点不会被改，英文字幕不适用这些规则。
- 个别需要保留句号的场景（比如歌词、诗句、引用）请看 `changes.csv` 自己改回。
- 字幕必须是 UTF-8 编码的 SRT 或 WebVTT；多行字幕会被合并成一行输出。
- 示例字幕是虚构的；文中第三方文章来自公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-punct-fix：清理配音文稿里影响朗读的标点
- subtitle-number-style：统一字幕里数字的写法
- subtitle-reflow：重新断句并调整字幕长度
- subtitle-repair：修复字幕格式和时间问题
- subtitle-filler-clean：清理字幕里的嗯呃啊和重复口头语

**关键词**：字幕标点清理、字幕句末去掉句号、字幕标点规范、字幕半角标点转全角、字幕感叹号重复合并、subtitle punctuation cleanup
