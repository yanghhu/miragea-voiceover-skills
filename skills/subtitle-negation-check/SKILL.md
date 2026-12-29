---
name: "subtitle-negation-check"
description: "字幕否定句核对、识别字幕把不建议听成建议怎么查、字幕否定词漏识别检查的文字技能：给做口播、课程、教程和带货视频字幕的人用，解决“机器识别把‘不建议’写成‘建议’，意思整个反了”“发布前不知道哪几句否定最该复听”的问题；`scan` 把含不、没有、别、无需、不得不等否定词的字幕条列进 `negations.csv`，双重否定单独标记；`compare` 用 `--script` 参考稿逐句找最相近的字幕条，参考稿有否定而字幕没有（或相反）的写进 `flags.csv`，对不上的句子标成疑似漏句；`verify` 核对清单与重新计算一致且字幕文件未被改动。词表规则会漏掉没收录的写法，也可能多标，最终以听原声为准；只读不改字幕，本地只用 Python 3.9+ 标准库，无需显卡，不联网。Check negations in subtitles."
version: "1.0.0"
display_name: "字幕否定句核对｜识别字幕不建议变建议一查就出"
display_name_en: "Subtitle Negation Check"
description_zh: "字幕否定句核对：把SRT字幕里含不、没有、别、无需的条目逐条列出，对照参考稿找出不建议被识别成建议这类否定丢失和疑似漏句，给出人工复听清单，不改字幕，可离线试跑，不用Key。"
description_en: "Subtitle negation check: list every SRT cue that carries a negation, flag double negations, and compare the subtitles with the script to catch a lost negation (for example a recognized line that dropped the word not) or a missing line. Read-only review list for a human re-listen; the subtitle file is never modified. Runs offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕否定句核对", "识别字幕不建议变建议", "字幕否定词漏识别检查", "字幕对稿检查漏句", "AI字幕发布前校对", "双重否定字幕", "字幕错字校对清单", "subtitle negation check", "ASR dropped the word not in subtitles", "compare subtitles with script"]
---

# 字幕否定句核对

![字幕否定句核对：识别字幕不建议变建议一查就出](assets/cover.png)

字幕否定句核对是给做口播、课程、教程和带货视频字幕的人用的文字技能：解决语音识别把“不建议”写成“建议”、整句意思反了又很难一眼发现的麻烦，把含否定词的字幕条逐条列出，并对照参考稿标出否定丢失和疑似漏句，交出一份人工复听清单，字幕文件一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。核对字幕本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

字幕否定句核对 = 一份 SRT（可选再加一份参考稿 txt）+ `subtitle_negation.py compare` → `negations.csv`（哪些条含否定词）、`flags.csv`（和参考稿对不上的地方）和汇总 `report.md`。脚本只出清单，不改字幕，不联网，最终以人耳复听为准。

## 为什么要单独核对字幕里的否定句

识别字幕里的错字多数一眼能看出来，但否定词丢了很难发现：“不建议直接上线”变成“建议直接上线”，句子通顺、没有错别字，意思却整个反了。2026 年 12 月 29 日一篇讲 AI 生成字幕的文章把专有名词、数字、否定句列为必须人工改的三类错，并说否定句最危险，“不建议”被转成“建议”意思正好相反；12 月 27 日一篇关于 AI 剪片字幕发布前核对的文章也提醒，AI 字幕要逐字通读再发布。这些是第三方文章的说法，不是本技能的实测。

所以与其整份字幕从头听一遍，不如先让脚本把含否定词的条目列出来，再用参考稿对一遍，把最该复听的几句挑出来。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做口播和带货视频的人 | 有讲稿，识别字幕后核对“不含”“不要”“不是”有没有丢 |
| 做课程和教程字幕的人 | 操作步骤里的“不要点这里”“无需重启”一旦丢掉否定会误导观众 |
| 做字幕交付审核的人 | 交付前给客户一份否定句清单，证明关键句已复听 |
| 做访谈和会议字幕的人 | 没有讲稿，只用 `scan` 列出所有否定句逐条听 |

和同类技能的分工：voice-negation-check 查的是配音前的稿子里否定句容不容易被读反；subtitle-translation-check 对比原文字幕与译文字幕；transcript-proofread 做整篇转写稿校对；subtitle-glossary-check 查术语。**字幕否定句核对只盯识别字幕里的否定词，并用参考稿找否定丢失和疑似漏句。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕文件 | `negations.csv`：条号、起点秒数、否定词、字幕原文；双重否定单独备注 |
| 可选：`--script` 参考稿（每句一行或用句号分隔的 txt） | `compare.csv`：每句参考稿对应的字幕条、相似度、一致或否定不一致 |
| 命令：`scan` 只扫字幕、`compare` 对稿、`verify` 核对、`demo` 示例、`transcribe` 识别 | `flags.csv`：需要复听的句子；`report.md`：汇总 |

处理规则：参考稿每句在字幕里找最相近的一到三条连续字幕（按字符相似度），相似度低于 0.55 的标成疑似漏句；匹配上的句子比较两边的否定词，不一致就写进 `flags.csv`。“不错、不仅、不过、特别、非常”这类含“不”“别”“非”但不是否定的常见词已排除；“不得不、不能不”按双重否定单独标记。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_negation.py selftest
python3 scripts/subtitle_negation.py demo -o ng_demo
python3 scripts/subtitle_negation.py scan ng_demo/raw.srt -o ng_out
python3 scripts/subtitle_negation.py compare ng_demo/raw.srt --script ng_demo/script.txt -o ng_out
python3 scripts/subtitle_negation.py verify ng_demo/raw.srt --script ng_demo/script.txt -o ng_out
cat ng_out/flags.csv
```

示例字幕和参考稿是虚构的：字幕里一句把“不建议”识别成了“建议”，参考稿里有两句在字幕里找不到对应。正式使用把示例换成你自己的文件：

```bash
python3 scripts/subtitle_negation.py scan 我的字幕.srt -o ng_out
python3 scripts/subtitle_negation.py compare 我的字幕.srt --script 讲稿.txt -o ng_out
```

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

字幕如果是用官方客户端从音频识别出来的，识别完成后再核对：

```bash
python3 scripts/miragea_audio.py recognize --file 我的录音.wav --subtitle-format srt --wait --output 识别结果.srt
python3 scripts/subtitle_negation.py compare 识别结果.srt --script 讲稿.txt -o ng_out
```

## 分步工作流

![字幕否定句核对工作流](assets/workflow.png)

1. **准备**：拿到字幕 SRT；有讲稿就整理成每句一行的 UTF-8 txt。
2. **scan 扫描**：看 `negations.csv`，知道整份字幕里有几条含否定词，双重否定的先标出来。
3. **compare 对稿**：有讲稿时运行，看 `flags.csv` 里否定不一致和疑似漏句。
4. **复听**：按 `flags.csv` 和 `negations.csv` 的时间点听原声，确认到底说了什么。
5. **人工改字幕**：本技能不改字幕，请在你的字幕编辑器里改；改完重新运行 `compare`。
6. **verify 核对**：确认清单与当前字幕一致，字幕文件没被动过，再把清单随交付留档。

## 场景示例

**场景一：有讲稿的口播视频。** 示例参考稿 7 句，字幕 6 条。`compare` 报出 3 处：参考稿“这个方案我们不建议直接上线”对应字幕是“这个方案我们建议直接上线”，否定词一边有一边没有，标为否定不一致；另有两句参考稿（“遇到报错请不要自己改配置”和“最后记得检查导出格式”）找不到足够相似的字幕条，标为疑似漏句，需要听原声确认是口播改了词还是字幕漏了。

**场景二：没有讲稿的访谈字幕。** 只运行 `scan`，示例字幕列出含否定词的 3 条：“不需要”“没有、别”，以及“不得不”（单独标为双重否定，请听原声确认）。你只需要把这几条时间点复听一遍，不必通篇重听。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我查字幕里有没有把不识别成别的意思” | 有讲稿就运行 `compare`，没有就运行 `scan`，汇报需要复听的条目和时间 |
| “这份字幕有没有漏句” | 运行 `compare`，汇报疑似漏句，并提醒其中可能是口播改了词 |
| “字幕改完了再核一遍” | 重新运行 `compare` 和 `verify`，汇报还剩几处 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_negation.py selftest
已写出示例：/tmp/tmpsh_7s4u4/raw.srt 和 /tmp/tmpsh_7s4u4/script.txt（虚构，字幕里有一句把“不建议”识别成“建议”，两句参考稿没有对应字幕）
字幕 6 条，参考稿 7 句，对不上 3 处
  稿第 1 句：否定不一致：参考稿 [不建议] 字幕 [无]，请听原声确认｜稿：这个方案我们不建议直接上线｜字幕：这个方案我们建议直接上线
  稿第 6 句：漏句？参考稿这句没有找到对应字幕（最相近 0.48）｜稿：遇到报错请不要自己改配置｜字幕：
  稿第 7 句：漏句？参考稿这句没有找到对应字幕（最相近 0.10）｜稿：最后记得检查导出格式｜字幕：
明细见 /tmp/tmpsh_7s4u4/o/compare.csv、flags.csv
核对通过：字幕 6 条、参考稿 7 句，三份清单与重新计算一致，字幕文件未被修改（指纹 72b8cf5895e19942）
selftest ok

$ python3 scripts/subtitle_negation.py demo -o ng_demo
已写出示例：ng_demo/raw.srt 和 ng_demo/script.txt（虚构，字幕里有一句把“不建议”识别成“建议”，两句参考稿没有对应字幕）

$ python3 scripts/subtitle_negation.py scan ng_demo/raw.srt -o ng_out
字幕 6 条，含否定词 3 条；清单见 ng_out/negations.csv
  第 2 条 [不需要] 这一步不需要重启服务 
  第 3 条 [没有、别] 没有备份的话千万别删除 
  第 5 条 [不得不] 你不得不承认效果很明显 双重否定，请听原声确认

$ python3 scripts/subtitle_negation.py compare ng_demo/raw.srt --script ng_demo/script.txt -o ng_out
字幕 6 条，参考稿 7 句，对不上 3 处
  稿第 1 句：否定不一致：参考稿 [不建议] 字幕 [无]，请听原声确认｜稿：这个方案我们不建议直接上线｜字幕：这个方案我们建议直接上线
  稿第 6 句：漏句？参考稿这句没有找到对应字幕（最相近 0.48）｜稿：遇到报错请不要自己改配置｜字幕：
  稿第 7 句：漏句？参考稿这句没有找到对应字幕（最相近 0.10）｜稿：最后记得检查导出格式｜字幕：
明细见 ng_out/compare.csv、flags.csv

$ python3 scripts/subtitle_negation.py verify ng_demo/raw.srt --script ng_demo/script.txt -o ng_out
核对通过：字幕 6 条、参考稿 7 句，三份清单与重新计算一致，字幕文件未被修改（指纹 72b8cf5895e19942）

$ cat ng_out/negations.csv
cue,start_s,words,note,text
2,3.1,不需要,,这一步不需要重启服务
3,6.1,没有、别,,没有备份的话千万别删除
5,12.1,不得不,双重否定，请听原声确认,你不得不承认效果很明显

$ cat ng_out/flags.csv
script_no,reason,script,cue_text
1,否定不一致：参考稿 [不建议] 字幕 [无]，请听原声确认,这个方案我们不建议直接上线,这个方案我们建议直接上线
6,漏句？参考稿这句没有找到对应字幕（最相近 0.48）,遇到报错请不要自己改配置,
7,漏句？参考稿这句没有找到对应字幕（最相近 0.10）,最后记得检查导出格式,

$ cat ng_out/report.md
# 字幕否定句核对报告

字幕 6 条，含否定词的 3 条（输入指纹 72b8cf5895e19942）。
- 第 2 条 3.1s [不需要] 这一步不需要重启服务 
- 第 3 条 6.1s [没有、别] 没有备份的话千万别删除 
- 第 5 条 12.1s [不得不] 你不得不承认效果很明显 双重否定，请听原声确认

参考稿 7 句，对不上的 3 处：
- 稿第 1 句：否定不一致：参考稿 [不建议] 字幕 [无]，请听原声确认；稿：这个方案我们不建议直接上线；字幕：这个方案我们建议直接上线
- 稿第 6 句：漏句？参考稿这句没有找到对应字幕（最相近 0.48）；稿：遇到报错请不要自己改配置；字幕：
- 稿第 7 句：漏句？参考稿这句没有找到对应字幕（最相近 0.10）；稿：最后记得检查导出格式；字幕：

只列清单不改字幕，字幕文件没有被修改。否定词匹配是词表规则，会漏掉没收录的写法，也可能多标，最终以听原声为准。
```

路径以你运行时的目录为准。示例字幕和参考稿是虚构的。

## 和常见做法的区别

| 对比项 | 整份字幕从头听一遍 | 编辑器里搜“不” | 本技能 |
|---|---|---|---|
| 找到含否定词的条目 | 靠人耳，容易漏 | 会命中“不错、不过”等非否定词 | 排除常见非否定词，双重否定单独标记 |
| 发现否定词丢失 | 要对着讲稿一句句比 | 看不出字幕里“少了”什么 | 对照参考稿，两边否定词不一致就标出 |
| 发现漏句 | 慢 | 不能 | 参考稿找不到对应字幕就标成疑似漏句 |
| 对字幕的改动 | 手改 | 手改 | 只读，不改字幕 |

## 常见问题（FAQ）

**AI 字幕把“不建议”识别成“建议”怎么查出来？**
有讲稿时运行 `compare`，参考稿有“不建议”而字幕条里没有否定词，会写进 `flags.csv`；没有讲稿时运行 `scan`，把所有含否定词的条目拉出来逐条复听。

**字幕里否定词漏识别还有哪些情况？**
常见的有“不”“没”被吞掉、“别”被听成同音字、“无需”变成“需要”。词表只收录常见写法，没收录的写法不会被发现，所以最终要听原声。

**字幕对稿检查漏句怎么做？**
准备一份每句一行的参考稿，运行 `compare --script 讲稿.txt`，相似度太低的句子会标成疑似漏句。口播现场改了词也会被标出，需要自己听原声确认。

**参考稿必须和口播一字不差吗？**
不用。匹配按字符相似度找最相近的一到三条字幕，口播有少量改动也能匹配上；改动太大的句子会标成疑似漏句，由你决定要不要改稿。

**脚本会自动改字幕吗？**
不会。它只读字幕，输出清单，`verify` 还会核对字幕文件没有被改动。要改字幕请在你的编辑器里改。

**“不过”“不错”“特别”会被当成否定吗？**
不会，这类常见词已经排除；“不得不”“不能不”这类双重否定单独标记，提醒你听原声确认。

**英文字幕能用吗？**
可以识别 not、no、never、n't 这类常见英文否定词；对稿比较按同样规则，中英文混排时中文部分按词表识别。

**要 Key 吗？**
核对字幕不需要 Key、不联网；只有用官方客户端把音频识别成字幕时才需要。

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

- 词表规则只收录常见否定写法，会漏掉没收录的，也可能把个别非否定词标出来，所以清单只是复听线索，不是对错判决。
- 对稿按字符相似度匹配，口播改动太大或字幕合并拆分过多时会出现疑似漏句的误报。
- 只读不改字幕；本技能不判断字幕语义对不对，只比较否定词有没有。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）；参考稿也必须是 UTF-8。
- 示例字幕和参考稿是虚构的；文中第三方文章来自公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-translation-check：对比原文字幕和译文字幕的条数、时间、数字
- voice-negation-check：配音前查稿子里容易被读反的否定句
- transcript-proofread：识别出的转写稿整篇校对
- subtitle-glossary-check：按术语表检查字幕里的专有名词
- subtitle-acceptance-sheet：交付前给字幕做时间码体检和抽查表

**关键词**：字幕否定句核对、识别字幕不建议变建议、字幕否定词漏识别检查、字幕对稿检查漏句、AI字幕发布前校对、subtitle negation check
