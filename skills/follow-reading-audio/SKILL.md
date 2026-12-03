---
name: "follow-reading-audio"
description: "课文跟读、逐句跟读、课文复读音频技能：给老师、家长和自学者用，把一篇英语课文或语文课文（一句一行，可写“句子 | 中文意思”）配成跟读练习音频；`check` 先算出每句读多久、留多久，并提醒过长的句子；`build` 用 Miragea 账号里你自己的角色逐句配音，每句读完留出与句子时长成比例的空白让学习者开口跟读，`--slow` 先慢读一遍再正常读一遍，`--times` 重复读，`--hint` 读完后再读中文意思，`--recap` 每个段落最后连读一遍，`--number` 报“第几句”，`--only` 只重做指定句子，输出 followreading.wav、followreading.lrc、followreading.srt 和 script.txt。不翻译、不改写、不评分，课文文本由你提供，使用教材内容请遵守版权。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Follow-reading audio, sentence by sentence repeat practice, lesson read-aloud track."
version: "1.0.0"
display_name: "课文跟读｜逐句跟读音频·英语课文·跟读间隔"
display_name_en: "Follow-Reading Audio · Lesson Sentences · Repeat Gaps"
description_zh: "课文跟读音频：把英语或语文课文逐句配成先读、留白、再读的跟读练习，句后留出与句长相当的跟读时间，可先慢读再正常读，输出WAV、LRC和字幕，用账号角色配音，本地无需显卡可离线试跑。"
description_en: "Turn a lesson text into a follow-reading practice track: each sentence is read, followed by a silent gap as long as the sentence, optionally a slow pass then a normal pass, with LRC and subtitles. Uses your own account role."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["课文跟读", "逐句跟读", "课文朗读", "英语课文跟读", "跟读音频", "课文复读", "跟读间隔", "英语跟读", "课文音频制作", "AI配音", "声音克隆", "LRC歌词字幕", "follow reading audio", "shadowing audio", "sentence by sentence repeat", "lesson read aloud", "voice cloning"]
---

# 课文跟读

![课文跟读：逐句先读再留白，让人开口跟读](assets/cover.png)

课文跟读是把一篇课文做成跟读练习音频的 Agent 技能：给老师、家长和自学者用，逐句先读、再留出与句长相当的空白让人开口跟读，可先慢读再正常读，输出 WAV、LRC 和字幕，本地无需显卡。

## 一句话定义

课文跟读 = 一篇课文（一句一行，可写 `句子 | 中文意思`）→ `follow_read.py check` 看每句读多久、留多久 → `follow_read.py build 课文.txt --voice 角色名 --slow 0.8` 用你账号里的角色逐句“读一遍、留空白、再读一遍” → `followreading.wav`（整段练习音频）、`followreading.lrc` 和 `followreading.srt`（时间轴）、`script.txt`（带编号的文本）。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 小学、初中英语老师 | 把本单元课文做成课后跟读音频，发到班级群让学生跟着读 |
| 家长 | 给孩子的英语课文或语文课文做一份“读一句、等孩子读一句”的练习音频 |
| 自学外语的成年人 | 把一段对话做成逐句跟读（也叫影子跟读）材料，通勤时开口练 |
| 语文老师 | 古诗、短文逐句领读，句后留出齐读时间 |
| 培训和教研 | 口语课的句型操练音频，慢读加正常读各一遍 |

本技能只负责“文本 → 跟读练习音频”这一步：不做翻译，不改写课文，不评分、不判断学习者读得对不对，课文文本由你提供。教材和课文受著作权保护，请使用你有权使用的内容。和同系列技能的分工：听写音频是读词让人写；英语听力材料是做听力题的整段对话；**课文跟读是读一句、留出时间让人开口重复**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `课文.txt`：每行一句；可写 `句子 \| 中文意思`；`== Unit 1 ==` 开始一个段落（会先读出段落名）；`#` 或 `//` 开头为注释 | `check`：逐句列出估算读多久、留多久，并提醒过长的句子；只打印，不改文件 |
| 同一份文本 + `--voice 角色名` 或 `--actor-id` | `build`：`followreading.wav`、`followreading.lrc`、`followreading.srt`、`script.txt`、`info.json` |
| `--slow 0.8` 或 `--times 3` | 先慢读一遍再正常读一遍；或同一句重复读 3 遍；每遍后都留空白 |
| `--hint`、`--recap`、`--number`、`--only` | 读完后读中文意思；每个段落末尾连读一遍；报“第几句”；只重做指定句子 |

## 空白留多长（固定、可查）

| 项目 | 规则 |
|---|---|
| 每遍之后的空白 | 该遍朗读时长 × `--ratio`（默认 1.2），不少于 `--min-gap`（默认 2 秒） |
| 慢读遍 | 空白按慢读后的实际时长计算，所以慢读之后留得更长 |
| 句与句之间 | 每遍读完另加 0.4 秒；`--hint` 的中文意思读完后加 0.6 秒 |
| 长句提醒 | 超过 `--max-chars`（默认 60 个字符）会在 `check` 里提示拆句 |

这些都是固定的字面规则；1.2 倍、2 秒、60 个字符是本技能自定的默认值，不是教学标准，可以用参数调整。

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/follow_read.py selftest
python3 scripts/follow_read.py check examples/lesson_sample.txt --slow 0.8
python3 scripts/follow_read.py build examples/lesson_sample.txt -o test/out --slow 0.8 --hint --recap --number --dry-run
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
python3 scripts/follow_read.py build 我的课文.txt -o out --voice 我的声音 --language en --slow 0.8 --hint --recap
python3 scripts/follow_read.py build 我的课文.txt -o out --voice 我的声音 --language en --slow 0.8 --hint --recap --only 3,4
```

## 分步工作流

![课文跟读工作流](assets/workflow.png)

1. **整理课文**：一句一行；英语课文可在后面加 ` | 中文意思`；按单元或段落用 `== 段落名 ==` 分段。
2. **检查**：`check` 看每句估算读多久、留多久，过长的句子拆成两句。
3. **设置**：低年级或生词多的课文用 `--slow 0.8` 先慢读再正常读；`--ratio` 调大给更长的跟读时间；英语课文加 `--language en`。
4. **配音**：`build --voice 角色名`；`--hint` 让中文意思跟在句后，`--recap` 在段落末尾连读一遍，`--number` 方便说“跟着第 5 句读”。
5. **试听和重做**：先听一遍，个别句子读得不理想，改文本后用 `--only 3,4` 只重做这几句；已生成的句子按内容缓存，重跑不重复生成。
6. **交付**：`followreading.wav` 发到班级群或音频平台，`followreading.lrc` 给支持歌词的播放器同步显示文本，成品按平台要求标注 AI 生成内容。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这篇课文做成跟读音频” | 整理成一句一行，`check`，再 `build` |
| “慢一点，先慢读一遍再正常读” | 加 `--slow 0.8` |
| “留的时间不够我读完” | 把 `--ratio` 调到 1.6 或更大，重新 `build` |
| “后面跟上中文意思” | 文本里写 `句子 \| 中文意思`，加 `--hint` |
| “第 3、4 句重做” | `build --only 3,4` |
| “先别调用接口” | 加 `--dry-run`，只看时间轴和文本 |

## dry-run 实际输出

```text
$ python3 scripts/follow_read.py selftest
2 句，0.4 分钟 → /tmp/tmpiwwkh52v/o/followreading.wav + followreading.lrc + script.txt  [dry-run：占位提示音，未调用接口]
selftest ok

$ python3 scripts/follow_read.py check examples/lesson_sample.txt --slow 0.8
8 句，每句读 2 遍、每遍后留出句长×1.2 的跟读时间（至少 2 秒）→ 全长约 1.7 分钟（粗估）
  == Unit 1 Hello ==
   1. Good morning, Amy.（读约 1.2 秒，留 2.0 秒）
   2. Good morning, Tom. How are you?（读约 2.5 秒，留 3.0 秒）
   3. I am fine, thank you.（读约 2.1 秒，留 2.5 秒）
   4. This is my new school bag.（读约 2.5 秒，留 3.0 秒）
   5. It is blue and white.（读约 2.1 秒，留 2.5 秒）
  == Unit 2 My Day ==
   6. I get up at six thirty.（读约 2.5 秒，留 3.0 秒）
   7. I have breakfast with my family.（读约 2.5 秒，留 3.0 秒）
   8. Then I go to school by bus.（读约 2.9 秒，留 3.5 秒）

$ python3 scripts/follow_read.py check examples/lesson_long.txt --max-chars 60
2 句，每句读 2 遍、每遍后留出句长×1.2 的跟读时间（至少 2 秒）→ 全长约 1.1 分钟（粗估）
   1. When I get home from school every afternoon, I usually do my homework first, and then I help my mother cook dinner in the kitchen before we all sit down together.（读约 12.9 秒，留 15.5 秒）  ← 句子较长，建议拆成两句
   2. Good night.（读约 0.8 秒，留 2.0 秒）

$ python3 scripts/follow_read.py build examples/lesson_sample.txt -o test/out --slow 0.8 --hint --recap --number --dry-run
8 句，2.5 分钟 → test/out/followreading.wav + followreading.lrc + script.txt  [dry-run：占位提示音，未调用接口]

$ cat test/out/followreading.lrc
[ti:lesson_sample]
[00:00.50]== Unit 1 Hello ==
[00:03.07]1. Good morning, Amy.
[00:13.38]2. Good morning, Tom. How are you?
[00:28.90]3. I am fine, thank you.
[00:41.87]4. This is my new school bag.
[00:57.15]5. It is blue and white.
[01:10.59]== 连读一遍 ==
[01:25.01]== Unit 2 My Day ==
[01:28.00]6. I get up at six thirty.
[01:43.04]7. I have breakfast with my family.
[01:58.80]8. Then I go to school by bus.
[02:16.63]== 连读一遍 ==

$ cat test/out/script.txt
跟读文本：lesson_sample（共 8 句）

== Unit 1 Hello ==
1. Good morning, Amy.　（早上好，艾米。）
2. Good morning, Tom. How are you?　（早上好，汤姆。你好吗？）
3. I am fine, thank you.　（我很好，谢谢。）
4. This is my new school bag.　（这是我的新书包。）
5. It is blue and white.　（它是蓝白相间的。）

== Unit 2 My Day ==
6. I get up at six thirty.　（我六点半起床。）
7. I have breakfast with my family.　（我和家人一起吃早餐。）
8. Then I go to school by bus.　（然后我坐公交车去学校。）
```

## 示例文本（examples/）

`examples/lesson_sample.txt` 是原创演示句，只演示格式：

```text
// 示例：英语课文跟读（内容为原创演示句，仅演示格式）
== Unit 1 Hello ==
Good morning, Amy. | 早上好，艾米。
Good morning, Tom. How are you? | 早上好，汤姆。你好吗？
I am fine, thank you. | 我很好，谢谢。
This is my new school bag. | 这是我的新书包。
It is blue and white. | 它是蓝白相间的。
== Unit 2 My Day ==
I get up at six thirty. | 我六点半起床。
I have breakfast with my family. | 我和家人一起吃早餐。
Then I go to school by bus. | 然后我坐公交车去学校。
```

`examples/poem_sample.txt` 是语文古诗逐句跟读的示例（`--language zh`），`examples/lesson_long.txt` 是故意写得过长的反例，用来演示 `check` 的提醒。

## 和常见做法的区别

| 对比项 | 点读类应用 | 手动录音剪辑 | 本技能 |
|---|---|---|---|
| 用自己的教材文本 | 只能用应用内置课文 | 可以 | 可以，文本由你提供 |
| 跟读空白 | 靠学习者自己点 | 手动剪空白 | 按句长自动留白，比例可调 |
| 慢读加正常读 | 视应用而定 | 录两遍 | 一个 `--slow` 参数 |
| 改一句 | 不能改 | 重录重剪 | `--only` 只重做指定句子 |
| 时间轴 | 无 | 另做 | 同时输出 LRC 和字幕 |

## 常见问题（FAQ）

**课文跟读音频怎么做？**
把课文整理成一句一行，先 `check` 看每句时长，再 `build --voice 角色名 --slow 0.8`，得到带跟读空白的 `followreading.wav`。

**英语课文怎么逐句跟读？**
课文每句一行，加 `--language en`；需要中文意思就写成 `句子 | 中文意思` 并加 `--hint`。

**跟读的空白留多长合适？**
默认是句子朗读时长的 1.2 倍、至少 2 秒，这是自定的起点，不是标准。学习者读不完就调大 `--ratio`，例如 1.6。

**能先慢读一遍再正常读吗？**
可以，`--slow 0.8` 先以 0.8 倍速读，再以正常速度读，每一遍后都留空白；语速范围以 `capabilities` 为准（0.25–4）。

**语文古诗怎么做逐句跟读？**
每句诗一行，用 `== 诗题 · 作者 ==` 做段落标题，加 `--language zh`，需要整首连读时加 `--recap`。

**读错的字或多音字怎么办？**
本技能不做读音纠正。试听发现读错，把课文里该词改成更常见的写法或同音字，再用 `--only` 重做那几句。

**会判断学习者读得对不对吗？**
不会。本技能只生成示范音频，不录音、不评分。

**一份课文能放多少句？**
没有固定上限。句子越多音频越长，可以按单元分成几份文本分别生成。

**能直接用教材原文吗？**
教材内容受著作权保护，请只使用你有权使用的内容，或改用自己原创的例句。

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

- 只生成示范朗读音频：不翻译、不改写、不录音、不评分，也不纠正学习者发音。
- 示范音频的语气、重音和读音来自你选的角色；语文朗读和英语发音示范要不要自己录，请由老师判断，成品务必先听一遍。
- 空白按句长比例计算，不会按学习者的实际速度自适应。
- `--dry-run` 输出占位提示音，只用于检查时间轴、编号和文本。
- 单次请求的字数上限以 `capabilities` 为准，过长的句子会在标点处自动切开。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Follow-reading audio**: `follow_read.py check lesson.txt` lists how long each sentence is read and how long the gap will be; `build lesson.txt --voice RoleName --slow 0.8` reads each sentence slowly, then normally, leaving a silent gap proportional to the sentence for the learner to repeat.
- `--hint` reads the meaning after the sentence, `--recap` reads each section straight through at the end, `--number` announces sentence numbers, `--only 3,4` rebuilds chosen sentences. It writes `followreading.wav`, `followreading.lrc`, `followreading.srt` and `script.txt`.
- It does not translate, rewrite, record or score the learner; you provide the text. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：课文跟读、逐句跟读、课文朗读、英语课文跟读、跟读音频、课文复读、跟读间隔、AI配音、声音克隆、follow reading audio、shadowing audio、lesson read aloud
