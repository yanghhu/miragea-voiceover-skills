---
name: "subtitle-burn-in"
description: "字幕烧录、硬字幕技能：给手里有 SRT 字幕和视频、要把字幕直接烧进画面的人用（竖屏短视频、横屏教程、课程录屏），解决“字幕超出画面”“竖屏字体太小或太大”“不知道 ffmpeg 样式怎么写”“烧完才发现有行太长”的问题；`check` 按视频像素尺寸估算每行宽度，列出超宽的行、显示不足 0.3 秒和读速偏快的字幕；`build` 写出画布与视频同尺寸的 subtitles.ass（字号、边距、描边都是真实像素），可用 `--wrap` 在标点后或汉字之间自动换行，不拆英文单词和数字，并回读核对条数与文字，同时生成 burn.sh（ffmpeg 命令，不自动运行）和烧录报告。它不运行 ffmpeg、不选字体、不翻译、不重新对时间；宽度是估算，字体需要本机已安装，边距由你设置，不保证避开任何 App 的界面按钮。`transcribe` 可用官方客户端的识别能力先生成 SRT。本地只用 Python 3.9+ 标准库，无需显卡，可用示例字幕离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Subtitle burn-in: SRT to a sized ASS, wrap and check lines, write the ffmpeg command."
version: "1.0.0"
display_name: "字幕烧录｜SRT转ASS·超宽行检查·ffmpeg硬字幕命令"
display_name_en: "Subtitle Burn-In · SRT to ASS, Wide-Line Check, ffmpeg"
description_zh: "字幕烧录：把SRT字幕按视频尺寸转成设好字体字号边距的ASS，自动换行并检查超宽行、显示太短和读不过来的字幕，再生成ffmpeg烧录命令，竖屏横屏都适用，本地无需显卡，可离线试跑。"
description_en: "Subtitle burn-in: turn an SRT into an ASS sized for your video, wrap long lines, flag lines that are too wide, too short or too fast, and write the ffmpeg command. Vertical or wide, offline demo, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕烧录", "硬字幕", "SRT转ASS", "字幕烧进视频", "竖屏字幕", "ffmpeg烧录字幕", "字幕超出画面", "字幕字号边距", "burn in subtitles", "hardcode subtitles ffmpeg", "SRT to ASS", "vertical video subtitles", "subtitle safe margin"]
---

# 字幕烧录

![字幕烧录：SRT 按视频尺寸转成 ASS，再烧进画面](assets/cover.png)

字幕烧录是把字幕直接写进视频画面的准备技能：给手里有 SRT 字幕、要出硬字幕视频的人用，解决字幕超出画面、竖屏字号边距不好定、不知道 ffmpeg 怎么写、烧完才发现有行太长的问题，把 SRT 按视频尺寸转成设好样式的 ASS，检查并换行，再生成 ffmpeg 烧录命令。

## 一句话定义

字幕烧录 = 一份 SRT 字幕 + 视频的像素尺寸 → `subtitle_burn.py check` 找出超宽的行 → `build --wrap` 换行并写出 `subtitles.ass` → `burn.sh` 里的 ffmpeg 命令把字幕烧进画面，外加一份写明问题字幕的烧录报告。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 竖屏短视频作者 | 1080x1920 的视频，字幕要大小合适、不超出两侧 |
| 教程和课程制作者 | 横屏录屏要把字幕烧进成片，发到不支持外挂字幕的地方 |
| 做过“烧完才发现”的人 | 导出前先检查哪几条太长、太短、读不过来，不必烧一遍再返工 |
| 不熟悉 ffmpeg 样式的人 | 字体、字号、边距、描边都用命令行参数设置，真实像素，不用手写样式 |
| 配音后补字幕的人 | 用配音或识别得到的 SRT 直接出硬字幕成片 |

和同类技能的分工：字幕格式转换技能负责 SRT、VTT、ASS 之间互转；字幕断句技能按字数重排字幕；字幕不同步检查技能对时间；**字幕烧录专管最后一步：按视频尺寸定样式、检查能不能放得下、给出烧录命令**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 SRT 字幕，视频像素尺寸（如 1080x1920） | `subtitles.ass`：画布与视频同尺寸，字号、边距、描边都是真实像素 |
| 同一份字幕 | `burn_report.md`：自动换行的条数、超宽行、显示太短、读速偏快的字幕 |
| 视频文件名（可选 `--video`） | `burn.sh`：ffmpeg 烧录命令，不会自动运行 |
| 音视频文件 | `transcribe` 生成 `transcript.srt`（需要 Key） |

## 规则说明

- **宽度估算**：汉字和中文标点算 1 个字宽，字母和数字算 0.5，空格算 0.3；每行上限 = （视频宽度 - 两侧边距）÷ 字号。这是估算，不是字体的真实度量，实际宽度以烧录后的画面为准。
- **默认样式**：字体 Noto Sans CJK SC，字号取视频短边的 5%，底边距取高度的 12%，左右边距取宽度的 5%，描边 3 像素，白字黑边。都可以用 `--font`、`--font-size`、`--margin-v`、`--margin-x`、`--outline` 改。
- **换行**：加 `--wrap` 后，超宽的行会尽量均匀地拆成几行，在标点后或汉字之间断开，不拆英文单词和数字，标点不放在行首。
- **检查项**：行太宽；显示不足 0.3 秒；按字宽计读速超过每秒 9（中文即每秒 9 个字）。这些阈值是经验值，你可以对照自己的视频判断。
- **回读核对**：写出 ASS 后重新读一遍，核对条数和文字与 SRT 一致，不一致就报错。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_burn.py selftest
python3 scripts/subtitle_burn.py transcribe --dry-run -o demo_in
python3 scripts/subtitle_burn.py check demo_in/transcript.srt --size 1080x1920
python3 scripts/subtitle_burn.py build demo_in/transcript.srt --size 1080x1920 --wrap --video clip.mp4 -o burn_out
```

换成自己的字幕：把 `--size` 改成你视频的真实像素尺寸，`build` 之后进入输出目录，运行 `sh burn.sh`（视频文件要放在能找到的位置）。`check` 和 `build` 只处理本地文件，不联网；只有 `transcribe` 调用识别接口，需要 Key。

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

![字幕烧录工作流](assets/workflow.png)

1. **准备 SRT**：已有字幕直接用；只有音视频时先 `transcribe` 生成。
2. **check**：填入视频的真实尺寸，看哪几条太宽、太短或读速偏快。
3. **build**：加 `--wrap` 自动换行，读 `burn_report.md` 里剩下的问题，回到字幕里手工改。
4. **烧录**：进入输出目录运行 `sh burn.sh`，命令用 ffmpeg 的 ass 滤镜把字幕画进视频，声音原样复制。
5. **抽帧看**：抽一帧确认字体存在、字号合适、字幕没有压住画面重点，不满意就调参数重新 `build`。

示例命令清单见 `examples/notes.txt`：

```text
# 字幕烧录之后：常见的下一步命令示例
# 1) 在 burn_out 目录运行烧录命令（需要本机 ffmpeg 带 libass，字体要已安装）：
sh burn.sh
# 2) 抽一帧看效果（第 4 秒，缩成 360 宽）：
ffmpeg -ss 4 -i clip_subtitled.mp4 -frames:v 1 -vf scale=360:-1 frame.png
# 3) 字幕太长要先重排：用同系列的字幕断句技能
#    python3 scripts/subtitle_reflow.py check 字幕.srt
# 4) 命令行里查识别接口的限制：
python3 scripts/miragea_audio.py capabilities
```

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这个竖屏视频的字幕烧进去” | 先问或读出视频尺寸，`check`、`build --wrap`，给出 `burn.sh` |
| “字幕会不会超出画面” | 只运行 `check`，读出超宽的条 |
| “字再大一点，位置再高一点” | 调 `--font-size` 和 `--margin-v` 重新 `build` |
| “只有视频，没有字幕” | 先 `transcribe` 生成 SRT，再检查和烧录 |
| “烧完字变成方块” | 说明是本机缺这个字体，换成已安装的字体名重新 `build` |

## dry-run 实际输出

```text
$ python3 scripts/subtitle_burn.py selftest
selftest ok

$ python3 scripts/subtitle_burn.py transcribe --dry-run -o demo_in
wrote demo_in/transcript.srt（5 条，示例字幕）  [dry-run：未调用接口]

$ python3 scripts/subtitle_burn.py check demo_in/transcript.srt --size 1080x1920
画面 1080x1920，字号 54，左右边距 54，每行约 18.0 字宽；共 5 条字幕
  第 2 条 行太宽：这一期讲怎么把字幕烧录进竖屏…（约 38.0 字宽，上限 18.0）
  第 2 条 读不过来：约 9.3 字宽/秒（超过 9）
  第 3 条 行太宽：Check that eve…（约 25.7 字宽，上限 18.0）
  第 4 条 显示太短：只显示 0.20 秒
问题 4 处

$ python3 scripts/subtitle_burn.py build demo_in/transcript.srt --size 1080x1920 --wrap --video clip.mp4 -o burn_out
OK ASS 回读核对：5 条，文字一致
自动换行 2 条，仍有问题 2 处
  第 2 条 读不过来：约 9.3 字宽/秒（超过 9）
  第 4 条 显示太短：只显示 0.20 秒
已写入 burn_out/subtitles.ass、burn.sh、burn_report.md

$ grep Dialogue burn_out/subtitles.ass
Dialogue: 0,0:00:00.00,0:00:02.60,Default,,0,0,0,,大家好，欢迎收看今天的视频。
Dialogue: 0,0:00:02.90,0:00:07.00,Default,,0,0,0,,这一期讲怎么把字幕烧录进竖屏\N短视频，让字幕不被界面按钮挡\N住，也不会超出画面。
Dialogue: 0,0:00:07.30,0:00:10.20,Default,,0,0,0,,Check that every line fits the\Nframe before you export.
Dialogue: 0,0:00:10.50,0:00:10.70,Default,,0,0,0,,好
Dialogue: 0,0:00:11.00,0:00:13.40,Default,,0,0,0,,导出之前再检查一遍。

$ cat burn_out/burn_report.md
# 烧录报告

画面 1080x1920，字体 Noto Sans CJK SC，字号 54，底边距 230，左右边距 54，描边 3。每行约 18.0 字宽（宽度为估算）。

字幕 5 条；自动换行 2 条（第 2、3 条）。

| 条 | 问题 | 说明 |
|---|---|---|
| 2 | 读不过来 | 约 9.3 字宽/秒（超过 9） |
| 4 | 显示太短 | 只显示 0.20 秒 |

烧录命令（未运行）：

    ffmpeg -i "clip.mp4" -vf "ass=subtitles.ass" -c:a copy "clip_subtitled.mp4"

$ cat burn_out/burn.sh
#!/bin/sh
# 在本目录运行；需要本机 ffmpeg 带 libass，字体 Noto Sans CJK SC 需已安装
ffmpeg -i "clip.mp4" -vf "ass=subtitles.ass" -c:a copy "clip_subtitled.mp4"
```

示例字幕是脚本内置的演示文字，含一条故意过长的、一条故意过短的字幕，用来展示检查结果；换成自己的字幕后以你的文件为准。

## 和常见做法的区别

| 对比项 | 剪辑软件里手动加字幕 | 直接写 ffmpeg 的 subtitles 滤镜 | 本技能 |
|---|---|---|---|
| 批量处理很多条 | 逐条操作 | 可以 | 可以 |
| 样式与视频尺寸对应 | 靠肉眼调 | 样式默认画布不一定与视频一致，字号容易偏 | 画布与视频同尺寸，参数是真实像素 |
| 烧前发现过长的行 | 看预览 | 烧完才知道 | `check` 先列出，`--wrap` 自动换行 |
| 可复现 | 难 | 命令可复现 | 命令和 ASS 文件都保存下来 |

## 常见问题（FAQ）

**字幕怎么烧进视频？**
先 `build` 得到 `subtitles.ass`，再运行 `burn.sh` 里的 ffmpeg 命令，用 ass 滤镜把字幕画进画面，声音原样复制。

**SRT 怎么转 ASS？**
`build` 同时完成转换：按视频尺寸写出画布一致的 ASS，字体、字号、边距、描边都可以用参数设置，并回读核对条数和文字。

**竖屏视频字幕多大合适？**
默认字号取短边的 5%，1080x1920 下约 54 像素，每行约 18 个汉字。这是起点，不是标准，请抽帧看后用 `--font-size` 调整。

**字幕超出画面怎么办？**
先 `check` 看哪几条超宽，再用 `build --wrap` 自动换行；仍然太长的字幕请在 SRT 里手工拆句。

**烧录后字幕变成方块怎么办？**
这是烧录的机器上没有安装所选字体。用 `--font` 换成已安装的字体名重新 `build`，再烧录。

**字幕会不会被短视频 App 的按钮挡住？**
不同 App 界面不同，本技能不保证避开。默认底边距取高度的 12%，需要时用 `--margin-v` 加大，并用抽帧结果确认。

**需要 Key 吗？需要显卡吗？哪些 Agent 能用？**
`check` 和 `build` 不需要 Key，不联网，运行 ffmpeg 也不需要联网；只有 `transcribe` 需要 Key，按账号规则计费。不需要显卡。Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等能运行 Python 的 Agent 都能用。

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

- 宽度是估算；字体需要在烧录的机器上已安装，否则会显示成方块。
- 烧录用 ffmpeg 的 ass 滤镜，需要本机 ffmpeg 带 libass；视频会重新编码。
- 不翻译、不重新对时间、不按说话人定位；一条字幕只放在底部居中。
- 烧进画面的字幕无法再关闭，请保留原始 SRT。AI 生成的配音和字幕请按平台要求做好标识。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Subtitle burn-in**: `subtitle_burn.py check` flags lines wider than the frame, cues shown under 0.3 seconds and cues read faster than 9 em per second; `build` writes a `subtitles.ass` whose canvas equals your video size (font size and margins are real pixels), optionally wraps long lines, re-reads it to verify, and writes `burn.sh` with the ffmpeg command (not run). Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- Width is an estimate and the font must be installed on the machine that burns the video; it does not translate, retime, or guarantee clearance of any app's buttons.

**关键词**：字幕烧录、硬字幕、SRT转ASS、字幕烧进视频、竖屏字幕、ffmpeg烧录字幕、burn in subtitles、hardcode subtitles ffmpeg、SRT to ASS
