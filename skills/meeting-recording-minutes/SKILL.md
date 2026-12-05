---
name: "meeting-recording-minutes"
description: "会议录音转纪要、录音转文字、会议纪要生成技能：给要把会议、访谈、培训录音整理成纪要的人用，解决录音听写慢、待办容易漏的问题；`transcribe` 调用 Miragea 开放 API 的语音识别，输出带时间轴的 transcript.srt 和 transcript.txt；`draft` 按停顿分段，用关键词规则标出可能的决议、待办、日期、数字和待确认的问题，生成 minutes_draft.md；最终的决议和待办由你或 Agent 对照录音写定，`check` 检查每项待办有没有负责人和有效截止日期；`readback` 用账号里你自己的角色把决议和待办语音回放成 recap.wav。不做说话人区分，不自动写结论，不抓取在线会议。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Meeting recording to minutes, transcript with timestamps, action items check."
version: "1.0.0"
display_name: "会议录音转纪要｜录音转文字·待办提取·纪要检查"
display_name_en: "Meeting Recording to Minutes · Transcript · To-dos"
description_zh: "会议录音转纪要：把会议录音识别成带时间轴的文字稿，标出决议、待办、日期等候选句，检查每项待办有负责人和截止日，再用你账号里的角色语音回放决议待办，本地无需显卡，可离线试跑。"
description_en: "Turn a meeting recording into a timed transcript, flag candidate decisions, to-dos and dates, check that every to-do has an owner and a deadline, then voice a recap of the decisions and to-dos with your own account role. No GPU, offline dry run."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["会议录音转纪要", "录音转文字", "会议纪要生成", "会议录音整理", "待办事项提取", "语音转周报", "访谈录音转文字", "音频转文字", "AI配音", "meeting minutes from recording", "audio to transcript", "action items", "meeting transcript", "speech to text"]
---

# 会议录音转纪要

![会议录音转纪要：录音转文字，标出决议和待办候选](assets/cover.png)

会议录音转纪要是把会议、访谈或培训录音整理成纪要的 Agent 技能：给要出纪要、盯待办的人用，解决录音听写慢、决议和待办容易漏掉的问题，先转成带时间轴的文字稿并标出候选句，定稿后检查负责人和截止日，还能语音回放，本地无需显卡。

## 一句话定义

会议录音转纪要 = 会议录音 → `meeting_minutes.py transcribe` 识别成 `transcript.srt` / `transcript.txt` → `meeting_minutes.py draft` 分段并标出候选决议、待办、日期 → 你或 Agent 对照录音写定 `minutes.md`（决议加待办） → `meeting_minutes.py check` 查负责人和截止日 → `meeting_minutes.py readback` 把决议和待办念成 `recap.wav`。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 项目经理、行政 | 周会、协调会录了音，想快速整理出决议和待办，不再一遍遍回听 |
| 创业者、小团队负责人 | 年底复盘、述职、周报季，把口头讨论变成能追踪的待办清单 |
| 培训、课程助教 | 培训或讲座录音转文字，再摘出要点 |
| 记者、研究者 | 访谈录音转成带时间点的文字稿，方便回查原话 |
| 用 Agent 做办公自动化的人 | 让 Agent 先转写、标注，再按你的要求写纪要，最后用 `check` 把关 |

本技能只处理你本人拥有或已获同意录制的本地录音文件，不接入在线会议软件，不做说话人区分。**脚本负责转写、标注、检查和回放；决议和待办的最终措辞由你或 Agent 对照录音写定，脚本不替你下结论。** 和同系列的技能区别：视频文案提取面向口播文案改写；字幕生成只出字幕；会议录音转纪要多了“候选标注 + 待办检查 + 语音回放”。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `transcribe 会议录音.m4a` | `transcript.srt`（带时间轴）、`transcript.txt` |
| `draft transcript.srt --gap 8 --max-seg 90 --title 标题` | `minutes_draft.md`：逐段记录，每句带时间点和标签，后面附候选决议、候选待办、涉及日期、涉及数字、待确认的问题 |
| `check minutes.md` | 逐项提醒：标题、日期、决议是否填写，待办缺负责人、缺截止日、截止日早于会议日 |
| `readback minutes.md --voice 角色名` | `recap.wav`、`recap.srt`、`recap.txt`：先报标题，再依次报决议和待办（含负责人和截止日） |

标签靠关键词规则判断（例如“决定”“同意”标为决议，“负责”“之前”标为待办），只是帮你快速定位，漏标和误标都会有，请以录音为准。

## 定稿纪要怎么写

`examples/minutes.md`：

```markdown
# 年底上线协调会
@日期 2026-12-05
## 决议
- 十二月二十五日正式上线
- 预算控制在八万元以内，超出需财务审批
## 待办
- 前端提测 | 小周 | 截止 2026-12-20
- 回归测试报告 | 小王 | 截止 2026-12-10
- 上线公告准备 | 小李 | 截止 2026-12-23
```

- 第一行 `# 会议标题`；`@日期` 写成 2026-12-05 这样的真实日期。
- `## 决议` 下每条决议一行，以 `- ` 开头。
- `## 待办` 下每项一行：`事项 | 负责人 | 截止 日期`。三段都要有，`check` 才不报提醒。

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/meeting_minutes.py selftest
python3 scripts/meeting_minutes.py transcribe -o test/out --dry-run
python3 scripts/meeting_minutes.py draft test/out/transcript.srt -o test/out --title 年底上线协调会
python3 scripts/meeting_minutes.py check examples/minutes.md
python3 scripts/meeting_minutes.py readback examples/minutes.md -o test/recap --dry-run
```

正式转写和回放需要 Miragea 的 API Key（回放还需要账号里你自己的角色，https://miragea.ai）：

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

然后处理自己的录音：

```bash
python3 scripts/meeting_minutes.py transcribe 我的会议录音.m4a -o out
python3 scripts/meeting_minutes.py draft out/transcript.srt -o out --title 周会纪要
python3 scripts/meeting_minutes.py check 我的纪要.md
python3 scripts/meeting_minutes.py readback 我的纪要.md -o recap_out --voice 我的声音
```

录音支持的格式和大小以 `python3 scripts/miragea_audio.py capabilities` 实时返回为准。

## 分步工作流

![会议录音转纪要工作流](assets/workflow.png)

1. **transcribe**：录音转成带时间轴的文字稿；人名、产品名、数字请人工校对。
2. **draft**：分段并标注候选句，先看“候选决议”和“待确认的问题”，再看“候选待办”。
3. **定稿**：对照录音，把决议和待办写进 `minutes.md`；有疑问的数字和日期，回到对应时间点复听。
4. **check**：补齐负责人和截止日期，改掉早于会议日的截止日。
5. **readback**（可选）：把决议和待办念出来，发给没参会的人听，或自己通勤时过一遍。
6. **分发**：由你自己发送纪要，并让与会者确认；涉及他人语音的录音须取得同意。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这段会议录音整理成纪要” | `transcribe` → `draft`，读取草稿后写出 `minutes.md`，再 `check` |
| “只要待办” | 读取 `minutes_draft.md` 的候选待办，核对录音后写成待办表 |
| “有哪些没定下来的” | 看“待确认的问题”一节并回到对应时间点 |
| “把决议念给我听” | `readback minutes.md --voice 角色名` |
| “先别调用接口” | 加 `--dry-run` |

## dry-run 实际输出

```text
$ python3 scripts/meeting_minutes.py selftest
selftest ok

$ python3 scripts/meeting_minutes.py transcribe -o test/out --dry-run
wrote test/out/transcript.srt, transcript.txt (7 句)  [dry-run：示例会议，未调用接口]

$ python3 scripts/meeting_minutes.py draft test/out/transcript.srt -o test/out --title 年底上线协调会
wrote test/out/minutes_draft.md（7 句，2 段；候选决议 1、候选待办 3、涉及日期 5、待确认 1）

$ python3 scripts/meeting_minutes.py check test/out/minutes_draft.md
决议 0 条，待办 1 条
提醒：@日期 没有填成 2026-12-05 这样的真实日期
提醒：“## 决议”下面没有写任何决议
提醒：第 46 行待办还是占位或有未填项：事项 | 负责人 | 截止 ____-_
纪要检查：3 条提醒

$ python3 scripts/meeting_minutes.py check examples/minutes.md
决议 2 条，待办 3 条
纪要检查：无提醒

$ python3 scripts/meeting_minutes.py readback examples/minutes.md -o test/recap --dry-run
8 句 → test/recap/recap.wav（33.8 秒）+ recap.srt + recap.txt  [dry-run：占位音频，未调用接口]

$ cat test/recap/recap.txt
会议纪要：年底上线协调会。
本次共有2条决议。
第1条，十二月二十五日正式上线。
第2条，预算控制在八万元以内，超出需财务审批。
接下来是3项待办。
第1项，前端提测，负责人小周，截止12月20日。
第2项，回归测试报告，负责人小王，截止12月10日。
第3项，上线公告准备，负责人小李，截止12月23日。
```

## 和常见做法的区别

| 对比项 | 手动回听记录 | 只做转写的工具 | 本技能 |
|---|---|---|---|
| 文字稿 | 慢、易漏 | 有 | 有，带时间轴 |
| 找决议和待办 | 靠记忆 | 自己通读 | 标出候选句并带时间点，方便回听 |
| 待办是否完整 | 容易漏负责人和日期 | 无 | `check` 逐项提醒 |
| 通知没参会的人 | 另写 | 无 | `readback` 生成语音回放 |
| 结论由谁定 | 你 | 你 | 仍然是你或 Agent，脚本只标注不下结论 |

## 常见问题（FAQ）

**会议录音怎么快速转成文字稿和纪要？**
先 `transcribe` 得到带时间轴的文字稿，再 `draft` 生成带候选标注的草稿，最后对照录音写定决议和待办，用 `check` 把关。

**能自动区分谁说了什么吗？**
不能。语音识别结果不区分说话人，需要人工在纪要里标注；多人会议请对照录音确认负责人。

**怎么从会议录音里提取待办事项？**
`draft` 会把含“负责”“之前”“需要”等字样的句子列为候选待办，并带时间点；你核对后写成 `事项 | 负责人 | 截止 日期`，再用 `check` 检查。

**脚本会自动写会议纪要吗？**
不会。脚本只转写、标注、检查和回放，纪要内容由你或你的 Agent 对照录音撰写。

**能直接处理腾讯会议、钉钉的在线录制链接吗？**
不能，只处理本地录音文件，不抓取链接，也不接入会议软件。

**识别不准怎么办？**
识别质量取决于录音清晰度；专有名词和数字请人工校对，重要的数字回到时间点复听。

**能用文字稿做周报吗？**
可以把 `transcript.txt` 交给 Agent 按你的周报格式整理，决议、待办仍建议先写进 `minutes.md` 再 `check`。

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

- 只处理本地录音文件：不接入在线会议、不抓取链接、不做说话人区分。
- 标签由关键词规则产生，会漏标和误标；决议和待办以录音和你写定的纪要为准。
- `--dry-run` 使用内置的示例会议，只用于检查流程和输出格式。
- `readback` 只念决议和待办，不念逐段记录；日期按 年月日 转成“几月几日”。
- 录音含他人声音和公司信息，请只在自己的电脑上处理，并取得与会者同意；文件大小和格式以 `capabilities` 为准。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Meeting recording to minutes**: `meeting_minutes.py transcribe` runs the official `recognize` endpoint on a local recording and writes a timed `transcript.srt` plus `transcript.txt`.
- `draft` groups the lines into segments and flags candidate decisions, to-dos, dates, numbers and open questions by keyword rules; you or your Agent write the final `minutes.md`; `check` verifies every to-do has an owner and a valid deadline; `readback` voices the decisions and to-dos with your own account role.
- No speaker separation, no automatic conclusions, local files only. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：会议录音转纪要、录音转文字、会议纪要生成、会议录音整理、待办事项提取、语音转周报、访谈录音转文字、音频转文字、AI配音、meeting minutes from recording、audio to transcript、action items
