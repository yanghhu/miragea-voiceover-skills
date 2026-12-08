---
name: "subtitle-reflow"
description: "字幕断句、字幕排版、字幕每行字数检查技能：给做短视频、课程、口播和访谈的创作者用，解决“一条字幕塞二三十个字”“一秒要读十几个字”“把数字或英文单词拆成两行”“字幕在屏幕上一闪而过”的问题；`transcribe` 用官方客户端把音视频识别成 SRT（`--dry-run` 给出示例长句字幕）；`check` 按你设的每行字数、行数、语速、最短和最长显示时间逐条检查，列出哪一条哪一行有问题；`reflow` 保持文字和整体时间不变，在标点处优先断行，不拆英文单词和数字，每条最多两行（可调），按宽度比例重新分配时间，写出 `subtitles_reflow.srt` 和 `reflow_report.md` 前后对照报告；语速太快这类断句解决不了的问题会单独列出，提示删字或延长显示。不改一个字、不翻译、不做画面对齐，中文按字不分词，限值是你自己的设置而不是平台规定。本地只用 Python 3.9+ 标准库，无需显卡，`--dry-run` 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Subtitle line breaking: check line length and reading speed, reflow an SRT without changing a word."
version: "1.0.0"
display_name: "字幕断句｜字幕排版·每行字数检查·语速检查"
display_name_en: "Subtitle Line Breaking · Reflow and Check"
description_zh: "字幕断句：把过长的字幕按每行字数和行数重新断句，先检查哪几条一行太长、语速太快或显示太短，再生成排好行的新字幕和对照报告，标点处优先断开，不拆英文单词和数字，无需显卡，可离线试跑。"
description_en: "Subtitle line breaking: check an SRT for lines that are too long, too many lines, reading speed that is too fast or cues shown too briefly, then reflow it into short lines that break at punctuation and never split an English word or a number. Standard library, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕断句", "字幕排版", "字幕每行字数", "字幕太长怎么拆", "字幕语速检查", "SRT断句", "字幕换行", "subtitle line breaking", "subtitle reflow", "SRT line length checker", "subtitle reading speed", "split long subtitles"]
---

# 字幕断句

![字幕断句：检查每行字数和语速，在标点处重新断行，文字一字不改](assets/cover.png)

字幕断句是把过长的字幕重新排成短行的技能：给做短视频、课程、口播和访谈的创作者用，解决一条字幕塞二三十个字、一秒要读十几个字、数字和英文单词被拆开的问题，先按每行字数、行数、语速检查，再在标点处断行并重新分配时间，一个字都不改，无需显卡。

## 一句话定义

字幕断句 = 一份 SRT 字幕 → `subtitle_reflow.py check` 按每行字数、行数、语速、显示时间逐条检查 → `subtitle_reflow.py reflow` 在标点处断行并重新分配时间 → `subtitles_reflow.srt` 加 `reflow_report.md` 前后对照。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 短视频创作者 | 识别出来的字幕一条几十个字，竖屏上三行挤满，想按“每行最多 16 个字、最多两行”重排 |
| 课程和口播制作 | 讲课字幕断在“一二三”“12345”中间，读起来别扭，想让数字和英文单词保持完整 |
| 访谈和会议视频 | 语速快的片段字幕一闪而过，想先找出是哪几条，再决定删字还是延长显示 |
| 双语或外语视频 | 英文行较长，想按“字母算半个字宽”统一控制每行宽度 |
| 剪辑交付前自查 | 导出前跑一遍 `check`，把超长行、重叠、过短显示列成清单 |

和同类技能的分工：旁白字幕对齐解决的是“配音和字幕的时间对不对”；字幕生成解决的是“从音视频得到字幕”；**字幕断句解决的是“已有字幕每条怎么分行、一条放多少字”**，不重新识别，也不改字。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 任意 UTF-8 的 SRT 字幕文件（自己的，或 `transcribe` 识别出来的） | `subtitles_reflow.srt`：断句后的新字幕，每条最多两行（可调），时间按宽度比例分配 |
| `--max-chars`、`--max-lines`、`--max-cps`、`--min-dur`、`--max-dur` | 终端里的逐条检查结果；断句改不了的语速问题单独列出 |
| `--strip-punct`（可选） | 去掉每行末尾的逗号句号，`reflow_report.md` 给出前后对照 |

## 宽度怎么算

- 一个汉字或全角标点算 1，字母、数字和半角标点算 0.5，所以 `--max-chars 16` 约等于 16 个汉字或 32 个英文字母。
- 默认值是 16、2 行、每秒 9、最短 1 秒、最长 7 秒，只是脚本的初始设置，不是任何平台的规定；请按你要发布的平台或剪辑软件的要求改。
- 中文只按字符数断，不做分词，所以偶尔会把一个词拆在两行；标点处优先断开能减少这种情况。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_reflow.py selftest
python3 scripts/subtitle_reflow.py transcribe --dry-run -o test
python3 scripts/subtitle_reflow.py check test/transcript.srt ; echo "退出码 $?"
python3 scripts/subtitle_reflow.py reflow test/transcript.srt -o test --strip-punct
python3 scripts/subtitle_reflow.py check test/subtitles_reflow.srt
cat test/reflow_report.md
```

换成自己的字幕：已有 SRT 就直接 `check` 和 `reflow`，不需要 Key。只有从音视频识别字幕才要调用接口，需要 Key。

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
python3 scripts/subtitle_reflow.py transcribe 我的视频.mp4 -o sub_out
python3 scripts/subtitle_reflow.py check sub_out/transcript.srt --max-chars 14
python3 scripts/subtitle_reflow.py reflow sub_out/transcript.srt -o sub_out --max-chars 14
python3 scripts/subtitle_reflow.py check sub_out/subtitles_reflow.srt --max-chars 14
```

## 分步工作流

![字幕断句工作流](assets/workflow.png)

1. **拿到 SRT**：用自己已有的字幕，或 `transcribe` 把音视频识别成 `transcript.srt`。
2. **定限值**：按发布平台的要求设 `--max-chars`、`--max-lines`、`--max-cps`。
3. **check**：看哪几条哪一行超长、有几行、语速多快、显示多久；先知道问题在哪。
4. **reflow**：在标点处优先断行，不拆英文单词和数字，每条最多 `--max-lines` 行，原条目的时间按宽度比例分给新条目。
5. **再 check**：对 `subtitles_reflow.srt` 再检查一次，行宽和重叠错误应该是 0。
6. **处理提醒**：语速太快、显示太短是断句解决不了的，要么删字，要么延长显示时间，报告里会列出是哪几条。
7. **导入剪辑软件**：把 `subtitles_reflow.srt` 导入，再抽几条对照画面看一眼。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这个字幕太长了帮我拆一下” | `check` 看问题，再 `reflow` |
| “每行最多 14 个字，最多两行” | `--max-chars 14 --max-lines 2` |
| “哪几条字幕语速太快” | `check`，看“语速”的提醒 |
| “去掉每行末尾的逗号句号” | `reflow --strip-punct` |
| “把视频先识别成字幕再排版” | `transcribe`，再 `check` 和 `reflow` |
| “先别联网” | `transcribe --dry-run`，或直接对已有 SRT 操作 |

## dry-run 实际输出

```text
$ python3 scripts/subtitle_reflow.py selftest
selftest ok

$ python3 scripts/subtitle_reflow.py transcribe --dry-run -o test
wrote test/transcript.srt（7 条，示例长句字幕）  [dry-run：未调用接口]

$ python3 scripts/subtitle_reflow.py check test/transcript.srt ; echo "退出码 $?"
共 7 条字幕（每行上限 16，最多 2 行，语速上限 9/秒）
错误：第 1 条（00:00:00） 第 1 行宽度 43.0，超过每行上限 16：大家好，欢迎来到今天的视频，这一期我们来聊一聊新
错误：第 3 条（00:00:09） 第 1 行宽度 37.0，超过每行上限 16：很多人把整段话放进一条字幕里，一行塞二三十个字，
错误：第 4 条（00:00:16） 第 1 行宽度 28.0，超过每行上限 16：Today we use the Subtitl
错误：第 5 条（00:00:19） 第 1 行宽度 27.0，超过每行上限 16：第二个问题是语速太快，一秒钟要读十几个字，根本跟
错误：第 6 条（00:00:21） 第 1 行宽度 47.0，超过每行上限 16：第三个问题是断句位置不对：把“一二三四五”拆成两
错误：第 7 条（00:00:29） 第 1 行宽度 30.0，超过每行上限 16：好了，今天先到这里，记得把字幕检查一遍再导出，我
提醒：第 4 条（00:00:16） 语速 9.3/秒，高于 9（宽度 28.0，显示 3.0 秒）：需要删字或延长显示时间
提醒：第 5 条（00:00:19） 语速 16.9/秒，高于 9（宽度 27.0，显示 1.6 秒）：需要删字或延长显示时间
提醒：第 6 条（00:00:21） 显示 7.5 秒，长于 7 秒，可以拆开
共 6 个错误、3 条提醒；可用 reflow 重新断句
退出码 1

$ python3 scripts/subtitle_reflow.py reflow test/transcript.srt -o test --strip-punct
原 7 条 → 11 条；错误 6 → 0；提醒 3 → 2
wrote test/subtitles_reflow.srt 和 test/reflow_report.md

$ python3 scripts/subtitle_reflow.py check test/subtitles_reflow.srt
共 11 条字幕（每行上限 16，最多 2 行，语速上限 9/秒）
提醒：第 6 条（00:00:16） 语速 9.2/秒，高于 9（宽度 27.5，显示 3.0 秒）：需要删字或延长显示时间
提醒：第 7 条（00:00:19） 语速 15.6/秒，高于 9（宽度 25.0，显示 1.6 秒）：需要删字或延长显示时间
没有错误，另有 2 条提醒

$ cat test/reflow_report.md
# 字幕断句报告

- 设置：每行上限 16，最多 2 行，语速上限 9/秒，最短 1 秒，最长 7 秒
- 原字幕 7 条 → 断句后 11 条
- 错误：6 → 0；提醒：3 → 2

## 需要你处理的提醒（断句改不了）
- 第 6 条（00:00:16） 语速 9.2/秒，高于 9（宽度 27.5，显示 3.0 秒）：需要删字或延长显示时间
- 第 7 条（00:00:19） 语速 15.6/秒，高于 9（宽度 25.0，显示 1.6 秒）：需要删字或延长显示时间

## 断句前后对照（前 8 条）

- 原：大家好，欢迎来到今天的视频，这一期我们来聊一聊新手第一次做短视频字幕最容易踩的几个坑。（00:00:00）
- 原：先看第一个问题。（00:00:07）
- 原：很多人把整段话放进一条字幕里，一行塞二三十个字，观众还没读完画面就切走了。（00:00:09）
- 原：Today we use the Subtitle Editor v2.0 to fix long lines.（00:00:16）
- 原：第二个问题是语速太快，一秒钟要读十几个字，根本跟不上。（00:00:19）
- 原：第三个问题是断句位置不对：把“一二三四五”拆成两行，或者把一个英文单词劈成两半，读起来非常别扭。（00:00:21）
- 原：好了，今天先到这里，记得把字幕检查一遍再导出，我们下期再见。（00:00:29）

说明：只改行和条目的划分，文字一字未改；时间按每条宽度比例分配。
```

dry-run 的示例字幕是脚本里写好的几句话，只用来演示命令；换成你自己的字幕后，结果以你的文件为准。

## 和常见做法的区别

| 对比项 | 剪辑软件里手动拆 | 自动识别后直接用 | 本技能 |
|---|---|---|---|
| 找问题 | 一条条看 | 不检查 | `check` 逐条列出超长、过快、过短、重叠 |
| 断句位置 | 靠眼睛 | 按识别分段，常常过长 | 标点处优先断，不拆英文单词和数字 |
| 时间 | 手动拖 | 保持原样 | 按宽度比例重新分配，总时间不变 |
| 文字 | 可能顺手改 | 不变 | 一字不改，报告里有前后对照 |

## 常见问题（FAQ）

**字幕一行最多放多少个字合适？**
没有统一标准，不同平台和画面比例要求不同。本技能默认每行 16 个字宽、最多两行，只是初始值，可用 `--max-chars` 和 `--max-lines` 改成你发布平台要求的数字。

**字幕太长怎么拆成两行？**
对 SRT 运行 `reflow`：它会在逗号、句号等标点处优先断行，行满了才强制断开，再把一条拆成多条，每条最多两行。

**字幕语速太快怎么办？**
先用 `check` 找出是哪几条。断句改不了语速，只能删掉一些字或延长这一条的显示时间，`reflow_report.md` 会单独列出这类条目。

**怎么避免把数字或英文单词拆在两行？**
`reflow` 把连续的字母数字当成一个整体，不会从中间断开，比如 12345、v2.0、Subtitle 都保持完整。

**这个技能会改字幕的文字吗？**
不会。只改每行和每条的划分以及时间，文字一字不改；`--strip-punct` 只去掉每行末尾的逗号和句号，需要时才加。

**中文会不会把一个词拆在两行？**
可能。脚本按字符数断行，不做分词；标点处优先断开能减少，但不能完全避免，导入剪辑软件后建议抽查几条。

**没有 Key 能用吗？需要显卡吗？**
对已有的 SRT 做 `check` 和 `reflow` 不需要 Key，不联网，不需要显卡，只用 Python 标准库。只有 `transcribe` 识别音视频才需要 Key。

**支持哪些 Agent？**
Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等能运行 Python 的 Agent 都能用。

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

- 只改每行和每条的划分以及时间，不改文字、不翻译、不核对字幕内容对不对。
- 中文按字符数断行，不做分词；每行宽度按汉字 1、字母数字 0.5 计算，是近似值，不等于播放器里的实际显示宽度。
- 默认限值是脚本的初始设置，不是平台规定，请按实际发布要求调整。
- 时间按每条的宽度比例分配，不看音频；如果需要和声音逐句对齐，请用旁白字幕对齐类技能。
- `transcribe` 的识别结果可能有错字，请自行校对。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Subtitle line breaking**: `subtitle_reflow.py check` tests an SRT for lines wider than your limit, too many lines, reading speed above your limit and cues shown too briefly or too long; `reflow` rebuilds the cues so each fits, breaking after punctuation where it can, never inside an English word or a number, sharing each original cue's time among the new cues by width, and writes `subtitles_reflow.srt` plus a before/after `reflow_report.md`. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It does not change a word and cannot fix a speed that is too fast; those cues are listed for you. Limits are your own settings, not a platform rule.

**关键词**：字幕断句、字幕排版、字幕每行字数、字幕太长怎么拆、字幕语速检查、SRT断句、subtitle line breaking、subtitle reflow、SRT line length checker
