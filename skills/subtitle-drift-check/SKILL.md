---
name: "subtitle-drift-check"
description: "字幕不同步检查、字幕对不上声音技能：给做视频、课程和播客的创作者用，解决“字幕和声音对不上”“越往后越不同步”“字幕整体快了或慢了几秒”的问题；`transcribe` 用官方客户端把音视频识别成带时间的 recognized.srt；`check` 把你的 SRT 或 WebVTT 字幕和识别字幕按文字相近程度逐条配对，算出每条的差值，报告差值中位数、首尾变化，并判断是整体偏移、逐渐漂移、局部错位还是基本对齐，列出偏离清单，写 drift_report.md 和 drift.csv；`fix` 整体平移或按直线校正，写出 fixed_subs.srt 并打印残余差值。识别时间是估计值，结论需要抽查；只读 UTF-8 的 SRT 和 WebVTT，不改文字、不翻译、不拆分合并字幕、不看画面。本地只用 Python 3.9+ 标准库，无需显卡，`--dry-run` 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Subtitle sync check: measure subtitle drift against the audio and fix an offset or gradual drift."
version: "1.0.0"
display_name: "字幕不同步检查｜字幕对不上声音·整体偏移·逐渐漂移"
display_name_en: "Subtitle Sync Check · Offset and Drift Fix"
description_zh: "字幕不同步检查：把你的字幕和音视频识别出的时间逐条比对，量出差多少秒，判断是整体偏移、越往后越漂移还是局部错位，并写出平移或直线校正后的字幕，打印残余差值，无需显卡，可离线试跑。"
description_en: "Subtitle sync check: compare your subtitles with the timing recognised from the audio, measure the difference per cue, tell a constant shift from gradual drift or local errors, and write a corrected file. Standard library, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕不同步检查", "字幕对不上声音", "字幕越往后越不同步", "字幕整体偏移", "字幕时间轴校正", "字幕漂移", "字幕提前或延后", "subtitle out of sync", "subtitle drift", "fix subtitle timing", "subtitle offset", "srt timing"]
---

# 字幕不同步检查

![字幕不同步检查：字幕与声音差多少、是整体偏移还是越往后越偏](assets/cover.png)

字幕不同步检查是量出字幕和声音差多少的技能：给做视频、课程和播客的创作者用，解决字幕对不上声音、越往后越不同步的问题，把你的字幕和音视频识别出的时间逐条比对，判断是整体偏移、逐渐漂移还是局部错位，再平移或按直线校正，本地运行无需显卡。

## 一句话定义

字幕不同步检查 = 你的字幕文件 + `subtitle_drift.py transcribe` 从音视频识别出的时间 → `subtitle_drift.py check` 逐条比对文字相近的字幕，量出“我的字幕比声音早或晚多少秒”并判断是整体偏移、逐渐漂移还是局部错位 → `subtitle_drift.py fix` 按判断整体平移或按直线校正，写出 `fixed_subs.srt`。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 视频创作者 | 剪辑后字幕和声音对不上，想先知道差多少、是不是越往后越严重，再决定怎么修 |
| 字幕翻译和校对者 | 拿到外部字幕文件，需要在发布前快速确认时间有没有跑偏 |
| 课程和播客制作者 | 配音改稿或换了片头之后，旧字幕整体错位 |
| 做二次剪辑的人 | 视频换了帧率或裁掉开头，字幕越往后越对不上 |
| 字幕审核 | 抽检一批视频，只想知道哪几条偏离趋势，需要回听 |

和同类技能的分工：旁白字幕对齐管“自己用技能配音时配音和字幕怎么对时间”；字幕断句管一条字幕怎么分行；字幕格式转换管换格式；**字幕不同步检查只回答“已经有的字幕和声音差多少、怎么个差法”**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 你的字幕（UTF-8 的 SRT 或 WebVTT）和同一段音视频识别出的 `recognized.srt` | `drift_report.md`（差值中位数、首尾变化、判断、偏离清单、未配上清单）、`drift.csv`（每条配上的字幕一行：我的开始、识别开始、差值） |
| `fix` 的 `--mode auto\|offset\|linear` | `fixed_subs.srt`：整体平移或按直线校正后的字幕，终端打印校正后的最大残余差值 |

## 怎么判断

- 脚本把你的每条字幕和识别字幕里文字最相近的一条配对（忽略标点和空格，顺序不能颠倒，相似度低于 `--min-sim` 的不配），差值 = 你的开始时间 减 识别开始时间。
- **整体偏移**：差值大致固定，比如每条都晚 0.8 秒，整体平移就能修。
- **逐渐漂移**：差值从头到尾在变大或变小，多半是帧率或时间基准不一致，按直线校正。
- **局部错位**：大部分对得上，只有几条偏离，平移解决不了，请按清单回听。
- **基本对齐**：差值都在容差（默认 0.30 秒，可用 `--tol` 修改）以内。
- 识别时间本身是估计值，所以结论是线索而不是定论，请抽查几条用耳朵确认。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_drift.py selftest
python3 scripts/subtitle_drift.py transcribe --dry-run -o test
python3 scripts/subtitle_drift.py check examples/drift_demo.txt test/recognized.srt -o test_out
python3 scripts/subtitle_drift.py fix examples/drift_demo.txt test/recognized.srt -o test_fix
```

换成自己的素材：只有识别这一步（`transcribe`）要调用接口、需要 Key；`check` 和 `fix` 只读两份字幕文件，不联网。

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
python3 scripts/subtitle_drift.py transcribe 我的视频.mp4 -o drift_out
python3 scripts/subtitle_drift.py check 我的字幕.srt drift_out/recognized.srt -o drift_out
python3 scripts/subtitle_drift.py fix 我的字幕.srt drift_out/recognized.srt --mode auto -o drift_out
```

## 分步工作流

![字幕不同步检查工作流](assets/workflow.png)

1. **识别时间**：`transcribe` 把音视频识别成 `recognized.srt`，作为声音的时间参照。
2. **逐条配对**：`check` 按文字相近程度把你的字幕和识别字幕配对，保持先后顺序。
3. **量差值**：每条配上的字幕算一个差值，得到中位数和首尾变化。
4. **看判断**：整体偏移、逐渐漂移、局部错位或基本对齐，报告里给出对应建议和偏离清单。
5. **fix 校正**：整体偏移用平移，逐渐漂移用直线校正；终端会打印校正后的最大残余差值。
6. **回听抽查**：在剪辑软件里导入 `fixed_subs.srt`，听第一条、最后一条和清单里的几条。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “字幕和声音对不上，差多少” | `transcribe` 后 `check`，读 `drift_report.md` 回答 |
| “字幕是不是越往后越对不上” | `check`，看判断是否为逐渐漂移和首尾变化 |
| “整体快了半秒，帮我修” | `fix --mode offset` |
| “哪几条有问题” | 读报告里的偏离清单和 `drift.csv` |
| “容差放宽到半秒” | 加 `--tol 0.5` |
| “先别调用接口” | 加 `--dry-run`，或直接用已有的 `recognized.srt` |

## dry-run 实际输出

```text
$ python3 scripts/subtitle_drift.py selftest
selftest ok

$ python3 scripts/subtitle_drift.py transcribe --dry-run -o test
wrote test/recognized.srt（6 条，示例字幕）  [dry-run：未调用接口]

$ python3 scripts/subtitle_drift.py check examples/drift_demo.txt test/recognized.srt -o test_out
配上 6/6 条  差值中位数 +0.85 秒  首尾变化 +0.69 秒
判断：逐渐漂移
偏离趋势超过 0.30 秒：0 条；未配上：0 条
wrote test_out/drift_report.md, drift.csv

$ cat test_out/drift_report.md
# 字幕不同步检查报告

- 我的字幕 6 条，识别字幕 6 条，文字相近并配上 6 条，未配上 0 条
- 差值 = 我的开始时间 减 识别开始时间（正数表示我的字幕比声音晚）
- 差值中位数 +0.85 秒；从第一条到最后一条配上的字幕，差值变化 +0.69 秒（跨 17.2 秒）
- 判断：**逐渐漂移**（容差 0.30 秒）

差值沿视频逐渐变大或变小，多半是帧率或时间基准不一致，用 fix --mode linear 按直线校正。

识别时间本身是估计值，请抽查几条用耳朵确认。

$ python3 scripts/subtitle_drift.py fix examples/drift_demo.txt test/recognized.srt -o test_fix
模式：linear  判断：逐渐漂移  差值中位数 +0.85 秒
校正后，配上的 6 条里最大残余差值 0.00 秒
wrote test_fix/fixed_subs.srt

$ cat test_fix/fixed_subs.srt
1
00:00:00,400 --> 00:00:03,000
大家好，欢迎收看今天的视频

2
00:00:03,400 --> 00:00:06,800
这一期我们聊聊字幕为什么对不上声音

3
00:00:07,200 --> 00:00:10,100
有的是整体快了半秒

4
00:00:10,400 --> 00:00:13,600
有的是越往后越对不上

5
00:00:14,200 --> 00:00:17,000
先量一量，再决定怎么修

6
00:00:17,600 --> 00:00:20,500
好，我们现在就开始
```

dry-run 的示例字幕写在脚本里，`examples/drift_demo.txt` 是故意做成“越往后越晚”的演示字幕，只用来演示命令；换成你自己的字幕后，结果以你的文件为准。

## 示例文件（examples/drift_demo.txt）

```text
1
00:00:00,916 --> 00:00:03,620
大家好，欢迎收看今天的视频

2
00:00:04,036 --> 00:00:07,572
这一期我们聊聊字幕为什么对不上声音

3
00:00:07,988 --> 00:00:11,004
有的是整体快了半秒

4
00:00:11,316 --> 00:00:14,644
有的是越往后越对不上

5
00:00:15,268 --> 00:00:18,180
先量一量，再决定怎么修

6
00:00:18,804 --> 00:00:21,820
好，我们现在就开始
```

## 和常见做法的区别

| 对比项 | 手动拖时间轴 | 字幕编辑软件的整体平移 | 本技能 |
|---|---|---|---|
| 先量再修 | 靠耳朵反复试 | 靠耳朵反复试 | 先量出每条差值，再决定怎么修 |
| 越往后越偏 | 逐段手调 | 平移修不好 | 能判断逐渐漂移，按直线校正 |
| 局部错位 | 要通篇听 | 要通篇听 | 报告列出偏离趋势的几条 |
| 结果可复核 | 无 | 无 | `drift.csv` 留每条差值，`fix` 打印残余差值 |

## 常见问题（FAQ）

**字幕和声音对不上怎么办？**
先运行 `transcribe` 和 `check`，看判断：整体偏移用 `fix --mode offset`，逐渐漂移用 `fix --mode linear`，局部错位按报告清单回听逐条改。

**字幕越往后越不同步是什么原因？**
最常见是字幕和视频的帧率或时间基准不一致，差值会随时间线性变大。`check` 会报告首尾变化，判断为逐渐漂移后用直线校正。

**字幕整体快了或慢了几秒怎么一次调好？**
`check` 给出差值中位数，`fix --mode offset` 按中位数整体平移，终端会打印校正后的最大残余差值。

**怎么检查一份外部字幕有没有跑偏？**
对同一段音视频先 `transcribe`，再 `check 外部字幕 recognized.srt`；差值都在容差内就是基本对齐，不用修。

**为什么有些字幕没配上？**
识别漏字或字幕改过文字时，相似度低于 `--min-sim`（默认 0.5）就不配对，报告会列出序号，`fix` 对这些条按同一规则校正时间。至少要配上 3 条才能判断。

**识别出来的时间准吗？**
识别时间是估计值，可能有零点几秒误差，所以默认容差 0.30 秒；结论请抽查几条用耳朵确认。

**需要 Key 吗？需要显卡吗？哪些 Agent 能用？**
`check` 和 `fix` 不需要 Key，不联网；只有 `transcribe` 识别音视频要 Key。不需要显卡，只用 Python 标准库。Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等能运行 Python 的 Agent 都能用。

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

- 只读 UTF-8 的 SRT 和 WebVTT；其他格式先用字幕格式转换技能转成 SRT。
- 两份字幕必须来自同一段音频，且至少有 3 条文字相近；文字差别太大时无法配对。
- 只用每条字幕的开始时间量差值，不判断结束时间合不合理，也不看画面。
- 不改字幕文字，不拆分或合并字幕条，不翻译；`fix` 只改时间。
- 校正按“整体平移”或“一条直线”两种模型，局部错位需要人工处理。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Subtitle sync check**: `subtitle_drift.py transcribe MEDIA` recognises the audio into `recognized.srt`; `check MY_SUBS recognized.srt` matches each of your cues to the recognised cue with the most similar text, measures your start minus the recognised start, and reports the median difference, the change from first to last cue and a verdict: constant shift, gradual drift, local errors or aligned. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- `fix --mode auto|offset|linear` writes `fixed_subs.srt` and prints the largest remaining difference. Recognised timing is an estimate; spot-check by ear. SRT and WebVTT only, no text edits.

**关键词**：字幕不同步检查、字幕对不上声音、字幕越往后越不同步、字幕整体偏移怎么调、字幕时间轴校正、subtitle out of sync、subtitle drift、fix subtitle timing
