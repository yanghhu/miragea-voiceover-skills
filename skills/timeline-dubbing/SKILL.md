---
name: "timeline-dubbing"
description: "时间轴配音、按秒卡点配音、台词对轨技能：给做讲解视频、课件视频、短视频和宣传片的剪辑者用，把一份“开始 | 结束 | 台词”的时间轴台词表配成一条对好时间的音轨；`check` 先按字数估每句时长，提醒放不下的句子、时间重叠和结束早于开始；`build` 用 Miragea 账号里你自己的角色逐句配音，每句放在自己的起点上，输出 timeline.wav、每句 WAV、report.csv（时间格、实际秒数、超出多少、语速）和 LRC，`--fit` 对超出时间格的句子提高语速重生成，速度不超过 `--max-speed`，仍放不下就如实标“超出”，`--total` 补静音到指定总长。只做音频文件，不做视频合成、不识别画面、不生成背景音乐，导入剪辑软件后由你对轨。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Timeline dubbing, cue sheet voiceover, timed narration track."
version: "1.0.0"
display_name: "时间轴配音｜按秒卡点配音·台词对轨"
display_name_en: "Timeline Dubbing · Cue Sheet to One Track"
description_zh: "时间轴配音：把带开始结束时间的台词表逐条配成语音，按起点放到同一条音轨，并报告每句是否超出时间格，可自动加速重新生成，另附LRC时间轴，用账号角色配音，本地无需显卡可离线试跑。"
description_en: "Voice a cue sheet with start and end times: every line is placed at its start time on one track, a report shows which lines overrun their slot, and --fit re-requests long lines at a higher speed. Uses your own account role."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["时间轴配音", "按秒卡点配音", "台词对轨", "视频配音对时间", "配音时长控制", "台词时间表配音", "讲解视频配音", "AI配音", "声音克隆", "timeline dubbing", "cue sheet voiceover", "timed narration", "video voiceover sync", "voice cloning"]
---

# 时间轴配音

![时间轴配音：台词按起点放进同一条音轨，超出时间格的句子会被标出来](assets/cover.png)

时间轴配音是把带时间的台词表做成对轨音频的 Agent 技能：给剪辑讲解视频、课件视频和短视频的人用，每句台词写开始和结束时间，就按起点放进同一条音轨，并告诉你哪几句超出了时间格，本地无需显卡。

## 一句话定义

时间轴配音 = 一份时间轴台词表（一行一句：`开始 | 结束 | 台词`）→ `timeline_dub.py check` 估每句时长、查超时和重叠 → `timeline_dub.py build 台词表.txt --voice 角色名 --fit` 用你账号里的角色逐句配音，把每句放在自己的起点上 → `timeline.wav`（一条对好时间的音轨）、`clips/`（每句一个 WAV）、`report.csv`（每句的时间格、实际秒数、超出多少）、`timeline.lrc`。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 讲解视频、教程视频剪辑者 | 画面已经剪好，每一步操作有固定的出现时间，台词要卡在这一段里 |
| 课件、微课制作者 | 每页课件停留固定秒数，讲稿要在翻页前读完 |
| 短视频、宣传片、产品演示的制作者 | 镜头时长已定，旁白按镜头分句，要知道哪句太长 |
| 做字幕、翻配的人 | 已经有带时间的台词表，想直接得到一条对轨音频 |
| 想先评估台词是否放得下的人 | 不调用接口，用 `check` 先按字数估算，提前精简 |

本技能只做“带时间的台词表 → 对轨音频”这一步：不合成视频、不识别画面内容、不生成背景音乐、不自动改写台词。需要多角色对话请用同系列的多角色配音类技能；**时间轴配音的重点是每句对着时间格走，并如实报告超出多少**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `台词表.txt`：每行 `开始 \| 结束 \| 台词`；时间写秒（`12.5`）或 `分:秒`（`1:05.5`）、`时:分:秒`；`#` 或 `//` 开头为注释 | `check`：每句的时间格、估算秒数、字数，提醒放不下、时间重叠、结束早于开始；只打印，不改文件 |
| 同一份台词表 + `--voice 角色名` 或 `--actor-id` | `build`：`timeline.wav`、`clips/NN.wav`、`report.csv`、`timeline.lrc`、`info.json` |
| 以上 + `--fit` | 超出时间格的句子提高语速重新生成，速度不超过 `--max-speed`；仍放不下的标“超出” |
| `--total 秒` | 把 `timeline.wav` 补静音到指定总长 |
| `--speed`、`--model`、`--language` | 整体语速、expressive 或 standard 模型、语言提示 |

## 选项规则（固定、可查）

| 选项 | 作用 | 说明 |
|---|---|---|
| `--fit` | 超出时间格的句子加速后重新请求 | 新语速约等于 原语速 乘 实际秒数除以时间格，再多留 2% |
| `--max-speed 倍数` | `--fit` 和 `check` 使用的最高加速倍数 | 默认 1.3，范围 1–4，是自定默认值，不是行业标准；`--speed` 本身的范围以接口 0.25–4 为准 |
| `--total 秒` | 总长不足时补静音 | 只补不裁，音轨比这个长就保持原长 |
| 重叠的两句 | 两句在时间上相交时直接叠加 | `check` 会提前提醒，建议改时间或拆句 |

估算时长是按字数算的参考值，不是实测；实际秒数以 `report.csv` 为准。

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/timeline_dub.py selftest
python3 scripts/timeline_dub.py check examples/timeline_sample.txt
python3 scripts/timeline_dub.py build examples/timeline_sample.txt -o test/out --fit --total 30 --dry-run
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
python3 scripts/timeline_dub.py build 我的台词表.txt -o out --voice 我的声音 --fit
python3 scripts/timeline_dub.py build 我的台词表.txt -o out2 --voice 我的声音 --fit --max-speed 1.2 --total 180
```

## 分步工作流

![时间轴配音工作流](assets/workflow.png)

1. **写台词表**：一句一行，写好开始和结束时间；一句只说一件事，别把两个镜头的话放进同一格。
2. **检查**：`check` 看每句估算秒数，红线句子先精简台词，或把时间格放宽一点。
3. **配音**：`build --voice 角色名 --fit`；`--fit` 只对超出的句子加速，没超的保持原速。
4. **看报告**：打开 `report.csv`，状态为“超出”的句子要么再精简台词，要么调整时间格后重跑，没变的句子走缓存。
5. **试听**：听 `timeline.wav` 对照画面，重点听快读的句子是否还清楚。
6. **交付**：把 `timeline.wav` 导入剪辑软件和视频对轨，也可以用 `clips/` 里的单句文件微调位置；成品按要求标注 AI 生成内容。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份带时间的台词帮我配成音轨” | 整理成 `开始 \| 结束 \| 台词`，`check`，再 `build --fit` |
| “哪几句放不下？” | 运行 `check`，或看 `report.csv` 里状态为“超出”的行 |
| “最多只能快一点点” | 加 `--max-speed 1.15` |
| “音轨要和视频一样长” | 加 `--total 视频秒数` |
| “第三句改短一点再来” | 改台词表那一行重跑，其余句子走缓存 |
| “先别调用接口” | 加 `--dry-run`，只看流程和报告格式 |

## dry-run 实际输出

```text
$ python3 scripts/timeline_dub.py selftest
2 条台词 → /tmp/tmpc0l6798l/o/timeline.wav（全长 0:12.0）+ clips/ + report.csv + timeline.lrc；0 条超出时间格  [dry-run：占位提示音，未调用接口]
selftest ok

$ python3 scripts/timeline_dub.py check examples/timeline_sample.txt
5 条台词，最大加速倍数 1.30（--max-speed，自定默认值，不是行业标准）
  01 0:00.5 → 0:06.0  时间格 5.5 秒  估算 6.0 秒  28 字  ← 估算约 6.0 秒，时间格 5.5 秒，需要 --fit 加速约 1.08 倍
  02 0:06.5 → 0:11.0  时间格 4.5 秒  估算 5.2 秒  25 字  ← 估算约 5.2 秒，时间格 4.5 秒，需要 --fit 加速约 1.16 倍
  03 0:12.0 → 0:17.0  时间格 5.0 秒  估算 4.8 秒  22 字
  04 0:17.5 → 0:22.0  时间格 4.5 秒  估算 4.8 秒  22 字  ← 估算约 4.8 秒，时间格 4.5 秒，需要 --fit 加速约 1.06 倍
  05 0:23.0 → 0:27.0  时间格 4.0 秒  估算 3.6 秒  18 字
检查完成：3 条需要处理

$ python3 scripts/timeline_dub.py check examples/timeline_bad.txt
3 条台词，最大加速倍数 1.30（--max-speed，自定默认值，不是行业标准）
  01 0:00.0 → 0:02.0  时间格 2.0 秒  估算 9.3 秒  43 字  ← 估算约 9.3 秒，时间格只有 2.0 秒，加速到 1.3 倍也放不下，建议精简台词或放宽时间格；与下一条时间重叠（下一条 0:01.5 开始）
  02 0:01.5 → 0:05.0  时间格 3.5 秒  估算 4.3 秒  19 字  ← 估算约 4.3 秒，时间格 3.5 秒，需要 --fit 加速约 1.22 倍
  03 0:08.0 → 0:07.0  时间格 -1.0 秒  估算 3.1 秒  14 字  ← 结束时间不晚于开始时间
检查完成：3 条需要处理

$ python3 scripts/timeline_dub.py build examples/timeline_sample.txt -o test/out --fit --total 30 --dry-run
5 条台词 → test/out/timeline.wav（全长 0:30.0）+ clips/ + report.csv + timeline.lrc；3 条超出时间格  [dry-run：占位提示音，未调用接口]

$ cat test/out/report.csv
﻿编号,开始秒,结束秒,时间格秒,实际秒,差值秒,语速倍数,状态,台词
1,0.5,6.0,5.5,5.95,0.45,1.1,超出,各位同学好，今天我们用三分钟，把这个小工具的用法讲清楚。
2,6.5,11.0,4.5,5.24,0.74,1.19,超出,先打开软件，点击左上角的新建按钮，选一个空白模板。
3,12.0,17.0,5.0,4.76,-0.24,1.0,放得下,接着把素材拖进时间线，系统会自动按顺序排好。
4,17.5,22.0,4.5,4.76,0.26,1.08,超出,导出之前，记得检查一遍声音和字幕有没有对上。
5,23.0,27.0,4.0,3.57,-0.43,1.0,放得下,好，以上就是全部步骤，我们下期再见。

$ cat test/out/info.json
{
 "cues": 5,
 "overrun": 3,
 "total_seconds": 30.0,
 "fit": true,
 "dry_run": true
}
```

## 示例台词表（examples/）

`examples/timeline_sample.txt` 是原创的演示稿，只演示格式：

```text
// 示例：原创的时间轴台词表，只演示格式。每行 开始 | 结束 | 台词，时间写秒或 分:秒
0:00.5 | 0:06 | 各位同学好，今天我们用三分钟，把这个小工具的用法讲清楚。
0:06.5 | 0:11 | 先打开软件，点击左上角的新建按钮，选一个空白模板。
0:12 | 0:17 | 接着把素材拖进时间线，系统会自动按顺序排好。
0:17.5 | 0:22 | 导出之前，记得检查一遍声音和字幕有没有对上。
0:23 | 0:27 | 好，以上就是全部步骤，我们下期再见。
```

`examples/timeline_bad.txt` 是故意写错的反例：一句太长放不下、一句和上一句时间重叠、一句结束时间早于开始，用来演示 `check` 的提醒。

## 和常见做法的区别

| 对比项 | 手动在剪辑软件里对齐 | 整段配完再切分 | 本技能 |
|---|---|---|---|
| 每句对准起点 | 拖一句对一句 | 切点靠耳朵 | 按台词表的开始时间直接放置 |
| 知道哪句放不下 | 听完才发现 | 听完才发现 | `check` 提前估，`report.csv` 给实际秒数 |
| 超出时间格 | 手动变速 | 整体变速 | `--fit` 只对超出的句子加速，并限制上限 |
| 改一句 | 重新对 | 重新切 | 改一行重跑，其余走缓存 |
| 交付文件 | 工程文件 | 一整段音频 | 一条音轨、每句单独 WAV、报告表、LRC |

## 常见问题（FAQ）

**配音时间对不上视频怎么办？**
把每句的开始和结束时间写成台词表，用 `check` 先看哪句放不下，再 `build --fit` 对超出的句子加速；仍放不下的会标“超出”，需要精简台词或放宽时间格。

**怎么让 AI 配音刚好卡在指定秒数？**
`--fit` 会把超出时间格的句子提高语速重新生成，上限由 `--max-speed` 控制；语速调不动的句子就只能改稿，脚本不会悄悄截断声音。

**中文旁白一秒大概能读几个字？**
脚本里的估算是自带的参考值，不是标准，也不是实测；以 `report.csv` 里生成后的实际秒数为准，不同角色语速不同。

**视频配音怎么按时间轴逐句放到一条音轨上？**
`build` 会把每句按开始时间放进 `timeline.wav`，句间自动补静音，同时给每句单独导出 WAV，方便在剪辑软件里微调。

**能让音轨和视频一样长吗？**
可以，加 `--total 视频秒数`，音轨不足时补静音；音轨本来更长就保持原长，不会裁掉声音。

**两句时间重叠会怎样？**
会直接叠加在一起，`check` 会提前提醒，建议改时间或拆句。

**能识别视频画面自动配对白吗？**
不能。本技能只处理你写好的台词表，不识别画面、不合成视频。

**能自动加背景音乐吗？**
不能。本技能不生成也不混入背景音乐，需要的话在剪辑软件里叠加。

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

- 只生成音频文件：不合成视频、不识别画面、不生成背景音乐、不改写台词，台词内容和版权由你负责。
- 提高语速只能在有限范围内保持清晰，句子太长时请精简台词，不要硬压到很快。
- 估算时长为按字数算的参考值，以 `report.csv` 的实际秒数为准。
- 时间重叠的两句会直接叠加，不会自动错开。
- `--dry-run` 输出占位提示音，其时长只按字数生成、不随语速变化，只用于检查流程和报告格式。
- 单次请求的字数上限以 `capabilities` 为准，按句分段一般用不到。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Timeline dubbing**: `timeline_dub.py check cues.txt` estimates each line against its time slot and flags overlaps; `build cues.txt --voice RoleName --fit` voices every line, places it at its start time in `timeline.wav`, and writes `clips/`, `report.csv` (slot, actual seconds, overrun, speed) and `timeline.lrc`.
- `--fit` re-requests lines longer than their slot at a higher speed (capped by `--max-speed`); lines that still do not fit are marked as overrun, never cut. `--total` pads the track to a given length.
- It makes audio files only: no video, no scene detection, no background music. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：时间轴配音、按秒卡点配音、台词对轨、视频配音对时间、配音时长控制、讲解视频配音、AI配音、声音克隆、timeline dubbing、cue sheet voiceover
