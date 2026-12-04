---
name: "emotion-tag-voiceover"
description: "情绪标签配音、台词情绪标注、同一句话多标签试听技能：给做短剧、广播剧、有声小说和角色对白的人用，想让每句台词带不同语气；稿子里每句行首用方括号写标签，例如 [着急]你怎么才回来；`check` 核对稿子里的标签是不是账号当前可用的标签（对照 capabilities 返回的 tags 列表），写错的给出最接近的写法；`audition` 把同一句话分别用不同标签和无标签各生成一遍，拼成一条试听音轨；`build` 用 Miragea 账号里你自己的角色逐句配音，每句带自己的标签，多说话人可分别指定角色，拼成 full.wav，另给每句 WAV、manifest.csv、LRC。标签由服务端定义，脚本不自造标签；只做音频文件，不改写台词、不换声线、不做背景音乐。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Emotion tag voiceover, per-line tags, audition tags."
version: "1.0.0"
display_name: "情绪标签配音｜台词情绪标注·同句多标签试听"
display_name_en: "Emotion Tag Voiceover · Per-line Tags"
description_zh: "情绪标签配音：给每句台词加上情绪标签，先用同一句话对比试听不同标签，再核对标签是否是账号可用的，最后逐句配音拼成完整音轨，附清单和LRC，用你账号里的角色，本地无需显卡可离线试跑。"
description_en: "Put an emotion tag in front of each line, audition one line under several tags, check the labels against what your account offers, then voice the script line by line into one track. Manifest and LRC. Uses your own account role."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["情绪标签配音", "台词情绪标注", "AI配音情绪标签", "AI配音怎么加情绪", "配音语气标签", "多标签试听", "AI配音", "声音克隆", "emotion tag voiceover", "per-line emotion tags", "audition tags", "expressive TTS tags", "voice cloning"]
---

# 情绪标签配音

![情绪标签配音：每句台词一个情绪标签，先试听再配音](assets/cover.png)

情绪标签配音是给每句台词标注情绪标签再配音的 Agent 技能：给做短剧、广播剧、有声小说和角色对白的人用，解决整段配音语气一个样的问题，先试听标签、再核对标签、最后逐句配音，本地无需显卡。

## 一句话定义

情绪标签配音 = 一份台词稿（一句一行，行首用方括号写情绪标签，如 `[着急]你怎么才回来？`）→ `emotion_tags.py check 稿子.txt --tags 标签表` 核对标签是不是账号当前可用的 → `emotion_tags.py audition "台词" --labels 标签甲,标签乙` 同一句话各带一个标签试听 → `emotion_tags.py build 稿子.txt -o out --voice 角色名` 逐句带各自的标签配音 → `full.wav`（完整音轨）、`lines/`（每句一个 WAV）、`manifest.csv`（每句的说话人、标签、时间）、`full.lrc`。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 短剧、漫剧、广播剧的创作者 | 同一场戏里有着急、难过、轻笑，不想整段都是一个语气 |
| 有声小说、有声书的制作者 | 对白和旁白需要不同的情绪，逐句标注后一次生成 |
| 角色对白、游戏台词的制作者 | 一句台词想先试听几种标签，再决定用哪个 |
| 想让 AI 配音更有语气的人 | 搜“AI配音怎么加情绪”，却不知道标签写在哪里、写对没有 |
| 用 Agent 批量配音的人 | 让 Agent 先核对标签再生成，避免写错标签白跑一轮 |

本技能只做“稿子里的情绪标签 → 逐句配音”：标签是服务端为所选模式定义的（见 `capabilities` 返回的 `tags[].label`），脚本不自造标签、不保证每个标签都有同样明显的效果；不改写台词、不换声线、不做背景音乐。要整篇口播配音请用同系列的口播配音类技能；**情绪标签配音的重点是每句一个标签、写错能提前发现、同一句话能先对比试听**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 台词稿 `稿子.txt`：一句一行，可写 `说话人：`，行首 `[标签]` 或 `【标签】`，空行分段，`#` 开头为注释 | `check`：说话人、每个标签用了几句、没有标签的句子数、粗估时长 |
| `--tags` 标签表：每行一个标签，或 `capabilities` 保存下来的 JSON | `check` 和 `build` 会核对标签，不在表里的报出来并给最接近的写法 |
| `audition "台词" --labels 甲,乙` | `audition_all.wav`（无标签对照加每个标签各一遍）、`audition/` 单独文件、`audition.txt` |
| `build 稿子.txt --voice 角色名` | `full.wav`、`lines/NN.wav`、`manifest.csv`、`full.lrc` |
| `--cast 说话人=角色名`（可重复） | 不同说话人用账号里不同的角色配音 |
| `--default-label 标签` | 没写标签的句子统一用这个标签 |
| `--gap`、`--para-gap` | 句间停顿（默认 0.4 秒）、空行处的段间停顿（默认 0.9 秒），都是自定默认值 |
| `--speed`、`--model`、`--language` | 整体语速、expressive 或 standard 模型、语言提示 |

## 稿子怎么写

```text
# 示例：一段两人对话的广播剧小片段（原创）。行首方括号里写情绪标签；说话人写在最前面，用冒号隔开。
旁白：[平静]凌晨一点，小满还在客厅里等人。
小满：[着急]你怎么才回来？电话也不接。
阿远：[叹气]项目临时加了个会，手机放包里了。

小满：[难过]我一个人坐了三个小时。
阿远：[温柔]对不起，下次我提前发消息。
小满：[轻笑]好吧，原谅你一次。
```

- 说话人写在最前面，用冒号隔开；不写说话人也可以。
- 标签写在台词前面的方括号里，一句可以叠多个，但建议一句一个主要情绪。
- 标签写在方括号里，不会被念出来；它被作为 `--tag` 传给官方客户端。
- 示例里的标签只是演示格式，真正可用的标签以你账号的 `capabilities` 为准。

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/emotion_tags.py selftest
python3 scripts/emotion_tags.py check examples/script.txt --tags examples/tags.txt
python3 scripts/emotion_tags.py audition "你怎么才回来？" --labels 着急,难过 -o test/aud --dry-run
python3 scripts/emotion_tags.py build examples/script.txt -o test/out --tags examples/tags.txt --dry-run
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

先把 `capabilities` 的返回内容保存成 `caps.json`（用你习惯的方式保存即可），再运行：

```bash
python3 scripts/emotion_tags.py check 我的稿子.txt --tags caps.json
python3 scripts/emotion_tags.py audition "你怎么才回来？" --labels 标签甲,标签乙 -o out --voice 我的声音
python3 scripts/emotion_tags.py build 我的稿子.txt -o out --voice 我的声音 --cast 旁白=我的旁白
```

`caps.json` 里是 `capabilities` 返回的内容，脚本会从里面读出 `tags[].label`，不需要手抄。

## 分步工作流

![情绪标签配音工作流](assets/workflow.png)

1. **取标签**：运行 `capabilities` 保存结果，看当前模式开放了哪些标签。
2. **写稿**：每句行首写一个标签，说话人写在最前面。
3. **核对**：`check` 一遍，写错的标签会给出最接近的写法。
4. **试听**：拿拿不准的那几句，用 `audition` 同一句话各带一个标签听一遍。
5. **配音**：`build` 逐句带标签生成，拼成完整音轨。
6. **交付**：看 `manifest.csv` 核对每句的标签和时间，按要求标注 AI 生成内容。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这段台词给我加点情绪” | 读 `capabilities` 的标签，给每句选标签，写成稿子，先 `check` |
| “这句话用哪个标签好听？” | `audition` 同一句话各带几个标签，让你对比 |
| “标签写对了吗？” | `check 稿子.txt --tags caps.json`，报出不在表里的标签 |
| “旁白和主角用不同的声音” | `build` 加 `--cast 旁白=角色A --cast 主角=角色B` |
| “先别调用接口” | 加 `--dry-run`，只看流程和清单格式 |
| “我要每句单独的文件” | 使用 `lines/NN.wav` |

## dry-run 实际输出

```text
$ python3 scripts/emotion_tags.py selftest
3 句 → /tmp/tmpfpee1e1c/o/full.wav（全长 0:04.2）、lines/、manifest.csv、full.lrc  [dry-run：占位提示音，未调用接口]
selftest ok

$ python3 scripts/emotion_tags.py check examples/script.txt --tags examples/tags.txt
共 6 句｜说话人：小满、旁白、阿远｜带标签 6 句，无标签 0 句｜粗估时长 16 秒
  标签 叹气：1 句
  标签 平静：1 句
  标签 温柔：1 句
  标签 着急：1 句
  标签 轻笑：1 句
  标签 难过：1 句
标签核对通过：稿子里的 6 个标签都在标签表里（共 8 个可用）

$ python3 scripts/emotion_tags.py audition "你怎么才回来？" --labels 着急,难过 -o test/aud --dry-run
试听 3 个版本（含无标签对照）→ test/aud/audition_all.wav 和 audition/  [dry-run：占位提示音，未调用接口]

$ python3 scripts/emotion_tags.py build examples/script.txt -o test/out --tags examples/tags.txt --dry-run
6 句 → test/out/full.wav（全长 0:18.4）、lines/、manifest.csv、full.lrc  [dry-run：占位提示音，未调用接口]

$ cat test/aud/audition.txt
同一句：你怎么才回来？
audition/00_无标签.wav	（无标签）
audition/01_着急.wav	着急
audition/02_难过.wav	难过

$ cat test/out/manifest.csv
﻿编号,说话人,标签,开始秒,时长秒,台词
1,旁白,平静,0.0,3.1,凌晨一点，小满还在客厅里等人。
2,小满,着急,3.5,2.77,你怎么才回来？电话也不接。
3,阿远,叹气,6.66,3.33,项目临时加了个会，手机放包里了。
4,小满,难过,10.9,2.38,我一个人坐了三个小时。
5,阿远,温柔,13.68,2.62,对不起，下次我提前发消息。
6,小满,轻笑,16.7,1.67,好吧，原谅你一次。
```

## 和常见做法的区别

| 对比项 | 整段配音一个语气 | 手动逐句试标签 | 本技能 |
|---|---|---|---|
| 每句不同情绪 | 不能 | 能，靠手动 | 稿子里每句一个标签，一次生成 |
| 标签写错 | 不知道 | 生成后才发现 | `check` 提前核对并给出最接近的写法 |
| 选哪个标签 | 靠猜 | 一句句试 | `audition` 同一句话对比试听 |
| 多说话人 | 分开做再拼 | 手动拼 | `--cast` 指定角色，自动拼接 |
| 交付文件 | 一整段音频 | 零散文件 | 完整音轨、每句 WAV、清单、LRC |

## 常见问题（FAQ）

**AI配音怎么加情绪？**
在稿子每句行首用方括号写标签，例如 `[着急]你怎么才回来？`。标签要用账号当前模式开放的，先运行 `capabilities` 看 `tags[].label`。

**AI配音有哪些情绪标签？**
标签由服务端为所选模式定义，数量和名称会变，所以以 `capabilities` 的实时返回为准。本技能不自造标签，示例里的标签只是演示格式。

**怎么知道自己写的情绪标签对不对？**
把 `capabilities` 的输出存成 `caps.json`，运行 `check 稿子.txt --tags caps.json`，不在表里的标签会被报出来，并给出最接近的写法。

**同一句台词用不同情绪标签有什么区别，怎么对比？**
用 `audition "台词" --labels 标签甲,标签乙`，脚本把无标签的对照和每个标签各生成一遍，拼成 `audition_all.wav`，中间留 0.8 秒间隔。

**一句话可以叠几个标签吗？**
可以写多个，但标签之间可能互相抵消，建议一句一个主要情绪，叠到 3 个以上时 `check` 会提示。

**多个角色的对话怎么配？**
稿子里写 `说话人：`，`build` 时用 `--cast 说话人=账号角色名`，不同说话人用不同角色；没指定的用 `--voice`。

**中途断网了怎么办？**
重跑同一条命令。已生成的句子在 `cache/` 里复用，同一句使用同一个幂等键，不会重复创建任务。

**标签没有明显效果怎么办？**
标签效果取决于所选模式和角色，也可能不明显。先用 `audition` 对比，再换标签、换模式（`--model expressive` 或 `standard`）或改写台词。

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

- 只生成音频文件：不改写台词、不换声线、不做背景音乐，稿子内容和版权由你负责。
- 标签由服务端为所选模式定义，脚本只把标签原样传给官方客户端，不保证每个标签效果一致；不同模式开放的标签可能不同。
- 每句独立生成，句与句之间的语气衔接靠你选标签和调停顿，脚本不会自动匹配情绪。
- `--dry-run` 输出占位提示音，其时长只按字数生成，只用于检查流程和清单格式。
- 单次请求的字数上限以 `capabilities` 为准，一句一行一般用不到。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Emotion tag voiceover**: write a tag in square brackets in front of each line, such as `[label]text`; `emotion_tags.py check script.txt --tags caps.json` verifies the labels against the `tags[].label` list your account returns and suggests the closest match for a typo.
- `audition "line" --labels A,B` voices the same line with no tag and with each tag so you can compare; `build script.txt -o out --voice RoleName` voices every line with its own tag, optional `--cast speaker=role`, and writes `full.wav`, `lines/`, `manifest.csv` and `full.lrc`.
- Tags are defined by the service for the chosen mode; the script never invents them. Audio files only: no script rewriting, no background music. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：情绪标签配音、台词情绪标注、AI配音情绪标签、AI配音怎么加情绪、配音语气标签、多标签试听、AI配音、声音克隆、emotion tag voiceover、audition tags
