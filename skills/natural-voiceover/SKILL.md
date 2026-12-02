---
name: "natural-voiceover"
description: "AI配音不自然、AI配音听感单调、AI配音怎么做到有语气的调优技能：给自媒体口播、课件配音、产品讲解的人用；先 `diagnose` 检查口播稿里常见的“念稿感”原因——书面语（据悉、该、并且、进行）、过长的句子、一句里堆太多“的”或数字、句长太整齐、全是句号没有问句和感叹、连续几句同一个开头；`polish` 按固定规则把书面词换成口语并在逗号处拆长句，输出改动清单供你通读；`build` 用 Miragea 账号里你自己的角色逐句配音，按句末标点、问句、【重】强调句调整停顿和语速，`--ab` 同时输出不调整的 flat.wav 方便对照听。只调整稿子和节奏，不改变音色本身、不做情绪标签推荐、不保证听感结果。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Natural AI voiceover, spoken rewrite, pause and speed tuning, A/B listening."
version: "1.0.0"
display_name: "AI配音不自然｜口语化改稿·停顿语速调优·听感对照"
display_name_en: "Natural AI Voiceover · Spoken Rewrite · Pause Tuning"
description_zh: "AI配音不自然怎么办：先检查口播稿里的书面语、长句和单调节奏，把书面词换成口语，再用账号里你自己的角色按句调整停顿和语速重新配音，另出前后对照音频，本地无需显卡可离线试跑。"
description_en: "Fix flat, robotic AI voiceover: check the script for written-style words, long sentences and monotone rhythm, swap them for spoken wording, then voice it with your own account role using per-sentence pauses and speeds, with a flat version for A/B listening."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["AI配音不自然", "AI配音听感单调", "AI配音怎么更自然", "AI配音有机械感", "AI配音语气", "口播稿口语化", "配音停顿", "配音语速", "AI配音", "声音克隆", "natural AI voiceover", "robotic voice fix", "spoken script rewrite", "pause tuning", "voice cloning"]
---

# AI配音不自然

![AI配音不自然：口语化改稿与停顿语速调优](assets/cover.png)

AI配音不自然是口播和课件配音最常见的问题：这个 Agent 技能给自媒体、讲师和产品讲解的人用，先检查稿子里的书面语、长句和单调节奏，改成口语后按句调整停顿和语速重新配音，并出对照音频，本地无需显卡。

## 一句话定义

AI配音不自然怎么办 = 先看稿子再看声音：`natural_voice.py diagnose 口播稿.txt` 找出书面语、长句、单调节奏等念稿感的来源 → `polish` 按固定规则换成口语并拆长句 → `build 口播稿.txt --voice 角色名 --ab` 用你账号里的角色逐句配音，按句末标点、问句和 `【重】` 强调句调整停顿与语速，同时输出不调整的 `flat.wav` 供对照。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 自媒体和短视频口播 | 配出来像在念通稿、听感很平，想先改稿再重配 |
| 课件和网课讲师 | 讲稿是书面文章，直接配音听着累，想改成讲课的语气和节奏 |
| 产品讲解和宣传 | 功能清单一句塞十几项，听的人记不住 |
| 播客和有声内容作者 | 想在整段里做出重点和起伏 |
| 做配音的团队 | 交付前用同一套规则自查稿子，留下 rhythm.csv 作为节奏记录 |

本技能只处理稿子和节奏：不改变音色本身，不推荐或自动添加情绪标签，也不保证听感结果，是否自然最终以你自己的耳朵为准。和同系列技能的分工：文章转语音处理排版符号和读音；AI配音通用版负责把文字转成语音；**AI配音不自然专做“稿子口语化 + 停顿语速”这一步，并给出前后对照音频**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `口播稿.txt`：一段一块，段落之间空一行；`【重】` 开头的句子是强调句；`[停顿 1.2]` 单独一行是手动停顿；`//` 开头为注释 | `diagnose`：逐句列出提示和整体提示，只打印、不改文件 |
| 同一份稿子 + `--max-chars` | `polish`：`polished.txt`（改后的稿子）和 `changes.md`（改前改后对照表） |
| 稿子 + `--voice 角色名` 或 `--actor-id` | `build`：`voiceover.wav`、`rhythm.csv`（每句的语速和前后停顿）、`final.txt` |
| `--ab`、`--flat`、`--speed`、`--only` | `--ab` 另出 `flat.wav`（统一停顿、不调语速）；`--flat` 只出不调整的版本；`--only 3,4` 只重做第 3、4 句 |

## 检查规则（固定、可查）

| 规则 | 提示什么 |
|---|---|
| 书面语词表 | 综上所述、据悉、此外、然而、并且、以及、因此、倘若、诸如、较为、尤为、极其、旨在、具备、予以、进行、该公司、该产品，以及单独的“该”（“应该”“该当”不算），给出口语替换词 |
| 长句 | 单句超过 `--max-chars`（默认 30 字）：一口气读完容易平，在逗号处拆开 |
| “的”太多 | 一句里“的”出现 4 次及以上：定语太长 |
| 数字太多 | 一句里 3 个及以上数字：听的人记不住 |
| 括号 | 括号里的内容口播不会读出来 |
| 同一开头 | 连续三句以同样两个字开头：像排比念稿 |
| 句长太整齐 | 5 句以上、句长标准差小于 3.5 字：缺少长短起伏 |
| 语气单一 | 6 句以上全部以句号结尾：没有问句和感叹 |

以上都是简单的字面规则，不是语言模型判断；30 字、3.5 字等阈值是本技能自定的提醒线，不是行业标准，可用 `--max-chars` 调整。

## 停顿和语速怎么调（build 的固定规则）

| 位置 | 做法 |
|---|---|
| 句末标点 | 句号停 0.45 秒，问号 0.6，叹号 0.5，分号 0.3，省略号 0.7，其他 0.4 |
| 段落结尾 | 在句末停顿上再加 0.6 秒 |
| `【重】` 强调句 | 语速乘 0.88，句前多停 0.25 秒 |
| 问句、7 字以内的短句 | 语速乘 0.95 |
| `[停顿 秒数]` | 在下一句前加上指定秒数 |
| `--flat` | 每句后统一停 0.3 秒，语速不变，用来对照 |

语速最终范围 0.25–4（接口限制），其余句子保持你给的 `--speed`。这些数值是起点，不是标准，请用 `--ab` 听着调。

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/natural_voice.py selftest
python3 scripts/natural_voice.py diagnose examples/stiff_script.txt
python3 scripts/natural_voice.py polish examples/stiff_script.txt -o test/polish
python3 scripts/natural_voice.py build examples/spoken_script.txt -o test/voice --dry-run --ab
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
python3 scripts/natural_voice.py build 我的口播稿.txt -o out --voice 我的声音 --ab
python3 scripts/natural_voice.py build 我的口播稿.txt -o out --voice 我的声音 --only 3,4
```

## 分步工作流

![AI配音不自然的调优工作流](assets/workflow.png)

1. **诊断**：`diagnose` 看每句的提示，先弄清楚“不自然”来自书面语、长句还是节奏。
2. **改稿**：`polish` 做字面替换和拆句，再通读 `changes.md`，按自己的说话习惯再改；换不出口语的地方自己重写。
3. **标重点**：每段挑一两句真正要强调的话加 `【重】`，挑一两句改成问句，节奏自然有起伏。
4. **配音**：`build --voice 角色名 --ab`，同时得到调整后的 `voiceover.wav` 和不调整的 `flat.wav`。
5. **对照听**：先听 `flat.wav` 再听 `voiceover.wav`，只改动听着不舒服的句子，用 `--only 句号` 局部重做。
6. **交付**：保留 `rhythm.csv` 作为节奏记录，成品按平台要求标注 AI 生成内容。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “我的 AI 配音听着很平，帮我看看稿子” | `diagnose`，解释每条提示 |
| “把书面语改成口语” | `polish`，给你看 `changes.md`，再由 Agent 按你的口吻润色 |
| “这一句要强调” | 在句首加 `【重】` 后 `build --only` |
| “我想对比一下调整前后” | `build --ab`，给你 `flat.wav` 和 `voiceover.wav` |
| “别调用接口，先看看效果” | 加 `--dry-run`，只看 `rhythm.csv` 的停顿和语速安排 |

## dry-run 实际输出

```text
$ python3 scripts/natural_voice.py selftest
5 句 → /tmp/tmpnb3vrq6i/o/voiceover.wav（9.8 秒），另有 flat.wav 作对照 + rhythm.csv + final.txt  [dry-run：占位音频，未调用接口]
selftest ok

$ python3 scripts/natural_voice.py diagnose examples/stiff_script.txt
第 1 句：书面语“据悉”，口播可换成“听说”
第 1 句：书面语“并且”，口播可换成“而且”
第 1 句：书面语“以及”，口播可换成“和”
第 1 句：书面语“旨在”，口播可换成“想要”
第 1 句：书面语“具备”，口播可换成“有”
第 1 句：书面语“进行”，口播可换成“做”
第 1 句：书面语“该产品”，口播可换成“这个产品”
第 1 句：57 字，超过 30 字，一口气读完会平：在逗号处拆成两句
第 2 句：书面语“该产品”，口播可换成“这个产品”
第 3 句：书面语“该产品”，口播可换成“这个产品”
第 4 句：书面语“该产品”，口播可换成“这个产品”
第 4 句：连续三句都以“该产”开头，节奏像排比念稿，换一种开头
第 5 句：书面语“综上所述”，口播可换成“总的来说”
第 5 句：书面语“较为”，口播可换成“比较”
第 5 句：书面语“该产品”，口播可换成“这个产品”
第 6 句：书面语“此外”，口播可换成“另外”
第 6 句：书面语“进行”，口播可换成“做”
整体：6 句全部以句号结尾，没有提问或感叹，语气会很平：挑一两句改成问句或加【重】标记
共 6 句，18 条提示（规则检查，只是建议，不是质量保证）

$ python3 scripts/natural_voice.py diagnose examples/spoken_script.txt
共 7 句，0 条提示（规则检查，只是建议，不是质量保证）

$ python3 scripts/natural_voice.py polish examples/stiff_script.txt -o test/polish
改了 6 句 → test/polish/polished.txt，对照见 test/polish/changes.md

$ cat test/polish/changes.md
# 改动清单（只做固定规则的替换和拆句，请通读后再配音）

| 原句 | 改后 |
|---|---|
| 据悉，该产品旨在帮助用户进行时间管理，并且具备日程提醒、任务排序、数据统计以及跨设备同步等多项功能，适用于办公人群。 | 听说，这个产品想要帮助用户做时间管理。而且有日程提醒、任务排序、数据统计和跨设备同步等多项功能，适用于办公人群。 |
| 该产品支持三种提醒方式。 | 这个产品支持三种提醒方式。 |
| 该产品支持五种任务视图。 | 这个产品支持五种任务视图。 |
| 该产品支持两种导出格式。 | 这个产品支持两种导出格式。 |
| 综上所述，该产品较为适合需要提升效率的用户。 | 总的来说，这个产品比较适合需要提升效率的用户。 |
| 此外，用户可以在设置中进行个性化调整。 | 另外，用户可以在设置中做个性化调整。 |

$ python3 scripts/natural_voice.py build examples/spoken_script.txt -o test/voice --dry-run --ab
7 句 → test/voice/voiceover.wav（23.9 秒），另有 flat.wav 作对照 + rhythm.csv + final.txt  [dry-run：占位音频，未调用接口]

$ cat test/voice/rhythm.csv
no,text,speed,pause_before,pause_after,emphasis
1,你有没有这种时候：任务一堆，不知道先做哪个？,0.95,0.0,0.6,
2,先别急着做，先排个队。,0.88,0.25,0.45,是
3,这个小工具就干这件事。,1.0,0.0,0.45,
4,它会提醒你，也会帮你排好先后。,1.0,0.0,0.45,
5,手机和电脑上的清单还能同步。,1.0,0.0,1.05,
6,想试试吗？,0.95,0.8,0.6,
7,先排今天最重要的三件事。,1.0,0.0,0.45,
```

## 示例稿（examples/）

书面味很重的稿子 `examples/stiff_script.txt`，用来演示 `diagnose` 和 `polish`：

```text
// 示例：故意写得很“书面”的口播稿（内容虚构）
据悉，该产品旨在帮助用户进行时间管理，并且具备日程提醒、任务排序、数据统计以及跨设备同步等多项功能，适用于办公人群。
该产品支持三种提醒方式。
该产品支持五种任务视图。
该产品支持两种导出格式。
综上所述，该产品较为适合需要提升效率的用户。
此外，用户可以在设置中进行个性化调整。
```

`examples/spoken_script.txt` 是口语化之后的版本，带 `【重】` 和手动停顿。示例内容均为虚构。

## 和常见做法的区别

| 对比项 | 在配音软件里手动加停顿 | 只换音色重配 | 本技能 |
|---|---|---|---|
| 找原因 | 凭感觉 | 凭感觉 | 先按固定规则逐句检查稿子 |
| 书面语 | 自己找 | 不处理 | 词表提示并给替换，改动有清单 |
| 停顿语速 | 每句手动设 | 统一 | 按标点、问句、强调句自动安排，写进 rhythm.csv |
| 前后对比 | 来回导出 | 无 | `--ab` 同时出调整前后两个文件 |
| 改一句 | 重新导出 | 全部重配 | `--only` 只重做指定句，其余复用缓存 |

## 常见问题（FAQ）

**AI配音不自然怎么办？**
先从稿子入手：用 `diagnose` 检查书面语、长句和单调节奏，用 `polish` 换成口语，再用 `build --ab` 按句调整停顿和语速，对照 `flat.wav` 听改善。音色本身不在本技能范围内。

**AI配音听感单调是什么原因？**
常见原因是稿子像书面文章：句子太长、句长太整齐、全是句号。本技能的检查规则就针对这几类；是否解决以你的听感为准，本技能不做质量承诺。

**AI配音怎么做到有语气？**
本技能能做的是用稿子和节奏来带出语气：问句、`【重】` 强调句、段落停顿。它不自动添加情绪标签；如果账号的模式支持语气标签，可用 `capabilities` 查看。

**AI配音有机械感怎么办？**
先排除稿子问题（书面语、长句），再用 `--ab` 对照停顿和语速的调整，最后才考虑换角色。

**强调某一句要怎么写？**
在这一句开头写 `【重】`，`build` 会把它的语速乘 0.88、句前多停 0.25 秒；`rhythm.csv` 会记录这一句。

**改了一句要全部重配吗？**
不用。`--only 句号` 只重做指定的句子（句号看 `rhythm.csv` 第一列），已生成的句子按内容和语速缓存复用。

**会不会改我的原稿？**
不会。`diagnose` 只打印；`polish` 写到新目录的 `polished.txt`，原稿不动，改动列在 `changes.md`。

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

- 只调整稿子和节奏，不改变音色，不自动添加情绪标签，不保证听感结果。
- 检查和替换是固定的字面规则，会有漏报和误报；`polish` 后必须通读。
- 停顿和语速的数值是起点，请用 `--ab` 对照后自行调整。
- `--dry-run` 输出占位音频，只用于检查句子划分、停顿和语速安排。
- 中文稿为主；其他语言的稿子可以配音，但书面语词表只针对中文。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Natural AI voiceover**: `natural_voice.py diagnose script.txt` flags the usual causes of a flat read (written-style words, long sentences, too many 的 or numbers, uniform sentence length, all full stops, repeated openings); `polish` swaps written words for spoken ones and splits long sentences (`polished.txt` + `changes.md`).
- `build script.txt --voice RoleName --ab` voices it with your own account role, with pauses and speed set per sentence (question marks, `【重】` emphasis sentences, paragraph ends) and writes `voiceover.wav`, `rhythm.csv`, `final.txt`, plus an untuned `flat.wav` for A/B listening.
- It tunes the script and rhythm only; it does not change the voice, add emotion tags or guarantee results. The rules are simple literal checks written in Chinese. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：AI配音不自然、AI配音听感单调、AI配音怎么更自然、AI配音有机械感、AI配音语气、口播稿口语化、配音停顿、配音语速、AI配音、声音克隆、natural AI voiceover、spoken script rewrite
