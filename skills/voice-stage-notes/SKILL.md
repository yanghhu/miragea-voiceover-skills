---
name: "voice-stage-notes"
description: "配音台词与舞台提示分离、配音稿括号提示去除的文字技能：给写短片独白、广播剧、口播、课程和有声稿的人用，解决“稿子里写了（颤抖，带哭腔）（停顿一下）【音乐起】，AI 配音可能把这几个字也念出来”的问题；`scan` 读取台词本，把括号里的语气、停顿、音乐、镜头类提示拆出来，只留台词，写入 `speak.txt`，提示逐条写入 `notes.csv`（行号、说话人、提示、位置），整行只有提示的行不进 `speak.txt`，`lines.csv` 对照原行号和新行号；括号里是简称、年份、单位这类句子的一部分时不删除，只登记在 `review.csv` 请你判断；`verify` 重新分离并核对 `speak.txt` 与台词本一致、里面没有残留提示括号。提示只是整理给你自己看，要表达语气请自己用语速、语气标签等接口参数，脚本不替你判断。脚本不改原稿，本地只用 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Split directions from the spoken words before generating."
version: "1.0.0"
display_name: "配音台词与舞台提示分离｜括号提示不被念出来"
display_name_en: "Voiceover Stage Note Splitter"
description_zh: "配音台词与舞台提示分离：把配音稿里（颤抖，带哭腔）（停顿一下）【音乐起】这类括号提示拆出来，只把台词送去配音，避免提示被念出声，提示另存成表，简称和年份括号保留，不联网，可离线试跑。"
description_en: "Voiceover stage note splitter: separate bracketed directions such as (trembling, close to tears), (pause) or [music in] from the lines that will be spoken, so only the words go to text-to-speech. Writes speak.txt and notes.csv, keeps abbreviation and year brackets; works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音台词与舞台提示分离", "AI配音把括号念出来了", "配音稿括号里的提示怎么处理", "配音稿去掉语气提示", "括号停顿AI配音会念吗", "台词和旁白提示分开", "剧本台词提取配音", "voiceover script remove stage directions", "AI voice reads brackets aloud", "text to speech parentheses"]
---

# 配音台词与舞台提示分离

![配音台词与舞台提示分离：括号提示不被念出来](assets/cover.png)

配音台词与舞台提示分离是把配音稿里写在括号中的提示拆出去的文字技能：给写短片独白、广播剧、口播和有声稿、想让 AI 配音只念台词的人用，解决稿子里的（颤抖，带哭腔）（停顿一下）【音乐起】被一起送去配音、可能被念出声的麻烦，把台词写进 speak.txt、提示逐条写进 notes.csv，简称和年份这类句子里的括号原样保留并请你判断，原稿一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

配音台词与舞台提示分离 = 一份带括号提示的台词本 + `voice_notes.py scan` → 只含台词的 `speak.txt`（送去配音）和记录全部提示的 `notes.csv`（留给你自己）；括号里属于句子本身的内容（简称、年份、单位）不删，列在 `review.csv` 里由你决定。脚本只读台词本，不改原稿，不联网，不生成音频。

## 为什么要把提示从台词里拿出来

写短片独白、广播剧或有声稿时，作者常在台词后面写“（颤抖，带哭腔）”“（停顿一下）”“【音乐起】”，写给自己或导演看。2026 年 12 月有教程提醒：普通文字转语音框里只放观众该听见的内容，写上“（颤抖，带一点哭腔）”，工具有可能把这几个字也念出来；另一篇配音教程建议在需要停顿的位置预留约 0.5 秒。这些来自第三方文章，不是本技能的实测，不同工具对括号的处理也不一样。

稳妥的做法是：生成前把提示拆出来单独存放，送去配音的文字里只有台词；提示想表达的语气，由你用语速、语气标签和断句来体现。本技能做的就是前半步：可靠地拆，并且留下可核对的记录。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 写短片独白、广播剧的人 | 剧本里有（轻声）（叹气）（笑）这类表演提示，只想让配音念台词 |
| 做口播和课程的人 | 稿子里夹着【此处插图】（停顿）这类写给自己看的备注 |
| 做有声书和有声稿的人 | 整行是【音乐起】【转场】的提示行，不该进入配音 |
| 做配音交付检查的人 | 需要一份“删了哪些提示、在第几行”的清单 |

和同类技能的分工：voice-script-clean 清理表情、网址和 Markdown 标记，括号内容只登记；emotion-tag-voiceover 用接口的语气标签表达情绪；voice-colloquial-check 查书面腔。**配音台词与舞台提示分离只做一件事：把括号里的舞台提示和台词分开，并留下记录。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| UTF-8 台词本，每行 `角色：台词（提示）` 或纯台词；空行和 # 开头的行跳过 | `speak.txt`（只含台词，送去配音） |
| 括号支持中文（）、英文 ()、【】、[]，括号内 40 字以内 | `notes.csv`（行号、说话人、提示、整行提示或行内提示、位置） |
| 命令：`scan` 分离、`verify` 核对 | `review.csv`（保留的括号）、`lines.csv`（原行号对新行号）、`report.md` |

判断规则：括号内容含语气、停顿、音乐、镜头、旁白、笑、叹气这类关键词，按提示拆出；纯数字、英文字母、“简称”“即”“又称”开头的括号视为句子的一部分，保留。关键词没覆盖到的提示会留在 `review.csv`，请你自己看。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_notes.py selftest
python3 scripts/voice_notes.py demo -o notes_demo
python3 scripts/voice_notes.py scan notes_demo/script.txt -o notes_out
python3 scripts/voice_notes.py verify notes_demo/script.txt -o notes_out
cat notes_out/speak.txt
cat notes_out/notes.csv
cat notes_out/review.csv
```

示例台词本是虚构的短片独白，只用来试跑。正式使用把你的稿子存成 UTF-8 文本再运行 `scan`。确认 `speak.txt` 没问题后，才把它送去配音（需要 Key，会按账号规则计费，先看 `capabilities`）：

```bash
python3 scripts/miragea_audio.py generate --text-file notes_out/speak.txt --actor-name 我的声音 --wait --output out.mp3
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

## 分步工作流

![配音台词与舞台提示分离工作流](assets/workflow.png)

1. **整理台词本**：每行 `角色：台词（提示）`，提示写在括号里；整行提示单独成行。
2. **scan 分离**：得到 `speak.txt`、`notes.csv`、`review.csv`、`lines.csv`。
3. **看 review.csv**：被保留的括号是简称、年份这类，还是漏掉的提示？漏掉的提示，手工从原稿里删，再重新 `scan`。
4. **verify 核对**：确认 `speak.txt` 与台词本一致、没有残留提示括号。
5. **把提示变成参数**：对照 `notes.csv`，用语速、语气标签、断句和停顿去表达，不要再写进台词；语气标签以 `capabilities` 实时返回为准。
6. **送去配音并听成品**：只用 `speak.txt` 生成，抽听带提示的那几句，确认没有被念出提示。

## 场景示例

**场景一：短片独白。** 示例台词本 6 行：第 1 行只有 `【音乐起，很轻】`，整行移出；“妈，别等了。（轻声，带一点哭腔）”拆成台词和提示；“看见咱家厨房的灯了。（停顿一下）我到了。”合并成一句连续的台词；“（叹气）你呀，路上慢一点。”提示在行首，被拆出。结果 `speak.txt` 5 行、`notes.csv` 5 条，`lines.csv` 记下第 1 行没有对应的新行。

**场景二：括号里有句子内容。** 旁白“世界卫生组织（简称WHO）在2025年（全年）发布了报告。”里的括号是句子的一部分，脚本不删，登记在 `review.csv` 第 6 行；你可以自己决定是否要保留“（全年）”。这样不会因为误删括号而改掉原意。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “括号里的提示别让 AI 念出来” | 运行 `scan` 和 `verify`，只用 `speak.txt` 配音 |
| “列一下稿子里写了哪些语气提示” | 运行 `scan`，把 `notes.csv` 按行号整理给你 |
| “哪些括号没被删” | 给出 `review.csv` 的行号和括号内容 |
| “先别调用接口” | 只做 `scan`、`verify`，不运行 `generate` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_notes.py selftest
已写出示例：/tmp/tmpj1amrfpl/script.txt（虚构的短片独白）
核对通过：speak.txt 5 行与原稿一致，提示 5 条都在 notes.csv，speak.txt 里没有提示括号
selftest ok

$ python3 scripts/voice_notes.py demo -o notes_demo
已写出示例：notes_demo/script.txt（虚构的短片独白）

$ python3 scripts/voice_notes.py scan notes_demo/script.txt -o notes_out
原稿 6 行，分离出提示 5 条，括号保留待判断 2 处，输出台词 5 行
送去配音的文字见 notes_out/speak.txt；提示见 notes_out/notes.csv；保留的括号见 notes_out/review.csv

$ python3 scripts/voice_notes.py verify notes_demo/script.txt -o notes_out
核对通过：speak.txt 5 行与原稿一致，提示 5 条都在 notes.csv，speak.txt 里没有提示括号

$ cat notes_out/speak.txt
女儿：妈，别等了。
女儿：看见咱家厨房的灯了。我到了。
妈妈：你呀，路上慢一点。
旁白：世界卫生组织（简称WHO）在2025年（全年）发布了报告。
女儿：这次真的到了。

$ cat notes_out/notes.csv
line,speaker,note,kind,position
2,,音乐起，很轻,pure_note,0
3,女儿,轻声，带一点哭腔,inline,6
4,女儿,停顿一下,inline,10
5,妈妈,叹气,inline,0
7,女儿,笑,inline,0

$ cat notes_out/review.csv
line,speaker,bracket_kept,position
6,旁白,（简称WHO）,6
6,旁白,（全年）,19

$ cat notes_out/lines.csv
original_line,speak_line
2,-
3,1
4,2
5,3
6,4
7,5

$ cat notes_out/report.md
# 配音台词与舞台提示分离报告

原稿 6 行，其中 1 行只有提示（已移出，不会被念）；共分离出 5 条提示；括号保留待你判断 2 处。

- 第 2 行：音乐起，很轻
- 第 3 行（女儿）：轻声，带一点哭腔
- 第 4 行（女儿）：停顿一下
- 第 5 行（妈妈）：叹气
- 第 7 行（女儿）：笑

这是按关键词判断的结果，不是实测：像“简称”“年份”“单位”这类括号会保留，其余关键词没覆盖到的提示请在 review.csv 里自己看。speak.txt 才是送去配音的文字，提示请对照 notes.csv 自己用语速、语气标签等参数表达。
```

路径以你运行时的目录为准。示例台词本是虚构的。

## 和常见做法的区别

| 对比项 | 手工逐个删括号 | 正则一把替换全部括号 | 本技能 |
|---|---|---|---|
| 会不会误删（简称WHO） | 看人 | 会 | 不删，登记到 review.csv |
| 提示有没有记录 | 删了就没了 | 没有 | notes.csv 记行号和位置 |
| 整行只有提示 | 容易漏 | 留下空行 | 移出并在 lines.csv 对照 |
| 能核对吗 | 难 | 难 | `verify` 重新分离对比 |

## 常见问题（FAQ）

**配音台词与舞台提示分离是什么？**
把配音稿里写在括号里的语气、停顿、音乐、镜头提示拆出来，只留台词送去配音，提示另存一份记录。

**AI配音会把括号里的字念出来吗？**
有的工具会，有的不会，要看工具怎么处理括号，我们没有统一结论。稳妥的做法是生成前把提示拆出去，只送台词；本技能的 `scan` 就做这一步。

**配音稿括号里的提示怎么处理？**
拆到 `notes.csv` 留给自己，再用语速、语气标签和断句去表达语气，不要留在送去配音的文字里。

**括号里的停顿怎么让 AI 配音停下来？**
脚本不替你生成停顿。可以用标点断句，或者看 `capabilities` 返回的语气标签和 voice-pause-tune 的做法，具体效果要听成品。

**简称、年份的括号会被删掉吗？**
不会。纯数字、英文字母或“简称”“即”开头的括号保留，登记在 `review.csv`；其余没有命中关键词的括号也保留，请你自己判断。

**整行只有【音乐起】怎么办？**
这种整行提示会移到 `notes.csv`，不进 `speak.txt`；`lines.csv` 里该行对应新行号写 `-`。

**会改我的原稿吗？**
不会，脚本只读原稿；`verify` 重新分离并核对结果文件。

**这个技能要 Key 吗？**
`demo`、`scan`、`verify` 不需要 Key、不联网；只有最后用官方客户端 `generate` 才需要。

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

- 判断提示靠关键词，不是语义理解：像（微微一笑，转身）这类含“笑”的会拆出，不含关键词的提示会保留，请看 `review.csv`。
- 只处理括号里的提示；写在括号外的“颤抖地说”这类句子，脚本不动。
- 拆出来的提示只是记录，语气要靠你用参数和断句去表达，效果以听成品为准。
- 括号内超过 40 字的内容不识别为提示，会原样保留。
- 写入 csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件当公式。
- 示例数据是虚构的；文中提到的第三方文章来自公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-script-clean：去表情、网址和 Markdown 标记
- emotion-tag-voiceover：用语气标签表达情绪
- voice-pause-tune：停顿调整
- voice-colloquial-check：口播书面腔检查
- ai-drama-dubbing：多角色剧本配音

**关键词**：配音台词与舞台提示分离、AI配音把括号念出来了、配音稿括号里的提示怎么处理、配音稿去掉语气提示、台词和旁白提示分开、voiceover script remove stage directions
