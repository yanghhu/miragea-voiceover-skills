---
name: "voice-source-survey"
description: "视频原声体检、视频原声静音段检测的文字技能：给做视频配音、视频翻译、双语字幕和课程出海的人用，解决“不知道原片哪里没人说话”“原声底噪大会不会影响转写”“原声有没有削波失真”“配音前该先看什么”的问题；`survey` 读取 WAV（mp4、mp3 等需要本机有 ffmpeg 转换），按帧测量响度，估算底噪，把整条音轨划成有声段、静音段和短停顿，输出 `spans.csv`（起止秒和类型）、`report.md`（总时长、有声时长、底噪、峰值、削波点数）和 `ideas.txt`；`verify` 重新测量并确认 `spans.csv` 与文件一致；`demo` 生成不含真人声音的合成示例音频。检查按响度进行，分不出人声和音乐，静音段只是“可能没人说话”的提示，请自己听一下确认。脚本不修改任何媒体文件，本地只用 Python 3.9+ 标准库，无需显卡，不联网。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Survey the source audio before dubbing."
version: "1.0.0"
display_name: "视频原声体检｜配音前看静音段底噪削波"
display_name_en: "Source Audio Survey"
description_zh: "视频原声体检：给视频配音或翻译前，测量原声音轨的总时长、有声时长、静音段、底噪、峰值和削波，列出哪些位置没人说话可以不放台词，只出报告不改文件，不联网、无需显卡，可离线试跑。"
description_en: "Source audio survey before dubbing or translating a video: measure total and sounding time, silent stretches, noise floor, peak and clipping, and list where nobody speaks. Report only, the media file is never changed; works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["视频原声体检", "视频原声静音段检测", "配音前检查原声", "音频底噪检测", "音频削波检查", "视频哪里没人说话", "音频静音段检测", "source audio silence detection", "check video audio before dubbing", "audio noise floor and clipping check"]
---

# 视频原声体检

![视频原声体检：配音前看静音段底噪削波](assets/cover.png)

视频原声体检是配音前测量原片音轨的文字技能：给做视频配音、视频翻译、双语字幕和课程出海、想先搞清楚原声里哪里有声哪里没人说话的人用，解决静音段位置不明、底噪偏大怕影响转写、原声削波失真、译文压缩没有参照的麻烦，输出 spans.csv 时间段表和 report.md 体检报告，媒体文件一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。体检本身不需要 Key。

## 一句话定义

视频原声体检 = 原片音轨（WAV，或装有 ffmpeg 时的 mp4、mp3 等） + `voice_source.py survey` → 时间段表 `spans.csv`（哪几秒有声、哪几秒静音）、体检报告 `report.md`（总时长、有声时长、底噪、峰值、削波点数）和建议 `ideas.txt`。脚本只读媒体文件，不修改，不联网，也不做降噪。

## 为什么配音和翻译前要先看一眼原声

2026 年 12 月多篇视频本地化文章都把“素材评估”放在流程第一步：先确认人声是否清晰、有没有明显的底噪和混响、中间有没有大段没人说话的区域，再去做转写、翻译和配音，因为转写的准确率决定后面所有语言版本的上限。其中一篇还提醒，大段无声或纯音乐的位置不需要配音，可以保留或删掉。另一类常见问题是长度：译文往往比原文长，没有停顿可用时只能加速或改稿。这些说法来自第三方文章，不是本技能的实测。

这些事可以先用一份时间段表看清：哪里有声、哪里静音、停顿有多长、底噪离人声有多远、有没有削波。本技能做的就是这一份表，最终怎么处理由你决定。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做视频翻译、出海配音的人 | 配外语之前，先看原片哪几段没人说话，译文压缩时有没有停顿可借用 |
| 做课程、教程录屏的人 | 录屏里有大段操作无声的位置，配音时可以不放台词 |
| 做字幕转写的人 | 转写前看底噪和削波，判断要不要先降噪或换素材 |
| 做口播剪辑的人 | 一键看清有声占比和长停顿，决定要不要先剪掉 |

和同类技能的分工：voice-sample-check 检查克隆用的录音样本；voice-gap-check 检查配音整轨有没有漏配；long-audio-transcribe 把长录音转写成字幕；voice-loudness-normalize 统一配音响度。**视频原声体检只做一件事：配音之前，看原片音轨的有声和静音分布。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一个 WAV，或装有 ffmpeg 时的视频、音频文件 | `spans.csv`（起、止、秒数、类型：有声、静音、短停顿） |
| 可选参数：`--min-silence` 静音至少多少秒才算静音段（默认 1.5）、`--frame` 帧长（默认 0.05 秒）、`--margin-db` 比底噪高多少算有声（默认 12 dB） | `report.md`（总时长、有声时长、底噪、峰值、削波点数、静音段列表） |
| 命令：`survey` 体检、`verify` 核对、`demo` 示例 | `ideas.txt`（下一步建议） |

判定方法：帧响度按 RMS 换算成 dBFS；底噪取所有帧响度的第 10 百分位，有声门限是底噪加 `--margin-db`，且不低于 -60 dBFS；有声段中间不到 0.3 秒的小空隙会并入有声段。这些阈值是你自己可调的设定，不是行业标准。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_source.py selftest
python3 scripts/voice_source.py demo -o source_demo
python3 scripts/voice_source.py survey source_demo/source.wav -o source_out
python3 scripts/voice_source.py verify source_demo/source.wav -o source_out
cat source_out/spans.csv
cat source_out/report.md
```

示例音频是脚本合成的音调和噪声，没有真人声音，只用来试跑。正式使用把 `source_demo/source.wav` 换成你的 WAV 或视频文件：

```bash
python3 scripts/voice_source.py survey 我的视频.mp4 -o source_out
```

视频和 mp3 需要本机装有 ffmpeg；没有 ffmpeg 时脚本给出中文提示，可先用剪辑软件导出 WAV。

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

## 分步工作流

![视频原声体检工作流](assets/workflow.png)

1. **取原片音轨**：直接给视频文件，或先导出 WAV。
2. **survey 体检**：得到 `spans.csv`、`report.md` 和 `ideas.txt`。
3. **先看底噪和削波**：有声段只比底噪高十几 dB，或削波点数很多，转写和配音对齐都更容易出错，先确认来源或降噪。
4. **再看静音段**：静音段是可能没人说话的位置，自己听一遍确认后，配音稿在这些位置可以不放台词，译文压缩时也能借用停顿。
5. **分不出人声和音乐**：有声段里可能是音乐，需要自己听；脚本只按响度判断。
6. **verify 核对**：换了素材或改了阈值后重新 `survey`，再 `verify`。

## 场景示例

**场景一：英文课程配中文前。** 示例音频 40 秒，有声约 28 秒，有 4 段不短于 1.5 秒的静音，分别在第 12.4、23.9、29.9、36.4 秒起；其中第 12.4 秒起的 3.5 秒是最长的一段。配音稿的翻译长于原文时，先看这几段能不能把后一句往后挪一点，而不是整体加速。

**场景二：录屏教程转写前。** 示例音频里有一段持续满幅的 4 秒音调，`report.md` 报告了 3600 个贴近满幅的采样点。真实素材出现大量削波点时，转写文字容易出错，先查录音设备或来源，再决定是否重录。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “配音前先看看这个视频原声怎么样” | 运行 `survey`，按总时长、有声时长、底噪、削波汇总 `report.md` |
| “这个视频哪里没人说话” | 给出 `spans.csv` 中类型为静音的起止时间，提醒自己听一遍确认 |
| “底噪大不大，会不会影响转写” | 给出底噪、有声段比底噪高多少 dB，并引用 `ideas.txt` |
| “别改我的视频” | 只运行 `survey` 和 `verify`，脚本本来就不修改媒体文件 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_source.py selftest
已写出示例：/tmp/tmpg1qalvkb/source.wav（40 秒的合成音频：有声段、静音段、一段削波，没有真人声音）
总时长 40.0 秒，有声约 28.0 秒，底噪 -52.8 dBFS，峰值 -0.0 dBFS，贴近满幅 3600 点
  静音 12.4-15.9 秒（3.5 秒）
  静音 23.9-25.9 秒（2.0 秒）
  静音 29.9-31.4 秒（1.5 秒）
  静音 36.4-40.0 秒（3.6 秒）
明细见 /tmp/tmpg1qalvkb/o/spans.csv，汇总见 /tmp/tmpg1qalvkb/o/report.md
核对通过：spans.csv 共 11 段，与重新测量一致，媒体文件未被改动
selftest ok

$ python3 scripts/voice_source.py demo -o source_demo
已写出示例：source_demo/source.wav（40 秒的合成音频：有声段、静音段、一段削波，没有真人声音）

$ python3 scripts/voice_source.py survey source_demo/source.wav -o source_out
总时长 40.0 秒，有声约 28.0 秒，底噪 -52.8 dBFS，峰值 -0.0 dBFS，贴近满幅 3600 点
  静音 12.4-15.9 秒（3.5 秒）
  静音 23.9-25.9 秒（2.0 秒）
  静音 29.9-31.4 秒（1.5 秒）
  静音 36.4-40.0 秒（3.6 秒）
明细见 source_out/spans.csv，汇总见 source_out/report.md

$ python3 scripts/voice_source.py verify source_demo/source.wav -o source_out
核对通过：spans.csv 共 11 段，与重新测量一致，媒体文件未被改动

$ cat source_out/spans.csv
start,end,seconds,type
0.00,1.00,1.00,短停顿
1.00,7.00,6.00,有声
7.00,7.40,0.40,短停顿
7.40,12.40,5.00,有声
12.40,15.90,3.50,静音
15.90,23.90,8.00,有声
23.90,25.90,2.00,静音
25.90,29.90,4.00,有声
29.90,31.40,1.50,静音
31.40,36.40,5.00,有声
36.40,40.00,3.60,静音

$ cat source_out/report.md
# 原声体检报告

- 来源：source.wav
- 总时长 40.0 秒，有声约 28.0 秒（70%）
- 峰值 -0.0 dBFS，贴近满幅的采样点 3600 个
- 底噪约 -52.8 dBFS，判定有声的门限 -40.8 dBFS，有声段比底噪高约 41 dB
- 不短于设定长度的静音 4 段

- 有 3600 个采样点贴近满幅（可能削波）：原声本身失真时，转写和配音对齐都更容易出错，先确认来源
- 有 4 段不短于设定的静音，这些位置可能是无人说话的画面，配音时可以不放台词（请自己听一下确认）

静音段（秒）：12.4-15.9、23.9-25.9、29.9-31.4、36.4-40.0

这是按响度做的测量，分不出人声和音乐；有声段里可能是音乐或环境声，请自己听一下。媒体文件没有被修改。

$ cat source_out/ideas.txt
有 3600 个采样点贴近满幅（可能削波）：原声本身失真时，转写和配音对齐都更容易出错，先确认来源
有 4 段不短于设定的静音，这些位置可能是无人说话的画面，配音时可以不放台词（请自己听一下确认）
```

路径以你运行时的目录为准。示例音频是合成的。

## 和常见做法的区别

| 对比项 | 打开剪辑软件听一遍 | 只看波形 | 本技能 |
|---|---|---|---|
| 静音段位置 | 靠耳朵记 | 靠肉眼估 | 起止秒写进 `spans.csv` |
| 底噪和削波 | 难量化 | 看得出但没数字 | 底噪 dBFS、峰值、削波点数 |
| 能重复核对吗 | 不能 | 不能 | `verify` 重新测量对比 |
| 分得出人声和音乐吗 | 能（靠听） | 看不出 | 分不出，只按响度 |

## 常见问题（FAQ）

**视频原声体检是什么？**
配音或翻译之前，测量原片音轨的有声时长、静音段、底噪、峰值和削波，列出可能没人说话的位置，只出报告，不改文件。

**视频哪里没人说话怎么找？**
运行 `survey`，看 `spans.csv` 里类型为静音的行；这是按响度判断的，静音段里可能有极轻的声音，请自己听一下确认。

**音频静音段检测怎么设置阈值？**
`--min-silence` 决定多长的安静才算静音段，`--margin-db` 决定比底噪高多少算有声；这两个都是你自己的设定，不是行业标准，素材底噪大时可以把 `--margin-db` 调大。

**音频底噪怎么看？**
`report.md` 里的底噪是所有帧响度的第 10 百分位，单位 dBFS；有声段比底噪高得越多越好，只高十几 dB 时建议转写前先降噪。

**音频削波怎么检查？**
脚本统计贴近满幅的采样点数，数量多说明原声可能失真；它不能判断失真有多严重，请自己听。

**视频原声里有背景音乐怎么办？**
脚本分不出人声和音乐，有声段会把音乐也算进去；有背景音乐的视频请自己听一遍，必要时先分离人声再体检。

**会改我的视频吗？**
不会，脚本只读媒体文件，只写 `spans.csv`、`report.md`、`ideas.txt`。

**这个技能要 Key 吗？**
体检不需要 Key、不联网；只有你后续用官方客户端生成配音时才需要。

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

- 这是按响度做的测量，不是语音检测：分不出人声和音乐，也不判断说了什么。
- 静音段只是“可能没人说话”的提示，请自己听一下再决定配音稿要不要留空。
- 视频、mp3 等需要本机有 ffmpeg 转成 WAV；没有时请先导出 WAV。
- 底噪取第 10 百分位，整条音频几乎没有安静帧时，底噪会被高估，有声门限随之偏高。
- 示例音频是合成的；文中第三方文章来自公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-sample-check：检查克隆用录音样本
- voice-gap-check：检查配音整轨有没有漏配
- long-audio-transcribe：把长录音转写成字幕
- voice-loudness-normalize：统一配音响度
- subtitle-drift-check：查字幕整体时间漂移

**关键词**：视频原声体检、视频原声静音段检测、配音前检查原声、音频底噪检测、音频削波检查、source audio silence detection
