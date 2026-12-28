---
name: "subtitle-noise-clean"
description: "字幕杂音条目清理、字幕里（音乐）[掌声]（笑声）怎么批量删除的文字技能：给做口播、课程、访谈和视频翻译字幕、想发布前清掉机器识别杂音的人用，解决“识别结果里整条只有[音乐]或哈哈哈”“台词前面挂着【笑声】”“字幕混进以下是为您生成的字幕”的问题；`scan` 列出会删除和修改的条目，`clean` 写出清理后的 `clean.srt`、`changes.csv`（改前改后和原因）、`flags.csv`（像 AI 提示语的句子，只标记不删除）和 `report.md`；`verify` 重新清理并核对 `clean.srt`，同时确认保留下来的每条起止时间没有被改动；没有字幕时 `transcribe` 用官方客户端把音视频识别成 `recognized.srt`（可 `--dry-run` 离线看流程）。有台词的条目文字不改，原字幕文件不会被修改，本地只用 Python 3.9+ 标准库，无需显卡，清理过程不联网。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Remove sound tag cues from subtitles."
version: "1.0.0"
display_name: "字幕杂音条目清理｜删掉音乐掌声笑声标记条"
display_name_en: "Subtitle Sound Tag Cleaner"
description_zh: "字幕杂音条目清理：把字幕里整条只有音乐、掌声、笑声、咳嗽的方括号标记和纯语气词条目删掉，台词开头结尾夹带的音效标记也去掉，像AI提示语的句子只标记，保留条时间轴不变，可离线试跑。"
description_en: "Subtitle sound tag cleaner for SRT: delete cues that hold only [music], (applause), laughter or coughing, strip such tags from the start or end of spoken lines, only flag lines that look like AI chat residue, and keep the timestamps of every kept cue. The input file is never modified; works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕杂音条目清理", "字幕删除音乐掌声标记", "字幕去掉笑声咳嗽", "AI字幕杂音条目", "字幕方括号音效删除", "字幕混入AI提示语", "subtitle sound tag removal", "SRT remove [music] cues", "remove applause laughter from subtitles"]
---

# 字幕杂音条目清理

![字幕杂音条目清理：删掉音乐掌声笑声标记条](assets/cover.png)

字幕杂音条目清理是整理机器识别字幕的文字技能：给做口播、课程、访谈和视频翻译、发布前想清掉杂音的人用，解决识别结果里整条只有音乐、掌声、笑声、咳嗽标记，或台词前后夹着【笑声】（咳嗽），以及字幕里混进“以下是为您生成的”这类AI提示语的麻烦，输出 clean.srt、changes.csv 改动明细和 flags.csv 标记表，保留条的起止时间原样不动，原字幕文件一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。清理杂音条目本身不需要 Key。

## 一句话定义

字幕杂音条目清理 = 一份 SRT 或 WebVTT 字幕 + `subtitle_noise.py clean` → 删掉整条只有音效标记、音符、纯笑声咳嗽的条目，去掉台词前后夹着的音效标记，得到 `clean.srt`、改动明细 `changes.csv`、只标记的 `flags.csv` 和汇总 `report.md`。脚本只读原字幕，不修改，不联网，有台词的文字不改。

## 为什么发布前要清掉字幕里的杂音条目

机器识别的字幕常把环境声也写成一条：`[音乐]`、`（掌声）`、`【笑声】`，或者一串“哈哈哈哈”。2026 年 12 月 28 日的几篇公开文章都提到这个返工点：一篇多语字幕实测写到，机器识别可能把环境音、咳嗽、笑声误写成台词，发布前要把这类杂音条目删掉；一篇 AI 剪片字幕核对文章提醒，AI 工作流的中间产物（比如“以下是为您生成的字幕初稿”）可能混进最终字幕，发布前要通读确认没有非内容文本残留。这些说法来自第三方文章，不是本技能的实测。

脚本先把这些条目找出来，删除确定的，拿不准的只标记，你再通读一遍就行。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做口播和课程字幕的人 | 识别结果里有整条只有 [音乐] 的条目，想批量删掉 |
| 做访谈和短视频字幕的人 | 烧录前去掉（笑声）（掌声）和纯笑声条目 |
| 做视频翻译的人 | 翻译前先把杂音条目删掉，避免翻译出“[音乐]”的译文 |
| 接手别人字幕的人 | 字幕里夹着 AI 提示语或音效标记，先统计有几处 |

和同类技能的分工：subtitle-filler-clean 清理台词里的嗯呃啊和重复口头语；subtitle-punct-style 统一标点写法；subtitle-repair 修字幕格式和时间；subtitle-reflow 重新断句。**字幕杂音条目清理只做一件事：删掉整条是音效标记或纯笑声的条目，并把夹带的标记去掉，台词文字不动。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕 | `clean.srt`（清理后的字幕，保留条的起止时间不变，重新编号） |
| 命令：`scan` 只看、`clean` 写出、`verify` 核对、`demo` 示例、`transcribe` 识别 | `changes.csv`（第几条、删除或去掉标记、改前、改后、原因） |
| 没有字幕时可用 `transcribe` 先识别 | `flags.csv`（像 AI 提示语的句子，只标记）和 `report.md` |

规则：整条只有一个音效标记（方括号、全角方括号、圆括号或【】里写着音乐、掌声、笑声、咳嗽、鼓掌、欢呼、music、applause、laughs 等词）的条目删除；整条只有音符 ♪ 或只有“哈哈哈”“咳咳”这类字的条目删除；台词开头或结尾的音效标记去掉，台词保留。括号里写别的内容（比如“（重点）”“（他说）”）不会被动。删除后前后条之间会留出时间空隙，保留条的时间不动。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_noise.py selftest
python3 scripts/subtitle_noise.py demo -o nz_demo
python3 scripts/subtitle_noise.py scan nz_demo/raw.srt -o nz_scan
python3 scripts/subtitle_noise.py clean nz_demo/raw.srt -o nz_out
python3 scripts/subtitle_noise.py verify nz_demo/raw.srt -o nz_out
cat nz_out/clean.srt
```

示例字幕是虚构的，只用来试跑。正式使用把 `nz_demo/raw.srt` 换成你自己的字幕：

```bash
python3 scripts/subtitle_noise.py clean 我的字幕.srt -o nz_out
```

没有字幕、只有视频或录音时，先识别（需要 Key）：

```bash
python3 scripts/subtitle_noise.py transcribe 我的视频.mp4 -o nz_in
python3 scripts/subtitle_noise.py clean nz_in/recognized.srt -o nz_out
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

![字幕杂音条目清理工作流](assets/workflow.png)

1. **取得字幕**：已有 SRT 或 WebVTT 就直接用；没有就 `transcribe` 识别出 `recognized.srt`。
2. **scan 先看**：看会删除哪些条、去掉哪些标记，不写字幕。
3. **clean 写出**：得到 `clean.srt`、`changes.csv`、`flags.csv`。
4. **看 flags.csv**：像 AI 提示语的句子只被标记，请自己决定删不删。
5. **verify 核对**：确认 `clean.srt` 与重新清理一致、保留条的起止时间没变。
6. **播放抽查**：把 `clean.srt` 配上视频看几处删除的位置，确认没有误删台词。

## 场景示例

**场景一：访谈字幕删掉音效条。** 示例字幕 9 条：第 1 条 `[音乐]`、第 3 条 `（掌声）`、第 5 条“哈哈哈哈”、第 7 条 `♪ ♪` 整条删除；“【笑声】先看第一步，打开文件”去掉开头标记，只留台词；“记得检查结尾 (咳嗽)”去掉结尾标记。9 条变成 5 条。

**场景二：字幕混进 AI 提示语。** 第 8 条“以下是为您生成的字幕初稿：”不是音效，脚本不替你删，只写进 `flags.csv`；你看过确认是残留后，自己删掉那一条，再对时间轴抽查。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把字幕里的音乐掌声笑声标记删掉” | 运行 `clean`，把 `changes.csv` 的改动摘要告诉你 |
| “先看看会删哪些，别动文件” | 只运行 `scan`，读 `changes.csv` 报告删除条数 |
| “字幕里有句像 AI 回复的话” | 说明脚本只标记；按 `flags.csv` 逐条确认后再手动删 |
| “这个视频没有字幕” | 先 `transcribe` 识别，再 `clean` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_noise.py selftest
已写出示例：/tmp/tmp6rij1hs_/raw.srt（虚构字幕，夹着音效标记）
字幕 9 条，会删除或修改 6 条，保留 5 条，另有 1 处只标记
  第 1 条 删除整条：[音乐] → （无）
  第 3 条 删除整条：（掌声） → （无）
  第 4 条 去掉标记：【笑声】先看第一步，打开文件 → 先看第一步，打开文件
  第 5 条 删除整条：哈哈哈哈 → （无）
  第 6 条 去掉标记：然后导出字幕，记得检查结尾 (咳嗽) → 然后导出字幕，记得检查结尾
  第 7 条 删除整条：♪ ♪ → （无）
明细见 /tmp/tmp6rij1hs_/o/changes.csv、flags.csv
已写出 /tmp/tmp6rij1hs_/o/clean.srt（5 条）；原文件未改动
核对通过：clean.srt 共 5 条（原 9 条），与重新清理一致，保留的每条起止时间与原字幕相同
selftest ok

$ python3 scripts/subtitle_noise.py transcribe 我的视频.mp4 -o nz_in --dry-run
wrote nz_in/recognized.srt（9 条，示例字幕）  [dry-run：未调用接口]

$ python3 scripts/subtitle_noise.py demo -o nz_demo
已写出示例：nz_demo/raw.srt（虚构字幕，夹着音效标记）

$ python3 scripts/subtitle_noise.py scan nz_demo/raw.srt -o nz_scan
字幕 9 条，会删除或修改 6 条，保留 5 条，另有 1 处只标记
  第 1 条 删除整条：[音乐] → （无）
  第 3 条 删除整条：（掌声） → （无）
  第 4 条 去掉标记：【笑声】先看第一步，打开文件 → 先看第一步，打开文件
  第 5 条 删除整条：哈哈哈哈 → （无）
  第 6 条 去掉标记：然后导出字幕，记得检查结尾 (咳嗽) → 然后导出字幕，记得检查结尾
  第 7 条 删除整条：♪ ♪ → （无）
明细见 nz_scan/changes.csv、flags.csv

$ python3 scripts/subtitle_noise.py clean nz_demo/raw.srt -o nz_out
字幕 9 条，会删除或修改 6 条，保留 5 条，另有 1 处只标记
  第 1 条 删除整条：[音乐] → （无）
  第 3 条 删除整条：（掌声） → （无）
  第 4 条 去掉标记：【笑声】先看第一步，打开文件 → 先看第一步，打开文件
  第 5 条 删除整条：哈哈哈哈 → （无）
  第 6 条 去掉标记：然后导出字幕，记得检查结尾 (咳嗽) → 然后导出字幕，记得检查结尾
  第 7 条 删除整条：♪ ♪ → （无）
明细见 nz_out/changes.csv、flags.csv
已写出 nz_out/clean.srt（5 条）；原文件未改动

$ python3 scripts/subtitle_noise.py verify nz_demo/raw.srt -o nz_out
核对通过：clean.srt 共 5 条（原 9 条），与重新清理一致，保留的每条起止时间与原字幕相同

$ cat nz_out/clean.srt
1
00:00:02,600 --> 00:00:06,000
大家好，今天讲一下字幕里的杂音条目。

2
00:00:08,100 --> 00:00:12,000
先看第一步，打开文件

3
00:00:14,100 --> 00:00:18,000
然后导出字幕，记得检查结尾

4
00:00:20,100 --> 00:00:24,000
以下是为您生成的字幕初稿：

5
00:00:24,100 --> 00:00:28,000
最后保存，谢谢大家

$ cat nz_out/changes.csv
cue,action,before,after,reason
1,删除整条,[音乐],',整条只有音效标记
3,删除整条,（掌声）,',整条只有音效标记
4,去掉标记,【笑声】先看第一步，打开文件,先看第一步，打开文件,去掉开头或结尾的音效标记 【笑声】
5,删除整条,哈哈哈哈,',整条只有笑声咳嗽语气
6,去掉标记,然后导出字幕，记得检查结尾 (咳嗽),然后导出字幕，记得检查结尾,去掉开头或结尾的音效标记 (咳嗽)
7,删除整条,♪ ♪,',整条只有音符

$ cat nz_out/flags.csv
cue,text,note
8,以下是为您生成的字幕初稿：,像 AI 助手的交互提示语，只标记，不替你删除，请自己决定

$ cat nz_out/report.md
# 字幕杂音条目清理报告

字幕 9 条；整条删除 4 条，去掉开头结尾音效标记 2 条，保留 5 条；另有 1 处只标记。

- 第 1 条 删除整条：[音乐] → （无）（整条只有音效标记）
- 第 3 条 删除整条：（掌声） → （无）（整条只有音效标记）
- 第 4 条 去掉标记：【笑声】先看第一步，打开文件 → 先看第一步，打开文件（去掉开头或结尾的音效标记 【笑声】）
- 第 5 条 删除整条：哈哈哈哈 → （无）（整条只有笑声咳嗽语气）
- 第 6 条 去掉标记：然后导出字幕，记得检查结尾 (咳嗽) → 然后导出字幕，记得检查结尾（去掉开头或结尾的音效标记 (咳嗽)）
- 第 7 条 删除整条：♪ ♪ → （无）（整条只有音符）
- 第 8 条 标记“以下是为您生成的字幕初稿：”：像 AI 助手的交互提示语，只标记，不替你删除，请自己决定

只处理整条是音效标记、音符、纯笑声咳嗽的条目，以及夹在有台词条目开头结尾的音效标记；有台词的条目文字不改。保留下来的每条起止时间原样不动，删除后前后会留出空隙。原字幕没有被修改。
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 手工逐条删 | 编辑器查找替换 | 本技能 |
|---|---|---|---|
| 整条只有 [音乐] 的条目 | 靠眼睛 | 只能清空文字，留下空条 | 整条删除并重新编号 |
| 台词里夹的【笑声】 | 容易漏 | 要写正则，会误伤正文括号 | 只处理开头结尾、且括号里是音效词 |
| 像 AI 提示语的句子 | 通读才发现 | 无法判断 | 只标记不删除 |
| 改了什么 | 不留记录 | 不留记录 | `changes.csv` 逐条改前改后和原因 |
| 能核对吗 | 不能 | 不能 | `verify` 重新清理并比对时间 |

## 常见问题（FAQ）

**字幕杂音条目清理是什么？**
把机器识别字幕里整条只有音乐、掌声、笑声、咳嗽标记的条目删掉，台词前后夹带的标记去掉，有台词的文字不改，原文件不改。

**字幕里的 [音乐] 怎么批量删除？**
运行 `clean`，整条只有 `[音乐]` 这类音效标记的条目会被删除，结果写进 `clean.srt`；想先看会删哪些，用 `scan`。

**字幕里的（笑声）（掌声）怎么去掉？**
整条只有标记的删除；夹在台词开头或结尾的标记去掉，台词保留。括号里不是音效词的内容不会被动。

**哈哈哈哈这种条目会被删吗？**
会，整条只由哈、呵、嘿、咳、嗯、啊这类字组成且不少于两个字的条目会删除；夹在台词里的笑声不动。

**字幕里混进“以下是为您生成的字幕”怎么办？**
脚本把像 AI 助手提示语的句子写进 `flags.csv`，只标记不删除，由你确认后手动处理。

**删除条目后时间轴会变吗？**
保留条的起止时间原样不变，前后会留出空隙；`verify` 会逐条核对。

**会改我的原字幕吗？**
不会，脚本只读原字幕，只写 `clean.srt`、`changes.csv`、`flags.csv` 和 `report.md`。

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

- 这是按固定规则找杂音条目，不是校对文字：不会判断字对不对，也不会合并删除后留下的短空隙。
- 音效词表是内置的一小组中英文词；写法不同的标记（比如“（现场嘈杂）”）不会被识别，会原样保留。
- 歌词、诗句字幕里的 ♪ 条目也会被当成音符删除，不想删请先用 `scan` 看。
- 字幕必须是 UTF-8 编码的 SRT 或 WebVTT；多行字幕会被合并成一行输出。
- 示例字幕是虚构的；文中第三方文章来自公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-filler-clean：清理字幕里的嗯呃啊和重复口头语
- subtitle-punct-style：统一字幕标点写法
- subtitle-number-style：统一字幕里数字的写法
- subtitle-repair：修复字幕格式和时间问题
- subtitle-reflow：重新断句并调整字幕长度

**关键词**：字幕杂音条目清理、字幕删除音乐掌声标记、字幕去掉笑声咳嗽、AI字幕杂音条目、字幕混入AI提示语、subtitle sound tag removal
