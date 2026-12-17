---
name: "voice-punct-fix"
description: "配音标点规范、配音稿标点统一技能：给要把网页、聊天记录、笔记或 Word 里复制出来的中文稿交给 TTS 配音的人用，解决配音停顿忽长忽短、省略号和破折号读法不一致的问题；`convert` 把汉字旁的半角 , ? ! : ; 改成全角，把 ... 或 。。。 统一成省略号，把 -- 统一成破折号，把汉字两侧的直引号改成弯引号，把全角字母数字改成半角，并去掉汉字之间多余的空格；句末没有结束标点、数字范围里的 ~、连续句号只登记到 review.csv，不替你改。输出 fixed.txt、original.txt、changes.csv、review.csv 和 report.md，`verify` 重新计算并确认再跑一遍不再改动。只改文字，不调用接口；改完的稿子再交给官方客户端配音，需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Unify Chinese punctuation in a script before text to speech."
version: "1.0.0"
display_name: "配音标点规范｜全半角统一·省略号破折号·引号·句末标点检查"
display_name_en: "Voiceover Punctuation Fix"
description_zh: "配音标点规范：配音前把中文文稿里的半角逗号问号、三个点、双横线和直引号统一成全角标点，缺结尾标点和波浪号范围只登记不乱改，输出改动清单和待确认清单并回读核对，本地运行无需显卡。"
description_en: "Voiceover punctuation fix: before text-to-speech, unify the punctuation of a Chinese script. Half-width commas and question marks, three dots, double hyphens and straight quotes become proper Chinese marks; missing end marks and ~ ranges are listed, never guessed. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音标点规范", "配音稿标点统一", "AI配音停顿不自然", "TTS标点符号", "文本规范化", "省略号破折号配音", "punctuation for TTS", "text normalization for TTS", "fix pauses in AI voiceover", "Chinese script punctuation"]
---

# 配音标点规范

![配音标点规范：统一全半角标点](assets/cover.png)

配音标点规范是配音前的文本规范化技能：给要把网页、聊天记录或笔记里复制的中文稿子交给 TTS 的人用，解决半角标点、三个点、双横线混用导致停顿不稳的问题，把标点统一成全角规范写法，句末缺标点和波浪号范围只登记不乱改，并输出改动清单和核对结果。

## 一句话定义

配音标点规范 = 一份中文配音稿 → `voice_punct.py convert` 把半角标点、三个点、双横线、直引号统一成规范的全角写法，写出 `fixed.txt`、`changes.csv`、`review.csv` 和 `report.md` → `verify` 回读核对；只改文字，不调用接口。

## 为什么配音前要统一标点

2026 年 12 月 16 日，清华系聆芯智语发布的 LingX-TTS 2.0 被报道主打“怎么说”：在指定文本位置控制停顿、笑、叹气等表达；同期 Caramel-2 的说明里也提到文本里的长短停顿标记会影响输出。无论哪家引擎，停顿都先从标点来：句号、逗号、省略号、破折号各自对应不同长度的停顿。可从网页、微信、笔记里复制出来的稿子，常常是半角逗号 `,`、三个英文句点 `...`、两个连字符 `--`、直引号 `"` 混着用，同一份稿子里同一种停顿有三种写法，配音出来节奏忽长忽短。先把标点统一，再批量配音，节奏才稳定，也方便之后只重配某一句。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 口播、解说博主 | 稿子从网页或聊天记录复制，半角全角混在一起 |
| 做课程的讲师 | Word 里的讲稿带全角空格和全角数字 |
| 做有声书、小说推文的作者 | 省略号写成三个点、对话引号是直引号 |
| 批量配音的团队 | 多人写稿，标点风格不一致，配音节奏不统一 |
| 配音前做校对的人 | 想先找出句末没标点的句子 |

和同类技能的分工：voice-script-clean 去表情、网址、话题标签和 Markdown 符号；voice-number-spoken 把数字改成读法；voice-script-split 把长稿拆成逐句稿；**配音标点规范只管标点本身的写法统一**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 文稿，一行一句 | `fixed.txt`（改写后）、`original.txt`（原稿）、`changes.csv`（改了什么）、`review.csv`（待确认）、`report.md` |
| 文稿加输出目录，运行 `verify` | 重新计算并比对，并确认再跑一遍不再改动 |

## 改写规则

1. 汉字旁的半角 `, ? ! : ;` 改成全角 `，？！：；`，汉字后行末或空格前的 `.` 改成 `。`。数字里的 `3.5`、`10:30` 不动。
2. `...`、`。。。`、`…` 统一成 `……`。
3. `--` 和单个 `—` 统一成 `——`。
4. 汉字两侧的直引号 `"好"` 改成弯引号 `“好”`；括号里含汉字的半角 `(含税)` 改成 `（含税）`。
5. 全角字母和数字（如 ３５、ＡＩ）改成半角；全角空格改成空格；汉字之间多余的空格去掉；行首行尾空格去掉。
6. 只登记不修改：句末没有结束标点、句末是逗号类标点、数字范围里的 `~`、连续句号。
7. 不含汉字的行、空行和以 `#` 开头的注释行保持原样。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_punct.py selftest
python3 scripts/voice_punct.py demo -o punct_demo
python3 scripts/voice_punct.py scan punct_demo/script.txt
```

改写并核对：

```bash
python3 scripts/voice_punct.py convert punct_demo/script.txt -o punct_out
python3 scripts/voice_punct.py verify punct_demo/script.txt punct_out
```

改好的 `fixed.txt` 可以交给官方客户端配音，账号里要有自己的角色，没有就先创建（本人或已获授权的录音）：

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
python3 scripts/miragea_audio.py generate --text-file punct_out/fixed.txt --actor-name 我的声音 --format wav --wait --output punct_voice.wav
```

## 分步工作流

![配音标点规范工作流](assets/workflow.png)

1. **scan**：先看会改哪些标点，不写任何文件。
2. **convert**：写出 fixed.txt、changes.csv、review.csv。
3. **看 review.csv**：给没有结束标点的句子补标点，决定 `3~5` 读“三到五”还是“三至五”。
4. **改稿再跑**：在原稿里手动修完后重新 convert。
5. **verify 后配音**：核对通过，再把 fixed.txt 交给官方客户端。

命令清单见 `examples/notes.txt`。

## 场景示例

**场景一：网页复制的口播稿。** 一段稿子里有 `今天聊聊配音,标点很重要!` 和 `等一下...我再想想。`，`convert` 后变成 `今天聊聊配音，标点很重要！` 和 `等一下……我再想想。`，changes.csv 逐处留痕。

**场景二：小说推文的对话。** 对话用直引号 `他说"明天见"然后就走了。`，改成弯引号后，整部稿子的引号风格一致，再配合 voice-script-split 拆成逐句稿。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份稿子标点帮我统一一下” | `convert 稿子`，说明改了几处、几处待确认 |
| “哪些句子没有结束标点” | 给你看 review.csv |
| “改完再核对一遍” | `verify 稿子 输出目录` |
| “改好的稿子配音” | 用官方客户端 `generate` 读 fixed.txt |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_punct.py selftest
selftest ok

$ python3 scripts/voice_punct.py demo -o punct_demo
wrote punct_demo/script.txt（9 行示例稿）

$ python3 scripts/voice_punct.py scan punct_demo/script.txt
第2行 [半角标点改全角] , -> ，
第2行 [半角标点改全角] ! -> ！
第3行 [直引号改弯引号] "明天见" -> “明天见”
第4行 [省略号统一] ... -> ……
第5行 [破折号统一] -- -> ——
第6行 [全角字母数字改半角] ３５ -> 35
第6行 [全角字母数字改半角] ＡＩ９ -> AI9
第7行 [汉字间多余空格]   -> 
第7行 [汉字间多余空格]   -> 
第8行 [半角括号改全角] (含周末) -> （含周末）
第10行 [半角标点改全角] ? -> ？
第10行 [半角标点改全角] . -> 。
第8行 [待确认] 数字范围用了 ~，读成“到”还是“至”请人工确认
第9行 [待确认] 句末没有结束标点，停顿可能不稳
共 12 处可改写，2 处待确认

$ python3 scripts/voice_punct.py convert punct_demo/script.txt -o punct_out
wrote punct_out/fixed.txt, original.txt, changes.csv, review.csv, report.md（改写 12 处，待确认 2 处）

$ cat punct_out/fixed.txt
# 示例稿：每行一句
今天聊聊配音，标点很重要！
他说“明天见”然后就走了。
等一下……我再想想。
这件事——真的很难说。
价格是35元，型号为AI9。
这是一句带空格的话。
活动时间 3~5 天（含周末）。
最后一句没有结束标点
你好吗？我很好。

$ cat punct_out/review.csv
﻿行号,原因,该行
8,数字范围用了 ~，读成“到”还是“至”请人工确认,活动时间 3~5 天（含周末）。
9,句末没有结束标点，停顿可能不稳,最后一句没有结束标点

$ python3 scripts/voice_punct.py verify punct_demo/script.txt punct_out
行数 10 / 10，不一致 0 行，再跑一遍仍会改动 0 处
verify ok：fixed.txt 与重新计算一致，行数相同，再跑一遍不再改动
```

路径以你运行时的目录为准。示例稿是虚构的。

## 和常见做法的区别

| 对比项 | 直接交给 TTS | 手动查找替换 | 本技能 |
|---|---|---|---|
| 同类标点写法 | 混用，停顿不稳 | 逐项手改，容易漏 | 统一规则，整稿一次改完 |
| 数字里的小数点、时间 | 不涉及 | 可能被误替换 | 不动 3.5 和 10:30 |
| 句末没标点 | 不提示 | 靠眼睛找 | 登记到 review.csv |
| 改动留痕 | 无 | 无 | changes.csv、report.md |

## 常见问题（FAQ）

**AI 配音停顿不自然怎么办？**
先检查稿子标点是否统一：半角逗号、三个点、双横线混用会让停顿忽长忽短。用本技能统一成全角标点，再重新配音。

**配音稿里的标点要用全角还是半角？**
中文稿建议用全角标点，数字里的小数点和时间冒号保持半角；本技能按这个规则改。

**省略号怎么写配音才稳定？**
统一写成 `……`（两个省略号字符），不要写三个英文句点；脚本会把 `...`、`。。。` 都改成 `……`。

**TTS 能读出破折号和省略号的停顿吗？**
停顿效果取决于引擎，请先试听；本技能只负责把写法统一，不承诺具体停顿时长。

**为什么有的句子只登记没有改？**
句末没有结束标点、`3~5` 这类范围、连续句号，改法有歧义，写进 review.csv 由你决定。

**会误改 3.5 或 10:30 吗？**
不会，只有汉字旁的标点才会改，数字之间的小数点和冒号保持不动。

**英文句子会被改吗？**
不含汉字的行保持原样；整段英文请用英文声音单独配音。

**需要 Key、显卡吗？**
改写不需要 Key，不联网，不需要显卡，只用 Python 3.9+ 标准库；配音才需要 Key。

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

- 只改文字，不调用接口，不判断语义，不补写标点，不翻译。
- 中英混排的行只改汉字旁的标点，英文句子内部的标点保持原样。
- 全角、半角写法是通行规范，你的出版物有固定格式时请以自己的为准。
- 标点对停顿的影响因引擎而异，请先试听再批量配音。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-script-clean：去表情、网址、话题标签和 Markdown 符号
- voice-script-split：把长稿拆成逐句稿
- voice-number-spoken：日期金额百分比电话改成读法
- voice-unit-spoken：单位和数学符号改成读法
- voice-abbr-spoken：英文缩写改成字母读音

## English Summary

- **Voiceover punctuation fix**: `voice_punct.py convert SCRIPT -o OUT` unifies the punctuation of a Chinese script before text-to-speech (half-width marks next to Chinese, three dots, double hyphens, straight quotes, full-width digits, stray spaces), writes `fixed.txt`, `changes.csv`, `review.csv` and a report; `verify` recomputes and checks a second pass changes nothing. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- Missing end marks, `~` ranges and repeated full stops are listed in `review.csv`, never guessed. Text only, no service call.

**关键词**：配音标点规范、配音稿标点统一、AI配音停顿不自然、TTS标点符号、文本规范化、省略号破折号配音、punctuation for TTS、text normalization for TTS
