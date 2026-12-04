---
name: "new-year-greeting-voice"
description: "新年祝福语音、批量拜年语音、一人一条定制祝福语音技能：给要在元旦、春节前给客户、长辈、同事、老师送祝福的人用，不想一条条录音；名单用 CSV 写称呼、关系和一件具体的事，模板文件按关系各写一条，用 {称呼} 和 {事} 占位；`preview` 逐人看填好的成稿；`check` 检查没替换的占位符、关系没有模板、重名、过长和夹带的长数字；`build` 用 Miragea 账号里你自己的角色逐人生成，每人一个 WAV，另给 manifest.csv，可加落款、指定语速、只重做某几个人。只做音频文件，不替你写祝福语、不群发、不换声线、不做背景音乐。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。New Year greeting voice, batch voice messages from a contact list."
version: "1.0.0"
display_name: "新年祝福语音｜批量拜年语音·一人一条定制祝福"
display_name_en: "New Year Greeting Voice · Batch Audio"
description_zh: "新年祝福语音：把名单和祝福模板批量变成一人一条的拜年语音，先逐人预览成稿、检查占位符与时长，再用你账号里的角色生成每人一个音频和清单，适合客户、长辈、同事，本地无需显卡可离线试跑。"
description_en: "Turn a contact list and greeting templates into one personal New Year voice message per person: preview every final text, check slots and length, then voice each one with your own account role. One audio file per person plus a manifest."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["新年祝福语音", "批量拜年语音", "拜年语音", "祝福语音", "元旦祝福语音", "春节拜年语音", "客户拜年语音", "语音贺卡", "AI配音", "声音克隆", "New Year greeting voice", "batch voice messages", "personalised greeting audio", "holiday voice message", "voice cloning"]
---

# 新年祝福语音

![新年祝福语音：名单加模板，一人一条拜年语音](assets/cover.png)

新年祝福语音是把名单和祝福模板批量做成一人一条拜年语音的 Agent 技能：给要在元旦、春节前问候客户、长辈、同事和老师的人用，解决逐条录音太慢又不想群发同一段的问题，先预览、再检查、最后批量生成，本地无需显卡。

## 一句话定义

新年祝福语音 = 一份名单 `contacts.csv`（称呼、关系、一件具体的事）+ 一份模板 `templates.txt`（每种关系一行，用 `{称呼}`、`{事}` 占位）→ `greeting_batch.py preview` 逐人看成稿 → `greeting_batch.py check` 查占位符、时长、重名 → `greeting_batch.py build -o out --voice 角色名` 逐人配音 → `out/audio/` 里每人一个 WAV，加 `manifest.csv`（称呼、用的模板、文件名、时长、正文）。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 销售、客户经理 | 元旦或春节前给几十位客户各发一条带名字、带一句合作回顾的语音问候 |
| 店主、社群运营 | 给老顾客、群友、会员发新年语音，不想所有人收到同一段 |
| 老师、班主任 | 给家长或毕业生录一条带称呼的新年问候 |
| 晚辈给长辈 | 长辈不爱看长文字，一条短语音更亲切，称呼和关心的话按人换 |
| 用 Agent 做节日触达的人 | 让 Agent 先预览、检查，再批量生成，出错的人单独重做 |

本技能只做“名单 + 模板 → 每人一条语音”：祝福语的内容由你（或你的 Agent）写好，脚本不替你想祝福语、不群发、不上传到任何聊天软件，也不换声线、不做背景音乐。同系列的年会主持、门店广播类技能面向现场播放；**新年祝福语音的重点是一人一条、发之前能逐人预览和检查、改了名单只重做改的那几个人**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `contacts.csv`：UTF-8，第一行是表头，`称呼` 必填，`关系`、`事` 可选 | `preview`：每人一行成稿，标明用了哪个模板 |
| `templates.txt`：每行 `关系 \| 模板`，必须有一行 `默认` | `check`：每人的字数、粗估时长、问题提示、合计时长 |
| `--sign 落款` | 每条祝福末尾追加一句落款，例如 `你的小李` |
| `build --voice 角色名` | `audio/01_称呼.wav` 等每人一个文件，`manifest.csv` |
| `--only 王总,小陈` | 只重做这几个人 |
| `--speed`、`--model`、`--language` | 整体语速（0.25–4）、expressive 或 standard 模型、语言提示 |

## 名单和模板怎么写

名单 `examples/contacts.csv`：

```text
称呼,关系,事
王总,客户,今年那个仓储项目配合得很顺
李阿姨,长辈,
小陈,同事,上个月你帮我顶了两次班
张老师,老师,
赵师傅,默认,
```

模板 `examples/templates.txt`：

```text
# 每行：关系 | 模板。{称呼} 换成名字；{事} 是可选的一句具体的事，没填就整段去掉。
# 找不到对应关系时，用“默认”那一行。
客户 | {称呼}，新年好。{事}。感谢这一年的信任，祝您来年生意兴隆，事事顺心。
长辈 | {称呼}，新年好。天冷了，记得多穿点。祝您身体健康，笑口常开。
同事 | {称呼}，新年好。{事}这一年谢谢你。祝你来年顺利，多休息，多开心。
老师 | {称呼}，新年好。这一年辛苦您了，祝您身体健康，万事顺意。
默认 | {称呼}，新年好。祝你新的一年平安顺心，常有开心的小事。
```

- `{称呼}` 换成名单里的称呼；`{事}` 是可选的“一件具体的事”，名单里这一格没填，这个槽和它后面紧跟的标点会一起去掉，整句话仍然通顺。
- 关系在模板里找不到时用 `默认` 那一行，`check` 会提醒。
- 一件具体的事比一串四字词管用：只有你知道的细节，才让一条语音像是专门录给这个人的。
- 示例里的祝福语只是演示格式，请换成你自己的话。

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/greeting_batch.py selftest
python3 scripts/greeting_batch.py preview examples/contacts.csv --templates examples/templates.txt --sign 你的小李
python3 scripts/greeting_batch.py check examples/contacts.csv --templates examples/templates.txt --max-seconds 30
python3 scripts/greeting_batch.py build examples/contacts.csv --templates examples/templates.txt -o test/out --dry-run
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

然后把示例换成自己的名单和模板：

```bash
python3 scripts/greeting_batch.py check 我的名单.csv --templates 我的模板.txt --max-seconds 30
python3 scripts/greeting_batch.py build 我的名单.csv --templates 我的模板.txt -o out --voice 我的声音 --sign 你的小李
python3 scripts/greeting_batch.py build 我的名单.csv --templates 我的模板.txt -o out --voice 我的声音 --only 王总 --speed 0.95
```

## 分步工作流

![新年祝福语音工作流](assets/workflow.png)

1. **填名单**：一人一行，称呼写对（称呼错了比不发更尴尬），关系和那件具体的事能填就填。
2. **写模板**：每种关系一行，自己出声念一遍，念着拗口的地方改短。
3. **preview**：逐人看成稿，确认没有把长辈写成“你好哥们”这类语气错位。
4. **check**：处理占位符没替换、没有对应模板、超时长、夹带长数字的提示；重名的人输出文件名会自动带序号。
5. **build**：每人一个 WAV，听几条抽样，再按需 `--only` 重做。
6. **发送**：由你自己通过聊天软件逐个发送，并按平台规则标注 AI 生成内容。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “给这 30 位客户做新年语音问候” | 读名单和模板，先 `preview`、`check`，再 `build` |
| “王总那条重做一下，语速慢一点” | `build --only 王总 --speed 0.95` |
| “长辈的别太长” | 缩短模板，`check --max-seconds` 复查 |
| “结尾加上我的名字” | `--sign 你的名字` |
| “先别调用接口” | 加 `--dry-run` |

## dry-run 实际输出

```text
$ python3 scripts/greeting_batch.py selftest
2 人 → /tmp/tmpua70cpe9/o/audio/、manifest.csv  [dry-run：占位提示音，未调用接口]
selftest ok

$ python3 scripts/greeting_batch.py preview examples/contacts.csv --templates examples/templates.txt --sign 你的小李
1. 王总（客户）：王总，新年好。今年那个仓储项目配合得很顺。感谢这一年的信任，祝您来年生意兴隆，事事顺心。你的小李
2. 李阿姨（长辈）：李阿姨，新年好。天冷了，记得多穿点。祝您身体健康，笑口常开。你的小李
3. 小陈（同事）：小陈，新年好。上个月你帮我顶了两次班。这一年谢谢你。祝你来年顺利，多休息，多开心。你的小李
4. 张老师（老师）：张老师，新年好。这一年辛苦您了，祝您身体健康，万事顺意。你的小李
5. 赵师傅（默认）：赵师傅，新年好。祝你新的一年平安顺心，常有开心的小事。你的小李

$ python3 scripts/greeting_batch.py check examples/contacts.csv --templates examples/templates.txt --max-seconds 30
共 5 人，5 个模板（同事、客户、老师、长辈、默认）
1. 王总｜模板：客户｜44 字｜粗估 9 秒
2. 李阿姨｜模板：长辈｜30 字｜粗估 6 秒
3. 小陈｜模板：同事｜41 字｜粗估 8 秒
4. 张老师｜模板：老师｜28 字｜粗估 5 秒
5. 赵师傅｜模板：默认｜27 字｜粗估 5 秒
合计粗估 34 秒｜检查通过，可以 build

$ python3 scripts/greeting_batch.py build examples/contacts.csv --templates examples/templates.txt -o test/out --dry-run
5 人 → test/out/audio/、manifest.csv  [dry-run：占位提示音，未调用接口]

$ cat test/out/manifest.csv
﻿编号,称呼,用的模板,文件,时长秒,正文
1,王总,客户,01_王总.wav,9.65,王总，新年好。今年那个仓储项目配合得很顺。感谢这一年的信任，祝您来年生意兴隆，事事顺心。
2,李阿姨,长辈,02_李阿姨.wav,6.31,李阿姨，新年好。天冷了，记得多穿点。祝您身体健康，笑口常开。
3,小陈,同事,03_小陈.wav,9.0,小陈，新年好。上个月你帮我顶了两次班。这一年谢谢你。祝你来年顺利，多休息，多开心。
4,张老师,老师,04_张老师.wav,5.78,张老师，新年好。这一年辛苦您了，祝您身体健康，万事顺意。
5,赵师傅,默认,05_赵师傅.wav,5.78,赵师傅，新年好。祝你新的一年平安顺心，常有开心的小事。
```

## 和常见做法的区别

| 对比项 | 群发同一段语音 | 逐条手动录音 | 本技能 |
|---|---|---|---|
| 有没有称呼 | 没有 | 有 | 每条都有称呼，按关系换语气 |
| 工作量 | 最小 | 人数越多越累 | 名单加模板，一次生成 |
| 发之前能否检查 | 无 | 靠重听 | `preview` 看成稿，`check` 查占位符和时长 |
| 改一个人 | 重来 | 重录 | `--only` 只重做那一条 |
| 交付文件 | 一段音频 | 零散文件 | 每人一个 WAV 加清单 |

## 常见问题（FAQ）

**怎么批量生成带名字的新年祝福语音？**
把称呼写进 `contacts.csv`，模板里用 `{称呼}` 占位，运行 `build` 就会逐人生成，每人一个 WAV。先用 `--dry-run` 看流程。

**新年祝福语音怎么做到一人一条，又不显得是群发？**
在名单的“事”这一列写一件只有你们才知道的具体的事，模板里用 `{事}` 引用；再按关系给客户、长辈、同事分别写模板。

**可以只重做其中几个人吗？**
可以，`--only 王总,小陈`。已经生成过的句子在 `cache/` 里复用，同一句使用同一个幂等键，不会重复创建任务。

**祝福语谁来写？脚本会帮我写吗？**
不会。脚本只负责把你写好的模板和名单合成语音；祝福语由你或你的 Agent 另行撰写，请按自己的话修改。

**名单里有重名怎么办？**
`check` 会提示重名，输出文件名自带序号（01_、02_ 开头），不会互相覆盖。

**一条祝福多长合适？**
`check --max-seconds 30` 会对粗估时长超过 30 秒的人报警；粗估只按字数算，仅作参考，实际时长看 `manifest.csv`。

**能直接发给对方吗？**
本技能只生成音频文件，不连接任何聊天软件，请自行发送。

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

- 只生成音频文件：不替你写祝福语、不群发、不换声线、不做背景音乐。
- 一个名单用一个角色；不同的人要用不同的角色，请分成几份名单分别生成。
- 多音字和少见姓氏的读法可能不准，重要的名字请抽听，必要时在名单里换成同音常用字或加注读法。
- `--dry-run` 输出占位提示音，其时长只按字数生成，只用于检查流程和清单格式。
- 名单含个人信息，请只在自己的电脑上处理，不要贴进聊天；单句字数上限以 `capabilities` 为准。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **New Year greeting voice**: `greeting_batch.py` fills a CSV of contacts (name, relation, one concrete thing) into per-relation templates with `{称呼}` and `{事}` slots, then voices one personal message per person with your own account role.
- `preview` shows each final text; `check` flags unreplaced slots, relations without a template, duplicate names, over-long messages and long digit strings; `build -o out --voice RoleName` writes one WAV per person plus `manifest.csv`; `--only` redoes selected people.
- Audio files only: it does not write the greetings, send messages, or add background music. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：新年祝福语音、批量拜年语音、拜年语音、祝福语音、元旦祝福语音、春节拜年语音、客户拜年语音、语音贺卡、AI配音、声音克隆、New Year greeting voice、batch voice messages
