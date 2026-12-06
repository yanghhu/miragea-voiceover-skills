---
name: "voice-casting-audition"
description: "选角试音、AI配音选音色、多角色配音怎么分配音色技能：给做有声剧、短剧配音、小说推文、动画和课程旁白的人用，解决“同一个角色有好几个候选音色，不知道选哪个”的问题；`check` 统计角色数乘候选音色数共多少条试听；`audition` 调用 Miragea 开放 API，让每个候选音色都念同一句试音台词，每个角色输出一条对比音频（用提示音数量区分候选一、二、三）、逐条试听文件和试听表 audition_sheet.csv；你在表里打分、在选中列填 1 后，`lock` 一键定稿，输出 cast.txt 和可直接粘贴到台词分轨导出技能的 --cast 参数。候选音色只能是账号里已有的角色；不做语音识别，不推荐音色，不自动打分。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Audition several voices on the same line, compare, and lock the cast."
version: "1.0.0"
display_name: "选角试音｜多音色同台词试听·角色音色定稿"
display_name_en: "Voice Casting Audition · Compare Voices · Lock Cast"
description_zh: "选角试音：把角色表里每个角色的试音台词，用账号里的多个候选角色逐个配音，生成每个角色的对比音频和试听表，打分选中后一键定稿角色音色，适合有声剧和多角色配音选声，本地无需显卡。"
description_en: "Voice casting audition: voice one test line per character with several candidate roles from your account, get a compare WAV per character and a score sheet, pick the winners and lock the cast. No GPU, offline dry run."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["选角试音", "AI配音选音色", "多角色配音怎么分配音色", "同一句台词对比音色", "配音音色试听", "角色音色定稿", "有声剧选角", "旁白音色怎么选", "voice casting audition", "compare TTS voices", "character voice selection", "audiobook voice casting", "multi-voice audition"]
---

# 选角试音

![选角试音：同一句台词，多个音色逐个试听，打分选中后定稿](assets/cover.png)

选角试音是给多角色配音挑音色的技能：给做有声剧、短剧配音、小说推文和课程旁白的人用，解决每个角色有好几个候选音色却不知道选哪个的问题，让每个候选音色念同一句试音台词，生成对比音频和试听表，打分选中后一键定稿，本地无需显卡。

## 一句话定义

选角试音 = 一份角色表（每个角色一句试音台词）加几个候选音色 → `casting_audition.py audition` 让每个候选音色都念同一句台词 → 每个角色得到一条对比音频和一张试听表 → 你打分、选中 → `casting_audition.py lock` 定稿，输出 `cast.txt` 和 `--cast` 参数。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做有声剧、短剧配音的人 | 主角、配角、旁白各有几个候选音色，先对比再开工 |
| 做小说推文、有声书的人 | 给男主、女主、反派挑区分度够大的音色，避免听起来像同一个人 |
| 做课程和微课旁白的人 | 同一段讲稿用几个音色试听，选最耐听的一个 |
| 团队里需要统一音色的人 | 把试听表发给同事打分，用表里的结果定稿 |
| 做多角色台词分轨的人 | 定稿后的 `--cast` 参数直接用于台词分轨导出 |

本技能只做“试听对比和定稿”：候选音色必须是你账号里已有的角色，不推荐音色，不自动打分，不做语音识别。**它负责让选音色这件事有对比、有记录。** 和同系列技能的区别：情绪标签配音比的是同一个音色的不同语气，台词分轨导出负责按角色出分轨，选角试音比的是同一句台词在不同音色上的效果，是它们之前的一步。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `check roles.txt --voices 声音A,声音B,声音C` | 屏幕显示角色数、候选数、试听条数和估算总长 |
| `audition roles.txt --voices 声音A,声音B,声音C -o out` | `out/clips/` 逐条试听 WAV、`out/compare/` 每个角色一条对比音频、`out/audition_sheet.csv` 试听表、`out/audition.md` |
| 在表里填“打分1-5”“选中” | 记录你的选择，选中列填 1 |
| `lock out/audition_sheet.csv -o out/cast.txt` | `cast.txt`（角色=音色）和可粘贴的 `--cast` 参数；有角色没选时列出问题、退出码 1 |

## 角色表怎么写

`examples/roles.txt`：

```text
# 角色：试音台词（每个角色一句完整的话，最好是剧里最有代表性的一句）
旁白：夜里十一点，办公室只剩一盏灯。
小满：这个版本明天就要上线，你怎么才告诉我？
老周：我也是刚发现，接口返回的数据对不上。
```

- 每个角色一行：`角色：试音台词`，全角或半角冒号都行，角色名不超过 20 个字，同一个角色只写一行。
- 试音台词选这个角色最有代表性的一句，至少一整句话，太短听不出差别。
- 以 `#` 或 `//` 开头的行是注释。
- 候选音色用 `--voices` 给出，用逗号隔开，最多 6 个；写成 `标签=ACTOR_ID` 表示按角色 ID 取，其余按名称精确匹配。

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/casting_audition.py selftest
python3 scripts/casting_audition.py check examples/roles.txt --voices 声音A,声音B,声音C
python3 scripts/casting_audition.py audition examples/roles.txt --voices 声音A,声音B,声音C -o test/out --dry-run
python3 scripts/casting_audition.py lock examples/audition_sheet_example.csv -o test/cast.txt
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
python3 scripts/casting_audition.py audition examples/roles.txt --voices 我的声音,角色二,角色三 -o out
python3 scripts/casting_audition.py lock out/audition_sheet.csv -o out/cast.txt --best
```

`--model` 可选 expressive 或 standard，`--speed` 取 0.25 到 4，`--gap` 是候选之间的停顿秒数（默认 0.8）。

## 分步工作流

![选角试音工作流](assets/workflow.png)

1. **列角色，写试音台词**：每个角色一行，台词要有这个角色的语气。
2. **挑候选音色**：用 `actors` 看账号里有哪些角色，每个角色的候选放 2 到 6 个。
3. **check**：看试听条数，条数多就分批试。
4. **audition --dry-run**：先离线确认文件结构，再正式运行。
5. **听对比音频**：`compare/` 里每个角色一条，每个候选前有提示音，一声是候选 1，两声是候选 2，以此类推。
6. **填试听表**：在 `audition_sheet.csv` 里给每条打分，选中的那条在“选中”列填 1，备注写原因。
7. **lock**：读回试听表，写出 `cast.txt` 和 `--cast` 参数；之后的多角色配音直接使用。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我给这几个角色试一下音色” | 整理角色表，`check` 后用你给的候选音色 `audition` |
| “哪个音色更适合旁白” | 给出对比音频和试听表，由你听完选择，Agent 不替你打分 |
| “就选第二个” | 在试听表“选中”列填 1，再 `lock` |
| “按我打的分定稿” | `lock --best` 取每个角色的最高分 |
| “先别调用接口” | 加 `--dry-run` |

## dry-run 实际输出

```text
$ python3 scripts/casting_audition.py selftest
selftest ok

$ python3 scripts/casting_audition.py check examples/roles.txt --voices 声音A,声音B,声音C
3 个角色 × 3 个候选音色 = 9 条试听，按阅读速度估算共约 33 秒音频
  旁白：15 字
  小满：19 字
  老周：18 字

$ python3 scripts/casting_audition.py audition examples/roles.txt --voices 声音A,声音B,声音C -o test/out --dry-run
3 个角色 × 3 个候选 = 9 条试听 → test/out/（clips/，compare/，audition_sheet.csv，audition.md）  [dry-run：占位音频，未调用接口]
  R01 旁白：compare/R01_旁白.wav
  R02 小满：compare/R02_小满.wav
  R03 老周：compare/R03_老周.wav

$ python3 scripts/casting_audition.py lock examples/audition_sheet_example.csv -o test/cast.txt
已定稿 3 个角色 → test/cast.txt
  旁白=声音B
  小满=声音A
  老周=声音C
可粘贴到 dialogue_stems.py build 后面：--cast 旁白=声音B --cast 小满=声音A --cast 老周=声音C
（候选写成 标签=ACTOR_ID 的，请把对应参数改成 --cast-id 角色=ACTOR_ID）
```

## 和常见做法的区别

| 对比项 | 一个个手动换音色重生成 | 只听官方示例音频 | 本技能 |
|---|---|---|---|
| 试听文本 | 每次可能不一样 | 示例文本和你的剧本无关 | 每个候选念同一句你的台词 |
| 对比方式 | 零散文件 | 逐个点开 | 每个角色一条对比音频，提示音标出候选序号 |
| 记录 | 靠记忆 | 靠记忆 | 试听表里打分、选中、备注 |
| 定稿后使用 | 手抄音色名 | 手抄音色名 | `lock` 直接输出 `--cast` 参数 |

## 常见问题（FAQ）

**多角色配音怎么分配音色？**
先给每个角色挑 2 到 6 个候选音色，用同一句有代表性的台词试听，再按区分度选：主要角色之间尽量音色差别大，旁白选最耐听的一个。本技能负责试听对比和定稿记录。

**AI配音怎么选音色？**
把你要配的真实台词放进角色表，让候选音色逐个念同一句，听对比音频，在试听表里打分和写备注，不要只凭名字或示例音频判断。

**同一句台词怎么对比不同音色？**
运行 `audition`，每个角色会得到一条对比音频，候选音色依次念同一句话，每个候选前面的提示音数量就是候选序号。

**旁白音色怎么选？**
旁白通常听得最久，建议用一整段而不只是一句话试听；把旁白的试音台词写长一点，听是否耐听、断句是否自然，再决定。

**选好音色之后怎么批量配音？**
运行 `lock` 得到 `--cast 角色=音色` 参数，直接粘贴到台词分轨导出技能的 `build` 命令后面，就能按角色批量配音。

**试听要调用接口吗？**
正式试听每个角色和候选音色的组合会请求一次接口，具体计费按你的账号规则；先用 `check` 看条数，用 `--dry-run` 先离线确认流程。

**候选音色从哪里来？**
只能是账号里已有的角色，用 `python3 scripts/miragea_audio.py actors` 查看；还没有自己的角色时，用本人或已获授权的录音先创建一个。

**能不能让它自动推荐最好的音色？**
不能。好不好听是主观判断，本技能只提供对比和记录；`--best` 只是按你自己打的分取最高分。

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

- 候选音色必须是账号里已有的角色，每次最多 6 个候选；不推荐音色，不自动打分，不做语音识别。
- 对比音频里的提示音只是用来区分候选序号，不是人声。
- `--dry-run` 只生成安静的占位音，用来检查文件结构，不能用来比较音色。
- 试听表是普通 CSV，用表格软件编辑后请保存为 CSV（UTF-8）再运行 `lock`。
- 输出音频为单声道 16 位 WAV，采样率 24000 Hz。
- 试音台词里不要放密码、客户隐私等敏感内容。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voice casting audition**: `casting_audition.py audition` voices one test line per character with every candidate role from your account, writes one compare WAV per character (beep count marks the candidate), the clips and a score sheet `audition_sheet.csv`.
- Fill the score and pick columns, then `lock` writes `cast.txt` and ready-to-paste `--cast` arguments for the dialogue stems skill; `--best` takes the highest score.
- Candidates must be roles that already exist in your account, up to 6 per run. No voice recommendation, no automatic scoring, no speech recognition. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：选角试音、AI配音选音色、多角色配音怎么分配音色、同一句台词对比音色、配音音色试听、角色音色定稿、有声剧选角、voice casting audition
