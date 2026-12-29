---
name: "subtitle-acceptance-sheet"
description: "字幕验收单、SRT字幕时间码检查、字幕交付前验收怎么做的文字技能：给做视频剪辑、字幕交付、课程录屏和短视频的人用，解决“字幕文件发出去才发现有重叠、空条、一闪而过”“不知道字幕和成片到底对不对得上”“剪辑同事要一张验收表”的问题；`check` 读取 SRT 或 WebVTT，列出空条、结束早于开始、与下一条重叠、显示太短太长、每秒字数偏高、停顿很长、编号不连续，写出 `issues.csv` 和 `report.md`；同时生成 `spot_check.csv`，包含开头、中间、结尾三处抽查点和问题最多的条目，打开视频逐点核对字幕是否同步；`verify` 核对输出与重新检查一致。字数和时长只是可调的提醒线，不是平台规定；本地只用 Python 3.9+ 标准库，无需显卡，不联网，原字幕不会被修改。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Check SRT timecodes before delivery."
version: "1.0.0"
display_name: "字幕验收单｜SRT时间码体检与首中尾抽查表"
display_name_en: "Subtitle Acceptance Sheet"
description_zh: "字幕验收单：交付视频前对 SRT 字幕做时间码体检，找出空条、结束早于开始、重叠、显示太短太长、每秒字数偏高和长停顿，再生成首中尾人工抽查表，原字幕文件不改，可离线试跑，不用Key。"
description_en: "Subtitle acceptance sheet: health-check the timecodes of an SRT file before delivery (empty cues, end before start, overlaps, too short or long, high characters per second, long gaps, numbering gaps) and write a first / middle / last spot-check sheet for a person to compare with the video. Local only, the subtitle file is never modified."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕验收单", "SRT字幕时间码检查", "字幕重叠检查", "字幕交付前检查", "字幕空条检查", "字幕一闪而过", "字幕每秒字数", "subtitle QC checklist", "SRT timecode checker", "check subtitle overlap before delivery"]
---

# 字幕验收单

![字幕验收单：SRT时间码体检与首中尾抽查表](assets/cover.png)

字幕验收单是给做视频剪辑、字幕交付、课程录屏和短视频的人用的文字技能：解决字幕文件发出去才发现重叠、空条、一闪而过、对不上成片的麻烦，对 SRT 或 WebVTT 做时间码体检，列出空条、结束早于开始、重叠、显示太短太长、每秒字数偏高和长停顿，再生成首中尾人工抽查表，原字幕一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。体检和抽查表本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

字幕验收单 = 一份 SRT（或 WebVTT）+ `subtitle_accept.py check` → `issues.csv`（哪一条、什么问题）、`spot_check.csv`（首中尾人工抽查表）和汇总 `report.md`。脚本只读字幕，不修改，不联网。

## 为什么交付前要先验收字幕

字幕出问题，往往不是识别错了几个字，而是时间码出了毛病：两条字幕叠在一起，一条结束时间写到了开始时间前面，某条只闪 0.4 秒，某条挤了三十多个字。2026 年 12 月 26 日一篇 faster-whisper 中文字幕教程提醒，先用一小段样片把识别错误、文件格式问题和剪辑时间线错位分别查清，再决定整条视频要不要重跑；它还提出用开头、中间、结尾三处定位错位，并附了字幕验收表。2026 年 12 月 29 日一篇掘金文章也强调，口播粗剪之后，按粗剪后时间轴对齐的字幕文件才是后续加动效、加字幕的依据。这些是第三方文章的说法，不是本技能的实测。

脚本能替你做的是机器能判断的部分：格式和时间码。字幕和声音对不对得上，要靠人在抽查点上听一下，所以验收单把两件事放在一起：先自动体检，再给你一张只需要看五六个点的抽查表。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做剪辑和字幕交付的人 | 发给客户或平台之前，先出一张验收单 |
| 做课程和录屏教程的人 | 识别出的字幕不逐条看，先让脚本找出可疑条目 |
| 做短视频的人 | 找出一闪而过、字数太多来不及读的字幕 |
| 接手别人字幕文件的人 | 先体检再动手，知道要修多少 |

和同类技能的分工：subtitle-repair 修复格式、编号和时间码语法问题；subtitle-drift-check 判断整体是不是整体偏了几秒；subtitle-lead-tune 让字幕整体提前出现；subtitle-reflow 重新断句。**字幕验收单只做交付前的体检和抽查：报出问题、给出抽查点，不替你改字幕。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕文件 | `issues.csv`：条号、开始时间、问题类型、数值、说明 |
| 命令：`check` 体检、`sheet` 只要抽查表、`verify` 核对、`demo` 示例 | `spot_check.csv`：开头、中间、结尾、问题最多的条目，附“视频是否对得上”和“偏差秒数”两列留白 |
| 可选提醒线：`--max-cps` 每秒字数、`--min-dur` 最短秒、`--max-dur` 最长秒、`--max-gap` 最长停顿秒 | `report.md`：各类问题数量和人工抽查步骤 |

检查规则：文字为空的条目；结束时间不晚于开始时间；下一条在这一条结束前开始；显示短于最短秒数；显示长于最长秒数；字数除以显示秒数高于提醒线；两条之间空着超过最长停顿；下一条开始时间比这一条还早；编号跳号。默认每秒 9 字、0.8 到 7 秒、停顿 4 秒，只是提醒线，不是平台规定，请按你的版式调整。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_accept.py selftest
python3 scripts/subtitle_accept.py demo -o accept_demo
python3 scripts/subtitle_accept.py check accept_demo/sample.srt -o accept_out
python3 scripts/subtitle_accept.py verify accept_demo/sample.srt -o accept_out
cat accept_out/issues.csv
cat accept_out/spot_check.csv
```

示例字幕是虚构的，故意留了问题。正式使用把示例换成你自己的字幕文件：

```bash
python3 scripts/subtitle_accept.py check 我的字幕.srt -o accept_out --max-cps 8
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

字幕如果是用官方客户端从音频识别出来的，识别完成后再验收：

```bash
python3 scripts/miragea_audio.py recognize --file 我的录音.wav --subtitle-format srt --wait --output 识别结果.srt
python3 scripts/subtitle_accept.py check 识别结果.srt -o accept_out
```

## 分步工作流

![字幕验收单工作流](assets/workflow.png)

1. **固定版本**：先确定成片剪辑版本，剪过之后再验收，否则时间都会变。
2. **check 体检**：得到 `issues.csv` 和 `report.md`，看各类问题有几处。
3. **改字幕**：按条号回到字幕里改；格式问题可以交给 subtitle-repair，整体偏移交给 subtitle-drift-check。
4. **重新 check**：直到问题只剩你认可的几条。
5. **人工抽查**：打开 `spot_check.csv`，把视频拖到每行的开始时间听一遍，填“对得上”或偏差秒数。
6. **verify 并交付**：核对输出与最终字幕一致，再把字幕和验收单一起交付。

## 场景示例

**场景一：录屏教程交付。** 示例字幕 7 条，`check` 报出 8 处：第 1 条与第 2 条重叠 200 毫秒；第 3 条只显示 0.4 秒；第 4 条是空条；第 5 条每秒 18.5 字，后面空了 8 秒；第 6 条结束时间早于开始时间；编号从 6 跳到 8。按条号逐条改完再次 `check`，问题清零后才进入抽查。

**场景二：识别字幕交给客户。** 一段访谈识别成 SRT 后，不逐条看，先 `check --max-cps 8` 找出字多的条目，再看 `spot_check.csv` 的开头、中间、结尾三个点：如果开头对得上、结尾差了 3 秒，说明中间被剪过，字幕要整体或分段平移，这时再用 subtitle-drift-check。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “交付前帮我检查一下这份字幕” | 运行 `check`，按问题类型汇报数量和最严重的几条 |
| “有没有字幕重叠或者一闪而过” | 运行 `check`，只汇报重叠和显示太短 |
| “给我一张抽查表” | 运行 `sheet`，说明怎么对着视频填偏差 |
| “字幕太挤了，放宽一点” | 用 `--max-cps` 调高提醒线再运行，并说明这只是提醒线 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_accept.py selftest
已写出示例：/tmp/tmp4_l713oq/sample.srt（虚构字幕，含故意留的问题）
共 7 条字幕，发现 8 处需要看，抽查点 5 个
  第 1 条 与下一条重叠 200毫秒
  第 3 条 显示太短 0.4秒
  第 4 条 空条 
  第 5 条 每秒字数偏高 18.5字/秒
  第 5 条 停顿很长 8.0秒
  第 6 条 结束早于开始 -1500毫秒
  第 6 条 停顿很长 7.5秒
  第 7 条 编号不连续 6→8
明细见 /tmp/tmp4_l713oq/o/issues.csv、spot_check.csv、report.md
核对通过：7 条字幕、8 处问题、抽查表与重新检查一致
selftest ok

$ python3 scripts/subtitle_accept.py demo -o accept_demo
已写出示例：accept_demo/sample.srt（虚构字幕，含故意留的问题）

$ python3 scripts/subtitle_accept.py check accept_demo/sample.srt -o accept_out
共 7 条字幕，发现 8 处需要看，抽查点 5 个
  第 1 条 与下一条重叠 200毫秒
  第 3 条 显示太短 0.4秒
  第 4 条 空条 
  第 5 条 每秒字数偏高 18.5字/秒
  第 5 条 停顿很长 8.0秒
  第 6 条 结束早于开始 -1500毫秒
  第 6 条 停顿很长 7.5秒
  第 7 条 编号不连续 6→8
明细见 accept_out/issues.csv、spot_check.csv、report.md

$ python3 scripts/subtitle_accept.py sheet accept_demo/sample.srt -o accept_sheet
共 7 条字幕，已写出 5 个抽查点：accept_sheet/spot_check.csv

$ python3 scripts/subtitle_accept.py verify accept_demo/sample.srt -o accept_out
核对通过：7 条字幕、8 处问题、抽查表与重新检查一致

$ cat accept_out/issues.csv
cue,number,start,type,detail,note
1,1,"00:00:01,000",与下一条重叠,200毫秒,下一条在这一条结束前就开始了
3,3,"00:00:06,100",显示太短,0.4秒,短于 0.8 秒，观众可能来不及读
4,4,"00:00:06,500",空条,,这一条没有文字，确认是不是该删
5,5,"00:00:09,000",每秒字数偏高,18.5字/秒,高于提醒线 9.0 字/秒，建议精简或延长
5,5,"00:00:09,000",停顿很长,8.0秒,两条之间空了很久，确认是不是漏了字幕
6,6,"00:00:19,000",结束早于开始,'-1500毫秒,结束时间不晚于开始时间，修正时间码
6,6,"00:00:19,000",停顿很长,7.5秒,两条之间空了很久，确认是不是漏了字幕
7,8,"00:00:25,000",编号不连续,6→8,编号跳了，可能漏了条目

$ cat accept_out/spot_check.csv
where,cue,start,end,text,video_matches(y/n),offset_seconds
开头,1,"00:00:01,000","00:00:03,200",大家好，欢迎来到今天的整理文件教程,,
中间,4,"00:00:06,500","00:00:09,000",,,
结尾,7,"00:00:25,000","00:00:28,000",最后提醒大家，不要覆盖原文件,,
问题多的一条,5,"00:00:09,000","00:00:11,000",这一句字特别多，字幕在两秒内要读完三十多个字，观众根本来不及看清楚每一个字,,
问题多的一条,6,"00:00:19,000","00:00:17,500",这一条的结束时间写在了开始时间前面,,

$ cat accept_out/report.md
# 字幕验收单

共 7 条字幕，发现 8 处需要看。

- 停顿很长：2 处
- 与下一条重叠：1 处
- 显示太短：1 处
- 空条：1 处
- 每秒字数偏高：1 处
- 结束早于开始：1 处
- 编号不连续：1 处

## 人工抽查

打开 spot_check.csv，把视频拖到每行的开始时间，听这句话是否和字幕同时出现；不一致就在最后两列写下偏差秒数。

字数、时长只是提醒线（每秒 9.0 字、0.8–7.0 秒），不是平台规定；原字幕文件没有被修改。
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 只看一遍字幕 | 靠播放器逐条点 | 本技能 |
|---|---|---|---|
| 重叠、倒错、空条 | 肉眼容易漏 | 要整条播完 | `check` 一次列全 |
| 每秒字数 | 凭感觉 | 凭感觉 | 按可调提醒线报出 |
| 是否同步 | 不确定 | 全部听，耗时 | 首中尾加问题条，约五六个点 |
| 交付记录 | 无 | 无 | `issues.csv`、`spot_check.csv`、`report.md` |

## 常见问题（FAQ）

**字幕验收单是什么？**
交付视频前对 SRT 字幕做的时间码体检加人工抽查表：自动找出空条、重叠、一闪而过、字数太多，再列出几个点让你对着视频核对。

**SRT 字幕时间码怎么检查？**
运行 `check` 读取字幕文件，脚本会比较每条的开始、结束和下一条的开始，写出 `issues.csv`。

**字幕重叠怎么查？**
下一条的开始时间早于这一条的结束时间就算重叠，`check` 会写出重叠了多少毫秒。

**字幕一闪而过是怎么回事？**
某条显示时间太短，观众来不及读。`check` 默认把短于 0.8 秒的条目列出来，可用 `--min-dur` 调整。

**字幕每秒多少字合适？**
没有统一标准。脚本默认 9 字每秒作提醒线，用 `--max-cps` 改成你的平台或版式需要的数值。

**字幕和视频对不对得上，脚本能判断吗？**
不能。脚本只看时间码，看不到画面和声音，所以生成首中尾抽查表，由人对着视频核对。

**脚本会改我的字幕吗？**
不会，只读字幕，只写 `issues.csv`、`spot_check.csv` 和 `report.md`。

**要 Key 吗？**
体检和抽查表不需要 Key、不联网；只有用官方客户端把音频识别成字幕时才需要。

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

- 只检查时间码、编号和文字是否为空，不判断字幕内容对不对，不会替你修改。
- 字数按去掉空白后的字符数计算，英文和数字也各算字符；提醒线只是默认值，不是平台规定。
- 对不对得上成片要靠人工抽查，抽查点只是样本，不能保证整条没有问题。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）。
- 示例字幕是虚构的；文中第三方文章来自公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-repair：修复字幕格式、编号和时间码语法
- subtitle-drift-check：判断字幕是否整体偏移了几秒
- subtitle-lead-tune：让字幕整体提前出现并保持相邻不叠
- subtitle-reflow：重新断句并调整字幕长度
- subtitle-noise-clean：删掉整条只有音乐、掌声标记的字幕条目

**关键词**：字幕验收单、SRT字幕时间码检查、字幕重叠检查、字幕交付前检查、字幕空条检查、subtitle QC checklist
