---
name: "voice-lip-prep"
description: "口型同步前素材核对、对口型前配音轨检查技能：给做视频翻译配音、短剧出海、广告本地化的人用，解决“新配音轨和视频长度对不上、开头结尾带多余静音、音量削波，丢进对口型工具后嘴型错位或被裁掉”的问题；`check` 读取视频文件头里的时长（MP4、MOV、M4V，不解码、不需要 ffmpeg）和 WAV 配音轨，核对时长差、开头静音、结尾静音、削波、采样率、声道，你用的工具有长度或文件大小上限时可用 `--max-minutes`、`--max-gb` 自己填入；输出 prep_report.csv 和 report.md；`verify` 重新测量并核对报告。脚本只读不改文件，也不调用接口，不做口型同步本身，配音生成才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Check video and dubbed track length before lip sync."
version: "1.0.0"
display_name: "口型同步前素材核对｜视频与配音轨等长·开头结尾静音·削波检查"
display_name_en: "Lip-Sync Prep Check"
description_zh: "口型同步前素材核对：把视频和新配音轨交给对口型工具之前，先核对两者是否等长、开头结尾静音多长、音量有没有削波、采样率够不够，只读不改文件、不调接口，无需显卡也不用装ffmpeg。"
description_en: "Lip-sync prep check: before a video and its new dubbed track go into a lip-sync tool, check that both are the same length, how much silence sits at the head and tail, whether the audio is clipped and its sample rate. Read-only, offline, no GPU, no ffmpeg."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["口型同步前素材核对", "对口型前配音轨检查", "配音和视频时长不一致怎么办", "配音音轨开头结尾静音检查", "配音音量削波检查", "视频配音口型对不上", "lip sync prep check", "dubbed audio length match video", "check audio clipping before lip sync", "dubbing audio video duration mismatch"]
---

# 口型同步前素材核对

![口型同步前素材核对：视频与配音轨的长度和静音检查](assets/cover.png)

口型同步前素材核对是视频配音的交付前自查技能：给做视频翻译配音、短剧出海和广告本地化的人用，解决新配音轨和视频长度不一致、开头结尾带多余静音、音量削波、采样率偏低，丢进对口型工具后嘴型错位或结尾被裁掉的问题，读取视频文件头时长和 WAV 配音轨，逐项核对并给出需要处理的清单。

## 一句话定义

口型同步前素材核对 = 视频文件 + 新配音轨（PCM WAV）→ `voice_lipprep.py check` 读取视频文件头时长并测量配音轨 → 输出时长差、开头静音、结尾静音、削波、采样率的核对表 → 你修好配音轨再交给对口型工具 → `verify` 重新核对；脚本只读不改文件，不调用接口。

## 为什么对口型之前要先核对素材

2026 年 12 月 17 日，ElevenLabs 发布首个口型同步模型 Eleven Lipsync：给它源视频和新音轨，正在说话的人嘴型会对上新音频，官方同时说明只要每位说话者的台词时长保持不变，任何新音频都可以使用。12 月 15 日发布的 Dubbing v2.5 则负责把声音配成多种语言。配音和口型同步连成一条线以后，最容易出问题的不是模型，而是交过去的素材：配音轨比视频长几秒、开头多了一截静音、音量削平了，嘴型就会错位或结尾被裁掉。本技能在交给任何对口型工具之前，先给视频和配音轨做一次体检。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做视频翻译配音的人 | 逐句配完拼成整轨，想确认和视频一样长再去对口型 |
| 短剧出海团队 | 批量集数交付前，每集先过一遍素材核对 |
| 广告本地化的人 | 同一支广告配多个语言版本，每个版本的音轨都要和成片等长 |
| 剪辑师 | 拿到配音师发来的 WAV，先确认开头结尾静音和音量有没有问题 |
| 做口播、讲解视频的博主 | 重配了一句台词后，确认整条音轨没有变长 |

和同类技能的分工：voice-slot-fit 在拼轨之前逐句核对每句配音和字幕时间槽；voice-gap-check 在整轨上核对字幕下有没有声音；voice-loudness-normalize 统一响度；voice-seam-declick 处理拼接处的爆音；**口型同步前素材核对只管“整条配音轨和视频放在一起之前，长度、静音、削波、采样率对不对”**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 视频 `scene.mp4`（MP4、MOV、M4V）和新配音轨 `dub.wav`（PCM WAV） | `prep_report.csv`（检查项、结果、状态、说明）、`report.md` |
| 同样的输入加上 `prep_out/`，运行 `verify` | 终端提示核对通过或失败 |

## 规则说明

1. 视频时长读取 MP4、MOV、M4V 文件头里的时长字段，不解码画面，也不需要 ffmpeg；webm、mkv、avi 请先转成 mp4。
2. 时长差 = 音轨时长 − 视频时长；绝对值不超过 `--tolerance`（默认 0.10 秒）算合适，否则标音轨偏长或偏短。
3. 开头静音、结尾静音：从第一个到最后一个超过阈值（默认 -45 dBFS）的 10 毫秒帧计算；超过 1 秒标“提示”，请确认原片是不是本来就留白。
4. 削波：满刻度样本占全部样本的比例达到 0.05% 以上标“需处理”，说明音量被削平，请降低增益后重新导出。
5. 采样率低于 `--min-rate`（默认 16000）标“提示”；声道和位深只记录，不判断。
6. 你使用的工具有长度或文件大小上限时，用 `--max-minutes`、`--max-gb` 填进去；脚本不知道任何工具的限制，只按你填的值判断。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_lipprep.py selftest
python3 scripts/voice_lipprep.py demo -o lip_demo
python3 scripts/voice_lipprep.py check lip_demo/scene.mp4 lip_demo/dub_ok.wav -o prep_ok
python3 scripts/voice_lipprep.py check lip_demo/scene.mp4 lip_demo/dub_long.wav -o prep_out --max-minutes 0.3
python3 scripts/voice_lipprep.py verify lip_demo/scene.mp4 lip_demo/dub_long.wav prep_out --max-minutes 0.3
```

看报告：

```bash
cat prep_out/report.md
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

用你自己的视频和配音轨运行 `check`；配音轨偏长或偏短时，先用 voice-slot-fit 找出是哪几句，再用官方客户端重配这些句子（`--speed` 取 0.25 到 4），重配后拼轨，再回来核对：

```bash
python3 scripts/miragea_audio.py generate --text "先看第一个问题，配音为什么比原片长。" --actor-name 我的声音 --format wav --speed 1.2 --wait --output clips/002.wav
```

## 分步工作流

![口型同步前素材核对工作流](assets/workflow.png)

1. **准备**：成片视频（mp4）和拼好的整条配音轨（wav）。
2. **check**：读取视频时长，测量配音轨。
3. **看清单**：先处理“需处理”和“音轨偏长、偏短”，再看“提示”。
4. **修音轨**：偏长或偏短回到逐句检查和重配；削波降低增益重新导出；多余静音在剪辑软件里修掉。
5. **verify**：修完重新 `check`，再 `verify` 核对报告。
6. **交付**：全部合适后，再交给你使用的对口型工具。

命令清单见 `examples/notes.txt`。

## 场景示例

**场景一：英文视频译成中文，整轨交给对口型工具。** 视频 8 分 20 秒，拼好的中文配音轨 8 分 23 秒，`check` 报“音轨偏长 3 秒”，结尾静音 3.1 秒，说明多出来的是结尾空白，在剪辑软件里裁掉后重新核对，时长差回到容差内再提交。

**场景二：广告出 3 个语言版本。** 3 条音轨分别 `check` 同一支 30 秒成片，其中一条削波占 0.4%，被标“需处理”，降低 3 分贝重新导出后合适；用 `--max-minutes` 填入工具给出的长度上限，确认成片没有超限。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “对口型之前帮我看看配音轨和视频一样长吗” | `check` 视频和 WAV，读出时长差 |
| “这条配音有没有爆音削波” | 读报告里的削波一行 |
| “开头是不是多了一段静音” | 读开头静音一行，给出秒数 |
| “改完再确认一遍” | 重新 `check`，再 `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_lipprep.py selftest
wrote /tmp/tmp8j_goiyv（scene.mp4 只有影片头、时长 20 秒、不能播放；dub_ok.wav 20.0 秒；dub_long.wav 21.8 秒且音量过大有削波）
selftest ok

$ python3 scripts/voice_lipprep.py demo -o lip_demo
wrote lip_demo（scene.mp4 只有影片头、时长 20 秒、不能播放；dub_ok.wav 20.0 秒；dub_long.wav 21.8 秒且音量过大有削波）

$ python3 scripts/voice_lipprep.py check lip_demo/scene.mp4 lip_demo/dub_ok.wav -o prep_ok
时长差（音轨减视频）：视频 20.00 秒，音轨 20.00 秒，差 +0.00 秒 → 合适
开头静音：0.40 秒 → 合适
结尾静音：0.43 秒 → 合适
削波：0 个满刻度样本（0.000%） → 合适
采样率：24000 Hz → 合适
声道与位深：1 声道，16 位 → 合适
文件大小：视频 0.0 MB，音频 0.9 MB → 合适
需处理 0 项，提示 0 项
输出：prep_ok/prep_report.csv、report.md

$ python3 scripts/voice_lipprep.py check lip_demo/scene.mp4 lip_demo/dub_long.wav -o prep_out --max-minutes 0.3
时长差（音轨减视频）：视频 20.00 秒，音轨 21.80 秒，差 +1.80 秒 → 音轨偏长
开头静音：0.30 秒 → 合适
结尾静音：1.50 秒 → 提示
削波：16624 个满刻度样本（3.177%） → 需处理
采样率：24000 Hz → 合适
声道与位深：1 声道，16 位 → 合适
文件大小：视频 0.0 MB，音频 1.0 MB → 合适
视频长度上限：0.33 分钟，你设的上限 0.3 分钟 → 需处理
需处理 3 项，提示 1 项
输出：prep_out/prep_report.csv、report.md

$ python3 scripts/voice_lipprep.py verify lip_demo/scene.mp4 lip_demo/dub_long.wav prep_out --max-minutes 0.3
检查 8 项，报告 8 行
核对通过：重新测量的结果与报告一致

$ cat prep_out/report.md
# 口型同步前素材核对报告

视频 lip_demo/scene.mp4，音轨 lip_demo/dub_long.wav。

| 检查项 | 结果 | 状态 |
|---|---|---|
| 时长差（音轨减视频） | 视频 20.00 秒，音轨 21.80 秒，差 +1.80 秒 | 音轨偏长 |
| 开头静音 | 0.30 秒 | 合适 |
| 结尾静音 | 1.50 秒 | 提示 |
| 削波 | 16624 个满刻度样本（3.177%） | 需处理 |
| 采样率 | 24000 Hz | 合适 |
| 声道与位深 | 1 声道，16 位 | 合适 |
| 文件大小 | 视频 0.0 MB，音频 1.0 MB | 合适 |
| 视频长度上限 | 0.33 分钟，你设的上限 0.3 分钟 | 需处理 |

## 需要处理

- 时长差（音轨减视频）：视频 20.00 秒，音轨 21.80 秒，差 +1.80 秒（多出 1.80 秒，需要裁掉或把偏长的句子重配）
- 削波：16624 个满刻度样本（3.177%）（占比偏高说明音量被削平，请降低增益后重新导出）
- 视频长度上限：0.33 分钟，你设的上限 0.3 分钟（上限来自你使用的工具，本脚本不知道任何工具的限制）

## 提示

- 结尾静音：1.50 秒（最后一句之后的空白，超过 1 秒请确认是不是原片就留白）

说明：只读取视频的影片头时长和音轨的采样，不解码视频、不改任何文件；上限只按你传入的值判断。
```

路径以你运行时的目录为准。示例视频只有影片头、不能播放，示例音轨是合成音调，不是语音，只用来演示流程。

## 和常见做法的区别

| 对比项 | 提交后看效果 | 逐句检查时长 | 本技能 |
|---|---|---|---|
| 检查时机 | 对口型跑完才发现错位 | 拼轨之前 | 拼轨之后、交给工具之前 |
| 检查对象 | 靠眼睛看嘴型 | 每句配音与字幕时间槽 | 整条配音轨与视频 |
| 能发现削波和多余静音 | 靠耳朵 | 不管 | 逐项给出数字 |
| 改动文件 | 重跑 | 不改 | 只读，不改文件 |

## 常见问题（FAQ）

**配音和视频时长不一致怎么办？**
先看 `check` 报的时长差和结尾静音：多出来的是结尾空白，剪掉即可；是句子变长了，回到逐句检查找出偏长的句子重配。

**对口型之前要检查哪些东西？**
配音轨和视频是否等长、开头结尾有没有多余静音、音量有没有削波、采样率是否够用，以及你使用的工具对长度、文件大小有没有限制。

**配音音轨开头结尾的静音多长算正常？**
没有统一标准；本技能把超过 1 秒的标成提示，请对照原片：原片开口前本来就有留白就不用处理。

**配音音量削波怎么检查？**
`check` 统计满刻度样本占比，达到 0.05% 以上标“需处理”；处理办法是降低增益后重新导出，重新生成配音时用 voice-loudness-normalize 控制响度。

**视频配音口型对不上，是素材问题吗？**
常见原因之一是配音轨比视频长或短、句子时长和原台词差距大；先用本技能排除整轨长度问题，再用逐句检查技能找具体句子。

**视频是 mkv 或 webm 怎么办？**
本技能只读 MP4、MOV、M4V 的文件头；其他格式请先用 ffmpeg 转成 mp4，再核对。

**长度和文件大小的上限是多少？**
不同工具规定不同，本脚本不知道任何工具的限制；请看你使用的工具的官方说明，把数值填进 `--max-minutes` 和 `--max-gb`。

**需要 Key、显卡吗？**
核对不需要 Key，不联网，不需要显卡，也不需要 ffmpeg，只用 Python 3.9+ 标准库；重配句子才需要 Key。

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

- 脚本不做口型同步本身，不解码画面，也不判断配音好不好听，只读文件头和测量配音轨。
- 配音轨必须是 PCM WAV；mp3、m4a 请先转成 wav。
- 视频时长来自文件头，个别损坏或未写完的文件读不出时长，请先重新导出。
- 本技能核对的是整条轨，逐句核对请用 voice-slot-fit。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-slot-fit：逐句配音和字幕时间槽的长度对齐检查
- voice-gap-check：整轨上核对字幕下有没有声音
- voice-loudness-normalize：统一多段配音的响度
- voice-seam-declick：逐句拼成整轨时的接缝检查
- voice-batch-audit：逐句配音文件的缺号、空文件和截断检查

## English Summary

- **Lip-sync prep check**: `voice_lipprep.py check VIDEO.mp4 AUDIO.wav -o OUT` reads the length from the movie header of an MP4 / MOV / M4V file, measures a PCM WAV dubbed track, and reports length difference, head and tail silence, clipping and sample rate; limits on length and file size are only checked when you pass your own values. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It is read-only: no service call, no key, no ffmpeg, no edits to any file; it does not do the lip sync itself.

**关键词**：口型同步前素材核对、对口型前配音轨检查、配音和视频时长不一致怎么办、配音音轨开头结尾静音检查、配音音量削波检查、lip sync prep check、dubbed audio length match video
