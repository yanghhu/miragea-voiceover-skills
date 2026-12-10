---
name: "dub-script-from-srt"
description: "字幕转配音稿、SRT 整理成配音文案的技能：给拿到一份字幕文件、想直接做配音的短视频创作者、短剧译配人员和课程制作者用，解决“字幕里夹着标记和音效提示不能直接念”“一句话被拆成两三条字幕配出来语气断断续续”“不知道每句配音有多少时间”的问题；`check` 列出字幕里的 HTML 标记、音乐和音效提示、说话人标签，以及没在句末停住的字幕条；`build` 清理这些内容后，把断在句中的相邻字幕合并成整句，导出 script.md 配音稿、带槽位和粗估朗读秒数的 dub_lines.csv、按句重排的 dub_script.srt 和 script_report.md；`transcribe` 可用官方客户端的识别能力先把音视频转成 SRT。它不改写、不翻译、不缩句，朗读秒数只是按字数的粗估，不调用配音接口，要逐句配音时用官方客户端的 generate。本地只用 Python 3.9+ 标准库，无需显卡，可离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Subtitle to dub script: clean an SRT into whole-sentence lines with slots, ready for voicing."
version: "1.0.0"
display_name: "字幕转配音稿｜SRT清理成整句稿·合并断句·去音效提示"
display_name_en: "Subtitle to Dub Script · Clean Sentence Lines from SRT"
description_zh: "字幕转配音稿：把SRT字幕清理成整句配音稿，去掉标记、音效提示和说话人标签，合并断在句中的字幕条，导出带槽位的稿件表和按句字幕，用账号里的角色配音，本地无需显卡可离线试跑。"
description_en: "Subtitle to dub script: clean an SRT into whole-sentence lines for voicing, remove tags, sound-effect notes and speaker labels, join cues that stop mid-sentence, and export a slot table and per-sentence subtitles. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕转配音稿", "SRT转配音文案", "字幕合并整句配音", "字幕去音效提示", "字幕去说话人标签", "字幕断句合并配音", "字幕文件直接配音", "SRT to voiceover script", "subtitle to dubbing script", "merge split subtitle lines for TTS", "remove sound cues from SRT", "clean SRT for text to speech"]
---

# 字幕转配音稿

![字幕转配音稿：脏字幕清理成整句配音稿](assets/cover.png)

字幕转配音稿是配音前的文稿整理技能：给拿到字幕文件、想直接配音的短视频创作者、译配人员和课程制作者用，解决字幕里夹着标记和音效提示、一句话被拆成几条字幕、不知道每句有多少时间的问题，在本地把 SRT 清理并合并成整句配音稿，导出带槽位的稿件表和按句字幕，不联网、无需显卡。

## 一句话定义

字幕转配音稿 = 一份 SRT 字幕（可能夹着标记、音效提示、说话人标签，一句话被拆成几条）→ `dub_script.py build` 在本地清理并合并成整句 → 得到每句一行、带开始结束时间和槽位的配音稿，再交给配音。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 短视频和口播创作者 | 手里有视频的字幕，想换一个声音重新配一遍，但字幕里有音乐标记和样式标记，不能直接念 |
| 短剧和视频译配人员 | 拿到译好的 SRT，一句话被拆成两三条，逐条配音语气会断断续续 |
| 课程和培训视频制作者 | 讲稿只存在字幕里，要先整理成完整的句子才方便逐句配音和改稿 |
| 用识别结果做配音的人 | 先用 `transcribe` 把音视频转成 SRT，再整理成可朗读的文稿 |
| 想知道每句有多少时间的人 | 稿件表里有槽位秒数和粗估朗读秒数，偏紧的句子会被标出 |

和同类技能的分工：字幕断句技能是把长字幕拆短以便阅读；字幕格式转换技能负责 SRT、VTT、ASS、LRC 互转；时间轴配音技能从带时间的台词表直接生成配音；**字幕转配音稿站在配音之前，方向相反：把拆碎的字幕合成整句，并清掉不该念出来的内容**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 字幕 | `script.md`：每句一行，写明序号、开始、结束和文字 |
| 字幕里的 HTML 标记、ASS 标记 | 清理后不出现在配音稿里 |
| `[背景音乐]`、`♪`、`（掌声）` 这类整条提示 | 整条丢弃，数量写进报告 |
| `[旁白]` 或 `NAME:` 开头的说话人标签、行首破折号 | 去掉标签，只留要念的文字 |
| 没在句末停住的相邻字幕条 | 合并成整句，槽位覆盖这几条的起止时间 |
| 同一批数据 | `dub_lines.csv`（槽位秒、粗估朗读秒、来源字幕条）、`dub_script.srt`（按句重排）、`script_report.md` |

## 清理和合并的规则

- **清理**：去掉 HTML 标签和花括号样式标记；整条只有音乐符号，或只有带“音乐、掌声、笑声、音效、背景、music、applause”等词的方括号提示，整条丢弃；开头的方括号标签、大写 NAME: 标签和破折号去掉；“注意：”这类普通冒号不动。
- **合并**：前一条没有以句号、问号、感叹号、省略号、分号或右引号结尾，下一条开始时间和前一条结束时间相差不超过 `--join-gap`（默认 0.8 秒），合并后整句不超过 `--max-sec`（默认 12 秒），就合并成一句。英文和数字相接处补一个空格。
- **槽位**：合并后的开始时间用第一条的开始，结束时间用最后一条的结束。
- 以上都是规则化处理，不理解语义；报告里会写合并了几句、丢弃了几条，请扫一遍稿子再配音。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/dub_script.py selftest
python3 scripts/dub_script.py transcribe --dry-run -o script_in
python3 scripts/dub_script.py check script_in/transcript.srt
python3 scripts/dub_script.py build script_in/transcript.srt -o script_out
```

换成自己的素材：把 SRT 放进工作目录，`build 我的字幕.srt -o script_out`。`check` 和 `build` 只读本地文件，不联网；只有 `transcribe`（识别音视频）和逐句配音用的 `generate` 才需要 Key。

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
python3 scripts/dub_script.py transcribe 我的视频.mp4 -o script_in
python3 scripts/dub_script.py build script_in/transcript.srt -o script_out
```

## 分步工作流

![字幕转配音稿工作流](assets/workflow.png)

1. **拿到 SRT**：已有字幕直接用；只有音视频时用 `transcribe` 调官方客户端的识别能力生成。
2. **check 体检**：看有哪些标记、音效提示、说话人标签，以及多少条字幕断在句中。
3. **build 整理**：清理并合并成整句，写出稿件表、按句字幕和报告。
4. **扫一遍稿子**：规则不理解语义，合并错了或标签多去了的地方，直接改 `script.md`，或调整 `--join-gap`、`--max-sec` 后重新 build。
5. **看槽位**：报告里标出粗估朗读秒数超过槽位的句子，决定缩短文字、提速还是放宽时间。
6. **逐句配音**：把整句交给官方客户端 `generate`，或交给同系列的时间轴配音技能，命令示例见 `examples/notes.txt`：

```text
# 字幕转配音稿之后：逐句配音的命令示例
# 先看 script_out/script.md 里的整句，再用官方客户端逐句生成（需要 Key，按账号规则计费）
python3 scripts/miragea_audio.py generate --text "第二步，合并断开的句子。" --actor-name 我的声音 --format wav --wait --output lines/003.wav
# 想把整份稿子一次配完，可以用同系列的时间轴配音技能，输入 script.md 或 dub_lines.csv 里的文字和槽位
```

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份字幕能直接拿去配音吗” | `check`，把标记、音效提示和断句情况告诉你 |
| “把字幕整理成配音稿” | `build`，给出稿子的位置和合并、丢弃数量 |
| “这个视频没有字幕，先转出来” | `transcribe`，再 `check` 和 `build` |
| “合并得太狠了” | 调小 `--max-sec` 或 `--join-gap` 后重新 `build` |
| “哪几句时间不够” | 读 `script_report.md` 里的槽位偏紧列表 |

## dry-run 实际输出

```text
$ python3 scripts/dub_script.py selftest
selftest ok

$ python3 scripts/dub_script.py transcribe --dry-run -o script_in
wrote script_in/transcript.srt（10 条，示例字幕）  [dry-run：未调用接口]

$ python3 scripts/dub_script.py check script_in/transcript.srt
共 10 条字幕
提醒：第 1 条没有在句末停住：各位同学好，今天我们来讲
提醒：第 3 条含声音提示：[背景音乐]
提醒：第 4 条含说话人标签：[旁白] 第一步，先把标记
提醒：第 4 条没有在句末停住：第一步，先把标记
提醒：第 6 条含声音提示：♪ ♪
提醒：第 8 条含标记：{\i1}注意不要改动原话。{\i0}
提醒：第 9 条没有在句末停住：d the script
build 后会得到 5 个整句；断在句中的字幕条 3 条

$ python3 scripts/dub_script.py build script_in/transcript.srt -o script_out
字幕 10 条 → 配音稿 5 句（合并 3 句，丢弃 2 条声音提示）；槽位偏紧 2 句
  第 001 句粗估 6.0 秒，槽位 4.6 秒
  第 003 句粗估 2.4 秒，槽位 1.5 秒
已写入 script_out/script.md、dub_lines.csv、dub_script.srt、script_report.md

$ cat script_out/script.md
# 配音稿

共 5 句，来自 10 条字幕。槽位是字幕给出的时间；朗读秒数是按字数的粗估，不是实测。

001 | 00:00:01.000 - 00:00:05.600 | 各位同学好，今天我们来讲怎样把一份字幕文件变成配音稿。
002 | 00:00:08.000 - 00:00:12.800 | 第一步，先把标记和音效提示清理掉。
003 | 00:00:15.500 - 00:00:17.000 | 第二步，合并断开的句子。
004 | 00:00:17.400 - 00:00:19.200 | 注意不要改动原话。
005 | 00:00:19.600 - 00:00:23.800 | Step three: read the script out loud before you record.

$ cat script_out/script_report.md
# 脚本报告

- 字幕 10 条 → 配音稿 5 句
- 合并了断在句中的字幕：3 句
- 丢弃的纯声音提示或音乐标记：2 条

## 槽位偏紧的句子（粗估）

- 第 001 句粗估 6.0 秒，槽位 4.6 秒
- 第 003 句粗估 2.4 秒，槽位 1.5 秒
```

示例字幕是脚本内置的演示稿：开头一句被拆成两条，中间夹着 `[背景音乐]` 和 `♪`，还有 `[旁白]` 标签、破折号和样式标记，最后一句是英文。换成自己的字幕后结果以你的文件为准。

## 和常见做法的区别

| 对比项 | 直接把 SRT 逐条交给配音 | 手工在文档里整理 | 本技能 |
|---|---|---|---|
| 标记和音效提示 | 会被念出来或要手工删 | 逐条找 | `check` 列出，`build` 清掉 |
| 被拆开的句子 | 一句话配成几段，语气断开 | 手工合并，容易丢时间 | 按标点和间隔合并，槽位自动覆盖 |
| 每句有多少时间 | 看不出来 | 要自己算 | 稿件表给出槽位秒和粗估朗读秒 |
| 可追溯 | 无 | 看不出合并了哪几条 | `dub_lines.csv` 写明来源字幕条 |

## 常见问题（FAQ）

**字幕文件怎么转成配音稿？**
运行 `python3 scripts/dub_script.py build 我的字幕.srt -o script_out`，在 `script_out/script.md` 里得到每句一行的配音稿，同时有带槽位的 `dub_lines.csv`。

**字幕里的音乐、音效提示会被念出来吗？**
`build` 会把整条是 `[背景音乐]`、`♪`、`（掌声）` 这类提示的字幕条丢弃，数量写进报告。夹在句子中间的括号内容不会被删，请在稿子里自己检查。

**一句话被拆成两三条字幕，配音怎么不断句？**
`build` 把前一条没有以句末标点结尾、且和下一条间隔不超过 0.8 秒的字幕合成一句，整句槽位覆盖这几条的起止时间。合并条件可以用 `--join-gap` 和 `--max-sec` 调整。

**字幕里的说话人标签怎么处理？**
行首的 `[旁白]`、`【小明】` 和大写的 `NAME:` 会被去掉，只留要念的文字。如果你需要按说话人分角色配音，请在 `build` 之前自己保留标签，或使用同系列的台词分轨技能。

**配音稿里的朗读秒数准吗？**
不是实测，只是按汉字、英文单词数量的粗估，用来提前发现偏紧的句子。真实长度要在生成配音以后量，同系列的配音版本验收技能可以检查超时。

**这个技能会改写、翻译或缩短句子吗？**
不会。只做清理和合并，文字原样保留。翻译和润色请先在别处完成，再把译好的 SRT 交给本技能整理。

**需要 Key 吗？需要显卡吗？哪些 Agent 能用？**
`check` 和 `build` 不需要 Key，不联网；只有 `transcribe` 识别音视频和用 `generate` 逐句配音才需要 Key，按账号规则计费。不需要显卡，只用 Python 标准库。Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等能运行 Python 的 Agent 都能用。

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

- 只读 UTF-8 的 SRT；其他格式先用字幕格式转换技能转成 SRT。
- 清理和合并是规则化的，不理解语义，请在配音前扫一遍 `script.md`。
- 朗读秒数是粗估；本技能不生成音频，逐句配音用官方客户端的 `generate`，按账号规则计费。
- 不改写、不翻译、不缩句，也不判断文字内容是否合适。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Subtitle to dub script**: `dub_script.py build my.srt -o script_out` cleans an SRT into whole-sentence lines: it removes markup, music and sound-effect notes and speaker labels, joins cues that stop mid-sentence, and writes script.md, a slot table with rough reading seconds, per-sentence subtitles and a report. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- `check` lists what would be read aloud by mistake. Reading time is a rough estimate from character counts; the tool does not rewrite, translate or shorten, so skim the script before voicing it.

**关键词**：字幕转配音稿、SRT转配音文案、字幕合并整句配音、字幕去音效提示、字幕去说话人标签、字幕文件直接配音、SRT to voiceover script、subtitle to dubbing script、clean SRT for text to speech
