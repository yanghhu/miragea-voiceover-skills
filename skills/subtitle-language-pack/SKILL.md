---
name: "subtitle-language-pack"
description: "多语言字幕交付包、多语言字幕验收技能：给同一个视频做了中文、英文、日文等多份 SRT 字幕、要一次交付或上传多个语言版本的人用，解决“某个语言少了几条字幕”“译文时间轴和原片对不上”“文件名没写语言代码”“交付前要一个个人工打开检查”的问题；文件按 名称.语言.srt 命名，`check` 把每个语言和基准语言逐条核对：条数是否一致、有没有空字幕、字幕是否互相重叠、每条的开始时间与基准相差是否超过容差，并提醒行太宽和读速过快，写出 pack_report.md 和 pack_report.csv；`pack` 只把通过的语言复制到交付文件夹，统一为 UTF-8 无 BOM 和 LF 换行，写出带条数和 SHA256 的 manifest.csv，再压成 subtitles_pack.zip，没通过的语言列出原因、不进包。`transcribe` 可用官方客户端的识别能力先出一份基准语言 SRT。它不翻译、不改时间轴、不评判译文好坏，条数和开始时间一致只说明几份字幕能对上。本地需要 Python 3.9+ 标准库，无需显卡，selftest、demo、check、pack 不需要 Key。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Subtitle language pack: check every language's SRT against a base language and zip only the ones that pass."
version: "1.0.0"
display_name: "多语言字幕交付包｜逐语言验收·合格再打包·SHA256清单"
display_name_en: "Subtitle Language Pack · Check, Then Zip"
description_zh: "多语言字幕交付包：把同一视频的多个语言SRT与基准语言逐一核对条数、起点和空条，合格的语言才打包并附清单与SHA256；先验收再交付，不翻译不改时间，本地运行，无需显卡，可离线。"
description_en: "Subtitle language pack: compare every language's SRT with a base language for cue count, start times and empty cues, then zip only the languages that pass with a SHA256 manifest. Check first, deliver second. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["多语言字幕交付包", "多语言字幕验收", "SRT字幕条数核对", "字幕文件批量打包", "多语种字幕时间轴核对", "字幕交付清单SHA256", "短剧出海字幕交付", "subtitle language pack", "check multilingual SRT files", "SRT cue count mismatch", "zip subtitle files with manifest", "multi-language subtitle delivery"]
---

# 多语言字幕交付包

![多语言字幕交付包：逐语言核对基准语言，合格再打包](assets/cover.png)

多语言字幕交付包是把同一视频的多份语言字幕先验收、再打包的技能：给做了中文、英文、日文等多个 SRT 版本、要一次交付或上传的人用，解决某个语言少了几条、译文时间轴和原片对不上、文件名没写语言代码、交付前要逐个打开检查的问题，每个语言和基准语言逐条核对，合格的才打包并附带 SHA256 清单，本地完成。

## 一句话定义

多语言字幕交付包 = 一个文件夹里按 `名称.语言.srt` 命名的多份字幕 → `subtitle_pack.py check` 逐个语言和基准语言核对 → `pack_report.md` 说明谁通过、谁不合格、为什么 → `pack` 只打包通过的语言，附 `manifest.csv`（条数与 SHA256）和 `subtitles_pack.zip`。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 短剧和视频出海的团队 | 一集做了多个语言的字幕，交付前确认每个语言都和原片对得上 |
| 课程和访谈视频的运营 | 中文、英文字幕一起上传到平台，先查条数和时间有没有错位 |
| 字幕翻译的接收方 | 收到译员交回的一批 SRT，先过一遍再放行 |
| 做交付清单的人 | 给客户一份带条数和 SHA256 的清单，之后能核对文件没被改过 |
| 不想逐个打开文件检查的人 | 一条命令出报告，哪个语言少条、哪个时间偏了一目了然 |

和同类技能的分工：双语字幕合并管把两份字幕合成一份；字幕格式转换管 SRT、VTT、ASS 互转；配音版本验收管多语言**配音**的时间线；**多语言字幕交付包只管一件事：多份语言字幕放在一起，哪些能交、哪些不能，交的时候带上清单**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 文件夹里的 `名称.语言.srt`（UTF-8 或 GB18030） | 屏幕上每个语言一行：通过、提醒或不合格，以及原因 |
| 基准语言（`--base`，不写则取按字母排第一的语言） | `pack_report.md` 和 `pack_report.csv`：语言、文件、条数、结果、说明 |
| 以上加 `pack` | `subtitles/` 文件夹：只含通过的语言，UTF-8 无 BOM、LF 换行 |
| 以上加 `pack` | `manifest.csv`：文件、语言、条数、结果、SHA256；`subtitles_pack.zip`：字幕加清单 |
| 没有基准语言字幕、只有音视频 | `transcribe` 用识别接口先出一份 `transcript.语言.srt` |

## 规则说明

- **文件名**：语言代码写在 `.srt` 前面，例如 `ep01.zh-CN.srt`、`ep01.en.srt`；没有语言代码的 SRT 会被跳过并在报告里列出。
- **不合格（FAIL）**：条数和基准语言不同；有空字幕；相邻字幕时间重叠；某条的开始时间与基准语言同序号那条相差超过 `--tol` 秒（默认 0.5）；文件不是 UTF-8 或 GB18030。
- **提醒（WARN）**：某行宽度超过 `--max-width`（默认 84，汉字日文算 2、其他算 1）；读速超过 `--max-cps`（默认每秒 20 个字符，不含空白）。提醒不挡交付，要一起打包加 `--allow-warn`。
- **打包**：默认只打包通过的语言；复制时统一为 UTF-8 无 BOM、LF 换行，所以 SHA256 对的是打包后的文件。
- **看不到的**：条数和开始时间一致，只说明几份字幕对得上，不代表译文好；翻译质量要人工或母语者看。

## 快速开始

先离线试跑，不需要 Key、不联网（示例里日语少了一条，法语后半段时间偏了，用来演示不合格的样子）：

```bash
python3 scripts/subtitle_pack.py selftest
python3 scripts/subtitle_pack.py demo -o pack_demo
python3 scripts/subtitle_pack.py check pack_demo -o pack_check --base zh-CN
cat pack_check/pack_report.md
```

换成自己的文件：把字幕放进一个文件夹并按 `名称.语言.srt` 命名，再把 `pack_demo` 换成这个文件夹的路径。`check` 和 `pack` 只处理本地文件，不联网，不改原文件；只有 `transcribe` 调用识别接口，需要 Key。

确认报告没问题，再打包：

```bash
python3 scripts/subtitle_pack.py pack pack_demo -o pack_out --base zh-CN
cat pack_out/manifest.csv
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

```bash
python3 scripts/miragea_audio.py capabilities
python3 scripts/subtitle_pack.py transcribe 你的视频.mp4 -o pack_in --lang zh-CN --dry-run
```

正式识别：`python3 scripts/subtitle_pack.py transcribe 你的视频.mp4 -o pack_in --lang zh-CN`，得到 `pack_in/transcript.zh-CN.srt`，可作为基准语言字幕。

## 分步工作流

![多语言字幕交付包工作流](assets/workflow.png)

1. **命名**：每份字幕按 `名称.语言.srt` 放进同一个文件夹，先定好基准语言。
2. **check**：看每个语言的结果和原因，读 `pack_report.md`。
3. **修**：不合格的语言退回译员或自己改，再跑一次 `check`。
4. **调参数**：时间可以松一点就加大 `--tol`；行宽或读速有提醒但能接受，打包时加 `--allow-warn`。
5. **pack**：只打包通过的语言，把 `subtitles_pack.zip` 和 `manifest.csv` 一起交出去。

命名示例和命令清单见 `examples/naming.txt` 与 `examples/notes.txt`：

```text
ep01.zh-CN.srt
ep01.en.srt
ep01.ja.srt
ep01.fr.srt
```

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我看看这几个语言的字幕能不能交” | `check` 出报告，告诉你每个语言的结果和原因 |
| “日语少了几条？” | 看报告里条数和从第几条起对不上 |
| “时间差一点点没关系” | 加大 `--tol` 重新 `check` |
| “能交的先打包” | `pack`，只带通过的语言 |
| “有提醒的也一起带上” | `pack` 加 `--allow-warn` |

## dry-run 实际输出

```text
$ python3 scripts/subtitle_pack.py selftest
selftest ok

$ python3 scripts/subtitle_pack.py demo -o pack_demo
wrote pack_demo（ep01.zh-CN.srt、ep01.en.srt、ep01.ja.srt、ep01.fr.srt，示例字幕：日语少一条，法语后半段时间偏了）

$ python3 scripts/subtitle_pack.py check pack_demo -o pack_check --base zh-CN
基准语言 zh-CN，共 4 个语言
  en     PASS   6 条  通过
  fr     FAIL   6 条  开始时间与基准相差超过 0.5 秒：4 条（第 3,4,5,6 条起）；读速超过每秒 20 字：第 5 条
  ja     FAIL   5 条  条数 5，基准语言 6
  zh-CN  PASS   6 条  通过
通过 2，提醒 0，不合格 2
wrote pack_check/pack_report.md、pack_check/pack_report.csv

$ cat pack_check/pack_report.md
# 多语言字幕验收报告

文件夹：pack_demo；基准语言：zh-CN

| 语言 | 文件 | 条数 | 结果 | 说明 |
|---|---|---|---|---|
| en | ep01.en.srt | 6 | PASS | 通过 |
| fr | ep01.fr.srt | 6 | FAIL | 开始时间与基准相差超过 0.5 秒：4 条（第 3,4,5,6 条起）；读速超过每秒 20 字：第 5 条 |
| ja | ep01.ja.srt | 5 | FAIL | 条数 5，基准语言 6 |
| zh-CN | ep01.zh-CN.srt | 6 | PASS | 通过 |

$ python3 scripts/subtitle_pack.py pack pack_demo -o pack_out --base zh-CN
基准语言 zh-CN，共 4 个语言
  en     PASS   6 条  通过
  fr     FAIL   6 条  开始时间与基准相差超过 0.5 秒：4 条（第 3,4,5,6 条起）；读速超过每秒 20 字：第 5 条
  ja     FAIL   5 条  条数 5，基准语言 6
  zh-CN  PASS   6 条  通过
通过 2，提醒 0，不合格 2
已打包 2 个语言：en、zh-CN
未打包 2 个语言：fr、ja
wrote pack_out/manifest.csv、pack_out/subtitles_pack.zip

$ cat pack_out/manifest.csv
file,lang,cues,status,sha256
ep01.en.srt,en,6,PASS,1487d40ca6811784c29e34609a88714ff63ed5043f130235ab94afee09bc263b
ep01.zh-CN.srt,zh-CN,6,PASS,951e39882bbc0408aeaeb444056ade4a5cfad18c395819a1074d6bb702cf65c2

$ python3 scripts/subtitle_pack.py transcribe 你的视频.mp4 -o pack_in --lang zh-CN --dry-run
wrote pack_in/transcript.zh-CN.srt（6 条，示例字幕）  [dry-run：未调用接口]
```

示例字幕只用来演示流程，换成自己的文件后以你的文件为准。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 逐个打开文件人工看 | 只看文件名和大小 | 本技能 |
|---|---|---|---|
| 条数是否一致 | 要数 | 看不出 | 自动核对 |
| 时间轴是否对得上 | 要拖着对 | 看不出 | 逐条比开始时间 |
| 交付留底 | 没有 | 没有 | manifest.csv 加 SHA256 |
| 是否动原文件 | 可能误改 | 不动 | 不动，只输出新文件夹 |

## 常见问题（FAQ）

**怎么检查多个语言的 SRT 字幕条数和时间轴是否一致？**
把文件按 `名称.语言.srt` 命名放进一个文件夹，运行 `check`，它把每个语言和基准语言逐条核对条数、空字幕、重叠和开始时间。

**字幕文件名要怎么写语言代码？**
写在 `.srt` 前面，如 `ep01.zh-CN.srt`、`ep01.en.srt`、`ep01.ja.srt`。没有语言代码的文件会被跳过，并在报告里列出来。

**译文比原文长，条数一样但时间对不上，怎么办？**
`check` 会报开始时间相差超过容差的条数和起始条号。可以退回译员调整，或加大 `--tol`；本技能不改时间轴。

**某个语言不合格，其他语言能先交吗？**
能。`pack` 默认只打包通过的语言，不合格的列出原因、不进包，修好后再跑一次即可。

**manifest.csv 里的 SHA256 有什么用？**
交付后对方可以用它核对收到的文件和你打包的是否一样。SHA256 对的是打包后的文件（UTF-8 无 BOM、LF 换行）。

**会翻译字幕或评判译文好坏吗？**
不会。只核对条数、时间、空条、行宽和读速，翻译质量要人工看。

**需要 Key 和显卡吗？**
`selftest`、`demo`、`check`、`pack` 不需要 Key，也不需要显卡；只有 `transcribe` 用官方客户端的识别能力，需要 Key，按账号规则计费。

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

- 只处理 SRT：编码需为 UTF-8 或 GB18030；按序号对齐，所以各语言字幕条要一一对应，译员合并或拆分过字幕条的版本会报条数不同。
- 行宽和读速是经验阈值，不同平台的要求以平台为准。通过只代表文件之间对得上，发布前请自己抽看。
- 字幕涉及他人内容时请先确认有授权。AI 生成或识别的字幕、配音请按平台要求做好标识。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Subtitle language pack**: `subtitle_pack.py check` compares each NAME.LANG.srt in a folder with a base language for cue count, empty cues, overlaps and start times, and warns about wide lines and fast reading speed; `pack` zips only the languages that pass, with a manifest of cue counts and SHA256. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It does not translate, retime or judge translation quality; matching cue counts and start times only mean the files line up.

**关键词**：多语言字幕交付包、多语言字幕验收、SRT字幕条数核对、字幕文件批量打包、subtitle language pack、check multilingual SRT files、SRT cue count mismatch、zip subtitle files with manifest
