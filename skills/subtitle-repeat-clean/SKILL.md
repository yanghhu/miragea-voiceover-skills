---
name: "subtitle-repeat-clean"
description: "字幕重复条目清理、AI字幕同一句重复出现怎么删、识别字幕循环重复处理的文字技能：给做口播、课程、会议和采访视频字幕的人用，解决“语音识别把同一句话连刷三条”“一条里‘好的好的好的’重复十几遍”“逐条手删又怕误删真重复”的问题；`scan` 列出相邻且文字相同（忽略标点空格）、间隔不超过 1 秒的重复条，`clean` 把它们合并成一条并写出 `clean.srt`，起点取第一条、终点取最后一条；条内同一短语连续重复和相隔较远的相同句只写进 `flags.csv`，不替你删除；`verify` 核对结果与重新计算一致且每个起止时间都取自原字幕。规则只认完全相同的文字，近似重复不合并，最终以听原声为准；本地只用 Python 3.9+ 标准库，无需显卡，不联网。Remove repeated subtitle cues."
version: "1.0.0"
display_name: "字幕重复条目清理｜识别字幕同一句刷屏好几遍一键合并"
display_name_en: "Subtitle Repeat Clean"
description_zh: "字幕重复条目清理：把识别字幕里连续出现的相同句子合并成一条，条内同一短语连续重复的疑似识别循环单独标记，相隔较远的相同句只提示，起止时间取自原字幕，不改原文件，可离线试跑无需Key。"
description_en: "Subtitle repeat clean: merge consecutive identical cues in speech-recognition subtitles into one, flag in-cue phrase loops and far-apart identical lines for a human re-listen, and keep every start and end time from the original file. The input subtitle file is never modified. Runs offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕重复条目清理", "AI字幕同一句重复出现怎么删", "识别字幕循环重复", "字幕重复句合并", "Whisper字幕重复", "字幕去重", "语音识别字幕校对", "subtitle repeat clean", "remove duplicate subtitle lines", "Whisper repeated subtitle loop"]
---

# 字幕重复条目清理

![字幕重复条目清理：识别字幕同一句刷屏好几遍一键合并](assets/cover.png)

字幕重复条目清理是给做口播、课程、会议和采访视频字幕的人用的文字技能：解决语音识别把同一句话连续刷出好几条、一条里同一个短语重复十几遍的麻烦，把相邻的相同字幕合并成一条，把疑似识别循环单独标记出来，每个起止时间都取自原字幕，原文件一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。清理字幕本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

字幕重复条目清理 = 一份 SRT 或 WebVTT + `subtitle_repeat.py clean` → `clean.srt`（相邻相同条已合并）、`changes.csv`（合并了哪几条）、`flags.csv`（只标记不删除的疑似循环）和汇总 `report.md`。脚本不联网，不改原字幕，最终以人耳复听为准。

## 为什么要单独清理字幕里的重复条目

语音识别在静音、背景音乐或口音重的地方，偶尔会把同一句话连续吐出好几条，或在一条里把“好的”“谢谢”重复十几遍。这类错误不会被错别字检查发现，观众却一眼就看到字幕在刷屏。2026 年 12 月 30 日有文章介绍 VideoCaptioner 的“语音识别、字幕优化、翻译与配音合成”全流程，同日另有文章介绍本地字幕翻译和 AI 配音工具；字幕批量生成之后的逐条校对，是这类流程里绕不开的一步。以上是第三方文章的说法，不是本技能的实测。

手工逐条删既慢又容易误删：真有人连说两遍“对对对”，却被当成重复删掉。所以本技能只合并文字完全相同且间隔很短的相邻条，其余情况只标记。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做口播和教程视频的人 | 识别字幕里同一句连刷三条，合并后再继续校对 |
| 做会议和采访字幕的人 | 一条里“嗯嗯嗯嗯”或“好的好的好的”循环，先标出来再听原声 |
| 做课程字幕交付的人 | 交付前清掉重复条，附上 `changes.csv` 作为处理记录 |
| 批量处理长音频字幕的人 | 一次扫描整份字幕，先看 `report.md` 知道有几处 |

和同类技能的分工：subtitle-filler-clean 清的是一条台词内部的口头语；subtitle-noise-clean 删的是整条只有音效标记的条目；subtitle-repair 修格式和时间轴错误；subtitle-reflow 重新断句。**字幕重复条目清理只处理“相邻相同条”的合并和“重复循环”的标记。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕文件 | `clean.srt`：相邻相同条合并后的字幕，剩余条目的时间不变 |
| 可选：`--gap` 秒数（默认 1.0） | `changes.csv`：从第几条起、合并了几条、处理原因 |
| 命令：`scan` 只扫、`clean` 合并、`verify` 核对、`demo` 示例、`transcribe` 识别 | `flags.csv`：条内短语循环、相隔较远的相同句；`report.md`：汇总 |

处理规则：两条相邻字幕去掉标点和空格后文字完全相同，且后一条起点与前一条终点相隔不超过 `--gap` 秒，就合并成一条，起点取第一条，终点取最后一条；连续三条以上的合并会在备注里提醒这像识别循环。一条里同一个 1 到 6 个字的短语连续出现 4 次以上，只标记。相隔较远的相同句子（6 个字以上）只提示，可能是真重复。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_repeat.py selftest
python3 scripts/subtitle_repeat.py demo -o rp_demo
python3 scripts/subtitle_repeat.py scan rp_demo/raw.srt -o rp_out
python3 scripts/subtitle_repeat.py clean rp_demo/raw.srt -o rp_out
python3 scripts/subtitle_repeat.py verify rp_demo/raw.srt -o rp_out
cat rp_out/flags.csv
```

示例字幕是虚构的：同一句“先打开设置页面”连刷三条，一条里“好的”重复五遍，还有一句相隔很远的相同句。正式使用把示例换成你自己的文件：

```bash
python3 scripts/subtitle_repeat.py clean 我的字幕.srt -o rp_out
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

字幕如果是用官方客户端从音频识别出来的，识别完成后再清理：

```bash
python3 scripts/miragea_audio.py recognize --file 我的录音.wav --subtitle-format srt --wait --output 识别结果.srt
python3 scripts/subtitle_repeat.py clean 识别结果.srt -o rp_out
```

## 分步工作流

![字幕重复条目清理工作流](assets/workflow.png)

1. **准备**：拿到字幕 SRT 或 WebVTT，确认是 UTF-8。
2. **scan 扫描**：看 `report.md`，知道有几处会合并、几处只标记。
3. **clean 合并**：写出 `clean.srt`，看 `changes.csv` 确认合并的是你想合并的。
4. **复听标记**：按 `flags.csv` 的条号听原声，决定条内循环要不要改、远处的相同句是不是真重复。
5. **调整 `--gap`**：想更保守就调小（如 `--gap 0.3`），想合并间隔更大的重复就调大，再重新运行。
6. **verify 核对**：确认 `clean.srt` 与重新计算一致，每个起止时间都取自原字幕，再随交付留档。

## 场景示例

**场景一：识别循环刷屏。** 示例字幕 9 条，“先打开设置页面”在第 2 到 4 条连续出现，`clean` 合并成 1 条（起点 2.6 秒、终点 8.5 秒），备注提醒“连续三条以上像识别循环，请听原声确认这句到底说了几遍”，清理后剩 7 条。

**场景二：条内循环和远处重复。** 第 6 条“好的好的好的好的好的”整条是同一个短语重复 5 次，只写进 `flags.csv`；第 8 条“导出之前记得检查字幕”与第 7 条相同但相隔十多秒，也只标记，因为讲师可能真的重复强调。你听原声后自己在字幕编辑器里决定。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份字幕同一句话出现好几遍，帮我清一下” | 运行 `clean`，汇报合并了几处、剩多少条，并列出只标记的条号 |
| “有没有识别循环的地方” | 运行 `scan`，汇报连续三条以上和条内循环的位置 |
| “合并太激进了，只合并挨得特别近的” | 用更小的 `--gap` 重新运行，再运行 `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_repeat.py selftest
已写出示例：/tmp/tmpy403h10n/raw.srt（虚构字幕，含连续重复条目）
字幕 9 条，合并重复 1 处后剩 7 条，另有 2 处只标记
  第 2 条起 合并重复：先打开设置页面 3 条→1 条
  标记 第 6 条：一条内同一短语连续重复 5 次，疑似识别循环，只标记，请听原声
  标记 第 8 条：与第 7 条文字相同但相隔较远，可能是真重复，不合并
明细见 /tmp/tmpy403h10n/o/changes.csv、flags.csv
已写出 /tmp/tmpy403h10n/o/clean.srt（7 条）；原文件未改动
核对通过：clean.srt 共 7 条（原 9 条），与重新清理一致，每个起点和终点都取自原字幕
selftest ok

$ python3 scripts/subtitle_repeat.py demo -o rp_demo
已写出示例：rp_demo/raw.srt（虚构字幕，含连续重复条目）

$ python3 scripts/subtitle_repeat.py scan rp_demo/raw.srt -o rp_out
字幕 9 条，合并重复 1 处后剩 7 条，另有 2 处只标记
  第 2 条起 合并重复：先打开设置页面 3 条→1 条
  标记 第 6 条：一条内同一短语连续重复 5 次，疑似识别循环，只标记，请听原声
  标记 第 8 条：与第 7 条文字相同但相隔较远，可能是真重复，不合并
明细见 rp_out/changes.csv、flags.csv

$ python3 scripts/subtitle_repeat.py clean rp_demo/raw.srt -o rp_out
字幕 9 条，合并重复 1 处后剩 7 条，另有 2 处只标记
  第 2 条起 合并重复：先打开设置页面 3 条→1 条
  标记 第 6 条：一条内同一短语连续重复 5 次，疑似识别循环，只标记，请听原声
  标记 第 8 条：与第 7 条文字相同但相隔较远，可能是真重复，不合并
明细见 rp_out/changes.csv、flags.csv
已写出 rp_out/clean.srt（7 条）；原文件未改动

$ python3 scripts/subtitle_repeat.py verify rp_demo/raw.srt -o rp_out
核对通过：clean.srt 共 7 条（原 9 条），与重新清理一致，每个起点和终点都取自原字幕

$ cat rp_out/clean.srt
1
00:00:00,000 --> 00:00:02,500
大家好，欢迎来到今天的教程。

2
00:00:02,600 --> 00:00:08,500
先打开设置页面

3
00:00:08,600 --> 00:00:12,000
然后选择导出格式。

4
00:00:12,100 --> 00:00:14,000
好的好的好的好的好的

5
00:00:14,100 --> 00:00:18,000
导出之前记得检查字幕。

6
00:00:30,000 --> 00:00:33,000
导出之前记得检查字幕

7
00:00:33,100 --> 00:00:36,000
最后保存文件，谢谢大家

$ cat rp_out/changes.csv
cue,action,text,result,reason
2,合并重复,先打开设置页面,3 条→1 条,连续 3 条相同合并成一条，起点用第 2 条，终点用第 4 条；连续三条以上像识别循环，请听原声确认这句到底说了几遍

$ cat rp_out/flags.csv
cue,text,note
6,好的好的好的好的好的,一条内同一短语连续重复 5 次，疑似识别循环，只标记，请听原声
8,导出之前记得检查字幕,与第 7 条文字相同但相隔较远，可能是真重复，不合并

$ cat rp_out/report.md
# 字幕重复条目清理报告

字幕 9 条；合并重复后剩 7 条（合并 1 处）；另有 2 处只标记。

- 第 2 条起 合并重复：先打开设置页面（连续 3 条相同合并成一条，起点用第 2 条，终点用第 4 条；连续三条以上像识别循环，请听原声确认这句到底说了几遍）
- 第 6 条 标记“好的好的好的好的好的”：一条内同一短语连续重复 5 次，疑似识别循环，只标记，请听原声
- 第 8 条 标记“导出之前记得检查字幕”：与第 7 条文字相同但相隔较远，可能是真重复，不合并

只合并文字完全相同（忽略标点和空格）且间隔不超过 1.0 秒的相邻条目；合并后的起点和终点都取自原字幕。条内短语循环和相隔较远的相同句子只标记，不替你删除。原字幕没有被修改。
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 编辑器里手工逐条删 | 搜索替换文字 | 本技能 |
|---|---|---|---|
| 找到相邻相同条 | 靠眼睛，长字幕容易漏 | 只能改文字，条还在 | 自动找出并合并成一条 |
| 合并后的时间 | 要自己改时间码 | 不处理 | 起点取第一条、终点取最后一条 |
| 防误删真重复 | 凭记忆 | 不区分 | 只合并间隔很短的完全相同条，其余只标记 |
| 对原字幕的改动 | 直接改 | 直接改 | 不改，结果写到新文件 |

## 常见问题（FAQ）

**AI 字幕同一句话重复出现好几遍怎么删？**
运行 `clean`，相邻且文字完全相同、间隔不超过 1 秒的条会合并成一条；合并记录在 `changes.csv`，原字幕不动。

**识别字幕循环重复是怎么回事？**
语音识别在静音或背景音处有时会把同一句反复输出，常见表现是连续多条相同，或一条里短语重复很多次。本技能把连续相同条合并，条内循环只标记，请听原声确认。

**字幕去重会不会把真的重复也删掉？**
只合并间隔很短的完全相同条。讲师隔了几秒再说一遍的句子只提示不删除；如果仍想保守，用 `--gap 0.3`。

**Whisper 字幕重复怎么处理？**
Whisper 一类识别结果出现的连续相同条同样适用：保存成 SRT 或 WebVTT 后运行 `clean`。条内循环请听原声后手工修改。

**近似但不完全相同的句子会合并吗？**
不会。只认去掉标点和空格后完全相同的文字，近似句保持原样，避免把有差别的句子误合并。

**合并后时间轴会变吗？**
合并出的那一条起点取第一条、终点取最后一条，都是原字幕里已有的时间；其余条目时间不变。`verify` 会核对这一点。

**要 Key 吗？**
清理字幕不需要 Key、不联网；只有用官方客户端把音频识别成字幕时才需要。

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

- 只认去掉标点和空格后文字完全相同的条目，近似重复和换了字的重复不会处理。
- 条内短语循环和相隔较远的相同句只标记，是否保留由你听原声决定。
- 合并后相邻条目之间的时间空隙保持原样，不会自动补齐；原字幕文件没有被修改。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）。
- 示例字幕是虚构的；文中第三方文章来自公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-filler-clean：清理字幕台词里的嗯呃啊和叠词口头语
- subtitle-noise-clean：删掉整条只有音乐、掌声的字幕条目
- subtitle-repair：修复字幕格式和时间轴错误
- subtitle-acceptance-sheet：交付前给字幕做时间码体检和抽查表
- transcript-proofread：识别出的转写稿整篇校对

**关键词**：字幕重复条目清理、AI字幕同一句重复出现怎么删、识别字幕循环重复、字幕重复句合并、Whisper字幕重复、subtitle repeat clean
