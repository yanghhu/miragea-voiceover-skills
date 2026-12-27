---
name: "subtitle-filler-clean"
description: "字幕口头禅清理、字幕去掉嗯啊语气词的文字技能：给用语音识别生成字幕、做口播和课程字幕、想让机器字幕更干净的人用，解决“字幕里一堆嗯呃啊”“然后然后、就是就是重复”“英文 um uh 要不要留”“整条字幕只有一个啊”的问题；`scan` 只列出会改什么，`clean` 写出清理后的 `clean.srt`、`changes.csv`（改前改后）、`flags.csv`（只标记不修改的那个、就是、然后）和 `report.md`；`verify` 重新清理并核对 `clean.srt`，同时确认时间轴没有被改动；没有字幕时 `transcribe` 用官方客户端把音视频识别成 `recognized.srt`（可 `--dry-run` 离线看流程）。规则只处理语气词和连续重复，不改写其他用词；“那个、这个、就是、然后”可能是真内容，所以只标记不删除，请自己判断。原字幕文件不会被修改，本地只用 Python 3.9+ 标准库，无需显卡，清理不联网。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Clean filler words from machine subtitles."
version: "1.0.0"
display_name: "字幕口头禅清理｜去掉嗯呃啊和重复口头语"
display_name_en: "Subtitle Filler Cleaner"
description_zh: "字幕口头禅清理：把语音识别字幕里的嗯、呃、啊语气词和然后然后等连续重复、英文um uh自动去掉，整条只剩语气词的字幕删除，时间轴原样保留，原字幕文件不改，不联网也能离线试跑。"
description_en: "Subtitle filler cleaner for machine-made SRT: remove um, uh and Chinese filler syllables, collapse repeated filler phrases, drop cues that hold only fillers, keep every timestamp, write clean.srt and a change report. The input file is never modified; works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕口头禅清理", "字幕去掉嗯啊", "去除字幕语气词", "语音识别字幕清理", "机器字幕整理", "字幕重复口头语", "SRT字幕去语气词", "subtitle filler word remover", "remove um and uh from SRT", "clean speech recognition subtitles"]
---

# 字幕口头禅清理

![字幕口头禅清理：去掉嗯呃啊和重复口头语](assets/cover.png)

字幕口头禅清理是整理语音识别字幕的文字技能：给做口播、课程、访谈和视频翻译、想把机器字幕里的嗯呃啊语气词和重复口头语去掉的人用，解决字幕满屏语气词、然后然后重复、整条字幕只有一个啊、英文 um uh 混在句子里的麻烦，输出 clean.srt、changes.csv 改动明细和 flags.csv 标记表，时间轴原样保留，原字幕文件一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。清理本身不需要 Key。

## 一句话定义

字幕口头禅清理 = 机器识别的字幕（SRT 或 WebVTT） + `subtitle_filler.py clean` → 清理后的 `clean.srt`、改动明细 `changes.csv`、只标记的 `flags.csv` 和汇总 `report.md`。脚本只读原字幕，不修改，不联网，不做改写，也不做翻译。

## 为什么机器字幕要先去口头禅

语音识别会把说话人的“嗯、呃、啊”和重复的口头语如实写进字幕。2026 年 12 月 27 日的一篇 LLM-Subtrans 实战文章把这类问题列在机器字幕的典型毛病里：短行碎句、对话挤在一行、嗯然后这类口头语，直接送去翻译时会拖累译文节奏。另一篇视频本地化文章也建议转写后先人工校对一遍再翻译。这些说法来自第三方文章，不是本技能的实测。

所以在翻译、配音、烧录字幕之前，先把确定无疑的语气词清掉，把拿不准的词标出来让你自己看，会省很多手工删除的时间。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做口播和课程字幕的人 | 识别出的字幕里满是嗯、呃、啊，想先自动清一遍再人工细校 |
| 做访谈、播客字幕的人 | 整条字幕只有一个“啊”或“嗯嗯”，想直接去掉 |
| 做视频翻译的人 | 翻译前清掉语气词和重复，译文更短更干净 |
| 做英文字幕的人 | 英文里的 um、uh、er 想批量去掉，句首字母自动大写 |

和同类技能的分工：subtitle-repair 修字幕格式和时间问题；subtitle-reflow 重新断句；subtitle-glossary-check 查术语译法；transcript-proofread 校对转写稿。**字幕口头禅清理只做一件事：去掉语气词和连续重复的口头语，其余一字不动。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕 | `clean.srt`（清理后的字幕，保留原起止时间） |
| 命令：`scan` 只看、`clean` 写出、`verify` 核对、`demo` 示例、`transcribe` 识别 | `changes.csv`（第几条、做了什么、改前、改后） |
| 没有字幕时可用 `transcribe` 先识别 | `flags.csv`（一条里重复出现的“那个、就是、然后”等，只标记）和 `report.md` |

规则只有四条：去掉句首的嗯、呃、额、啊、哦、唔；去掉逗号后面的这些语气词；把连续重复的“然后然后、就是就是、那个那个”合并成一个；去掉英文 um、uh、er。清理后整条为空的字幕会被删除，其他字幕的起止时间保持原样，不补齐空隙。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_filler.py selftest
python3 scripts/subtitle_filler.py demo -o filler_demo
python3 scripts/subtitle_filler.py scan filler_demo/raw.srt -o filler_scan
python3 scripts/subtitle_filler.py clean filler_demo/raw.srt -o filler_out
python3 scripts/subtitle_filler.py verify filler_demo/raw.srt -o filler_out
cat filler_out/clean.srt
```

示例字幕是虚构的，只用来试跑。正式使用把 `filler_demo/raw.srt` 换成你自己的字幕：

```bash
python3 scripts/subtitle_filler.py clean 我的字幕.srt -o filler_out
```

没有字幕、只有视频或录音时，先识别（需要 Key）：

```bash
python3 scripts/subtitle_filler.py transcribe 我的视频.mp4 -o filler_in
python3 scripts/subtitle_filler.py clean filler_in/recognized.srt -o filler_out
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

![字幕口头禅清理工作流](assets/workflow.png)

1. **取得字幕**：已有 SRT 或 WebVTT 就直接用；没有就 `transcribe` 识别出 `recognized.srt`。
2. **scan 先看**：只列出会改动的条目，不写字幕，确认规则没有误伤。
3. **clean 写出**：得到 `clean.srt`、`changes.csv`、`flags.csv`。
4. **看 flags.csv**：“那个、这个、就是、然后”在一条里出现两次以上只会被标记，请自己决定要不要改，因为它们可能是真内容。
5. **verify 核对**：确认 `clean.srt` 与重新清理一致、时间轴递增且没有重叠。
6. **再进入下一步**：清理后的字幕再去做翻译、断句或烧录。

## 场景示例

**场景一：口播课程字幕。** 示例字幕 7 条，清理后剩 5 条：第 1 条只有“嗯，”和第 4 条只有“啊”被整条删除；“呃，大家好”变成“大家好”；“然后然后，打开设置，就是就是找到导出按钮”变成“然后，打开设置，就是找到导出按钮”；第 5 条“那个，点一下那个”因为“那个”出现两次只被标记，不被删除。

**场景二：英文教程字幕。** 示例里的“Um, then you choose the format, uh, and save it.”清理后是“Then you choose the format, and save it.”，句首字母自动大写，时间轴不变。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这份字幕里的嗯啊去掉” | 运行 `clean`，把 `changes.csv` 的改动摘要告诉你 |
| “先看看会删掉什么，别动文件” | 只运行 `scan`，列出会改的条目 |
| “那个、就是也帮我去掉” | 说明这些词可能是真内容，脚本只标记；按 `flags.csv` 逐条改，或让你确认后再手动改 |
| “这个视频没有字幕” | 先 `transcribe` 识别，再 `clean` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_filler.py selftest
已写出示例：/tmp/tmpogf6gmge/raw.srt（虚构的机器识别字幕，含语气词和重复）
原字幕 7 条，清理后会剩 5 条，会改动 6 条，另有 1 处只标记
  第 1 条 整条删除：嗯， → （删除）
  第 2 条 去掉句首语气词：呃，大家好，今天我们来讲一下导出字幕。 → 大家好，今天我们来讲一下导出字幕。
  第 3 条 合并重复口头语：然后然后，打开设置，就是就是找到导出按钮。 → 然后，打开设置，就是找到导出按钮。
  第 4 条 整条删除：啊 → （删除）
  第 6 条 去掉英文 um/uh：Um, then you choose the format, uh, and save it. → Then you choose the format, and save it.
  第 7 条 去掉句首语气词：嗯嗯，好，今天就到这里。 → 好，今天就到这里。
明细见 /tmp/tmpogf6gmge/o/changes.csv 和 /tmp/tmpogf6gmge/o/flags.csv
已写出 /tmp/tmpogf6gmge/o/clean.srt（5 条）；原文件未改动
核对通过：clean.srt 共 5 条，与重新清理一致，时间轴保持原样；原字幕 7 条未被改动
selftest ok

$ python3 scripts/subtitle_filler.py transcribe 我的视频.mp4 -o filler_in --dry-run
wrote filler_in/recognized.srt（7 条，示例字幕）  [dry-run：未调用接口]

$ python3 scripts/subtitle_filler.py demo -o filler_demo
已写出示例：filler_demo/raw.srt（虚构的机器识别字幕，含语气词和重复）

$ python3 scripts/subtitle_filler.py scan filler_demo/raw.srt -o filler_scan
原字幕 7 条，清理后会剩 5 条，会改动 6 条，另有 1 处只标记
  第 1 条 整条删除：嗯， → （删除）
  第 2 条 去掉句首语气词：呃，大家好，今天我们来讲一下导出字幕。 → 大家好，今天我们来讲一下导出字幕。
  第 3 条 合并重复口头语：然后然后，打开设置，就是就是找到导出按钮。 → 然后，打开设置，就是找到导出按钮。
  第 4 条 整条删除：啊 → （删除）
  第 6 条 去掉英文 um/uh：Um, then you choose the format, uh, and save it. → Then you choose the format, and save it.
  第 7 条 去掉句首语气词：嗯嗯，好，今天就到这里。 → 好，今天就到这里。
明细见 filler_scan/changes.csv 和 filler_scan/flags.csv

$ python3 scripts/subtitle_filler.py clean filler_demo/raw.srt -o filler_out
原字幕 7 条，清理后会剩 5 条，会改动 6 条，另有 1 处只标记
  第 1 条 整条删除：嗯， → （删除）
  第 2 条 去掉句首语气词：呃，大家好，今天我们来讲一下导出字幕。 → 大家好，今天我们来讲一下导出字幕。
  第 3 条 合并重复口头语：然后然后，打开设置，就是就是找到导出按钮。 → 然后，打开设置，就是找到导出按钮。
  第 4 条 整条删除：啊 → （删除）
  第 6 条 去掉英文 um/uh：Um, then you choose the format, uh, and save it. → Then you choose the format, and save it.
  第 7 条 去掉句首语气词：嗯嗯，好，今天就到这里。 → 好，今天就到这里。
明细见 filler_out/changes.csv 和 filler_out/flags.csv
已写出 filler_out/clean.srt（5 条）；原文件未改动

$ python3 scripts/subtitle_filler.py verify filler_demo/raw.srt -o filler_out
核对通过：clean.srt 共 5 条，与重新清理一致，时间轴保持原样；原字幕 7 条未被改动

$ cat filler_out/clean.srt
1
00:00:01,300 --> 00:00:04,000
大家好，今天我们来讲一下导出字幕。

2
00:00:04,100 --> 00:00:07,000
然后，打开设置，就是找到导出按钮。

3
00:00:09,100 --> 00:00:12,000
那个，点一下那个，导出就好了。

4
00:00:12,100 --> 00:00:15,000
Then you choose the format, and save it.

5
00:00:15,100 --> 00:00:17,500
好，今天就到这里。

$ cat filler_out/changes.csv
cue,action,before,after
1,整条删除,嗯，,
2,去掉句首语气词,呃，大家好，今天我们来讲一下导出字幕。,大家好，今天我们来讲一下导出字幕。
3,合并重复口头语,然后然后，打开设置，就是就是找到导出按钮。,然后，打开设置，就是找到导出按钮。
4,整条删除,啊,
6,去掉英文 um/uh,"Um, then you choose the format, uh, and save it.","Then you choose the format, and save it."
7,去掉句首语气词,嗯嗯，好，今天就到这里。,好，今天就到这里。

$ cat filler_out/flags.csv
cue,word,note
5,那个,同一条里出现 2 次，可能是口头禅，也可能是真内容，请自己看

$ cat filler_out/report.md
# 字幕口头禅清理报告

原字幕 7 条，清理后 5 条；改动 6 条（其中整条删除 2 条），另有 1 处只标记不修改。

- 第 1 条 整条删除：嗯， → （删除）
- 第 2 条 去掉句首语气词：呃，大家好，今天我们来讲一下导出字幕。 → 大家好，今天我们来讲一下导出字幕。
- 第 3 条 合并重复口头语：然后然后，打开设置，就是就是找到导出按钮。 → 然后，打开设置，就是找到导出按钮。
- 第 4 条 整条删除：啊 → （删除）
- 第 6 条 去掉英文 um/uh：Um, then you choose the format, uh, and save it. → Then you choose the format, and save it.
- 第 7 条 去掉句首语气词：嗯嗯，好，今天就到这里。 → 好，今天就到这里。
- 第 5 条 标记“那个”：同一条里出现 2 次，可能是口头禅，也可能是真内容，请自己看

这是按固定规则做的清理，不是改写：只去掉语气词和连续重复，不会改动其他用词；“那个、就是、然后”这类词可能是真内容，所以只标记。整条删除后时间轴不补齐，相邻字幕保持原来的起止时间。原字幕文件没有被修改，请对着 changes.csv 自己确认。
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 手工逐条删 | 编辑器查找替换 | 本技能 |
|---|---|---|---|
| 整条只剩语气词的字幕 | 一条条找 | 删完留下空条 | 整条删除并重新编号 |
| 连续重复口头语 | 靠眼睛 | 要写正则 | 内置规则合并 |
| 可能是真内容的词 | 容易误删 | 容易误删 | 只标记，不删除 |
| 改了什么 | 不留记录 | 不留记录 | `changes.csv` 逐条改前改后 |
| 能核对吗 | 不能 | 不能 | `verify` 重新清理比对 |

## 常见问题（FAQ）

**字幕口头禅清理是什么？**
把机器识别字幕里的语气词和连续重复的口头语按固定规则去掉，整条只剩语气词的字幕删除，时间轴原样保留，原文件不改。

**怎么批量去掉字幕里的嗯和啊？**
运行 `clean`，句首和逗号后面的嗯、呃、额、啊、哦、唔会被去掉；不想直接写文件时先用 `scan` 看会改什么。

**为什么“那个”“就是”没有被删掉？**
它们既可能是口头禅，也可能是真内容，比如“那个按钮”。脚本只在一条里出现两次以上时标记到 `flags.csv`，请自己判断。

**英文字幕里的 um 和 uh 能去掉吗？**
可以，um、uh、er、erm 会被去掉，如果句首被去掉，下一个单词的首字母会自动大写。

**清理后字幕时间会变吗？**
不会，每条保留原来的起止时间；整条删除的字幕不会补齐空隙，所以相邻两条之间可能多出一小段空白。

**会改我的原字幕吗？**
不会，脚本只读原字幕，只写 `clean.srt`、`changes.csv`、`flags.csv` 和 `report.md`。

**没有字幕怎么办？**
先用 `transcribe` 把视频或录音识别成 `recognized.srt`，需要 Key；也可以用任何你已有的识别工具导出 SRT。

**这个技能要 Key 吗？**
`demo`、`scan`、`clean`、`verify` 不需要 Key、不联网；只有 `transcribe` 识别音视频才需要。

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

- 这是按固定规则做的清理，不是语义改写：不会判断一个“啊”是不是真有意义，如“啊，这样啊”里的感叹，句首的“啊”也会被去掉，请看 `changes.csv`。
- 只处理中文语气词（嗯呃额啊哦唔）和英文 um、uh、er、erm；其他语言和方言口头语不处理。
- 字幕必须是 UTF-8 编码的 SRT 或 WebVTT；多行字幕会被合并成一行输出。
- 整条删除后不补齐时间空隙，也不重新断句，需要的话再用字幕断句技能处理。
- 示例字幕是虚构的；文中第三方文章来自公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-repair：修复字幕格式和时间问题
- subtitle-reflow：重新断句
- subtitle-glossary-check：检查术语译法是否统一
- transcript-proofread：校对转写稿
- subtitle-lead-tune：调整字幕提前量

**关键词**：字幕口头禅清理、字幕去掉嗯啊、去除字幕语气词、语音识别字幕清理、机器字幕整理、subtitle filler word remover
