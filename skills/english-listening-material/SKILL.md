---
name: "english-listening-material"
description: "英语听力材料、听力音频制作、听力题对话配音技能：把按题号写好的英语对话（`## Q1` 开一道题，`A:` `B:` 是两位说话人，`Q:` 题干，`Key:` 答案）用 Miragea 账号里你自己的两个角色配成听力音频：每题先报题号，对话默认读两遍，播完留出答题停顿，逐题输出 `Q01.wav`，同时输出整卷 listening.wav、listening.srt 时间轴、transcript.txt 文字稿、answer_key.txt 答案表和 items.csv 题目清单；`check` 离线检查每题说话人、预估时长和缺失答案，`--repeat`、`--pause` 调整遍数和停顿，`--only 2` 只重做指定题。适用于英语老师、培训机构、教研员和自学者制作课堂听力练习与模拟听力卷。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。English listening test audio, dialogue voiceover, answer key."
version: "1.0.0"
display_name: "英语听力材料｜听力音频制作·对话配音·听力题音频"
display_name_en: "English Listening Test Audio · Dialogue Voiceover"
description_zh: "英语听力材料制作工具：把按题号写好的两人对话，配成每题报题号、对话读两遍、留答题停顿的听力音频，输出整卷音频、逐题文件、文字稿和答案表，改一题只重做这一题，本地无需显卡运行。"
description_en: "English listening test audio maker: a question-numbered two-speaker dialogue script becomes one audio per question (number announcement, dialogue played twice, answer pause) plus a full-test audio, transcript and answer key; fix one question and only that one is re-voiced."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["英语听力材料", "听力音频制作", "英语听力制作", "听力对话配音", "英语听力题音频", "模拟听力卷", "听力练习音频", "课堂听力", "AI配音", "声音克隆", "English listening test audio", "listening comprehension audio", "dialogue voiceover", "listening exam audio", "voice cloning"]
---

# 英语听力材料

![英语听力材料：按题号的听力练习音频](assets/cover.png)

英语听力材料是一个把按题号写好的两人英语对话配成听力练习音频的 Agent 技能：给英语老师、培训机构和教研员用，每题先报题号、对话读两遍并留答题停顿，输出逐题音频、整卷音频、文字稿和答案表，改某一题只重做这一题，本地无需显卡。

## 一句话定义

英语听力材料制作 = 按题号写好的两人对话 → `english_listening.py build 听力.txt --voice-a 角色甲 --voice-b 角色乙` → 每题先报题号、对话读两遍、留答题停顿，得到 `items/Q01.wav` 逐题音频，另有 `listening.wav` 整卷音频、`listening.srt`、`transcript.txt` 文字稿、`answer_key.txt` 答案表和 `items.csv` 题目清单。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 中小学和高中英语老师 | 给班级做课堂听力小测、单元听力练习、模拟听力卷 |
| 培训机构和教研员 | 批量制作听力题库，每题一个文件，按题号管理 |
| 英语自学者 | 把自己写的对话练习做成听力，反复跟听 |
| 备考辅导老师 | 按听力考试的节奏（报题号、读两遍、留答题时间）自制训练音频 |

本技能只制作你自己写的原创或已获授权的对话材料，不提供真题，也不抓取任何试卷。和同系列技能的分工：听写音频做的是单词、句子听写；**英语听力材料做的是两人对话听力题**，有两位说话人、题号、重复遍数和答案表。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `听力.txt`：`## Q1 题名` 开一道题；`A:` `B:` 为两位说话人；`Q:` 题干；`Key:` 答案 | `items/Q01.wav`、`Q02.wav`……：每题一个文件，含题号、对话遍数和答题停顿 |
| `--voice-a`、`--voice-b`：两位说话人的账号角色，`--voice-n` 为报题号的旁白角色 | `listening.wav`：整卷音频；`listening.srt`：每题的起止时间 |
| `--repeat`、`--pause`：播放遍数和答题停顿秒数 | `transcript.txt`：文字稿；`answer_key.txt`：答案表；`items.csv`：题号、文件、时长、答案 |
| `--only 2`：只重做这些题 | `cache/`：按句缓存，改一道题只重配改过的句子 |

## 能力一览

| 项目 | 说明 |
|---|---|
| 脚本格式 | `## Q1 题名` 或 `## Question 1 题名`；`A:`、`B:` 两位说话人；没有标签的行是旁白；`Q:` 题干，`Key:` 或 `答案：` 为答案 |
| 检查 | `check` 逐题统计句数、说话人和预估时长，提示缺少答案的题和只有一位说话人的题 |
| 题号播报 | `--number en` 读 Question one，`--number zh` 读 第1题，`--number none` 不报；可用 `--intro`、`--outro` 加全卷开头结尾旁白 |
| 遍数与停顿 | `--repeat` 默认 2 遍，第二遍前读 `--again` 的提示；`--pause` 为答题停顿，默认 10 秒 |
| 题干朗读 | 默认只写进文字稿，不读；加 `--read-questions` 由旁白在对话前读题干 |
| 增量 | `--only` 只重做指定题；句子按文字、音色和语速缓存，断网后重跑续做 |
| 语速与模型 | `--speed` 0.25–4，默认 1.0；`--model expressive\|standard`；`--language` 是语言提示，默认 en |
| 本地依赖 | Python 3.9+ 标准库，无需显卡；输出单声道 WAV |

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/english_listening.py selftest
python3 scripts/english_listening.py check examples/listening.txt
python3 scripts/english_listening.py build examples/listening.txt -o test --voice-a 角色甲 --voice-b 角色乙 --dry-run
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
python3 scripts/english_listening.py build 我的听力.txt -o test --voice-a 我的声音甲 --voice-b 我的声音乙
python3 scripts/english_listening.py build 我的听力.txt -o test --voice-a 我的声音甲 --voice-b 我的声音乙 --only 2 --pause 12
```

## 分步工作流

![英语听力材料工作流](assets/workflow.png)

1. **写对话**：每题一段原创对话，用 `## Q1 题名` 分题，`A:` `B:` 交替发言，每句尽量短；同时写好 `Q:` 题干和 `Key:` 答案。
2. **检查**：`check 听力.txt` 看每题时长和是否缺答案。
3. **试听**：先 `--only 1` 生成第一题，确认两位说话人的音色、语速和停顿。
4. **整卷生成**：`build 听力.txt -o test --voice-a 角色甲 --voice-b 角色乙`。
5. **调整**：对话太快就加 `--speed 0.9`；答题时间不够就加大 `--pause`；某题改稿后用 `--only` 单独重做。
6. **交付**：`items/` 里的文件按题发给学生，`listening.wav` 做整卷播放，`transcript.txt` 和 `answer_key.txt` 留给老师。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这几段对话做成英语听力音频” | `check` → `build --voice-a 角色甲 --voice-b 角色乙` |
| “每题读两遍，中间留 15 秒答题” | `--repeat 2 --pause 15` |
| “第 3 题改了，只重做这一题” | 改稿后 `build --only 3` |
| “要一份答案表和文字稿” | 交付 `answer_key.txt` 和 `transcript.txt` |
| “题号用中文报” | `--number zh` |
| “慢一点，给初中生用” | `--speed 0.9` |

## dry-run 实际输出

```text
$ python3 scripts/english_listening.py selftest
2 道题 → /tmp/tmp7n56b3tl/o/（items/ 每题一个音频 / listening.wav / listening.srt / transcript.txt / answer_key.txt / items.csv）全卷约 0.5 分钟  [dry-run：占位音频，未调用接口]
selftest ok

$ python3 scripts/english_listening.py check examples/listening.txt
Q01  3 句  说话人 A/B  约 42 秒
Q02  3 句  说话人 A/B  约 42 秒
Q03  3 句  说话人 A/B  约 44 秒
共 3 题，全卷约 2.1 分钟（粗估），0 题缺答案

$ python3 scripts/english_listening.py build examples/listening.txt -o test --voice-a 角色甲 --voice-b 角色乙 --dry-run
3 道题 → test/（items/ 每题一个音频 / listening.wav / listening.srt / transcript.txt / answer_key.txt / items.csv）全卷约 2.5 分钟  [dry-run：占位音频，未调用接口]

$ cat test/answer_key.txt test/items.csv
1. B
2. C
3. A
no,name,file,seconds,key
1,Library hours,Q01.wav,47.2,B
2,Changing a class,Q02.wav,47.2,C
3,Weekend plan,Q03.wav,49.3,A

$ python3 scripts/english_listening.py build examples/listening.txt -o test_fix --voice-a 角色甲 --voice-b 角色乙 --only 2 --repeat 1 --pause 5 --dry-run
1 道题 → test_fix/（items/ 每题一个音频 / listening.wav / listening.srt / transcript.txt / answer_key.txt / items.csv）全卷约 0.4 分钟  [dry-run：占位音频，未调用接口]
```

## 示例听力脚本（examples/listening.txt，原创）

```text
# Campus Life Listening Practice (original sample)
## Q1 Library hours
A: Excuse me, what time does the library close on Friday?
B: It closes at six, but it stays open until nine on weekdays before exams.
A: Great, I will study there on Thursday evening then.
Q: When does the library close on Friday?
Key: B
## Q2 Changing a class
A: Hi, I would like to change my Tuesday art class to Wednesday.
B: Wednesday is full, but there is a place on Thursday at four.
A: Thursday works for me. Please put my name down.
Q: Which day will the girl attend art class?
Key: C
## Q3 Weekend plan
A: Are you free this Saturday? We could go hiking near the lake.
B: I have a football match in the morning, but I am free after lunch.
A: Perfect. Let us meet at the station at two.
Q: What time will they meet?
Key: A
```

## 和常见做法的区别

| 对比项 | 请人现场录音 | 网页配音工具 | 本技能 |
|---|---|---|---|
| 题号和遍数 | 手工剪辑 | 逐段手动拼接 | 自动报题号、读指定遍数、留答题停顿 |
| 两人对话 | 需要两位录音者 | 逐句切换音色 | `A:` `B:` 自动分配两个角色 |
| 改一道题 | 重录 | 整段重做 | `--only` 只重做这一题 |
| 答案和文字稿 | 另行整理 | 另行整理 | 同步生成 `answer_key.txt` 和 `transcript.txt` |
| 声音 | 录音者本人 | 通用音色 | 账号里你自己的角色 |

## 常见问题（FAQ）

**英语听力材料怎么自己制作？**
把对话按题号写成 TXT：`## Q1` 开题，`A:` `B:` 交替发言，`Key:` 写答案，运行 `build 听力.txt --voice-a 角色甲 --voice-b 角色乙`；先加 `--dry-run` 离线试跑。

**英语听力音频怎么做成每题读两遍？**
默认就是两遍：`--repeat 2`，第二遍前会读一句 Listen again；想读三遍改成 `--repeat 3`，不要提示语就加 `--again ""`。

**听力对话怎么用两个不同的声音？**
用 `--voice-a` 和 `--voice-b` 分别指定账号里的两个角色，脚本按 `A:` 和 `B:` 自动切换；报题号的旁白用 `--voice-n`，不写则同 A。

**听力题每题之间的答题时间怎么设置？**
用 `--pause 秒数`，默认 10 秒；整卷统一设置，想让某道题更长，可以把那题单独用 `--only` 加更大的 `--pause` 重做。

**听力音频能同时生成答案和文字稿吗？**
可以。`Key:` 行会进入 `answer_key.txt`，对话和题干进入 `transcript.txt`；它们不会被朗读，除非加 `--read-questions` 读题干。

**改了一道题，需要整套重做吗？**
不需要。改稿后用 `--only 3` 只重做第 3 题，句子按文字、音色和语速缓存，未改动的句子直接复用。

**能做三个人的对话吗？**
本技能支持 A、B 两位说话人和一位旁白；三人以上的对话请拆成两人对话，或用同系列的多角色配音技能。

**能提供听力真题或自动写题吗？**
不能。本技能只负责把你写好的原创或已授权对话配成音频，不提供试卷，也不自动出题。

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

- 只生成人声，不生成背景音乐、环境音或考场提示音。
- 时长按词数粗估，以 `build` 实际结果和 `items.csv` 为准。
- 两位说话人和旁白都必须是账号里已有的角色；没有角色时先 `create-actor`。
- 对话内容、题目和答案由你自己负责核对，本技能不审核内容正误。
- `--dry-run` 输出占位音频，只用于检查题号、遍数和文件名。
- 对话需是你自己原创或已获授权的内容，不用于冒充官方考试材料。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **English listening test audio**: a question-numbered script (`## Q1`, `A:` and `B:` speakers, `Q:` stem, `Key:` answer) → `english_listening.py build listening.txt --voice-a RoleA --voice-b RoleB` → one WAV per question with the number announced, the dialogue played twice and an answer pause.
- **Extras**: `listening.wav` for the whole test, `listening.srt`, `transcript.txt`, `answer_key.txt` and `items.csv`; `check` works offline; `--only 2` re-voices one question.
- Uses two roles from your own account. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：英语听力材料、听力音频制作、英语听力制作、听力对话配音、英语听力题音频、模拟听力卷、AI配音、English listening test audio、listening comprehension audio、dialogue voiceover
