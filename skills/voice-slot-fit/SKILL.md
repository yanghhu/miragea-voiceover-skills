---
name: "voice-slot-fit"
description: "配音时长对齐检查、配音比字幕长怎么办技能：给做视频翻译配音、短剧出海、课程本地化的人用，解决“逐句配好的声音比原字幕时间长，拼进时间线会压住下一句，或要对口型却长度不一致”的问题；`check` 读取原 SRT 和逐句配音文件夹，按文件名里的数字对应字幕序号，测每个文件的有声长度，与字幕时间槽比较，标出合适、偏长、偏长但可借空隙、偏短、缺文件；输出 slot_report.csv、redo.txt 重配清单（含建议 speed）和 report.md；`verify` 重新测量并核对报告。脚本只测量，不翻译、不改稿、不改音频，也不调用接口，重配时用官方客户端生成，需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Check each dubbed line against its subtitle time slot."
version: "1.0.0"
display_name: "配音时长对齐检查｜逐句配音比字幕长还是短·建议speed·重配清单"
display_name_en: "Dub Slot Fit Check"
description_zh: "配音时长对齐检查：逐句核对配音文件比原字幕时间槽长还是短，找出会压到下一句的偏长句，给出建议语速和重配清单，配音拼轨、对口型前先自查，只测量不改音频、不调接口，本地运行无需显卡。"
description_en: "Dub slot fit check: compares every dubbed line file with the time slot of its subtitle line, finds lines that run too long (into the next line) or too short, suggests a speed for the retry and writes a redo list, before you assemble the track or lip-sync. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音时长对齐检查", "配音比字幕长怎么办", "配音语速适配视频时长", "逐句配音对齐字幕时间", "口型同步前配音时长核对", "配音超时", "dubbing duration match", "dub longer than original line", "TTS fit subtitle timing", "check dubbed line length before lip sync"]
---

# 配音时长对齐检查

![配音时长对齐检查：逐句配音与字幕时间槽对比](assets/cover.png)

配音时长对齐检查是视频配音的交付前自查技能：给做视频翻译配音、短剧出海和课程本地化的人用，解决逐句配好的声音比原字幕时间槽更长或更短、拼进时间线会压住下一句、对口型前长度对不上的问题，读取原字幕和逐句配音文件夹，测每句有声长度，标出偏长、偏短和缺文件，给出建议语速和重配清单。

## 一句话定义

配音时长对齐检查 = 原字幕 SRT + 逐句配音文件夹 → `voice_slot.py check` 测每个文件的有声长度并与字幕时间槽比较 → 输出报告和带建议 speed 的重配清单 → 你用官方客户端重配偏长或偏短的句子 → `verify` 重新核对；脚本本身不调用接口，不改音频。

## 为什么配音拼轨前要先查每句的时长

2026 年 12 月 17 日，ElevenLabs 发布首个口型同步模型 Eleven Lipsync，官方说明新音频只要每位说话者的台词时长保持不变就能使用；12 月 15 日发布的 Dubbing v2.5 则以减少未配音片段、重复旁白作卖点。两条消息指向同一件事：视频配音交付时，每一句的长度要落在原来那句的时间里。译成另一种语言后，句子常常比原句更长，逐句生成的声音拼进时间线就会压住下一句，或者在对口型时对不上。本技能在拼轨之前，先用字幕的时间槽给每一句配音量一次尺子。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做视频翻译配音的人 | 译文配音比原句长，想知道哪几句要提速或改稿 |
| 短剧出海团队 | 逐句配好后，对口型工具要求台词时长与原片一致 |
| 课程本地化的讲师 | 配音要贴着 PPT 或录屏的字幕节奏 |
| 剪辑师 | 拼时间线前，先拿到一张“哪几句超了”的清单 |
| 做解说、口播的博主 | 字幕先剪好，再逐句配音，需要核对每句够不够放 |

和同类技能的分工：voice-length-budget 在生成之前按字数估时长；voice-speed-check 测整条配音轨的逐句语速；voice-gap-check 在整轨上核对字幕下有没有声音；voice-batch-audit 查逐句文件有没有缺号、空文件和截断；**配音时长对齐检查只管“逐句文件已经生成之后，每句长度和原字幕时间槽差多少”**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 原字幕 `cues.srt` 和逐句配音文件夹 `clips/`（`001.wav`、`002.wav` 这样，文件名里的第一个数字对应字幕序号） | `slot_report.csv`（槽位秒、有声秒、比值、状态、建议 speed）、`redo.txt`、`report.md` |
| 同样的输入加上 `slot_out/`，运行 `verify` | 终端提示核对通过或失败 |

## 规则说明

1. 有声长度从文件里第一个到最后一个超过阈值（默认 -45 dBFS）的 10 毫秒帧计算，文件头尾的静音不算。
2. 比值 = 有声长度 ÷ 字幕时间槽长度；比值高于 1 加 `--tolerance`（默认 0.10）算偏长，低于 1 减容差算偏短。
3. 偏长的句子，如果多出来的长度还放得进它和下一条字幕之间的空隙，标成“偏长但可借空隙”，只有接受把声音挪进空隙才算放得下。
4. 建议 speed = `--base-speed` × 比值，限制在 0.25 到 4 之间，只是第一次重试的估算，重配后请再检查一遍。
5. 文件按名字里的第一个数字对应字幕序号；找不到对应编号的算“缺文件”，字幕里没有的编号会列为多余文件。
6. 一个字幕条目对应一个文件；一条字幕被拆成多个文件时，请先合并成一个再检查。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_slot.py selftest
python3 scripts/voice_slot.py demo -o slot_demo
python3 scripts/voice_slot.py check slot_demo/cues.srt slot_demo/clips -o slot_out
python3 scripts/voice_slot.py verify slot_demo/cues.srt slot_demo/clips slot_out
```

看报告和重配清单：

```bash
cat slot_out/report.md
cat slot_out/redo.txt
```

正式使用：先看账号里有哪些角色，没有就先创建（本人或已获授权的录音）：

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

把逐句配音放进 `clips/`，用你自己的字幕文件运行 `check`；对 `redo.txt` 里的句子，用建议 speed 重配（`--speed` 取 0.25 到 4），重配后再检查：

```bash
python3 scripts/miragea_audio.py generate --text "先看第一个问题，配音为什么比原片长。" --actor-name 我的声音 --format wav --speed 1.47 --wait --output clips/002.wav
```

## 分步工作流

![配音时长对齐检查工作流](assets/workflow.png)

1. **准备**：原字幕 SRT 一条一句，逐句配音文件按序号命名放进 `clips/`。
2. **check**：测每个文件的有声长度，对比字幕时间槽。
3. **看清单**：先处理“偏长”，再看“偏长但可借空隙”和“偏短”，补上“缺文件”。
4. **重配**：偏长的句子先用建议 speed 提速，提速到听感不自然时改短译文再配。
5. **verify**：重配后重新运行 `check`，再用 `verify` 核对报告。
6. **交付**：全部合适后再拼轨、对口型或烧录字幕。

命令清单见 `examples/notes.txt`。

## 场景示例

**场景一：英文视频译成中文配音。** 原片 40 条字幕，逐句配好后运行 `check`，发现第 12、27、33 条比原时间槽长三成以上，其中第 27 条后面有 0.8 秒空隙能借，另外两条按 `redo.txt` 的建议 speed 重配，第二次检查全部落进容差内。

**场景二：短剧出海对口型前自查。** 对口型工具要求每句台词时长与原片一致，用 `--tolerance 0.05` 收紧容差，`check` 列出 6 条偏长、2 条偏短，对偏短的句子把 speed 调慢，对偏长的句子先改短译文再配音，再次检查后才交给对口型工具。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我看看逐句配音有没有比字幕长的” | `check` 字幕和 clips 文件夹，读出偏长清单 |
| “哪几句要重配，speed 调多少” | 读 `redo.txt`，给出建议 speed |
| “按建议重配第 2 句” | 用官方客户端按建议 speed 重新生成 `clips/002.wav` |
| “重配完了再确认一遍” | 重新 `check`，再 `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_slot.py selftest
wrote /tmp/tmpyxwn1h2g（cues.srt 6 条字幕，clips/ 5 个合成示例配音文件：第2条偏长，第3条偏长但能借空隙，第5条偏短，第6条没有文件）
selftest ok

$ python3 scripts/voice_slot.py demo -o slot_demo
wrote slot_demo（cues.srt 6 条字幕，clips/ 5 个合成示例配音文件：第2条偏长，第3条偏长但能借空隙，第5条偏短，第6条没有文件）

$ python3 scripts/voice_slot.py check slot_demo/cues.srt slot_demo/clips -o slot_out
第1条 槽位2.50秒 配音2.30秒 比值0.92 合适
第2条 槽位3.00秒 配音4.40秒 比值1.47 偏长 建议speed=1.47
第3条 槽位2.20秒 配音2.50秒 比值1.14 偏长但可借空隙 建议speed=1.14
第4条 槽位3.00秒 配音2.97秒 比值0.99 合适
第5条 槽位3.20秒 配音1.41秒 比值0.44 偏短 建议speed=0.44
第6条 槽位2.00秒 配音-秒 比值- 缺文件
共 6 条字幕：合适 2、偏长 1、偏长但可借空隙 1、偏短 1、缺文件 1
输出：slot_out/slot_report.csv、redo.txt、report.md

$ python3 scripts/voice_slot.py verify slot_demo/cues.srt slot_demo/clips slot_out
字幕 6 条，报告 6 行
核对通过：重新测量的结果与报告一致

$ cat slot_out/report.md
# 配音时长对齐报告

字幕 6 条，配音文件夹 slot_demo/clips；容差 10%，阈值 -45 dBFS，基准 speed 1。

| 状态 | 条数 |
|---|---|
| 合适 | 2 |
| 偏长 | 1 |
| 偏长但可借空隙 | 1 |
| 偏短 | 1 |
| 缺文件 | 1 |

## 需要处理的字幕条

- 第 2 条 偏长：槽位 3.00 秒，配音 4.40 秒，建议 speed 1.47：先看第一个问题，配音为什么比原片长。
- 第 3 条 偏长但可借空隙：槽位 2.20 秒，配音 2.50 秒，建议 speed 1.14：这一句配得稍微长了一点。
- 第 5 条 偏短：槽位 3.20 秒，配音 1.41 秒，建议 speed 0.44：第五句配得太短，后面空了一大截。
- 第 6 条 缺文件：槽位 2.00 秒，配音 - 秒，建议 speed -：好，今天就到这里，再见。

## 多余的文件编号

- 没有。

说明：只测量每个文件的有声长度，不翻译、不改稿、不改音频、不改字幕；建议 speed 是估算，重配后请再检查一遍。

$ cat slot_out/redo.txt
第2条 建议speed=1.47 槽位3.00秒 实际4.40秒：先看第一个问题，配音为什么比原片长。
第3条 建议speed=1.14 槽位2.20秒 实际2.50秒：这一句配得稍微长了一点。
第5条 建议speed=0.44 槽位3.20秒 实际1.41秒：第五句配得太短，后面空了一大截。
```

路径以你运行时的目录为准。示例字幕和占位音都是虚构的；占位音是合成音调，不是语音，只用来演示流程。

## 和常见做法的区别

| 对比项 | 拼进时间线后再看 | 只看整条配音轨 | 本技能 |
|---|---|---|---|
| 检查时机 | 拼完才发现压句 | 整轨上看声音在哪 | 拼轨之前，按句检查 |
| 粒度 | 靠耳朵找 | 整条轨的覆盖情况 | 每句一个比值 |
| 能不能借空隙 | 不知道 | 不知道 | 标出“偏长但可借空隙” |
| 重配依据 | 凭感觉调 speed | 无 | `redo.txt` 里有建议 speed |

## 常见问题（FAQ）

**配音比字幕长怎么办？**
先看多出来多少：多出的部分放得进下一条字幕前的空隙就可以借；放不下就用建议 speed 提速重配，提速后不自然再改短译文。`check` 会把这三种情况分开列出来。

**怎么让配音语速适配视频时长？**
用 `check` 得到每句比值，按 `redo.txt` 的建议 speed 重配；speed 取 0.25 到 4，建议先小幅调整再听。

**逐句配音怎么对齐字幕时间？**
本技能只负责核对每句长度和字幕时间槽，不移动音频；对齐之后再用拼轨工具按字幕开始时间放置各句。

**对口型之前要先检查什么？**
先让每句台词的长度接近原句，再交给对口型工具；`--tolerance` 收紧到 0.05 可以只放过差异很小的句子。

**配音文件怎么命名才能对上字幕？**
文件名里的第一个数字就是字幕序号，如 `001.wav`、`line_2.wav`；一条字幕只对应一个文件。

**偏短的句子要处理吗？**
不一定。偏短只是比时间槽短，如果后面本来就留白可以不处理；要和原画面的口型贴近时，可以降低 speed 重配。

**建议 speed 准吗？**
它是按比值估算的第一次重试值，不同语言、不同角色的语速不完全按比例变化，重配后请再 `check` 一遍。

**需要 Key、显卡吗？**
检查不需要 Key，不联网，不需要显卡，只用 Python 3.9+ 标准库；重配句子才需要 Key。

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

- 脚本不调用接口、不判断译文好坏，也不改音频、不改字幕，只测量每个文件的有声长度。
- 有声长度依赖阈值：背景噪声大的文件，可以把 `--threshold` 调高（例如 -40）再试。
- 一条字幕对应一个文件，文件名里的第一个数字对应序号；一个文件里有多句话请先拆开。
- 建议 speed 是估算，重配后要再次检查。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-length-budget：生成之前按字数估算每句时长
- voice-speed-check：整条配音轨的逐句语速测量
- voice-gap-check：整轨上核对字幕下有没有声音
- voice-batch-audit：逐句配音文件的缺号、空文件和截断检查
- voice-seam-declick：逐句拼成整轨时的接缝检查

## English Summary

- **Dub slot fit check**: `voice_slot.py check FILE.srt CLIPS_DIR -o OUT` measures the voiced length of every dubbed line file and compares it with the time slot of its subtitle line; it labels lines as fine, too long, too long but fits the gap, too short, or missing, and writes a redo list with a suggested speed. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It only measures: no service call, no key, no edits to audio or subtitles; you redo lines yourself with the official client.

**关键词**：配音时长对齐检查、配音比字幕长怎么办、配音语速适配视频时长、逐句配音对齐字幕时间、口型同步前配音时长核对、dubbing duration match、dub longer than original line
