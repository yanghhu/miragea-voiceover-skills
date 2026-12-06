---
name: "pronunciation-fix"
description: "读音校对、AI配音读错字怎么办、多音字配音纠正技能：给做口播、广告片、新闻播报、课程和有声内容的人用，解决“品牌名、多音字、数字和英文缩写总被读错”的问题；`scan` 扫描文稿里的数字、符号、字母词和内置多音字词清单；`draft` 生成“原词=替换写法”的词表草稿；`listen` 调用 Miragea 开放 API，把包含每个词条的那一句，用你的账号角色分别念原句和替换句，合成一条对比音频并生成试听表；你在表里把读对的打 1 后，`finalize` 留下采用的词条，`apply` 批量替换，输出给配音用的 spoken.txt、给字幕用的 original.txt 和替换记录。多音字清单只是常见词的提醒，读音以试听为准；不做语音识别，不自动判断读得对不对。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Fix mispronounced brand names, numbers and polyphones before voicing."
version: "1.0.0"
display_name: "读音校对｜配音多音字·数字·品牌名读音纠正"
display_name_en: "Pronunciation Fix · Polyphones, Numbers, Brand Names"
description_zh: "读音校对：配音前扫描文稿里的多音字、数字、品牌名和字母词，建立读音词表，用账号角色把原句和替换句各念一遍对比，选中读对的写法后批量替换，输出配音稿和字幕原稿，本地无需显卡。"
description_en: "Pronunciation fix: scan a voiceover script for polyphones, numbers, brand names and letter words, keep a lexicon, voice the original and the respelled sentence side by side, then apply the winners. No GPU, offline dry run."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["读音校对", "AI配音读错字怎么办", "多音字配音纠正", "配音品牌名读音", "配音数字怎么读", "配音读音词表", "文稿注音", "AI配音多音字", "pronunciation fix", "TTS pronunciation lexicon", "AI voice mispronounce brand name", "TTS numbers and acronyms", "voiceover script cleanup"]
---

# 读音校对

![读音校对：扫描文稿、建词表、原句替换句对比试听、批量替换](assets/cover.png)

读音校对是配音前的文稿检查技能：给做口播、广告片、新闻播报和课程配音的人用，解决品牌名、多音字、数字和英文缩写被读错的问题，先扫描文稿建立读音词表，再把原句和替换句各念一遍对比，选中读对的写法后批量替换，本地无需显卡。

## 一句话定义

读音校对 = 一份配音文稿 → `pron_fix.py scan` 找出容易读错的数字、字母词和多音字词 → 写成“原词=替换写法”的词表 → `listen` 把原句和替换句各念一遍 → 你把读对的打 1 → `apply` 批量替换，得到给配音用的 `spoken.txt` 和给字幕用的 `original.txt`。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做口播和短视频的人 | 品牌名、人名、产品型号总被读错，想一次定好写法再批量配音 |
| 做广告片和宣传片的人 | 价格、折扣、日期、电话号码要按口语读，不能念成一串数字 |
| 做新闻播报和资讯音频的人 | 数字、百分数、单位符号、英文缩写多，重复修改很费时间 |
| 做课程和有声内容的人 | 专业术语和多音字词需要统一读法，改过的写法要能复用 |
| 团队里要统一读法的人 | 词表是普通文本文件，整个团队共用，下次配音直接沿用 |

本技能只做“文稿读音检查和替换”：不做语音识别，不自动判断读得对不对，读音以你自己试听为准。**它负责让读错的词有记录、有对比、能批量改。** 和同系列技能的区别：转写校对是校对识别出来的文字，新闻播报里的词表只服务那一个场景，读音校对是适用于任何配音文稿的独立前置步骤。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `scan script.txt` | 屏幕列出每一处易读错的地方：行号、命中词、类别、建议 |
| `draft script.txt -o lexicon.txt` | 词表草稿：数字类写好建议读法，字母词和多音字词留作注释待填 |
| `listen script.txt --lexicon lexicon.txt --voice 角色名 -o out` | `out/compare/compare_all.wav`、`out/clips/` 原句和替换句、`out/listen_sheet.csv` |
| 在试听表“采用”列填 1 | 记录你认为读对了的替换写法 |
| `finalize out/listen_sheet.csv -o final_lexicon.txt` | 只保留采用的词条 |
| `apply script.txt --lexicon final_lexicon.txt -o out` | `spoken.txt`（给配音）、`original.txt`（给字幕）、`changes.md` |

## 词表怎么写

`examples/lexicon.txt`：

```text
长行咖啡成立于2026年，全国门店已超过1200家。
今年冬天推出新品，限时优惠30%，活动到12月31日。
客服电话13812345678，订单号以A12B开头。
店长在银行办完业务，重新回到门店。
欢迎关注长行咖啡官方账号。
```

- 每行一条：`原词=替换写法`，等号右边就是要交给配音的文字。
- 以 `#` 或 `//` 开头的行是注释；同一个原词只写一条。
- 数字类词条替换时只匹配完整数字，不会把 `1200` 里的 `12` 误换掉；较长的原词优先于较短的原词。
- 多音字和品牌名没有通用写法：常用办法是换成同音常见字（例如把“长行”写成“常行”），再用 `listen` 听一遍确认。

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/pron_fix.py selftest
python3 scripts/pron_fix.py scan examples/script.txt --lexicon examples/lexicon.txt
python3 scripts/pron_fix.py draft examples/script.txt -o test/lexicon_draft.txt
python3 scripts/pron_fix.py listen examples/script.txt --lexicon examples/lexicon.txt -o test/out --dry-run
python3 scripts/pron_fix.py finalize examples/listen_sheet_example.csv -o test/final_lexicon.txt
python3 scripts/pron_fix.py apply examples/script.txt --lexicon test/final_lexicon.txt -o test/spoken
```

正式试听需要 Miragea 的 API Key 和账号里已有的角色（https://miragea.ai）：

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

然后用账号里真实的角色名称试听：

```bash
python3 scripts/pron_fix.py listen examples/script.txt --lexicon examples/lexicon.txt --voice 我的声音 -o out
```

`--max` 限制试听的词条数（默认 20），`--model` 可选 expressive 或 standard，`--speed` 取 0.25 到 4。拿到 `spoken.txt` 后，可以用 `python3 scripts/miragea_audio.py generate --text-file test/spoken/spoken.txt --voice 我的声音 --wait --output out.wav` 正式配音。

## 分步工作流

![读音校对工作流](assets/workflow.png)

1. **scan**：看一遍文稿里有哪些数字、字母词、符号和常见多音字词。
2. **draft**：生成词表草稿，数字类建议可直接用，其余的自己填替换写法。
3. **改词表**：把草稿整理成 `lexicon.txt`，品牌名和多音字换成同音常见字或拆开写。
4. **listen**：每个词条所在的一句话念两遍，对比音频里一声提示是原句，两声提示是替换句。
5. **填试听表**：读对的在“采用”列填 1，需要再改的写备注，改完词表重新 `listen`。
6. **finalize**：只保留采用的词条，得到定稿词表。
7. **apply**：批量替换，`spoken.txt` 交给配音，`original.txt` 留作字幕和对外发布的文案。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这稿子里哪些地方可能读错” | `scan` 并按行号列出，不替你判断读得对不对 |
| “帮我把数字都改成口语读法” | `draft` 生成词表草稿，确认后 `apply` |
| “长行咖啡读成了 zhǎng” | 在词表里加一条替换写法，`listen` 给你对比 |
| “就用第二种” | 在试听表“采用”列填 1，再 `finalize` |
| “先别调用接口” | 只做 `scan`、`draft`、`apply`，或给 `listen` 加 `--dry-run` |

## dry-run 实际输出

```text
$ python3 scripts/pron_fix.py selftest
selftest ok

$ python3 scripts/pron_fix.py scan examples/script.txt --lexicon examples/lexicon.txt
5 行文稿，发现 9 处易读错的地方（词表已覆盖 3 处）
分类：多音字词 2，字母词 1，年份 1，手机号 1，整数 3，百分数 1
  第2行 12月 [整数] → 十二月
  第2行 31日 [整数] → 三十一日
  第3行 13812345678 [手机号] → 一三八一二三四五六七八
  第3行 A12B [字母词] → 写成汉字读法或字母逐个写开，听过再定
  第4行 银行 [多音字词] → 常见读音 háng，上下文不同读音会变，请试听
  第4行 重新 [多音字词] → 常见读音 chóng，上下文不同读音会变，请试听

$ python3 scripts/pron_fix.py draft examples/script.txt -o test/lexicon_draft.txt
词表草稿 → test/lexicon_draft.txt（6 条可直接用，3 条待你填写）

$ python3 scripts/pron_fix.py listen examples/script.txt --lexicon examples/lexicon.txt -o test/out --dry-run
4 个词条各试听两遍（原句、替换句）→ test/out/compare/compare_all.wav、clips/、listen_sheet.csv  [dry-run：占位音频，未调用接口]

$ python3 scripts/pron_fix.py finalize examples/listen_sheet_example.csv -o test/final_lexicon.txt
采用 3 条，放弃 1 条 → test/final_lexicon.txt
  长行咖啡=常行咖啡
  2026年=二零二六年
  30%=百分之三十

$ python3 scripts/pron_fix.py apply examples/script.txt --lexicon test/final_lexicon.txt -o test/spoken
共替换 4 处（3 个词条）→ test/spoken/spoken.txt（给配音用）、original.txt（字幕文案用）、changes.md
```

## 和常见做法的区别

| 对比项 | 配音后听到读错再逐句重配 | 手工在文稿里一个个改 | 本技能 |
|---|---|---|---|
| 发现时机 | 配完才发现 | 靠自己通读 | 配音前 `scan` 按行号列出 |
| 验证写法 | 重配一遍才知道 | 靠猜 | 原句和替换句各念一遍对比 |
| 复用 | 下次又错 | 改完就忘 | 词表是文本文件，下次直接沿用 |
| 字幕文案 | 容易和配音稿混在一起 | 容易混 | `original.txt` 和 `spoken.txt` 分开存 |

## 常见问题（FAQ）

**AI配音读错字怎么办？**
先用 `scan` 找出这一处，再在词表里写一个替换写法（比如换成同音常见字），用 `listen` 听原句和替换句，读对了就采用，最后 `apply` 批量替换后再配音。

**多音字配音怎么纠正？**
本技能自带一份常见多音字词的提醒清单，命中后只告诉你常见读音，真正的读音要看上下文，所以必须试听。读错的词在词表里换一种写法，再听一遍确认。

**品牌名总被读错，怎么让配音读对？**
把品牌名写进词表，替换成读音更稳的写法，例如同音常见字，再用 `listen` 对比。确认后这条词表可以反复用在以后的所有配音稿上。

**配音里的数字、日期、电话号码怎么读？**
`draft` 会给出建议读法：年份和手机号按数字逐个读，百分数读成“百分之几”，整数按口语读。你可以直接采用，也可以按业务习惯改。

**英文缩写和字母词怎么处理？**
`scan` 会把它们标成字母词，替换写法由你决定：可以写成汉字读法，也可以把字母用空格或汉字拆开，再试听确认。

**替换后字幕上会不会出现改过的字？**
不会。`apply` 同时输出 `spoken.txt` 和 `original.txt`，配音用前者，字幕和对外文案用后者。

**试听会调用接口吗？**
`listen` 每个词条会请求两次接口（原句、替换句），具体计费按你的账号规则；先用 `--dry-run` 离线确认流程，用 `--max` 控制数量。`scan`、`draft`、`finalize`、`apply` 都不联网。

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

- 多音字清单是少量常见词的提醒，不是完整词库，没被命中不代表不会读错。
- 不做语音识别，不自动判断读得对不对；`listen` 的对比需要你自己听。
- `--dry-run` 只生成安静的占位音，用来检查文件结构，不能用来判断读音。
- 替换是按字面匹配的：同一个原词在文稿里每处都会被换，需要区别对待的请写更长的原词。
- 试听表是普通 CSV，用表格软件编辑后请保存为 CSV（UTF-8）再运行 `finalize`。
- 文稿里不要放密码、客户隐私等敏感内容。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Pronunciation fix**: `pron_fix.py scan` lists numbers, dates, percentages, phone numbers, letter words, symbols and a small list of common polyphonic words by line; `draft` writes a lexicon (`word=respelling`) to edit.
- `listen` voices the sentence that holds each entry twice, original then respelled, into one compare WAV and a sheet; mark the winners with 1 and run `finalize`, then `apply` writes `spoken.txt` for the voice and `original.txt` for captions. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- The polyphone list is only a reminder, listening decides; no speech recognition and no automatic judging.

**关键词**：读音校对、AI配音读错字怎么办、多音字配音纠正、配音品牌名读音、配音数字怎么读、配音读音词表、文稿注音、pronunciation fix
