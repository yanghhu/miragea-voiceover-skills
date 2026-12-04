---
name: "revision-redub"
description: "口播改稿补录、局部重配、改稿只重配改动句技能：给做口播视频、课程讲解、有声稿的人用，稿子改了几句不想整篇重配；`diff` 对比新旧两版稿子，列出保留、改动、新增、删除的句子；`build` 用 Miragea 账号里你自己的角色逐句配音，同样的句子、角色和参数直接复用缓存，只请求改动和新增的句子，再裁掉句首句尾空白、按中位响度对齐、加淡入淡出、按停顿拼成 full.wav，另给每句 WAV、report.csv（复用或新生成）、changes.txt、LRC。只做音频文件，不改写稿子、不识别口误、不换声线；改稿后在同一输出目录重跑同一条命令即可。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Revision redub, re-voice edited lines only, patch a voiceover."
version: "1.0.0"
display_name: "口播改稿补录｜局部重配·只重做改动的句子"
display_name_en: "Revision Redub · Re-voice Only Edited Lines"
description_zh: "口播改稿补录：口播稿改了几句，只把改动和新增的句子重新配音，没改的句子直接复用，再按停顿和响度拼成完整音轨，附逐句报告和LRC，用你账号里的角色配音，本地无需显卡可离线试跑。"
description_en: "After a voiceover script is edited, re-voice only the changed and added lines, reuse the unchanged ones, and join everything again with matched loudness and pauses. Per-line report and LRC. Uses your own account role."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["口播改稿补录", "局部重配", "改稿重新配音", "只改几句重新配音", "口播修改补录", "配音改一句", "AI配音", "声音克隆", "revision redub", "re-voice edited lines", "patch voiceover", "voiceover retake", "voice cloning"]
---

# 口播改稿补录

![口播改稿补录：稿子改了几句，只重配改动的句子，其余复用](assets/cover.png)

口播改稿补录是改稿后只重配改动句的 Agent 技能：给做口播视频、课程讲解和有声稿的人用，稿子改了几句，只把改动和新增的句子重新配音，没改的句子复用，再拼成完整音轨，本地无需显卡。

## 一句话定义

口播改稿补录 = 新旧两版口播稿（一句一行，空行分段）→ `revision_redub.py diff 旧稿.txt 新稿.txt` 列出哪些句子保留、改动、新增、删除 → `revision_redub.py build 新稿.txt -o out --voice 角色名` 用你账号里的角色逐句配音，**同样的句子、角色和参数直接复用，只请求改动和新增的句子** → `full.wav`（完整音轨）、`lines/`（每句一个 WAV）、`report.csv`（每句是复用还是新生成）、`changes.txt`（这次重配了哪几句）、`full.lrc`。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 口播视频、知识讲解的创作者 | 配音交付后客户或自己改了两三句，不想整篇重新生成 |
| 课程讲师、课件制作者 | 讲稿里有一处数据或术语更新，只补录那一句 |
| 有声稿、解说词的制作者 | 一轮轮改稿，每一轮都想知道到底重配了哪几句 |
| 剪辑师 | 想拿到每句单独的 WAV，方便在剪辑软件里替换改动的那一句 |
| 想省时间的人 | 稿子很长，只改了几句，其余句子的声音保持不变 |

本技能只做“改稿后的局部重配和拼接”：不改写稿子、不识别口误、不换声线、不做背景音乐。要整篇口播配音请用同系列的口播配音类技能；**口播改稿补录的重点是改了几句就只重配几句，并把新旧句子拼得音量接近**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 旧稿 `旧稿.txt` 和新稿 `新稿.txt`：一句一行，空行分段，`#` 或 `//` 开头为注释 | `diff`：保留、改动、新增、删除各几句，并列出改动和新增的原文；只打印，不改文件 |
| 新稿 + `--voice 角色名` 或 `--actor-id` | `build`：`full.wav`、`lines/NN.wav`、`report.csv`、`changes.txt`、`full.lrc`、`info.json` |
| 同一输出目录再次运行 | 句子文字、角色和参数都没变的走 `cache/` 复用，只有改动和新增的句子请求接口 |
| `--old 旧稿.txt` | 只在 `--dry-run` 时用来标出哪些句子算复用；正式运行以缓存是否命中为准 |
| `--gap`、`--para-gap` | 句间停顿（默认 0.35 秒）、空行处的段间停顿（默认 0.8 秒），都是自定默认值 |
| `--no-match` | 不做响度对齐 |
| `--speed`、`--model`、`--language` | 整体语速、expressive 或 standard 模型、语言提示 |

## 拼接规则（固定、可查）

| 步骤 | 做法 |
|---|---|
| 裁空白 | 去掉每句开头和结尾低于该句峰值 2% 的部分，再各留 0.03 秒 |
| 响度对齐 | 每句的 RMS 向所有句子的中位数靠拢，最多调整正负 6 dB，不够的不硬拉 |
| 淡入淡出 | 每句首尾各 0.015 秒，避免拼接处的咔哒声 |
| 停顿 | 句与句之间补静音，空行处用较长的段间停顿 |
| 总音量 | 整条音轨的峰值归一到 -1 dBFS（`--peak` 可改） |

这些数值是脚本自带的默认值，不是行业标准；最终听感以你的耳朵为准，不满意就调 `--gap`、`--para-gap`。

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/revision_redub.py selftest
python3 scripts/revision_redub.py diff examples/script_v1.txt examples/script_v2.txt
python3 scripts/revision_redub.py build examples/script_v2.txt -o test/out --old examples/script_v1.txt --dry-run
```

正式生成需要 Miragea 的 API Key 和账号里你自己的角色（https://miragea.ai）：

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
python3 scripts/revision_redub.py build 第一版.txt -o out --voice 我的声音
python3 scripts/revision_redub.py build 第二版.txt -o out --voice 我的声音
```

第二条命令用的是同一个输出目录 `out`：第一版里没改的句子直接取自 `out/cache/`，只有改动和新增的句子请求接口。

## 分步工作流

![口播改稿补录工作流](assets/workflow.png)

1. **写稿**：一句一行，一句只说一件事；段落之间空一行。
2. **首次配音**：`build 第一版.txt -o out --voice 角色名`，得到完整音轨和每句 WAV。
3. **改稿**：直接改文本文件，或另存成第二版。
4. **看差异**：`diff 第一版.txt 第二版.txt`，确认只有预期的句子被改动。
5. **补录**：`build 第二版.txt -o out --voice 角色名`，同一个输出目录，只有改动和新增的句子请求接口。
6. **核对**：看 `changes.txt` 知道重配了哪几句，听这几句前后的衔接；交付时按要求标注 AI 生成内容。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “第二句改了，帮我只重配这一句” | 保存新稿，`diff` 确认，再在同一输出目录 `build` |
| “这次到底改了哪几句？” | 运行 `diff` 或看 `changes.txt` |
| “改完听起来音量不一致” | 保持响度对齐开启；仍不满意可调整该句的稿子后重配 |
| “停顿太短了” | 加 `--gap 0.5 --para-gap 1.0` 重跑，句子走缓存不重新请求 |
| “先别调用接口” | 加 `--dry-run`，只看流程和报告格式 |
| “我要每句单独的文件” | 使用 `lines/NN.wav` |

## dry-run 实际输出

```text
$ python3 scripts/revision_redub.py selftest
3 句 → /tmp/tmpute_luao/o/full.wav（全长 0:04.2）；复用 0 句，新生成 3 句  [dry-run：占位提示音，未调用接口]
selftest ok

$ python3 scripts/revision_redub.py diff examples/script_v1.txt examples/script_v2.txt
  02 改动：第一步，先把三个月没打开过的文件移到一个临时文件夹。
  04 新增：第三步，文件名前面加上日期，方便排序。
对比完成：保留 3 句，改动 1 句，新增 1 句，删除 0 句；重配只需要请求改动和新增的 2 句

$ python3 scripts/revision_redub.py build examples/script_v2.txt -o test/out --old examples/script_v1.txt --dry-run
5 句 → test/out/full.wav（全长 0:24.9）；复用 3 句，新生成 2 句  [dry-run：占位提示音，未调用接口]

$ cat test/out/report.csv
﻿编号,状态,开始秒,时长秒,台词
1,复用,0.0,4.76,大家好，今天用一分钟讲清楚怎么整理桌面文件。
2,新生成,5.11,5.71,第一步，先把三个月没打开过的文件移到一个临时文件夹。
3,复用,11.18,3.81,第二步，按项目给剩下的文件建文件夹。
4,新生成,15.34,3.81,第三步，文件名前面加上日期，方便排序。
5,复用,19.95,5.0,最后，每周五花五分钟清理一次，桌面就不会再乱了。

$ cat test/out/changes.txt
第 2 句（0:05.1 处）：第一步，先把三个月没打开过的文件移到一个临时文件夹。
第 4 句（0:15.3 处）：第三步，文件名前面加上日期，方便排序。
```

## 示例稿（examples/）

`examples/script_v1.txt` 是原创的第一版口播稿：

```text
// 示例：原创的口播稿第一版，只演示格式。一句一行，空行分段
大家好，今天用一分钟讲清楚怎么整理桌面文件。
第一步，把用不到的文件全部移到一个临时文件夹。
第二步，按项目给剩下的文件建文件夹。

最后，每周五花五分钟清理一次，桌面就不会再乱了。
```

`examples/script_v2.txt` 是第二版：改了第二句，并在第三句后新增了一句。上面的 `diff` 和 `report.csv` 就是用这两个文件跑出来的。

## 和常见做法的区别

| 对比项 | 整篇重新配音 | 手动切一句再替换 | 本技能 |
|---|---|---|---|
| 请求量 | 每次整篇 | 只请求改的句子 | 只请求改动和新增的句子 |
| 知道改了哪几句 | 要自己对照 | 靠记忆 | `diff` 和 `changes.txt` 列出 |
| 新旧句音量 | 一致 | 容易忽高忽低 | 按中位响度对齐 |
| 拼接处 | 无 | 手动处理 | 裁空白、淡入淡出、补停顿 |
| 交付文件 | 一整段音频 | 零散文件 | 完整音轨、每句 WAV、报告表、LRC |

## 常见问题（FAQ）

**配音稿改了一句话，要整篇重新配音吗？**
不用。把改过的稿子在同一个输出目录再 `build` 一次，没改的句子从缓存复用，只有改动和新增的句子请求接口。

**AI 配音怎么只重新生成改过的那一句？**
先用 `diff` 确认哪句变了，再用同一个输出目录、同一个角色和参数 `build`。缓存按句子文字、角色和参数匹配，所以只有变了的句子是新生成。

**口播稿改稿后怎么知道重配了哪几句？**
看 `changes.txt`，里面列出这次新生成的句子和它在音轨里的位置；`report.csv` 的状态列也标了每句是复用还是新生成。

**补录的句子和前后句子音量不一致怎么办？**
拼接时按所有句子的中位响度对齐，每句最多调整正负 6 dB；仍有差别时，多半是句子本身语气不同，可以改写那一句再重配。

**配音拼接处有咔哒声或停顿不自然怎么办？**
每句会裁掉首尾空白并做 0.015 秒淡入淡出；停顿用 `--gap` 和 `--para-gap` 调，改参数重跑不会重新请求没变的句子。

**我改了语速或换了角色，句子还会复用吗？**
不会。语速、模型、语言和角色任何一项变了，缓存就对不上，所有句子都会重新生成。只想换整体风格时请有意识地这样做。

**口误了，能自动发现并补录吗？**
不能。本技能不识别口误，也不改写稿子；你改好稿子，它负责只重配改动的句子。

**中途断网了怎么办？**
重跑同一条命令。已生成的句子在 `cache/` 里，同一句使用同一个幂等键，不会重复创建任务。

**需要显卡吗？哪些 Agent 能用？**
不需要显卡，只跑 Python 标准库。Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等能运行 Python 的 Agent 都能用。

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

- 只生成音频文件：不改写稿子、不识别口误、不换声线、不做背景音乐，稿子内容和版权由你负责。
- 复用的前提是句子文字、角色和参数都没变；多一个空格也算改动，会重新生成。
- 同一句每次生成的语气可能略有不同，所以只改一句时，其余句子保持复用才能保持声音一致。
- 响度对齐只能缩小差别，不能让不同语气的句子听起来完全一样。
- `--dry-run` 输出占位提示音，其时长只按字数生成，只用于检查流程和报告格式。
- 单次请求的字数上限以 `capabilities` 为准，一句一行一般用不到。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Revision redub**: `revision_redub.py diff old.txt new.txt` lists kept, changed, added and removed lines; `build new.txt -o out --voice RoleName` voices every line but reuses cached audio for lines whose text, role and options did not change, so only edited and added lines are requested.
- The track is rebuilt with trimmed edges, loudness matched to the median (within 6 dB), short fades and pauses, and written as `full.wav` plus `lines/`, `report.csv`, `changes.txt` and `full.lrc`.
- It makes audio files only: no script rewriting, no mistake detection, no background music. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：口播改稿补录、局部重配、改稿重新配音、只改几句重新配音、口播修改补录、配音改一句、AI配音、声音克隆、revision redub、patch voiceover
