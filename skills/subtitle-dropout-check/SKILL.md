---
name: "subtitle-dropout-check"
description: "字幕漏识别检查、字幕有一大段空白怎么办、语音转文字漏了一段怎么查的文字技能：给做会议纪要、访谈、课程和长视频字幕的人用，解决“识别显示完成，但中间少了一段”的问题；`scan` 读入 SRT，找出超过设定秒数没有任何字幕的空档（含开头过晚和结尾过早），写出 `gaps.csv`、`blocks.csv`（按时间块的覆盖率）和 `report.md`；`recheck` 生成带前后余量的回听片段清单和可复制的 ffmpeg 命令文本；`verify` 核对输出与重新计算一致、原字幕没被改。空档不一定是漏识别，音乐和静音也没有字幕，需要回听确认；阈值是可调的工作参考值；本地只用 Python 3.9+ 标准库，无需显卡，不联网。Subtitle dropout check."
version: "1.0.0"
display_name: "字幕漏识别检查｜字幕空档自查"
display_name_en: "Subtitle Dropout Check"
description_zh: "字幕漏识别检查：找出字幕里超过设定秒数没有任何字幕的空档，含开头过晚、结尾过早，按时间块统计覆盖率，生成回听片段清单，原字幕不改，不联网，适合会议录音、访谈、课程和长视频识别后自查。"
description_en: "Subtitle dropout check for SRT: find stretches where no subtitle is shown although someone may be speaking, including a late first cue and an early last cue, with a coverage table per time block and a padded clip list for listening or re-recognising only those stretches. The gap limit is your own working value. Read-only on the input file. Runs offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕漏识别检查", "字幕有一段空白", "语音转文字漏了一段", "字幕缺失检查", "字幕空档检查", "识别漏句怎么查", "SRT字幕检查", "字幕覆盖率", "subtitle dropout check", "missing subtitles in transcript", "whisper skipped part of audio"]
---

# 字幕漏识别检查

![字幕漏识别检查：字幕空档自查](assets/cover.png)

字幕漏识别检查是给做会议纪要、访谈、课程和长视频字幕的人用的文字技能：解决语音转文字显示完成、中间却少了一段的问题，读入一份 SRT 或 WebVTT 字幕，找出超过你设定秒数没有任何字幕的空档（包括第一条出现得太晚、最后一条结束得太早），按时间块统计字幕覆盖率，并生成回听片段清单，原字幕不改，空档只是线索，是否真的漏识别要回听确认。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。检查字幕本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

字幕漏识别检查 = 一份 SRT 或 WebVTT 字幕（可加媒体总长）+ `subtitle_dropout.py scan` → `gaps.csv`（空档清单，含前后两条字幕原文）、`blocks.csv`（每个时间块的字幕覆盖率）和 `report.md`；`recheck` 再生成带余量的回听片段清单。

## 语音转文字漏了一段怎么查：它解决什么问题

长录音交给语音识别后，状态显示完成，文字读起来也通顺，但中间可能有一段根本没有被转出来，光读文字很难发现。字幕有时间码，这是最好的线索：相邻两条字幕之间如果有一大段空白，而那段时间里其实有人在说话，就是漏识别。常见情形有几种：会议里一段轻声发言没转出来；第一句话很晚才出现，开头被吞了；录音还在继续，最后一条字幕却早早结束；一整个时间块里字幕稀稀拉拉。脚本把这些位置列出来，让你只回听几处，而不是从头听到尾。

## 字幕空档多长算有问题

没有统一数字。讲话有停顿，音乐、现场静音和纯画面本来就没有字幕。脚本默认把超过 4 秒没有任何字幕当作值得回听的空档，这只是起步的工作参考值；访谈和会议可以放宽到 8 到 10 秒，快节奏口播可以收紧，用 `--max-gap` 调整。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 整理会议纪要的人 | 识别完成后，找出哪几段时间没有文字，回听补上 |
| 做访谈、播客字幕的人 | 长录音分段识别后，检查段与段衔接处有没有丢句 |
| 做课程、讲座视频的人 | 确认开头和结尾都有字幕，没有被整段吞掉 |
| 做字幕交付的人 | 交付前留一份空档清单和覆盖率，说明哪些是静音、哪些已补 |

和同类技能的分工：subtitle-drift-check 检查字幕整体是否漂移；subtitle-reading-speed 检查每条字幕读得完读不完；subtitle-repair 修复格式和时间码错误；subtitle-acceptance-sheet 交付前做整体体检。**字幕漏识别检查只回答一个问题：哪些时间段完全没有字幕。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕文件 | `gaps.csv`：空档序号、类型（开头、中间、结尾）、起止秒、时长、前后两条字幕 |
| 命令：`scan`、`recheck`、`verify`、`demo`、`transcribe` | `blocks.csv`：每个时间块的覆盖秒数、覆盖率、字数 |
| `--max-gap`（空档阈值，默认 4 秒）、`--total`（媒体总长，秒）、`--block`（时间块，默认 60 秒）、`--pad`（回听余量，默认 2 秒） | `report.md`、`recheck.csv`、`recheck.txt`（ffmpeg 命令文本） |

已知限制：只看有没有字幕，不判断那段时间里是不是真有人说话；不给 `--total` 就不检查结尾；字幕条目互相重叠时按最晚结束时间计算。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_dropout.py selftest
python3 scripts/subtitle_dropout.py demo -o dr_demo
python3 scripts/subtitle_dropout.py scan dr_demo/meeting.srt -o dr_out --total 120
cat dr_out/gaps.csv
python3 scripts/subtitle_dropout.py verify dr_demo/meeting.srt -o dr_out --total 120
```

示例字幕是虚构的。正式使用换成你自己的文件，媒体总长用秒数（可用 ffprobe 或播放器查看）：

```bash
python3 scripts/subtitle_dropout.py scan 我的字幕.srt -o dr_out --total 3600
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

字幕如果是用官方客户端从音频识别出来的，识别完成后再检查：

```bash
python3 scripts/miragea_audio.py recognize --file 我的录音.wav --subtitle-format srt --wait --output 识别结果.srt
python3 scripts/subtitle_dropout.py scan 识别结果.srt -o dr_out
```

## 分步工作流

![字幕漏识别检查工作流](assets/workflow.png)

1. **准备**：拿到 SRT 或 WebVTT（UTF-8），记下音视频的总时长（秒）；没有字幕就先用 `transcribe` 或官方客户端识别。
2. **scan 找空档**：带上 `--total` 跑一遍，看有几段空档、合计多少秒。
3. **看覆盖率**：打开 `blocks.csv`，覆盖率特别低的时间块优先回听。
4. **recheck 生成回听清单**：按 `recheck.txt` 里的命令切出片段，戴耳机听，确认是静音音乐还是真的漏了。
5. **补字幕**：真有人说话的，用官方客户端只重新识别这一小段，或手工补写，再合并进总字幕。
6. **verify 留档**：对补完的字幕重新 `scan`，空档清单里只剩确认是静音的段落，再 `verify` 核对后留档。

## 场景示例

**场景一：会议录音识别后自查。** 示例是一场 120 秒的周会字幕，默认阈值下找出 4 段空档：开头 6 秒没有字幕；24 秒到 47.5 秒之间整整 23.5 秒空白（前一句讲到后端接口，后一句已经是第三条测试环境，中间明显漏了内容）；63 秒到 67.6 秒 4.6 秒；90 秒之后到结尾 30 秒没有字幕。最长的一段就是第一个要回听的位置。

**场景二：只关心长空档。** 访谈里停顿多，用 `--max-gap 10` 重新检查，清单只剩 10 秒以上的空档，回听工作量小很多。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “检查这份字幕有没有漏掉一段” | 运行 `scan`，汇报空档几段、最长多少秒 |
| “这段录音一共 1 小时，也查一下结尾” | 加 `--total 3600` 重新运行 |
| “给我回听的片段清单” | 运行 `recheck`，给出 `recheck.txt` 里的命令 |
| “确认没改我的原字幕” | 运行 `verify`，汇报是否通过 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_dropout.py selftest
已写出示例：/tmp/tmpv5sx7ilt/meeting.srt（虚构，11 条周会字幕，媒体总长按 120 秒）
字幕 11 条，找到 4 段空档，合计 64.1 秒
  空档 1（开头）：0:00:00 到 0:00:06，6.0 秒
  空档 2（中间）：0:00:24 到 0:00:47，23.5 秒
  空档 3（中间）：0:01:03 到 0:01:07，4.6 秒
  空档 4（结尾）：0:01:30 到 0:02:00，30.0 秒
覆盖率低于 50% 的时间块：第1块、第2块
明细见 /tmp/tmpv5sx7ilt/o/gaps.csv、blocks.csv、report.md
核对通过：字幕 11 条，空档 4 段，原字幕未被修改（指纹 56e203644e17c51e）
生成 4 个回听片段（每段前后各留 2 秒）；ffmpeg 命令见 /tmp/tmpv5sx7ilt/o/recheck.txt，脚本本身不调用 ffmpeg
  空档 1：0.00 秒到 8.00 秒
  空档 2：22.00 秒到 49.50 秒
  空档 3：61.00 秒到 69.60 秒
  空档 4：88.00 秒到 120.00 秒
selftest ok

$ python3 scripts/subtitle_dropout.py demo -o dr_demo
已写出示例：dr_demo/meeting.srt（虚构，11 条周会字幕，媒体总长按 120 秒）

$ python3 scripts/subtitle_dropout.py scan dr_demo/meeting.srt -o dr_out --total 120
字幕 11 条，找到 4 段空档，合计 64.1 秒
  空档 1（开头）：0:00:00 到 0:00:06，6.0 秒
  空档 2（中间）：0:00:24 到 0:00:47，23.5 秒
  空档 3（中间）：0:01:03 到 0:01:07，4.6 秒
  空档 4（结尾）：0:01:30 到 0:02:00，30.0 秒
覆盖率低于 50% 的时间块：第1块、第2块
明细见 dr_out/gaps.csv、blocks.csv、report.md

$ cat dr_out/gaps.csv
gap,kind,start,end,seconds,from,to,prev_cue,prev_text,next_cue,next_text
1,开头,0.00,6.00,6.0,0:00:00,0:00:06,',',1,大家好，今天开周会
2,中间,24.00,47.50,23.5,0:00:24,0:00:47,4,接下来讲后端接口的改动,5,第三条是测试环境的问题
3,中间,63.00,67.60,4.6,0:01:03,0:01:07,7,下面请小王讲一下数据,8,数据看板已经更新
4,结尾,90.00,120.00,30.0,0:01:30,0:02:00,11,周一上午十点开需求评审,','

$ cat dr_out/blocks.csv
block,start,end,covered_seconds,covered_percent,chars
1,0,60,29.7,49.5,67
2,60,120,25.0,41.7,49

$ cat dr_out/report.md
# 字幕漏识别空档检查报告

字幕 11 条（输入指纹 56e203644e17c51e），找到 4 段空档，合计 64.1 秒。
阈值：超过 4 秒没有任何字幕算空档；媒体总长按 120 秒检查结尾（工作参考值，可用 --max-gap 调整）。

- 空档 1（开头）：0:00:00 到 0:00:06，共 6.0 秒；前一条：无；后一条：大家好，今天开周会
- 空档 2（中间）：0:00:24 到 0:00:47，共 23.5 秒；前一条：接下来讲后端接口的改动；后一条：第三条是测试环境的问题
- 空档 3（中间）：0:01:03 到 0:01:07，共 4.6 秒；前一条：下面请小王讲一下数据；后一条：数据看板已经更新
- 空档 4（结尾）：0:01:30 到 0:02:00，共 30.0 秒；前一条：周一上午十点开需求评审；后一条：无

空档不一定是漏识别：音乐、静音、纯画面都会没有字幕。请回听这些时间段确认，脚本只标记、不改原字幕。

$ python3 scripts/subtitle_dropout.py scan dr_demo/meeting.srt -o dr_long --total 120 --max-gap 10
字幕 11 条，找到 2 段空档，合计 53.5 秒
  空档 1（中间）：0:00:24 到 0:00:47，23.5 秒
  空档 2（结尾）：0:01:30 到 0:02:00，30.0 秒
覆盖率低于 50% 的时间块：第1块、第2块
明细见 dr_long/gaps.csv、blocks.csv、report.md

$ python3 scripts/subtitle_dropout.py recheck dr_demo/meeting.srt -o dr_out --total 120
生成 4 个回听片段（每段前后各留 2 秒）；ffmpeg 命令见 dr_out/recheck.txt，脚本本身不调用 ffmpeg
  空档 1：0.00 秒到 8.00 秒
  空档 2：22.00 秒到 49.50 秒
  空档 3：61.00 秒到 69.60 秒
  空档 4：88.00 秒到 120.00 秒

$ cat dr_out/recheck.txt
# 回听或单独重新识别：把 原音频.wav 换成你的文件名，再复制执行

ffmpeg -ss 0.00 -to 8.00 -i 原音频.wav -vn gap_01.wav
ffmpeg -ss 22.00 -to 49.50 -i 原音频.wav -vn gap_02.wav
ffmpeg -ss 61.00 -to 69.60 -i 原音频.wav -vn gap_03.wav
ffmpeg -ss 88.00 -to 120.00 -i 原音频.wav -vn gap_04.wav

$ python3 scripts/subtitle_dropout.py verify dr_demo/meeting.srt -o dr_out --total 120
核对通过：字幕 11 条，空档 4 段，原字幕未被修改（指纹 56e203644e17c51e）

$ python3 scripts/subtitle_dropout.py transcribe 我的录音.wav -o dr_in --dry-run
wrote dr_in/recognized.srt（11 条，示例字幕）  [dry-run：未调用接口]
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 从头到尾重听 | 只读转写文字 | 本技能 |
|---|---|---|---|
| 能否发现漏掉的一段 | 能，但耗时最长 | 文字通顺时很难发现 | 用时间码直接列出空档 |
| 是否要上传字幕 | 不涉及 | 不涉及 | 不联网，本地处理 |
| 阈值能否自己定 | 看人 | 不涉及 | `--max-gap` 自己设 |
| 可重复核对 | 否 | 否 | `verify` 可核对 |
| 是否改原字幕 | 不涉及 | 不涉及 | 只读，另写文件 |

## 常见问题（FAQ）

**语音转文字漏了一段怎么查？**
拿到 SRT 后运行 `subtitle_dropout.py scan 字幕.srt -o dr_out --total 总秒数`，打开 `gaps.csv`，按时长从长到短回听。

**字幕中间有一大段空白是漏识别吗？**
不一定。音乐、静音、纯画面都没有字幕。脚本只标出空档，是否真的漏了要回听确认。

**字幕开头很晚才出现正常吗？**
如果片头确实是音乐或静音就正常；第一条字幕晚于阈值时脚本会标成“开头”空档，请回听开头几十秒。

**识别显示完成，为什么还会少一段？**
识别任务完成只表示流程结束，不保证每一段都被转成文字。有时间码的字幕可以用本技能核对覆盖情况。

**漏掉的那一段怎么补？**
用 `recheck` 给出的命令切出片段，回听后只对这一小段重新识别或手工补写，再合并回总字幕。

**会改我的字幕吗？**
不会。`scan` 和 `recheck` 只读原字幕，结果另写文件；`verify` 可核对原字幕没被改。

**要 Key 吗？**
检查字幕不需要 Key、不联网；只有用官方客户端把音频识别成字幕时才需要。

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

- 只按时间码找空档，不判断那段时间里有没有人说话；空档是线索，不是结论。
- 阈值是工作参考值，请按你的内容类型调整。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）。
- `recheck.txt` 只是 ffmpeg 命令文本，需要你自己安装 ffmpeg 并把文件名换成真实音频。
- 示例字幕是虚构的。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-drift-check：检查字幕时间轴漂移
- subtitle-reading-speed：检查字幕读速和显示时长
- subtitle-repair：修复字幕格式和时间码错误
- subtitle-split-merge：按时间拆分和合并字幕
- subtitle-acceptance-sheet：交付前给字幕做时间码体检

**关键词**：字幕漏识别检查、字幕有一段空白、语音转文字漏了一段、字幕缺失检查、subtitle dropout check
