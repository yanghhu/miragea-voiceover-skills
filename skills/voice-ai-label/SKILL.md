---
name: "voice-ai-label"
description: "AI配音标识生成、配音AI生成声明、声音授权记录技能：给做完配音、准备发布短视频或音频的人用，解决发布时不知道怎么写 AI 生成声明、声音来源和授权说不清、事后找不到授权记录的问题；`make` 按 info.json 里的作品名、角色、声音来源、授权人、平台和日期，写出 voice_notice.txt（可以交给配音念的声明句）、caption.txt（发布页简介文案）、label.json（留档记录）和 label_card.md（授权记录与发布前自查清单）；声音来源选“已授权”时必须填写授权人或授权书编号；`check` 查找文案里有没有 AI 标识用词，`verify` 重新计算并核对。只生成文字文件，不调用接口，用词仅作起点，不是法律意见，请对照所发布平台当前的规则；配音用官方客户端，需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Generate AI voice notices, captions and authorization records before publishing."
version: "1.0.0"
display_name: "AI配音标识生成｜AI生成声明·声音授权记录·发布前自查"
display_name_en: "Voice AI Label Maker"
description_zh: "AI配音标识生成：配音发布前，按作品信息生成AI生成声明句、简介标注文案、label.json留档记录和声音授权记录卡，并检查已有文案是否带AI标识用词，本地运行无需显卡。"
description_en: "Voice AI label maker: after a voiceover is done, generate the spoken AI notice, the caption line, a label.json record and a voice authorization card from the work info, and check whether existing text already carries AI wording. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["AI配音标识生成", "AI生成声明", "配音AI标识", "声音授权记录", "视频AI生成标注文案", "AI配音发布前自查", "AI voice disclosure", "AI generated voice label", "voice authorization record", "AI voiceover disclosure text"]
---

# AI配音标识生成

![AI配音标识生成：发布前把声明和授权记录备齐](assets/cover.png)

AI配音标识生成是配音发布前的文字处理技能：给做完 AI 配音、准备发布短视频或音频的人用，解决 AI 生成声明不知怎么写、声音来源和授权说不清、事后找不到授权记录的问题，按作品信息生成可念的声明句、发布页简介文案、留档记录和授权记录卡，并能检查已有文案里是否带 AI 标识用词。

## 一句话定义

AI配音标识生成 = 一份 `info.json`（作品名、角色、声音来源、授权人、平台、日期）→ `voice_label.py make` 写出 `voice_notice.txt`（可念的声明句）、`caption.txt`（发布页简介文案）、`label.json`（留档记录）、`label_card.md`（授权记录与发布前自查）→ `check` 查文案里有没有 AI 标识用词 → `verify` 重新计算并核对；只生成文字，不调用接口，不是法律意见。

## 为什么发布前要备好标识和授权记录

2026 年 12 月 17 日，北京商报报道了配音演员史泽鲲连续 218 天发布“反向道歉”声明，抗议声音被 AI 仿冒盗用，并调查到线上商家以几十元报价提供名人声音克隆；报道中律师的看法是，商家有义务保证服务不构成侵权。12 月 15 日 ElevenLabs 发布 Dubbing v2.5，把 AI 配音扩展到 90 多种语言和歌声，AI 配音越做越像真人。声音越像，越需要在发布时讲清楚：这是 AI 生成的、用的是谁的声音、有没有授权。本技能不做判断，只帮你把声明句、简介文案和授权记录一次备齐，留档可查。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 用自己声音克隆做口播的博主 | 发布前要在简介里写清楚配音由 AI 生成 |
| 替客户做配音的工作室 | 需要给每条作品留一份声音来源和授权人记录 |
| 做短剧、有声书的团队 | 多个角色、多集内容，要有统一的声明句和记录格式 |
| 做批量视频的运营 | 每条视频都要加声明，用同一套模板更省事 |
| 内部合规或审核人员 | 抽查文案里有没有 AI 标识用词 |

和同类技能的分工：quips-voice-consent-ledger 管声音授权台账；quips-voice-ad-wordcheck 检查广告违禁词；quips-voice-cast-consistency 核对角色声音；**AI配音标识生成只负责发布前的声明句、简介文案和留档记录**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `info.json`：title、voice_name、voice_source、authorized_by、ai_parts、producer、platform、date | `voice_notice.txt`、`caption.txt`、`label.json`、`label_card.md` |
| 一个文案文本文件，运行 `check` | 终端逐行列出命中的 AI 标识用词 |
| `info.json` 加输出目录，运行 `verify` | 重新计算并与四个文件比对，一致则通过 |

## 字段说明

- **voice_source**：`self` 本人录音；`authorized` 已获书面授权的录音，此时 `authorized_by` 必填；`platform` 服务提供的预置角色。
- **ai_parts**：列表，可包含 `voice`（配音）、`subtitle`（字幕）、`script`（文稿）。
- **date**：格式 YYYY-MM-DD。
- 字段缺失、取值不对时直接报错并退出，不会写出半成品。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_label.py selftest
python3 scripts/voice_label.py demo -o label_demo
```

换成自己的作品：编辑 `label_demo/info.json`。声明句可以交给官方客户端念成片头，账号里要有自己的角色，没有就先创建（本人或已获授权的录音）：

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
python3 scripts/miragea_audio.py generate --text "本作品的配音由人工智能生成合成。" --actor-name 我的声音 --format wav --wait --output label_notice.wav
```

生成并核对：

```bash
python3 scripts/voice_label.py make label_demo/info.json -o label_out
python3 scripts/voice_label.py check label_out/caption.txt
python3 scripts/voice_label.py verify label_demo/info.json label_out
```

## 分步工作流

![AI配音标识生成工作流](assets/workflow.png)

1. **填 info.json**：作品名、角色、声音来源、平台、日期；用别人的授权声音要写授权人或授权书编号。
2. **make**：写出声明句、简介文案、label.json 和记录卡。
3. **看一遍文字**：声明句和简介文案是起点，请对照你所发布平台当前的标识规则，必要时自行改词。
4. **加到作品里**：声明句念成片头或片尾，简介文案贴到发布页；记录卡和授权材料一起留档。
5. **check 与 verify**：确认文案里确实带了标识用词，且四个文件与 info.json 一致。

命令清单见 `examples/notes.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我写这条视频的 AI 生成声明” | 先问清作品名、声音来源和平台，再 `make` |
| “这个声音是别人授权的，帮我留记录” | 把授权人写进 authorized_by，`make` 后交付 label_card.md |
| “简介里有没有写 AI 配音” | `check 简介文件` |
| “声明句也配成音频” | 用官方客户端 `generate` 念 voice_notice.txt 的内容 |
| “再核对一遍” | `verify info.json 输出目录` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_label.py selftest
selftest ok

$ python3 scripts/voice_label.py demo -o label_demo
wrote label_demo/info.json, caption_draft.txt

$ python3 scripts/voice_label.py check label_demo/caption_draft.txt
未找到 AI 标识用词：建议用 make 生成声明句和简介文案

$ python3 scripts/voice_label.py make label_demo/info.json -o label_out
wrote label_out/voice_notice.txt, caption.txt, label.json, label_card.md
声明句：本作品的配音、字幕由人工智能生成合成。

$ cat label_out/voice_notice.txt
本作品的配音、字幕由人工智能生成合成。

$ cat label_out/caption.txt
【AI生成声明】本作品《三个睡前小习惯》的配音、字幕由人工智能生成合成，声音来源：本人录音。

$ python3 scripts/voice_label.py check label_out/caption.txt
第1行 含「AI生成」
第1行 含「人工智能生成」
找到 2 处 AI 标识用词（仅表示出现过该词，是否合规请对照平台规则）

$ python3 scripts/voice_label.py verify label_demo/info.json label_out
核对 4 个文件，不一致 0 个
verify ok：四个文件与 info.json 重新计算的结果一致
```

路径以你运行时的目录为准。示例的作品信息是虚构的。

## 和常见做法的区别

| 对比项 | 发布时临时手写 | 只靠平台自带的勾选项 | 本技能 |
|---|---|---|---|
| 声明用词 | 每条写法不一 | 由平台决定 | 同一套模板，批量一致 |
| 声音来源和授权人 | 记在脑子里 | 一般不记录 | 写进 label.json 和记录卡 |
| 授权声音缺授权人 | 容易漏 | 无提示 | 缺少 authorized_by 直接报错 |
| 留档 | 无 | 无 | 四个文件，可重新核对 |

## 常见问题（FAQ）

**AI 配音的视频需要标注吗？**
平台和相关办法对 AI 生成合成内容有标识要求，具体用词和位置以你发布的平台当前规则为准。本技能生成的文案只是起点。

**AI 生成声明怎么写？**
可以用 `make` 生成的声明句，例如“本作品的配音由人工智能生成合成。”，并在简介里加一句来源说明，再按平台要求调整。

**用别人授权的声音要留什么记录？**
至少留授权人和授权书编号，以及作品、日期和用途。`authorized` 模式下 `authorized_by` 必填，记录卡里会写明。

**声明句可以直接配成音频吗？**
可以，把 `voice_notice.txt` 里的句子交给官方客户端 `generate`，用你自己的角色念出来，放在片头或片尾。

**这个技能算法律意见吗？**
不算。它只生成文字和记录，不判断是否合规，也不替代平台规则或专业意见。

**会不会修改我的视频或音频文件？**
不会。只读写文本和 JSON 文件，不处理音视频。

**label.json 是平台要求的格式吗？**
不是。它是给你自己留档的记录文件，字段由本技能定义。

**需要 Key、显卡吗？**
生成标识文字不需要 Key，不联网，不需要显卡，只用 Python 3.9+ 标准库；只有把声明句配成音频时才需要 Key。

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

- 只生成文字和记录，不处理音视频文件，不往音频里写隐式标识。
- 声明用词是通用写法，各平台规则不同且会更新，发布前请自行对照。
- `check` 只能说明文案里出现过某个词，不能说明是否合规。
- 不会验证授权材料的真假，只检查有没有填授权人。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voice AI label maker**: `voice_label.py make info.json -o OUT` writes a spoken AI notice, a caption line, a `label.json` record and a voice authorization card; `check` looks for AI wording in a caption and `verify` recomputes the files. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- An authorized voice requires an `authorized_by` value. It writes text only, never calls the service, and is not legal advice.

**关键词**：AI配音标识生成、AI生成声明、配音AI标识、声音授权记录、视频AI生成标注文案、AI配音发布前自查、AI voice disclosure、AI generated voice label
