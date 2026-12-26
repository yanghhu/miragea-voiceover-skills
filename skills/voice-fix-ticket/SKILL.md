---
name: "voice-fix-ticket"
description: "配音返修单、AI配音听完怎么返工的文字技能：给做口播、教程、广告和讲解视频的人用，解决“听出一堆问题，记在脑子里或随手记在备忘录，回头不知道在哪一句、先改哪个”的问题；`transcribe` 用官方客户端把配音识别成带时间的 recognized.srt（可 `--dry-run` 离线看流程）；`build` 读你的 SRT 或 WebVTT 字幕和 `notes.txt`（每行“时间 类别 说明”，如 `00:12 数字 二十分钟读错`），把每个问题放进它所在的那一句字幕，按读错和数字、声音、措辞三级排好先后，生成 `fix_list.txt`、要重配的 `redo_lines.txt`、`fix.csv`、`report.md` 和 `ideas.txt`，提示时间落在字幕之外、同一句有多个问题、问题句太多时整段重配更省事；`verify` 核对返修单与字幕一致。脚本只读文字，不听声音，不改字幕，也不替你重配；问题是你听出来的，时间要对应你听的那一版配音。本地只用 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Turn listening notes into a ranked fix list per subtitle line."
version: "1.0.0"
display_name: "配音返修单｜听出的问题对到字幕句子"
display_name_en: "Voice-over Fix Ticket"
description_zh: "配音返修单：听完AI配音把听出的问题按时间记下来，对照字幕找到每个问题在哪一句，按读错、声音、措辞排好先后，导出要重配的句子清单，脚本不联网、不改字幕、无需显卡，可离线试跑。"
description_en: "Voice-over fix ticket: take the problems you wrote down while listening (time, kind, note) and the timed subtitle file, find the subtitle line each problem sits in, rank them by how serious they are, and list the lines to regenerate. Reads files only, never edits subtitle text, works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音返修单", "AI配音听完怎么改", "配音哪里读错了怎么定位", "配音返工清单", "配音问题记录表", "重配哪几句", "配音验收返修", "voice over fix list", "AI voice-over revision notes", "which lines to regenerate"]
---

# 配音返修单

![配音返修单：听出的问题对到字幕句子](assets/cover.png)

配音返修单是整理配音听感问题的文字技能：给做口播、教程、广告和讲解视频、听完 AI 配音要返工的创作者用，解决听出的问题只记了时间、回头找不到是哪一句、不知道先改哪个的麻烦，让你把“几分几秒 什么问题”的听感记录和带时间的字幕放在一起，每个问题自动对到它所在的那句话，按读错和数字、声音、措辞排好先后，同时导出需要重配的句子清单，并提示时间不在字幕里、同一句问题太多的情况，字幕文字一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

配音返修单 = 一份带时间的字幕（SRT 或 WebVTT） + 你听配音时记下的问题（每行“时间 类别 说明”） → `voice_fix.py build` 把每个问题放进它所在的那一句字幕，按“读错和数字、声音、措辞”三级排好先后，生成 `fix_list.txt`，并把要重配的句子汇总到 `redo_lines.txt`；脚本只读文字，不听声音，不改字幕，也不替你重配。

## 为什么听完配音还要做一张返修单

AI 配音生成之后，大家都知道要从头听一遍。2026 年 12 月，多篇中文教程把“生成后检查”单独列成一步：数字、英文和专有名词要单独听，停顿和语速要结合画面听，发布前再完整听一遍。另一篇本地化教程建议把问题按严重程度分级，信息错误先改，节奏不协调其次，个别措辞最后，避免在细枝末节上耗掉修改时间。这些来自第三方文章，不是本技能的结论。

问题是听的时候只来得及记“1 分 05 秒那里读错了”。回头改稿时，还要拿着时间去翻字幕、找是哪一句、判断先改哪个、整理要重配的句子。这一步机械又容易漏，本技能把它交给脚本：你只管记时间和问题，其余自动对上。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做口播和知识视频的人 | 听完整条配音，记下读错的词、过快的句子，一次整理成返工清单 |
| 做商品和广告口播的人 | 数字、价格、品牌名读错要先改，语气问题随后再调 |
| 做教程和讲解的人 | 一条长配音听出十几处问题，知道哪几句要重配 |
| 带助手或同事一起审片的人 | 对方只记时间和一句话，你拿到按级别排好的返修单 |

和同类技能的分工：voice-spot-listen 在听之前挑出最该先听的句子；voice-readback-check 用识别回读对比文字；voice-batch-audit 检查批量生成的音频文件。**配音返修单在你听完之后，把人耳听出的问题对到字幕句子，排好先后，导出重配清单。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 字幕：UTF-8 的 SRT 或 WebVTT（没有就用 `transcribe` 从配音识别） | `fix_list.txt`（一行一个问题：级别、第几句、时间、类别、字幕原文、你写的说明） |
| `notes.txt`：每行 `时间 类别 说明`，时间写 分:秒、时:分:秒 或秒数 | `redo_lines.txt`（要重配的句子原文，一行一句，按视频先后） |
| 类别写第一个词：读错、数字、漏读、错词、信息、停顿、语速、语气、杂音、重音、措辞、其他 | `fix.csv`、`report.md`、`ideas.txt`（时间不在字幕里、同一句多个问题、问题句太多） |

级别规则：级别 1 是内容读错（读错、数字、漏读、错词、信息），级别 2 是声音问题（停顿、语速、语气、杂音、重音），级别 3 是措辞和其他；不认识的类别会保留并排在最后。问题放进覆盖那个时间的字幕条；落在两条字幕之间的空隙时归到下一条并提示。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_fix.py selftest
python3 scripts/voice_fix.py demo -o fix_demo
python3 scripts/voice_fix.py build fix_demo/subs.srt fix_demo/notes.txt -o fix_out
python3 scripts/voice_fix.py verify fix_demo/subs.srt fix_demo/notes.txt fix_out
cat fix_out/fix_list.txt
cat fix_out/ideas.txt
```

示例字幕和听感记录是虚构的空气炸锅清洁教程，只用来试跑。正式使用先拿到自己配音的字幕。有现成字幕就直接用；没有字幕，用官方客户端识别（需要 Key，会按账号规则计费，先看 `capabilities`）：

```bash
python3 scripts/voice_fix.py transcribe 我的配音.wav -o fix_in --dry-run
python3 scripts/voice_fix.py transcribe 我的配音.wav -o fix_in
```

第一条加 `--dry-run`，离线写出示例字幕，只用来看流程；第二条才会调用接口，需要下面配置好 Key。然后：

```bash
python3 scripts/voice_fix.py build fix_in/recognized.srt 我的听感记录.txt -o fix_out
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

![配音返修单工作流](assets/workflow.png)

1. **拿到带时间的字幕**：配音定稿后导出 SRT，或用 `transcribe` 识别。字幕必须对应你正在听的这一版配音。
2. **边听边记**：每发现一个问题写一行：时间、类别、一句说明。时间用播放器上看到的时间，不用精确到毫秒。
3. **build**：看终端提示，再看 `fix_list.txt` 和 `ideas.txt`。
4. **先改级别 1**：读错、数字、漏读、错词，用 `redo_lines.txt` 里的原句改稿，同一句有多个问题就一次改完。
5. **再改级别 2、3**：声音和措辞问题，可以改标点、拆句，或调语速、语气标签后再重配。
6. **重配改动的句子**：只重配改过的句子，用你账号里的角色，生成后拼回整条配音。
7. **复听与再记**：重配后时间会变，用新配音重新识别字幕，再听一遍，有新问题再记新的返修单；`verify` 检查返修单与字幕一致，加 `--strict` 时有任何提示也会失败。

## 场景示例

**场景一：听出七处问题，一处时间写错。** 用 `demo` 的字幕和听感记录，`build` 写入 6 条、涉及 5 句，提示三条：一条时间 02:30 在字幕之外，没有写进返修单；第 4 句同时有“数字”和“停顿”两个问题，建议一次改完；有问题的句子占全部 10 句的一半，整段重配可能比逐句返修省事。这些在回头改稿之前就知道了。

**场景二：只剩两处，逐句重配。** 改完大部分后重新听，只剩两处问题，用 `examples/notes_fix.txt` 重新 `build`，`redo_lines.txt` 只有两句，`verify --strict` 通过，可以只重配这两句。

```bash
python3 scripts/voice_fix.py build fix_demo/subs.srt examples/notes_fix.txt -o fix_two
python3 scripts/voice_fix.py verify fix_demo/subs.srt examples/notes_fix.txt fix_two --strict
cat fix_two/redo_lines.txt
```

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “配音听完了，帮我整理要改的地方” | 先要字幕或用 `transcribe` 识别，把你记的时间和问题写成 `notes.txt`，运行 `build` 和 `verify` |
| “1 分 05 秒那里读错了，是哪一句” | 读字幕找到覆盖 01:05 的那一条，写进返修单 |
| “哪几句要重配” | 给你 `redo_lines.txt`，一行一句，按视频先后 |
| “先别调用接口” | `transcribe` 加 `--dry-run`，或直接用已有字幕 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_fix.py selftest
wrote /tmp/tmpl952a3v0/subs.srt, notes.txt（10 条字幕、7 条听出的问题，虚构的清洁教程）
字幕 10 条，问题记录 7 条，写入返修单 6 条（涉及 5 句），提示 3 条；wrote /tmp/tmpl952a3v0/o/fix_list.txt, redo_lines.txt, fix.csv, report.md, ideas.txt
返修单 6 行，重配句子 5 句
verify ok：每条问题都对上了字幕原文，重配清单一致
提示 3 条（见 ideas.txt）
selftest ok

$ python3 scripts/voice_fix.py transcribe 我的配音.wav -o fix_in --dry-run
wrote fix_in/recognized.srt（10 条，示例字幕）  [dry-run：未调用接口]

$ python3 scripts/voice_fix.py demo -o fix_demo
wrote fix_demo/subs.srt, notes.txt（10 条字幕、7 条听出的问题，虚构的清洁教程）

$ python3 scripts/voice_fix.py build fix_demo/subs.srt fix_demo/notes.txt -o fix_out
字幕 10 条，问题记录 7 条，写入返修单 6 条（涉及 5 句），提示 3 条；wrote fix_out/fix_list.txt, redo_lines.txt, fix.csv, report.md, ideas.txt

$ python3 scripts/voice_fix.py verify fix_demo/subs.srt fix_demo/notes.txt fix_out
返修单 6 行，重配句子 5 句
verify ok：每条问题都对上了字幕原文，重配清单一致
提示 3 条（见 ideas.txt）

$ cat fix_out/fix_list.txt
级别1 第4句 00:00:17 数字 | 等机器凉下来，大概要二十分钟，这段时间可以先准备工具。 | 二十分钟听起来像两十分钟
级别1 第8句 00:01:05 读错 | 第三步，处理油垢，用软毛刷蘸洗洁精刷。 | 蘸读成了zhan，应该是zhàn
级别2 第2句 00:00:06 语速 | 一共四步，每一步都不难。 | 一共四步这句太快
级别2 第4句 00:00:17 停顿 | 等机器凉下来，大概要二十分钟，这段时间可以先准备工具。 | 凉下来后面没有换气
级别2 第9句 00:01:20 停顿 | 顽固的油渍泡十分钟再刷，别用钢丝球。 | 顽固的油渍后面停太久
级别3 第5句 00:00:32 措辞 | 准备软毛刷、中性洗洁精和一块干布。 | 中性洗洁精说得拗口，想换成普通洗洁精

$ cat fix_out/ideas.txt
00:02:30「读错」不在字幕范围内（字幕到 00:01:38），没有写进返修单，请核对时间是不是剪辑后的时间。
第 4 句有 2 个问题（数字、停顿），建议一次改完这一句再重配。
有问题的句子 5 句，占全部 10 句的一半左右或更多，整段重配可能比逐句返修省事。

$ python3 scripts/voice_fix.py build fix_demo/subs.srt examples/notes_fix.txt -o fix_two
字幕 10 条，问题记录 2 条，写入返修单 2 条（涉及 2 句），提示 0 条；wrote fix_two/fix_list.txt, redo_lines.txt, fix.csv, report.md, ideas.txt

$ python3 scripts/voice_fix.py verify fix_demo/subs.srt examples/notes_fix.txt fix_two --strict
返修单 2 行，重配句子 2 句
verify ok：每条问题都对上了字幕原文，重配清单一致
没有需要调整的地方

$ cat fix_two/redo_lines.txt
等机器凉下来，大概要二十分钟，这段时间可以先准备工具。
第三步，处理油垢，用软毛刷蘸洗洁精刷。
```

路径以你运行时的目录为准。示例字幕和听感记录是虚构的。

## 和常见做法的区别

| 对比项 | 听完凭记忆或备忘录改 | 让大模型直接整理时间点 | 本技能 |
|---|---|---|---|
| 时间对应哪句 | 要手动翻字幕 | 可能凭印象对错句 | 取自字幕条的起止时间，返修单里附字幕原文 |
| 先改什么 | 想到哪改哪 | 排序不固定 | 按读错和数字、声音、措辞三级排好 |
| 要重配哪几句 | 手动整理，容易漏 | 可能改写句子 | `redo_lines.txt` 直接取字幕原文，一字不改 |
| 是否改字幕 | 不涉及 | 可能改写 | 不改，只读 |

## 常见问题（FAQ）

**配音返修单是什么？**
一张按严重程度排好的表：每一行是听配音时发现的一个问题、它在字幕里的第几句、字幕原文和你写的说明，另外附一份要重配的句子清单。

**AI配音听完怎么改？**
先把听出的问题按“时间 类别 说明”记下来，对着带时间的字幕运行 `build`，先改读错和数字，再改停顿、语速，最后改措辞，只重配改动的句子。

**配音哪里读错了怎么定位？**
记下读错处的播放时间，`build` 会用字幕找到覆盖这个时间的那一句，并在返修单里写出字幕原文。字幕是识别出来的，时间是估计值，不准时要结合听感确认。

**怎么只重配有问题的几句？**
看 `redo_lines.txt`，里面是需要重配的句子原文，一行一句；改好稿后用你账号里的角色重新生成这几句，再拼回整条配音。

**时间写错了、写成剪辑后的时间怎么办？**
时间超过字幕范围会被写进 `ideas.txt` 并提示，不会放进返修单。请按你听的那一版配音对应的字幕记时间；剪辑改动过时间，就用成片重新识别字幕。

**问题类别可以自己写吗？**
可以。常用类别有固定级别，写别的词也会保留，排在最后，并在提示里列出常用类别。

**能自动听出读错吗？**
不能。本技能不听声音，问题是你听出来的；它只负责把问题对到字幕句子、排好先后、汇总重配清单。

**这个技能要 Key 吗？**
`demo`、`build`、`verify` 不需要 Key、不联网；只有 `transcribe` 识别配音时才需要。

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

- 只读字幕文字：不改字幕、不翻译、不听声音，也不替你判断哪里有问题。
- 句子归属按字幕的起止时间；识别出来的时间是估计值，边界附近的问题请自己确认。
- 字幕必须对应你听的那一版配音；重配后要重新取字幕再记新的问题。
- 听感记录每行以时间开头；读不出来的行会在提示里列出，不会静默丢掉。
- 写入 csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件当公式。
- 示例数据是虚构的；文中提到的第三方文章来自其公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-spot-listen：配音后挑出最该先听的句子并记录听后结果
- voice-readback-check：配音识别回读，和原文逐句比对
- voice-batch-audit：批量配音文件的检查与重配清单
- voice-cue-sheet：先配音后排画面，字幕对到秒、帧号和时间码
- subtitle-drift-check：字幕与音频不同步检查

**关键词**：配音返修单、AI配音听完怎么改、配音哪里读错了怎么定位、配音返工清单、配音问题记录表、重配哪几句、voice over fix list
