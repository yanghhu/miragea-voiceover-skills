---
name: "subtitle-repair"
description: "字幕修复、SRT 修复技能：给手里有打不开、乱码、编号错乱、时间重叠或带空条的 SRT 字幕的人用（自动字幕下载后、识别结果、网上下的字幕、手工改乱的文件），解决“剪辑软件导入报错”“平台上传提示格式不对”“字幕显示成乱码”“两条字幕叠在一起”的问题；`check` 只读不改，逐条列出编号不对、空条、开始晚于结束、与上一条重叠、顺序颠倒、重复条以及显示过久或单行过长；`fix` 宽松读取（带 BOM、CRLF、点号毫秒、缺小时、单横线箭头、条间缺空行、GB18030 编码）后写出 repaired.srt：按开始时间排序、删空条和重复条、倒挂的开始结束对调、重叠处把前一条结束提前、编号重排、标准时间码、UTF-8，并写 fix_report.md 记录每一项改动，写出后回读核对条数、文字和时间。它不改措辞、不翻译、不猜读不出的时间，过长的条只报告；不会判断字幕内容是否正确，也不能修复内容缺失的字幕。`transcribe` 可用官方客户端的识别能力先生成 SRT。本地只用 Python 3.9+ 标准库，无需显卡，可用内置的故意写坏的示例离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Subtitle repair: read a broken SRT, list problems, write a clean one with a change report."
version: "1.0.0"
display_name: "字幕修复｜SRT打不开·编号错乱·时间重叠·乱码"
display_name_en: "Subtitle Repair · Broken SRT, Overlaps, Garbled Text"
description_zh: "字幕修复：把打不开、乱码、编号错乱、时间重叠或有空条的SRT字幕读出来逐项列出问题，再写出排好序、重新编号、重叠已让开的干净字幕和改动清单，回读核对，无需显卡，可离线试跑。"
description_en: "Subtitle repair: read a damaged SRT, list every problem, and write a clean one with sorted cues, new numbers and overlaps resolved, plus a change report. Garbled text to UTF-8, offline demo, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕修复", "SRT修复", "字幕打不开", "字幕乱码", "字幕时间重叠", "字幕编号错乱", "SRT导入报错", "自动字幕整理", "fix broken srt", "srt file repair", "subtitle overlap fix", "srt garbled characters", "renumber srt"]
---

# 字幕修复

![字幕修复：把有问题的 SRT 读出来、列问题、写出干净字幕](assets/cover.png)

字幕修复是把有问题的 SRT 字幕文件整理干净的本地技能：给手里有打不开、乱码、编号错乱、时间重叠或带空条字幕的人用，解决剪辑软件导入报错、平台上传提示格式不对、字幕叠在一起的问题，宽松读取后逐项列出问题，再写出排好序、重新编号、重叠已让开的新字幕和改动清单。

## 一句话定义

字幕修复 = 一份有问题的 SRT → `subtitle_repair.py check` 逐条列出问题 → `fix` 宽松读取并写出 `repaired.srt`（排序、去空条和重复条、重叠让开、编号重排、标准时间码、UTF-8）和 `fix_report.md`（每一项改动）→ 回读核对条数、文字和时间。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做视频的剪辑师 | 剪辑软件导入字幕报错，或导入后两条字幕叠在一起 |
| 从平台下载过自动字幕的人 | 下载下来的 SRT 编号乱、有空条、毫秒用了点号，上传别处提示格式不对 |
| 用识别结果的人 | 识别出的字幕有时间重叠或重复条，要先清理再交付 |
| 手工改过字幕的人 | 改着改着编号乱了、顺序错了、开始和结束写反了 |
| 拿到旧字幕的人 | 老文件是 GBK 或 GB18030 编码，在新软件里显示成乱码 |

和同类技能的分工：字幕格式转换技能负责 SRT、VTT、ASS、LRC 互转；字幕断句技能按字数重排；字幕不同步检查技能对声音时间；转写校对技能改错字；**字幕修复专管文件本身的毛病：读得出来、排得整齐、时间不打架**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份有问题的 SRT（UTF-8 或 GB18030） | 屏幕上逐条列出的问题清单（`check` 只读不改） |
| 同一份字幕 | `repaired.srt`：排好序、编号 1 到 N、标准时间码、UTF-8 无 BOM |
| 同一份字幕 | `fix_report.md`：发现的问题、每一项改动、修复后仍需人工看的条 |
| 音视频文件 | `transcribe` 生成 `transcript.srt`（需要 Key） |

## 规则说明

- **宽松读取**：以时间轴行（两个时间中间是 `-->`，也认单横线箭头）作为一条字幕的开头；前一行如果只是数字就当作编号；认带点号的毫秒、缺小时的时间、一位数的分秒；去掉简单的粗体、字体标签。
- **检查项**：编号不是 1、2、3 顺序；没有文字；开始晚于结束；时长为零；与上一条重叠；开始时间早于上一条；与上一条文字和时间完全相同；显示超过 `--max-sec` 秒（默认 10）；单行超过 `--max-chars` 个字符（默认 84）。后两项的默认值只是经验起点，请按你的平台和视频调整。
- **修复动作**：删除空条；开始结束写反的对调；按开始时间排序；删除完全重复的相邻条；重叠处把前一条的结束提前到后一条的开始（可用 `--min-gap` 留出间隔）；编号重排；写成标准 `00:00:00,000`。
- **不做的事**：不改措辞、不翻译、不猜读不出的时间（读不出的条会在报告里列出行号并不收入）；显示过久和行过长只报告，不自动改。
- **回读核对**：写出后重新读一遍，核对条数、文字和时间与保留的内容一致，不一致就报错。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_repair.py selftest
python3 scripts/subtitle_repair.py demo -o repair_demo
python3 scripts/subtitle_repair.py check repair_demo/broken.srt
python3 scripts/subtitle_repair.py fix repair_demo/broken.srt -o repair_out
```

换成自己的字幕：把 `repair_demo/broken.srt` 换成你的文件路径。`check` 和 `fix` 只处理本地文件，不联网；只有 `transcribe` 调用识别接口，需要 Key。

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
python3 scripts/miragea_audio.py capabilities
```

## 分步工作流

![字幕修复工作流](assets/workflow.png)

1. **拿到字幕**：已有文件直接用；只有音视频时先 `transcribe` 生成。
2. **check**：看问题清单，心里有数，原文件不会被改动。
3. **fix**：写出 `repaired.srt` 和 `fix_report.md`，先读报告里每一项改动是否都能接受。
4. **看遗留项**：报告最后列出显示过久、行过长等只报告不改的条，在字幕里手工处理。
5. **导入使用**：把 `repaired.srt` 导入剪辑软件或上传平台；原文件保留，不覆盖。

示例命令清单见 `examples/notes.txt`：

```text
# 字幕修复之后：常见的下一步命令示例
# 1) 先检查，不改文件（把 10 秒和 84 字符换成你的标准）：
python3 scripts/subtitle_repair.py check 字幕.srt --max-sec 8 --max-chars 40
# 2) 修复，重叠处让出 0.04 秒间隔：
python3 scripts/subtitle_repair.py fix 字幕.srt -o repair_out --min-gap 0.04
# 3) 看改动清单：
cat repair_out/fix_report.md
# 4) 字幕太长要重排：用同系列的字幕断句技能
#    python3 scripts/subtitle_reflow.py check repair_out/repaired.srt
# 5) 命令行里查识别接口的限制：
python3 scripts/miragea_audio.py capabilities
```

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这个字幕导入剪映报错” | `check` 看问题，`fix` 写出干净文件 |
| “字幕在播放器里是乱码” | `fix` 读取 GB18030 并写成 UTF-8 |
| “两条字幕叠在一起” | `check` 找出重叠条，`fix` 让开重叠 |
| “编号乱了，帮我重排” | `fix` 排序并重编号 |
| “只有视频，没有字幕” | 先 `transcribe` 生成 SRT，再 `check` 和 `fix` |

## dry-run 实际输出

```text
$ python3 scripts/subtitle_repair.py selftest
selftest ok

$ python3 scripts/subtitle_repair.py demo -o repair_demo
wrote repair_demo/broken.srt（故意写坏的示例字幕）

$ python3 scripts/subtitle_repair.py check repair_demo/broken.srt
编码 UTF-8（带 BOM）；读到 7 条字幕
  第 2 条 编号：写的是 1，应为 2
  第 2 条 重叠：与上一条重叠 0.200 秒
  第 3 条 编号：写的是 空，应为 3
  第 3 条 时间倒挂：开始 00:00:07,000 晚于结束 00:00:06,000
  第 4 条 编号：写的是 9，应为 4
  第 4 条 空条：没有文字
  第 5 条 编号：写的是 4，应为 5
  第 6 条 编号：写的是 5，应为 6
  第 6 条 重叠：与上一条重叠 2.500 秒
  第 6 条 重复：与上一条文字和时间完全相同
  第 7 条 编号：写的是 6，应为 7
问题 11 处

$ python3 scripts/subtitle_repair.py fix repair_demo/broken.srt -o repair_out
OK 回读核对：5 条，文字和时间一致
发现问题 11 处，改动 5 项，修复后剩余可疑 0 处
  原第 3 条开始结束对调
  删除空条（原第 4 条，00:00:08,000）
  删除与上一条完全重复的字幕（00:00:10,000）
  原第 1 条结束 00:00:03,000 提前到 00:00:02,800（让出重叠）
  原第 2 条结束 00:00:06,400 提前到 00:00:06,000（让出重叠）
已写入 repair_out/repaired.srt、repair_out/fix_report.md

$ cat repair_out/repaired.srt
1
00:00:00,500 --> 00:00:02,800
大家好，欢迎收看今天的视频。

2
00:00:02,800 --> 00:00:06,000
这一期讲怎么修好打不开的字幕文件。

3
00:00:06,000 --> 00:00:07,000
这一条的开始和结束写反了。

4
00:00:10,000 --> 00:00:12,500
先看编号，再看时间。

5
00:00:13,000 --> 00:00:15,500
最后导出干净的 SRT。

$ cat repair_out/fix_report.md
# 字幕修复报告

原文件编码 UTF-8（带 BOM）；读到 7 条，修复后 5 条。

## 发现的问题（11 处）

- 第 2 条 编号：写的是 1，应为 2
- 第 2 条 重叠：与上一条重叠 0.200 秒
- 第 3 条 编号：写的是 空，应为 3
- 第 3 条 时间倒挂：开始 00:00:07,000 晚于结束 00:00:06,000
- 第 4 条 编号：写的是 9，应为 4
- 第 4 条 空条：没有文字
- 第 5 条 编号：写的是 4，应为 5
- 第 6 条 编号：写的是 5，应为 6
- 第 6 条 重叠：与上一条重叠 2.500 秒
- 第 6 条 重复：与上一条文字和时间完全相同
- 第 7 条 编号：写的是 6，应为 7

## 做了哪些改动

- 原第 3 条开始结束对调
- 删除空条（原第 4 条，00:00:08,000）
- 删除与上一条完全重复的字幕（00:00:10,000）
- 原第 1 条结束 00:00:03,000 提前到 00:00:02,800（让出重叠）
- 原第 2 条结束 00:00:06,400 提前到 00:00:06,000（让出重叠）

## 修复后仍需人工看的（只报告，不改）

- 无

$ python3 scripts/subtitle_repair.py transcribe --dry-run -o demo_in
wrote demo_in/transcript.srt（4 条，示例字幕）  [dry-run：未调用接口]
```

示例字幕由 `demo` 命令写出，里面故意放了编号重复、时间倒挂、空条、重复条和重叠；换成自己的字幕后以你的文件为准。

## 和常见做法的区别

| 对比项 | 用文本编辑器手改 | 直接用格式转换工具 | 本技能 |
|---|---|---|---|
| 一次找出所有问题 | 靠肉眼逐条看 | 多数只在报错时停下 | `check` 一次列全 |
| 处理乱码编码 | 要自己试编码 | 不一定识别 | 自动尝试 UTF-8 和 GB18030 |
| 记录改了什么 | 没有记录 | 没有记录 | `fix_report.md` 逐项记录 |
| 改完是否一致 | 不知道 | 不知道 | 回读核对条数、文字和时间 |

## 常见问题（FAQ）

**SRT 字幕文件打不开或导入报错怎么办？**
先运行 `check` 看是编号、时间码还是编码的问题，再运行 `fix` 写出标准格式的 `repaired.srt`，用新文件重新导入。

**字幕显示成乱码怎么修？**
老字幕常是 GBK 或 GB18030 编码。`fix` 会在 UTF-8 读不了时改用 GB18030 读取，并写成 UTF-8。如果两种都不是，脚本会提示你另存为 UTF-8。

**两条字幕时间重叠怎么办？**
`fix` 把前一条的结束提前到后一条的开始，可用 `--min-gap` 留出间隔；改动会写进 `fix_report.md`，请确认前一条还够读完。

**SRT 编号乱了怎么重新编号？**
`fix` 先按开始时间排序，再从 1 开始连续编号；原编号不保留。

**YouTube 或剪辑软件导出的自动字幕可以直接修吗？**
可以，只要是 SRT 文本文件。本技能只整理文件格式和时间冲突，不判断字幕内容对不对，错字请另做校对。

**会改我的字幕文字吗？需要 Key 吗？**
不会改措辞，也不翻译；只有空条会被删除，完全重复的相邻条会合并为一条。`check` 和 `fix` 不需要 Key，不联网，不需要显卡；只有 `transcribe` 需要 Key，按账号规则计费。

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

- 只处理 SRT 文本；VTT、ASS 请先用字幕格式转换技能转成 SRT。
- 读不出时间的条会被排除并在报告里列出行号，不会替你猜时间。
- 重叠让开后前一条显示变短，请确认还读得完；显示过久和行过长只报告，不自动改。
- 不判断内容是否正确；识别字幕的错字需要人工或转写校对。AI 生成的配音和字幕请按平台要求做好标识。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Subtitle repair**: `subtitle_repair.py check` lists numbering errors, empty cues, reversed times, overlaps, out-of-order and duplicate cues, and overlong cues; `fix` reads a damaged SRT leniently (BOM, CRLF, dot milliseconds, missing hours, GB18030), writes `repaired.srt` (sorted, renumbered, overlaps resolved, UTF-8) and `fix_report.md`, then re-reads it to verify. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It never rewrites wording, translates, or guesses unreadable times; overlong cues are only reported.

**关键词**：字幕修复、SRT修复、字幕打不开、字幕乱码、字幕时间重叠、字幕编号错乱、fix broken srt、srt file repair、subtitle overlap fix
