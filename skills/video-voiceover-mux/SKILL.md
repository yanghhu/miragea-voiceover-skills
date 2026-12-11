---
name: "video-voiceover-mux"
description: "配音合成进视频、视频换配音技能：给已经有配音 WAV、想把它放回视频里的人用（口播、短剧、解说、课程、翻配后的成片），解决“配音做好了不知道怎么合进视频”“合进去后原声盖住配音”“配音比视频长被截掉”“合完不知道对不对”的问题；`probe` 用 ffprobe 读视频时长和有无原声，`check` 对比配音长度并报告超长、无原声、削波、太小声，`build` 写出可读可改的 mux.sh（ffmpeg 命令），加 `--run` 才真正合成：keep 模式保留原声、降低指定分贝并在配音说话时用 sidechaincompress 自动压低，replace 模式只留配音；画面流直接复制不重编码，音频转 AAC；`verify` 回读结果核对时长、画面和声音、峰值响度。`voice` 可用官方客户端的生成能力把文稿逐句配成 voice.wav。它不选配乐、不改画面、不翻译、不对口型，压低程度由你调参数，不保证任何平台的响度标准。本地需要 Python 3.9+ 标准库和 ffmpeg，无需显卡，selftest、check 和只写命令不需要 Key。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Voice-over muxing: put a voice-over WAV on a video with ffmpeg, keep and duck the original sound or replace it, then verify."
version: "1.0.0"
display_name: "配音合成进视频｜保留原声压低·替换原声·ffmpeg合成"
display_name_en: "Voice-over Muxing · Keep and Duck Original Sound"
description_zh: "配音合成进视频：把配音WAV用ffmpeg放上本地视频，可保留原声并在说话时自动压低，或直接替换原声，画面不重编码，合成前检查时长，合成后核对结果，无需显卡，可离线生成命令。"
description_en: "Voice-over muxing: lay a voice-over WAV on a local video with ffmpeg, keep the original sound and duck it while the voice speaks, or replace it. Picture is copied, length checked before and after. No GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音合成进视频", "视频换配音", "配音合成", "原声压低", "保留原声配音", "ffmpeg合成配音", "视频替换音轨", "配音超过视频时长", "mux voiceover into video", "ffmpeg replace audio track", "duck original audio", "add voiceover to video ffmpeg", "sidechaincompress"]
---

# 配音合成进视频

![配音合成进视频：保留原声并在说话时压低，画面不重编码](assets/cover.png)

配音合成进视频是把现成的配音 WAV 放回本地视频的技能：给手里有口播、短剧、解说或翻配配音、却不知道怎么合进视频的人用，解决原声盖住配音、配音比视频长被截掉、合完不知道对不对的问题，先检查长度和原声，再写出可读的 ffmpeg 命令，合成时画面不重编码，并回读核对结果。

## 一句话定义

配音合成进视频 = 一段视频 + 一份配音 WAV → `voice_mux.py check` 对比时长和原声 → `build` 写出 `mux.sh`（ffmpeg 命令）→ 加 `--run` 合成 `result.mp4`（keep：保留原声并在配音说话时压低；replace：只留配音；画面直接复制）→ `verify` 回读核对。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 口播和课程博主 | 配音已经做好，要放回屏幕录制或口播视频里 |
| 短剧和解说作者 | 解说配音要压在原片声音上面，原声还要留着 |
| 翻配和本地化团队 | 译配后的整轨配音要放回片子，按时间点开始 |
| 做过合成却翻车的人 | 配音被原声盖住、配音比视频长被截掉、合完没人核对 |
| 命令行不熟的人 | 想要一条能看懂、能改、能复核的 ffmpeg 命令 |

和同类技能的分工：配音干声交付技能把逐句配音对位成整轨；时间轴配音技能按秒卡点生成整轨；字幕烧录技能把字幕画进视频；**配音合成进视频只管最后一步：把整轨配音放到视频的声音上，并核对结果**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 本地视频（mp4、mov 等 ffmpeg 能读的格式） | 屏幕上的体检结果：时长、有无画面和原声 |
| 配音 WAV（自己生成或已有） | 超长、无原声、削波、太小声的提醒 |
| 以上两者加模式和起点 | `mux.sh`：可读可改的 ffmpeg 命令；加 `--run` 得到 `result.mp4` |
| `result.mp4` 和原视频 | `verify` 的核对：时长相差不超过 0.3 秒、有画面有声音、平均和峰值响度 |

## 规则说明

- **keep 模式**：原声先降低 `--orig-db` 分贝（默认 -6），再用 `sidechaincompress`，以配音为触发信号，配音说话时进一步压低原声（`--ratio` 默认 8，数值越大压得越多），最后和配音混合。压低程度由你调，默认值只是起点，不保证符合任何平台的响度标准。
- **replace 模式**：丢掉原声，只留配音。视频没有音频流时，keep 会自动退成 replace，并在输出里说明。
- **起点**：`--start` 指定配音从视频第几秒开始（用延迟实现）。
- **长度**：输出长度取视频长度；配音比视频长的部分会被截掉，`check` 会先告诉你多出几秒。
- **不重编码画面**：画面流用 `-c:v copy`，速度快、画质不变；音频编码成 AAC。
- **回读核对**：`verify` 用 ffprobe 看画面和声音是否都在、时长是否与原视频相差不超过 0.3 秒，并用 ffmpeg 的 volumedetect 报告平均和峰值响度。

## 快速开始

先离线试跑，不需要 Key、不联网，需要本机装有 ffmpeg 和 ffprobe：

```bash
python3 scripts/voice_mux.py selftest
python3 scripts/voice_mux.py demo -o mux_demo
python3 scripts/voice_mux.py check mux_demo/demo_video.mp4 mux_demo/voice.wav --start 0.5
python3 scripts/voice_mux.py build mux_demo/demo_video.mp4 mux_demo/voice.wav -o mux_out --start 0.5 --run
python3 scripts/voice_mux.py verify mux_out/result.mp4 --video mux_demo/demo_video.mp4
```

换成自己的文件：把示例路径换成你的视频和配音。`probe`、`check`、`build`、`verify` 只处理本地文件，不联网；只有 `voice` 命令调用生成接口，需要 Key。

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
python3 scripts/voice_mux.py voice examples/script.txt -o mux_voice --dry-run
```

正式生成配音：`python3 scripts/voice_mux.py voice 文稿.txt -o mux_voice --voice 你的角色名`，得到 `mux_voice/voice.wav`，再交给 `build`。

## 分步工作流

![配音合成进视频工作流](assets/workflow.png)

1. **probe**：读视频时长、有没有原声，也看配音文件的长度和峰值。
2. **check**：配音会不会比视频长、视频有没有原声、配音是否削波或太小声。
3. **build**：写出 `mux.sh`，先读一遍命令，需要时改参数；不加 `--run` 不会合成。
4. **--run**：真正合成 `result.mp4`，画面直接复制，音频转 AAC。
5. **verify**：核对时长、画面和声音，并用耳朵听一遍压低是否合适，不合适就调 `--orig-db` 和 `--ratio` 重做。

示例文稿和命令清单见 `examples/script.txt` 与 `examples/notes.txt`：

```text
这一段是配音示例。
原声会在我说话的时候自动压低。
说完以后，原声又回来了。
```

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这段配音放进视频，原声留着” | `check` 后 `build --mode keep --run` |
| “原声不要了，只留配音” | `build --mode replace --run` |
| “配音从第 3 秒开始” | 加 `--start 3` |
| “原声还是太响” | 调低 `--orig-db`（如 -10）或调大 `--ratio` 后重做 |
| “合出来对不对” | `verify` 核对时长、画面、声音、响度 |
| “先给我命令看看” | 不加 `--run`，给你看 `mux.sh` |

## dry-run 实际输出

```text
$ python3 scripts/voice_mux.py selftest
wrote /tmp/tmpjnr2mq4e/demo_video.mp4（8 秒，测试图像加 220Hz 原声）
wrote /tmp/tmpjnr2mq4e/voice.wav（4.9 秒，测试提示音代替配音）
wrote /tmp/tmpjnr2mq4e/mux.sh（模式 keep）
wrote /tmp/tmpjnr2mq4e/result.mp4
selftest ok

$ python3 scripts/voice_mux.py demo -o mux_demo
wrote mux_demo/demo_video.mp4（8 秒，测试图像加 220Hz 原声）
wrote mux_demo/voice.wav（4.9 秒，测试提示音代替配音）

$ python3 scripts/voice_mux.py probe mux_demo/demo_video.mp4 --voice mux_demo/voice.wav
视频：时长 8.00 秒，画面有，原声有
配音：时长 4.90 秒，峰值 -6.0 dBFS

$ python3 scripts/voice_mux.py check mux_demo/demo_video.mp4 mux_demo/voice.wav --start 0.5
视频 8.00 秒；配音 4.90 秒，从 0.50 秒开始，到 5.40 秒结束
没有发现问题

$ python3 scripts/voice_mux.py build mux_demo/demo_video.mp4 mux_demo/voice.wav -o mux_out --start 0.5 --run
wrote mux_out/mux.sh（模式 keep）
wrote mux_out/result.mp4

$ python3 scripts/voice_mux.py verify mux_out/result.mp4 --video mux_demo/demo_video.mp4
结果：时长 8.00 秒（原片 8.00 秒），画面有，声音有
响度：平均 -13.0 dB，峰值 -6.0 dB
核对通过

$ python3 scripts/voice_mux.py voice examples/script.txt -o mux_voice --dry-run
wrote mux_voice/voice.wav（3 句，8.5 秒）  [dry-run：占位提示音，未调用接口]
```

示例视频是测试图像加一个持续的测试音，配音是测试提示音，只用来演示流程；换成自己的文件后以你的文件为准。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 剪辑软件手动拖轨 | 手写 ffmpeg 命令 | 本技能 |
|---|---|---|---|
| 合成前检查长度 | 靠肉眼看时间线 | 没有检查 | `check` 先报告超长和无原声 |
| 保留原声并自动压低 | 手动画音量包络 | 要自己写 sidechaincompress | keep 模式内置 |
| 命令可复核 | 看不到命令 | 命令在你自己手里 | 写出 `mux.sh`，可读可改 |
| 合完核对 | 靠听 | 通常没有 | `verify` 回读时长、画面、声音、响度 |

## 常见问题（FAQ）

**怎么把配音放进视频并保留原声？**
用 `build 视频 voice.wav --mode keep --run`。原声会先降低指定分贝，并在配音说话时再自动压低，之后和配音混合；默认值只是起点，听完可调参数重做。

**怎么用 ffmpeg 替换视频的原声？**
用 `--mode replace`，脚本写出的命令把画面流复制、音频换成你的配音。命令会保存在 `mux.sh`，你可以直接看到和修改。

**配音比视频长会怎样？**
输出长度取视频长度，多出的部分会被截掉。`check` 会先告诉你多出几秒，可以改 `--start`、缩短文稿或调快语速重新生成。

**视频没有原声时 keep 模式怎么办？**
没有音频流可保留，脚本会自动按 replace 处理并在输出里说明，不会报错中断。

**合成会重新编码画面吗？**
不会，画面流直接复制，画质不变；只有音频编码成 AAC。需要别的音频编码，可以改 `mux.sh` 里的参数。

**需要 Key 和显卡吗？需要装什么？**
合成本身不需要 Key，也不需要显卡，但需要本机装有 ffmpeg 和 ffprobe。只有 `voice` 命令用官方客户端的生成能力，需要 Key，按账号规则计费。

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

- 需要本机装有 ffmpeg 和 ffprobe，且 ffmpeg 版本支持 sidechaincompress 和 amix 的 normalize 参数（较新的 4.4 以上版本）。
- 只做声音合成：不选配乐、不改画面、不翻译、不对口型、不去除原声里的人声。
- 压低程度靠参数和耳朵判断，不保证符合任何平台的响度标准；成片请自行试听。
- 输出为 mp4 容器时音频编码为 AAC；其他容器请改 `mux.sh`。AI 生成的配音请按平台要求做好标识。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voice-over muxing**: `voice_mux.py check` compares a voice-over WAV with a local video (length, original audio, clipping); `build` writes a readable ffmpeg command in `mux.sh` and, with `--run`, mixes the voice over the original sound (ducked with sidechaincompress) or replaces it, copying the video stream; `verify` re-reads the result with ffprobe and volumedetect. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It needs ffmpeg and ffprobe. It does not pick music, change the picture, translate, or lip-sync.

**关键词**：配音合成进视频、视频换配音、原声压低、保留原声配音、ffmpeg合成配音、视频替换音轨、mux voiceover into video、ffmpeg replace audio track、duck original audio
