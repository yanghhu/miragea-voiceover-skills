---
name: "subtitle-format-convert"
description: "字幕格式转换、SRT转ASS、SRT转VTT技能：给做视频和播客的创作者用，解决“剪辑软件不认这个字幕格式”“网页播放器要 VTT 手里只有 SRT”“ASS 里带着样式标记导出来一堆乱码”“想要 LRC 滚动歌词”的问题；`inspect` 先看文件是什么格式、几条字幕、有没有重叠和样式标记；`convert` 在 SRT、WebVTT、ASS/SSA、LRC 之间互转并可输出纯文本 TXT，格式按内容识别而不是看后缀，保留每条文字和起止时间（SRT 与 VTT 精确到毫秒，ASS 与 LRC 精确到百分之一秒），默认清掉 ASS 样式标记和 VTT 标签，`--keep-tags` 可保留，`--offset` 整体平移，`--to all` 一次输出全部格式；转完会把写出的文件读回来，核对条数、文字和时间，有差异就报错；`transcribe` 可用官方客户端把音视频识别成 SRT 再转。不翻译、不对齐音频、不拆分合并字幕、不设计 ASS 特效样式，只用一套默认样式。本地只用 Python 3.9+ 标准库，无需显卡，`--dry-run` 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Subtitle format conversion: SRT to ASS, SRT to VTT, VTT to SRT, ASS to SRT and SRT to LRC with a read-back check."
version: "1.0.0"
display_name: "字幕格式转换｜SRT转ASS·VTT·LRC·TXT·回读核对"
display_name_en: "Subtitle Format Converter · SRT VTT ASS LRC TXT"
description_zh: "字幕格式转换：把SRT、VTT、ASS、LRC字幕互相转换，保留每条文字和起止时间，可整体平移，转完自动回读核对条数、文字和时间，导入剪辑软件前先验一遍，无需显卡，可离线试跑。"
description_en: "Subtitle format conversion: convert between SRT, WebVTT, ASS and LRC (and plain text), keep each cue's text and timing, strip style tags, shift timing, then read the result back and compare. Standard library, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕格式转换", "SRT转ASS", "SRT转VTT", "ASS转SRT", "SRT转LRC", "字幕转纯文本", "字幕乱码", "字幕整体平移", "subtitle converter", "srt to ass", "srt to vtt", "vtt to srt", "ass to srt", "srt to lrc"]
---

# 字幕格式转换

![字幕格式转换：SRT、VTT、ASS、LRC、TXT 互转，转完回读核对](assets/cover.png)

字幕格式转换是在 SRT、VTT、ASS、LRC 之间互转字幕的技能：给做视频和播客的创作者用，解决剪辑软件或播放器不认字幕格式、ASS 带样式标记、想要 LRC 滚动歌词的问题，保留每条文字和起止时间，转完自动回读核对条数、文字和时间，本地运行无需显卡。

## 一句话定义

字幕格式转换 = 任意一份 SRT、WebVTT、ASS/SSA 或 LRC 字幕 → `subtitle_convert.py inspect` 看清格式和问题 → `subtitle_convert.py convert --to srt|vtt|ass|lrc|txt|all` 输出目标格式 → 脚本把写出的文件读回来，核对条数、文字和时间。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 视频创作者 | 识别出来是 SRT，剪辑软件要 ASS 或者想换一套样式，先转格式再导入 |
| 网页和课程开发者 | HTML5 播放器的字幕轨要 WebVTT，手里只有 SRT |
| 播客和朗读作者 | 想要播放器里滚动显示的 LRC 歌词式字幕，或只要一份纯文本文字稿 |
| 字幕整理者 | ASS 里带着大括号样式标记，导出文本后一堆乱码，想清理成干净的 SRT |
| 剪辑助理 | 字幕整体快了半秒，想一次平移再转格式 |

和同类技能的分工：字幕生成只负责识别出 SRT；字幕断句管一条字幕怎么分行；旁白字幕对齐管配音和字幕怎么对时间；**字幕格式转换只回答“同一份字幕怎么换成另一种格式、换完有没有变”**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| UTF-8 编码的 SRT、WebVTT、ASS/SSA 或 LRC 文件（自己的，或 `transcribe` 识别出来的），格式按内容识别 | 同名的 `.srt`、`.vtt`、`.ass`、`.lrc`、`.txt`，写进 `-o` 指定的目录 |
| `--offset`、`--keep-tags`、`--font`、`--font-size`、`--play-res`、`--last-dur` | 终端里每个文件一行回读核对结果：OK 或 FAIL，以及原因 |

## 转换时保留什么、舍弃什么

- **保留**：每条字幕的文字（多行仍是多行）和起止时间；SRT、VTT 精确到毫秒，ASS、LRC 精确到百分之一秒，所以毫秒到厘秒之间会有最多半个厘秒的取整。
- **默认舍弃**：ASS 的大括号样式和位置标记、VTT 的标签和位置设置；用 `--keep-tags` 可以原样留在文字里。
- **LRC 的特点**：只有起点，没有终点。读 LRC 时，每行的结束就是下一行的开始，最后一行显示 `--last-dur` 秒（默认 3 秒）；写 LRC 时只留起点，一条字幕的多行用空格连成一行。
- **ASS 的输出**：只写一套默认样式（字体、字号、画布可用参数改），不做特效、卡拉 OK、位置设计；要做复杂样式请在字幕编辑软件里继续调整。
- **编码**：只读 UTF-8（带不带 BOM 都行）；遇到其他编码会提示先另存为 UTF-8，不猜测编码。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_convert.py selftest
python3 scripts/subtitle_convert.py transcribe --dry-run -o test
python3 scripts/subtitle_convert.py inspect test/transcript.srt
python3 scripts/subtitle_convert.py convert test/transcript.srt --to all -o test_out
python3 scripts/subtitle_convert.py convert examples/ass_demo.txt --to srt -o test_ass
```

换成自己的字幕：已有字幕文件直接 `inspect` 和 `convert`，不需要 Key。只有从音视频识别字幕才要调用接口，需要 Key。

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

```bash
python3 scripts/subtitle_convert.py transcribe 我的视频.mp4 -o sub_out
python3 scripts/subtitle_convert.py convert sub_out/transcript.srt --to ass --font-size 56 -o sub_out
```

## 分步工作流

![字幕格式转换工作流](assets/workflow.png)

1. **拿到字幕**：用自己已有的字幕文件，或 `transcribe` 把音视频识别成 `transcript.srt`。
2. **inspect 先看**：确认识别出的格式、条数，有没有重叠、结束不晚于开始、样式标记。
3. **convert 转换**：`--to` 选目标格式，想一次拿全就用 `--to all`；整体偏了就加 `--offset`。
4. **看回读结果**：每个文件一行 OK 或 FAIL；FAIL 时脚本以非零退出码结束，请回头检查源字幕。
5. **导入使用**：把 `.ass` 或 `.srt` 导入剪辑软件，把 `.vtt` 放进网页播放器的字幕轨，把 `.lrc` 放进支持滚动歌词的播放器。
6. **抽查几条**：在目标软件里打开，对照画面看第一条、最后一条和中间一两条。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这个字幕是什么格式、有没有问题” | `inspect` |
| “把 SRT 转成 ASS” | `convert --to ass`，需要时加 `--font`、`--font-size` |
| “网页播放器要 VTT” | `convert --to vtt` |
| “ASS 里的样式标记清掉，要干净 SRT” | `convert --to srt`（默认清理标记） |
| “字幕整体提前半秒再转” | `--offset -0.5` |
| “要一份纯文字稿” | `convert --to txt`，每条字幕一行 |
| “要滚动歌词那种” | `convert --to lrc` |
| “全格式各来一份” | `convert --to all` |

## dry-run 实际输出

```text
$ python3 scripts/subtitle_convert.py selftest
selftest ok

$ python3 scripts/subtitle_convert.py transcribe --dry-run -o test
wrote test/transcript.srt（5 条，示例字幕）  [dry-run：未调用接口]

$ python3 scripts/subtitle_convert.py inspect test/transcript.srt
格式：SRT  字幕条数：5  时间范围：00:00:00,000 - 00:00:16,000
空文字条：0  多行条：2  与下一条重叠：0  结束不晚于开始：0  样式标记：0 处

$ python3 scripts/subtitle_convert.py convert test/transcript.srt --to all -o test_out
读入 SRT：5 条
OK VTT -> test_out/transcript.vtt  条数、文字、时间一致
OK ASS -> test_out/transcript.ass  条数、文字、时间一致
OK LRC -> test_out/transcript.lrc  文字一致（只保留起点）
OK TXT -> test_out/transcript.txt  txt 逐行对照

$ cat test_out/transcript.vtt
WEBVTT

00:00:00.000 --> 00:00:02.800
大家好，欢迎收看今天的视频。

00:00:03.000 --> 00:00:06.400
这一期讲字幕格式怎么转，
SRT、VTT、ASS 一次说清。

00:00:06.800 --> 00:00:09.500
Import the file into your editor
and check the first line.

00:00:10.000 --> 00:00:13.200
转换前后文字和时间都不变。

00:00:13.600 --> 00:00:16.000
好，我们开始吧。

$ cat test_out/transcript.lrc
[00:00.00]大家好，欢迎收看今天的视频。
[00:03.00]这一期讲字幕格式怎么转， SRT、VTT、ASS 一次说清。
[00:06.80]Import the file into your editor and check the first line.
[00:10.00]转换前后文字和时间都不变。
[00:13.60]好，我们开始吧。

$ python3 scripts/subtitle_convert.py inspect examples/ass_demo.txt
格式：ASS  字幕条数：4  时间范围：00:00:00,500 - 00:00:13,000
空文字条：0  多行条：1  与下一条重叠：0  结束不晚于开始：0  样式标记：4 处

$ python3 scripts/subtitle_convert.py convert examples/ass_demo.txt --to srt -o test_ass
读入 ASS：4 条
OK SRT -> test_ass/ass_demo.srt  条数、文字、时间一致

$ cat test_ass/ass_demo.srt
1
00:00:00,500 --> 00:00:03,200
本期教程：字幕格式转换

2
00:00:03,500 --> 00:00:07,000
先把 ASS 转成 SRT，
再检查时间有没有变

3
00:00:07,400 --> 00:00:10,100
Import the file into your editor.

4
00:00:10,500 --> 00:00:13,000
转换完成，我们下期见。

$ python3 scripts/subtitle_convert.py convert examples/lrc_demo.txt --to vtt --offset -0.5 -o test_lrc
读入 LRC：5 条；平移 -0.500 秒，0 条被截到 0 秒
OK VTT -> test_lrc/lrc_demo.vtt  条数、文字、时间一致

$ cat test_lrc/lrc_demo.vtt
WEBVTT

00:00:00.000 --> 00:00:03.700
欢迎收听今天的节目。

00:00:03.700 --> 00:00:09.300
这一段讲格式转换的几个注意点。

00:00:09.300 --> 00:00:14.500
第一，先确认文件是 UTF-8 编码。

00:00:14.500 --> 00:00:19.800
第二，转完回读，核对条数和文字。

00:00:19.800 --> 00:00:22.800
好，节目到这里。
```

dry-run 的示例字幕是脚本里写好的几句话，`examples/` 里是一份带样式标记的 ASS 和一份 LRC，只用来演示命令；换成你自己的字幕后，结果以你的文件为准。

## 示例文件（examples/ass_demo.txt）

```text
[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.50,0:00:03.20,Default,,0,0,0,,{\an8\pos(960,60)}本期教程：字幕格式转换
Dialogue: 0,0:00:03.50,0:00:07.00,Default,,0,0,0,,先把 {\b1}ASS{\b0} 转成 SRT，\N再检查时间有没有变
Dialogue: 0,0:00:07.40,0:00:10.10,Default,,0,0,0,,Import the file into your editor.
Dialogue: 0,0:00:10.50,0:00:13.00,Default,,0,0,0,,{\fad(200,200)}转换完成，我们下期见。
```

## 和常见做法的区别

| 对比项 | 在线转换网页 | 字幕编辑软件 | 本技能 |
|---|---|---|---|
| 操作 | 上传文件，逐个点 | 图形界面逐个导出 | 一条命令，可 `--to all` 一次出全 |
| 转完是否变了 | 要自己对比 | 要自己对比 | 自动回读，核对条数、文字和时间 |
| 样式标记 | 常常原样带过去 | 要手动处理 | 默认清掉，`--keep-tags` 才保留 |
| 平移时间 | 多数不支持 | 支持，手动 | `--offset` 一步，被截到 0 秒的条数会提示 |
| 样式设计 | 无 | 强 | 只做一套默认样式，复杂样式用编辑软件 |

## 常见问题（FAQ）

**SRT 怎么转成 ASS？**
运行 `convert 字幕文件 --to ass -o 输出目录`，默认字体 Arial、字号 48、画布 1920x1080，可用 `--font`、`--font-size`、`--play-res` 修改。中文字幕请把 `--font` 改成电脑里有的中文字体名，否则播放时可能出现方框。

**SRT 怎么转成 VTT，给网页播放器用？**
`convert 字幕文件 --to vtt`。脚本会加上 WEBVTT 文件头，并把时间里的逗号换成小数点。

**ASS 转 SRT 后文字里有大括号乱码怎么办？**
ASS 的样式和位置写在大括号里。`convert --to srt` 默认把这些标记清掉，只留文字和时间；用 `--keep-tags` 才会保留。

**SRT 怎么转成 LRC 滚动歌词？**
`convert 字幕文件 --to lrc`。LRC 只有每行的起点，没有终点，一条字幕的多行会用空格连成一行。

**转完字幕会不会少字或者时间变了？**
脚本写完文件会读回来，核对条数、文字和时间：SRT 与 VTT 允许半个毫秒的取整，ASS 与 LRC 允许半个厘秒；超出就报 FAIL。LRC 只核对文字和起点。

**导入剪辑软件提示字幕乱码怎么办？**
先确认文件是 UTF-8 编码。本工具只读 UTF-8，写出时也一律是 UTF-8；如果源文件是其他编码，请先用编辑器另存为 UTF-8。

**字幕整体快了或慢了怎么调？**
`--offset 秒数`，正数推后、负数提前。被推到 0 秒之前的条会截成 0 秒，并在输出里提示条数。

**没有 Key 能用吗？需要显卡吗？哪些 Agent 能用？**
对已有字幕做 `inspect` 和 `convert` 不需要 Key，不联网，不需要显卡，只用 Python 标准库。只有 `transcribe` 识别音视频才需要 Key。Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等能运行 Python 的 Agent 都能用。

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

- 只读 UTF-8 文件；格式按内容识别，不按后缀。识别不出时会报错并提示支持的格式。
- ASS 只读 `[Events]` 里的 `Dialogue` 行，忽略样式表和特效；输出只有一套默认样式。
- 同一时间多条对白、屏幕定位、逐字特效转成别的格式后不会保留，转成 ASS 也不会重建。
- 不翻译、不改字、不对齐音频、不拆分或合并字幕条；时间只做整体平移。
- `transcribe` 的识别结果可能有错字，请自行校对。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Subtitle format conversion**: `subtitle_convert.py inspect FILE` reports the format, cue count, overlaps and style tags; `convert FILE --to srt|vtt|ass|lrc|txt|all` writes the target formats, keeps every cue's text and timing, strips ASS and WebVTT tags by default, can shift all times with `--offset`, then reads each output back and compares cue count, text and timing. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- Input is detected from the content (UTF-8 only). LRC has start times only; ASS output uses one default style. No translation, no audio alignment, no cue splitting.

**关键词**：字幕格式转换、SRT转ASS、SRT转VTT、ASS转SRT、SRT转LRC、字幕转纯文本、subtitle converter、srt to ass、srt to vtt、vtt to srt
