---
name: "voice-readback-check"
description: "配音核对、配音漏读检查、音频对照文稿技能：给做有声书、广播剧、口播和课程配音的人用，解决“音频这么长，有没有漏读、读错、多读”要从头听一遍的问题；`transcribe` 调用官方客户端的识别接口把本地音频或视频转成文字和 SRT，`compare` 把文稿按句拆开，与识别文字逐字比对（忽略标点和空格），输出 report.md：整体吻合率、低于阈值的句子（文稿原文、识别结果、时间点、疑似漏读或读错）、识别里多出文稿没有的内容，并导出 retake.txt 待重做句清单，可交给配音技能只重做这几句；`verify` 一步完成识别加比对。只比对文字，不评价音色、情绪和停顿；识别本身也会出错，标出的位置需要回听确认。本地只用 Python 3.9+ 标准库，无需显卡，`--dry-run` 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Voice readback check: recognise the audio and diff it with the script."
version: "1.0.0"
display_name: "配音核对｜音频转文字对照文稿·漏读错读检查"
display_name_en: "Voice Readback Check · Find Missed and Misread Lines"
description_zh: "配音核对：把配好的音频识别成文字，逐字对照原文稿，算出整体吻合率，列出漏读、读错和多出的句子并标注时间点，导出待重做句清单，批量配音交付前自查，本地运行无需显卡，可离线试跑。"
description_en: "Voice readback check: recognise a finished voice-over, compare it with the script character by character, get an overall match rate, a list of missed, misread or extra sentences with timestamps, and a retake list. Local, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音核对", "配音漏读检查", "音频对照文稿", "配音错字检查", "AI配音漏句", "有声书配音校验", "配音吻合率", "待重做句清单", "voice readback check", "voiceover script check", "audio vs script", "missed lines in TTS", "TTS accuracy check"]
---

# 配音核对

![配音核对：识别音频后对照文稿，列出漏读、读错和待重做句](assets/cover.png)

配音核对是把配好的音频自动对照原文稿的检查技能：给做有声书、广播剧、口播和课程配音的人用，解决音频太长、不想从头听一遍才能知道有没有漏读、读错、多读的问题，识别音频后逐字比对，输出整体吻合率、待回听的句子和时间点以及待重做句清单，无需显卡。

## 一句话定义

配音核对 = 文稿 + 配好的音频 → `readback_check.py transcribe` 识别成文字 → `readback_check.py compare` 逐字对照 → `report.md` 吻合率与待回听句子 + `retake.txt` 待重做句清单。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做有声书、小说推文的人 | 一章几十分钟，批量生成后想快速知道哪几句被漏读 |
| 做广播剧、有声剧的人 | 逐句台词对照文稿，确认没有丢台词、串台词 |
| 做课程、培训配音的人 | 讲稿改过几版，交付前核对音频和最终稿一致 |
| 做口播、短视频的人 | 成片里的配音是否照最终文案读出来 |
| 需要交付给客户的人 | 交付前留一份核对报告，列出已确认和已重做的句子 |

和同系列技能的分工：转写校对处理的是“识别结果里的错字”，用词表纠正；配音质检看音量、爆音、静音；读音校对在配音前检查多音字。**配音核对专门处理“配好的音频和文稿一不一样”**，是配音交付前的最后一道文字核对。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 文稿 `script.txt`，每行一段，`#` 开头是注释 | 按句拆开的核对对象 |
| `transcribe 音频` | `transcript.txt`、带时间轴的 `transcript.srt` |
| `compare 文稿 识别结果 -o 目录` | `report.md` 核对报告、`retake.txt` 待重做句清单 |
| `verify 文稿 音频 -o 目录` | 以上全部，一步完成 |

## 文件格式

文稿，每行一段，`#` 开头的行是注释，不参与核对：

```text
# 示例文稿：每行一段，# 开头是注释
大家好，欢迎收听今天的节目。
这一期我们聊三件和睡眠有关的小事。
第一，睡前一小时放下手机。
第二，每天固定起床的时间。
第三，午后不再喝咖啡。
谢谢收听，我们下期再见。
```

## 快速开始

先离线试跑，不需要 Key、不联网（示例识别结果里故意有一处读法不同、一处漏读）：

```bash
python3 scripts/readback_check.py selftest
python3 scripts/readback_check.py transcribe -o test/out --dry-run
python3 scripts/readback_check.py compare examples/script.txt test/out/transcript.srt -o test/out
python3 scripts/readback_check.py verify examples/script.txt 配好的音频.wav -o test/out2 --dry-run
```

换成自己的音频：识别要调用接口，需要 Key。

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

核对自己的音频：

```bash
python3 scripts/readback_check.py verify 我的文稿.txt 配好的音频.wav -o check_out
```

## 分步工作流

![配音核对工作流](assets/workflow.png)

1. **准备文稿**：用最终定稿的文字，每行一段，和配音时用的是同一份。
2. **transcribe**：识别配好的音频，得到文字和带时间轴的 SRT。
3. **compare**：按句比对，看终端里的整体吻合率，再打开 `report.md`。
4. **回听**：只听报告标出的句子和时间点，判断是真的漏读读错，还是识别不准。
5. **重做**：把 `retake.txt` 交给配音技能只重做这几句，替换进成片。
6. **再核对**：重新合成后再跑一遍，直到没有需要回听的句子。
7. **标注**：对外发布时按平台要求标注 AI 生成内容。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “看看这段配音有没有漏句” | `verify 文稿 音频`，读 `report.md` 里的疑似漏读 |
| “吻合率多少” | 看终端第一行和报告开头的整体吻合率 |
| “哪几句要重做” | 给出 `retake.txt`，并附每句的时间点 |
| “阈值调严一点” | 加 `--threshold 0.95` 重新 `compare` |
| “先别联网” | 加 `--dry-run`，只用内置示例走一遍 |

## dry-run 实际输出

```text
$ python3 scripts/readback_check.py selftest
selftest ok

$ python3 scripts/readback_check.py transcribe -o test/out --dry-run
wrote test/out/transcript.srt, transcript.txt (5 句)  [dry-run：示例识别结果，未调用接口]

$ python3 scripts/readback_check.py compare examples/script.txt test/out/transcript.srt -o test/out
整体吻合率 84.1%：文稿 6 句，需回听 2 句，多出内容 1 处 → test/out/report.md、retake.txt

$ python3 scripts/readback_check.py verify examples/script.txt 配好的音频.wav -o test/out2 --dry-run
wrote test/out2/transcript.srt, transcript.txt (5 句)  [dry-run：示例识别结果，未调用接口]
整体吻合率 84.1%：文稿 6 句，需回听 2 句，多出内容 1 处 → test/out2/report.md、retake.txt
```

## 和常见做法的区别

| 对比项 | 从头听一遍 | 只看字幕 | 本技能 |
|---|---|---|---|
| 找漏读 | 要听完全程 | 字幕来自文稿时发现不了 | 识别实际读出的内容再对照文稿 |
| 定位 | 靠记忆 | 无 | 报告给出时间点和识别结果 |
| 返工 | 凭感觉挑句子 | 无 | `retake.txt` 一句一行 |
| 留档 | 无 | 无 | `report.md` 可存档 |

## 常见问题（FAQ）

**AI配音漏读怎么检查？**
把配好的音频用 `transcribe` 识别成文字，再用 `compare` 与文稿逐字对照；吻合率低、被标为“疑似漏读”的句子就是要回听的位置。

**怎么知道有声书配音有没有读错字？**
`compare` 会列出低于阈值的句子，并同时给出文稿和识别结果，一眼看出差在哪里；读错的字再回听确认。

**音频对照文稿的吻合率多少算合格？**
没有统一标准。默认阈值是 90%，用来筛出需要回听的句子，可以用 `--threshold` 调整；吻合率不等于质量分。

**识别出来的字和文稿不一样，一定是配音错了吗？**
不一定。识别本身也会出错，数字、英文缩写和同音字尤其容易不同，所以报告只是定位，必须回听确认。

**数字被识别成汉字，会被当成读错吗？**
可能会被标出来。报告会在含阿拉伯数字的句子下提示“请直接回听”，回听确认读法正确即可。

**可以只重做有问题的那几句吗？**
可以。`retake.txt` 一句一行，交给你正在用的配音技能只重做这几句，再替换进成片，其余部分不用动。

**需要联网和 Key 吗？**
`selftest`、`compare` 和 `--dry-run` 不联网；`transcribe` 和 `verify` 正式识别要 Key，并按账号规则计费。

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

- 只比对文字：不评价音色、情绪、语速和停顿，也不检查音量和爆音。
- 识别结果不是标准答案，数字、英文缩写、同音字和人名容易出入，标出的位置必须回听。
- 不区分说话人，多角色台词按文稿顺序整体比对。
- 逐字比对按顺序进行，整段被调换顺序时吻合率会偏低，以回听为准。
- 阈值默认 90% 是本技能自定的筛选值，不是行业标准。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voice readback check**: `readback_check.py transcribe` recognises a finished voice-over (text plus a timed SRT) with the official client; `compare` matches the script and the recognised text character by character, ignoring punctuation and spaces.
- `report.md` gives the overall match rate, every sentence below the threshold with the script line, what was recognised and the timestamp, and extra text that is not in the script; `retake.txt` lists the sentences to re-generate. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- Text comparison only: no judging of voice, emotion or pauses, and the recogniser can be wrong too, so every flagged place needs a listen.

**关键词**：配音核对、配音漏读检查、音频对照文稿、配音错字检查、AI配音漏句、有声书配音校验、配音吻合率、voice readback check
