---
name: "subtitle-hallucination-check"
description: "字幕幻觉检查、AI字幕凭空多出台词怎么查、语音识别幻觉字幕技能：给做语音转字幕、短剧字幕、网课字幕的人用，解决“静音段落里冒出台词、结尾莫名出现点赞订阅或字幕由某某提供、同一句话循环刷屏”的问题；`scan` 读入 SRT 和静音区间（每行“开始秒 结束秒”，或 ffmpeg silencedetect 日志），标出静音里有字、常见结尾套话、同一句连续循环三次以上的条目，写出 `flags.csv`、`review.txt`（回听时间段）和 `report.md`；`verify` 核对输出与重新计算一致、字幕没被改。结果只是回听清单，静音检测可能把小声说话当静音，要听原音再决定删不删；判定线是可调的工作参考值；本地只用 Python 3.9+ 标准库，无需显卡，不联网。Subtitle hallucination check."
version: "1.0.0"
display_name: "字幕幻觉检查｜找出AI凭空编的字幕"
display_name_en: "Subtitle Hallucination Check"
description_zh: "字幕幻觉检查：识别出的字幕里哪些是模型凭空编的？对照静音区间找出静音里冒出的台词、点赞订阅类结尾套话和同一句循环刷屏，生成回听时间段清单，不联网，不改字幕，交付前先过一遍。"
description_en: "Subtitle hallucination check for SRT: find cues speech recognition may have invented. Flags text shown over silent stretches (from a silence list or an ffmpeg silencedetect log), stock closing phrases such as thanks for watching, and the same line looping three or more times, then writes a listen-back list. Read-only on the subtitle file. Runs offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕幻觉检查", "AI字幕凭空多出台词", "语音识别幻觉", "字幕静音段有字", "字幕结尾点赞订阅", "字幕循环重复同一句", "Whisper幻觉字幕", "字幕回听清单", "subtitle hallucination", "whisper hallucination srt", "silence detect subtitle"]
---

# 字幕幻觉检查

![字幕幻觉检查：找出AI凭空编的字幕](assets/cover.png)

字幕幻觉检查是给做语音转字幕、短剧字幕和网课字幕的人用的文字技能：解决识别字幕里静音段落冒出台词、结尾出现点赞订阅之类套话、同一句话循环刷屏的问题，读入一份 SRT 和一份静音区间，标出可疑的字幕条并写成回听时间段清单，字幕文件不改，结果只是提示，删不删要回听原音确认。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。检查字幕本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

字幕幻觉检查 = 一份 SRT + 一份静音区间 + `subtitle_halluc.py scan` → `flags.csv`（哪一条、为什么可疑）、`review.txt`（回听时间段）和 `report.md`。脚本只读字幕，不修改，不联网。

## AI字幕凭空多出台词怎么查：它解决什么问题

语音识别遇到静音、背景音乐或很轻的环境声时，偶尔会“补”出一段根本没人说的字幕。常见的有三种样子：一是整段静音里冒出一句完整的台词；二是片尾莫名出现“感谢观看，请不吝点赞订阅”“字幕由某某社群提供”这类训练数据里常见的套话；三是同一句话（比如“好的”）连着循环好几条。这些字幕读起来很像真话，光看文字很难发现，所以要把字幕时间和声音里的静音区间对照。脚本先把可疑的条目挑出来，你只需回听这几处，不必把整条视频重听一遍。

## 字幕静音段有字：静音区间怎么来

静音区间有两种给法：

1. 手写或从剪辑软件抄出来：每行写“开始秒 结束秒”，`#` 开头的行是注释。
2. 用 ffmpeg 检测：本机装有 ffmpeg 时，运行下面这行（日志打印在终端里），把屏幕上打印的 silence_start、silence_end 日志行复制存成 silence.log，直接交给 `--silence`，脚本会读取日志里的 `silence_start` 和 `silence_end`。

```text
ffmpeg -hide_banner -i 我的录音.wav -af silencedetect=noise=-35dB:d=1 -f null -
```

阈值 -35dB 和最短 1 秒只是常用的起点，背景音乐大的素材请自己调；检测结果不一定准，所以脚本只给回听清单。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做语音转字幕的人 | 识别完成后、发布前，检查有没有凭空多出来的字幕 |
| 做 AI 短剧字幕的团队 | 无声镜头、转场处出现完整台词，交付前排查 |
| 做网课、访谈字幕的人 | 片头片尾音乐段出现“点赞订阅”类套话 |
| 做字幕交付的人 | 给客户一份“可疑条目已回听”的清单 |

和同类技能的分工：subtitle-dropout-check 找的是相反的问题，有声音却没字幕；subtitle-repeat-clean 清理字幕里相邻的重复条；subtitle-noise-clean 清理音效类字幕条；subtitle-acceptance-sheet 交付前做整体体检。**字幕幻觉检查只回答一个问题：哪些字幕可能是模型凭空编出来的。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕 | `flags.csv`：条号、时间、开始和结束秒、可疑类型、字幕文字、说明 |
| 静音区间文件（每行“开始秒 结束秒”或 ffmpeg silencedetect 日志） | `review.txt`：每个可疑条目前后各留 3 秒的回听时间段 |
| `--ratio`（静音占比，默认 0.6）、`--loop`（循环次数，默认 3） | `report.md`：各类数量和可疑条目清单 |

已知限制：套话词表是内置的一小批常见说法，不会覆盖所有；静音检测会把很轻的说话当成静音，也会漏掉有背景噪声的“假说话”；同一句循环只比较相邻条目，去掉标点和大小写后完全相同才算。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_halluc.py selftest
python3 scripts/subtitle_halluc.py demo -o hc_demo
python3 scripts/subtitle_halluc.py scan hc_demo/sample.srt --silence hc_demo/silence.txt -o hc_out
cat hc_out/review.txt
python3 scripts/subtitle_halluc.py verify hc_demo/sample.srt --silence hc_demo/silence.txt -o hc_out
```

示例字幕是虚构的。正式使用换成你自己的文件：

```bash
python3 scripts/subtitle_halluc.py scan 我的字幕.srt --silence silence.log -o hc_out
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

字幕如果是用官方客户端从音频识别出来的，识别完成后再做检查：

```bash
python3 scripts/miragea_audio.py recognize --file 我的录音.wav --subtitle-format srt --wait --output 识别结果.srt
python3 scripts/subtitle_halluc.py scan 识别结果.srt --silence silence.log -o hc_out
```

## 分步工作流

![字幕幻觉检查工作流](assets/workflow.png)

1. **识别**：用官方客户端或你自己的工具得到 SRT。
2. **取静音**：用 ffmpeg silencedetect 或剪辑软件得到静音区间。
3. **scan 扫描**：看三类可疑条目各有几条。
4. **回听**：打开 `review.txt`，按时间段回听原音。
5. **处理**：真的没人说话的条目，在你的字幕编辑器里删除；原话就保留。
6. **verify 留档**：核对后把字幕、`flags.csv` 和 `report.md` 一起留档或交付。

## 场景示例

**场景一：检查一节手作课的识别字幕。** 示例是 9 条虚构字幕和 2 段静音。`scan` 找到 6 条要回听：第 3 条“感谢观看，请不吝点赞订阅”是套话；第 4 条“字幕由 Amara.org 社群提供”既是套话，又有整条落在 9.5 到 19.5 秒的静音里；第 5 到 8 条同一句“好的”连续 4 次。第 9 条在 28.5 到 29.9 秒的静音之后，正常说话，不会被标。

**场景二：检查短剧片尾。** 用 ffmpeg 检测出片尾音乐段的静音区间，`scan` 后只看标成“静音里有字”的条目，按 `review.txt` 的时间段回听，确认是不是模型把音乐“听”成了台词。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份字幕有没有凭空多出来的句子” | 取静音区间后运行 `scan`，汇报各类数量 |
| “片尾那句点赞订阅是原话吗” | 读 `flags.csv` 对应条目，给出回听时间段 |
| “同一句怎么刷了好几条” | 看“循环重复”条目，给出起止条号 |
| “确认没改我的字幕文件” | 运行 `verify`，汇报是否通过 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_halluc.py selftest
已写出示例：/tmp/tmpypz3xfme/sample.srt（9 条）和 /tmp/tmpypz3xfme/silence.txt（2 段静音），内容虚构
字幕 9 条，静音 2 段；需要回听 6 条
  套话：2
  循环重复：4
  静音里有字：1
  第 3 条 0:00:06 [套话] 感谢观看，请不吝点赞订阅
  第 4 条 0:00:12 [静音里有字；套话] 字幕由 Amara.org 社群提供
  第 5 条 0:00:20 [循环重复] 好的
  第 6 条 0:00:22 [循环重复] 好的
  第 7 条 0:00:24 [循环重复] 好的
  第 8 条 0:00:26 [循环重复] 好的
明细见 /tmp/tmpypz3xfme/o/flags.csv、review.txt、report.md
核对通过：回听 6 条，字幕文件未被修改（指纹 fbc2be2fae729d20）
selftest ok

$ python3 scripts/subtitle_halluc.py demo -o hc_demo
已写出示例：hc_demo/sample.srt（9 条）和 hc_demo/silence.txt（2 段静音），内容虚构

$ python3 scripts/subtitle_halluc.py scan hc_demo/sample.srt --silence hc_demo/silence.txt -o hc_out
字幕 9 条，静音 2 段；需要回听 6 条
  套话：2
  循环重复：4
  静音里有字：1
  第 3 条 0:00:06 [套话] 感谢观看，请不吝点赞订阅
  第 4 条 0:00:12 [静音里有字；套话] 字幕由 Amara.org 社群提供
  第 5 条 0:00:20 [循环重复] 好的
  第 6 条 0:00:22 [循环重复] 好的
  第 7 条 0:00:24 [循环重复] 好的
  第 8 条 0:00:26 [循环重复] 好的
明细见 hc_out/flags.csv、review.txt、report.md

$ cat hc_out/flags.csv
cue,time,start,end,flags,text,detail
3,0:00:06,6.10,9.00,套话,感谢观看，请不吝点赞订阅,含常见结尾套话：感谢观看、请不吝点赞、点赞订阅
4,0:00:12,12.00,15.00,静音里有字；套话,字幕由 Amara.org 社群提供,字幕时长 3.0 秒，其中 3.0 秒落在静音区间（100%）；含常见结尾套话：字幕由、Amara.org
5,0:00:20,20.00,22.00,循环重复,好的,同一句连续出现 4 次（第 5 至 8 条）
6,0:00:22,22.10,24.00,循环重复,好的,同一句连续出现 4 次（第 5 至 8 条）
7,0:00:24,24.10,26.00,循环重复,好的,同一句连续出现 4 次（第 5 至 8 条）
8,0:00:26,26.10,28.00,循环重复,好的,同一句连续出现 4 次（第 5 至 8 条）

$ cat hc_out/review.txt
第 3 条  回听 0:00:03 到 0:00:12  套话
第 4 条  回听 0:00:09 到 0:00:18  静音里有字；套话
第 5 条  回听 0:00:17 到 0:00:25  循环重复
第 6 条  回听 0:00:19 到 0:00:27  循环重复
第 7 条  回听 0:00:21 到 0:00:29  循环重复
第 8 条  回听 0:00:23 到 0:00:31  循环重复

$ cat hc_out/report.md
# 字幕幻觉检查报告

字幕 9 条（指纹 fbc2be2fae729d20），静音区间 2 段；需要回听 6 条。
判定线：字幕有 60% 以上落在静音里算“静音里有字”（工作参考值，可用 --ratio 调整）；同一句连续 3 次以上算“循环重复”。

统计：套话 2、循环重复 4、静音里有字 1

- 第 3 条（0:00:06）套话：感谢观看，请不吝点赞订阅
- 第 4 条（0:00:12）静音里有字；套话：字幕由 Amara.org 社群提供
- 第 5 条（0:00:20）循环重复：好的
- 第 6 条（0:00:22）循环重复：好的
- 第 7 条（0:00:24）循环重复：好的
- 第 8 条（0:00:26）循环重复：好的

这只是回听清单：静音检测可能把小声说话当成静音，套话有时确实是原话。请回听原音再决定删不删，脚本不改任何字幕。

$ python3 scripts/subtitle_halluc.py verify hc_demo/sample.srt --silence hc_demo/silence.txt -o hc_out
核对通过：回听 6 条，字幕文件未被修改（指纹 fbc2be2fae729d20）

$ python3 scripts/subtitle_halluc.py transcribe 我的录音.wav -o hc_in --dry-run
wrote hc_in/recognized.srt（9 条，示例字幕）  [dry-run：未调用接口]
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 从头到尾重听一遍 | 只看文字找怪句子 | 本技能 |
|---|---|---|---|
| 能否发现静音里的字幕 | 靠人，很费时 | 看不出 | 对照静音区间自动标出 |
| 能否找出结尾套话 | 靠人 | 容易漏 | 内置词表自动标出 |
| 能否找出同一句循环 | 靠人 | 长字幕里容易漏 | 自动标出起止条号 |
| 是否要上传字幕 | 不涉及 | 看工具 | 不联网，本地处理 |
| 是否改原字幕 | 不涉及 | 可能 | 只读，另写文件 |

## 常见问题（FAQ）

**AI 生成的字幕为什么会凭空多出台词？**
识别模型在静音或音乐段也会输出文字，有时会补出训练数据里常见的句子，所以要和声音对照检查。

**怎么知道字幕是不是模型编的？**
运行 `subtitle_halluc.py scan`，看 `flags.csv` 里被标出的条目，再按 `review.txt` 的时间段回听原音。

**字幕结尾的“点赞订阅”是原话吗？**
不一定。脚本会把含这类套话的条目标出来，回听确认：原话就保留，没人说过就删除。

**同一句话循环刷好几条怎么办？**
`scan` 会把连续三次以上相同的条目标成“循环重复”，回听后保留真正说过的那一次即可。

**静音区间怎么得到？**
可以手写，也可以用 ffmpeg 的 silencedetect 滤镜生成日志，直接交给 `--silence`。

**它会自动删掉可疑字幕吗？**
不会。脚本只读字幕，只给回听清单，删不删由你听过原音后决定。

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

- 静音检测有误差，小声说话可能被当成静音，所以结果只是回听清单。
- 套话词表有限，识别不出的套话需要你自己回听发现。
- 同一句循环只比较相邻条目。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）。
- 示例字幕和静音区间是虚构的。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-dropout-check：找有声音却没字幕的空档
- subtitle-repeat-clean：清理字幕里相邻的重复条
- subtitle-noise-clean：清理音效类字幕条
- subtitle-edit-diff：对比原始字幕和改稿
- subtitle-acceptance-sheet：交付前给字幕做体检

**关键词**：字幕幻觉检查、AI字幕凭空多出台词、语音识别幻觉、字幕静音段有字、subtitle hallucination
