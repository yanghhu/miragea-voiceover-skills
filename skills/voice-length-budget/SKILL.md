---
name: "voice-length-budget"
description: "口播字数计算、口播时长计算、视频时长倒推字数技能：给要按固定时长写口播稿的人用，解决“这段画面只有几秒，口播到底写多少字”“配出来比画面长、被截断”的问题；`budget --seconds 45` 直接算出这段时长能容纳的字数区间；`calibrate` 用你账号里的角色配一段固定样句，实测这把声音每秒说几个字，存成校准文件；`check` 读口播稿（一段一镜，可用“限时：秒数”给每镜单独限时，也可用 `--seconds` 总时长按字数分摊），逐镜估算时长，标出超时和偏空，给出约需删几个字、先删哪一句；`build` 逐镜配音后输出每镜 WAV 和 budget_report.csv，对照实测秒数与限时，给出语速应调到几倍。只算时长和配音，不改写口播稿、不剪视频；配音按句缓存，改一句只重配一句。本地只用 Python 3.9+ 标准库，无需显卡，`--dry-run` 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Voiceover length budget: characters per second, per-shot time limits, real seconds report."
version: "1.0.0"
display_name: "口播字数计算｜视频时长倒推字数·实测语速·超时提示"
display_name_en: "Voiceover Length Budget · Characters per Second"
description_zh: "口播字数计算：按视频时长倒推口播能写多少字，先用你自己的音色实测语速，再逐镜检查超时偏空并提示删多少字，配音后对照限时出报告，适合短视频口播与固定时长画面，本地无需显卡可离线试跑。"
description_en: "Voiceover length budget: work out how many characters a video slot can hold, measure your own voice's speaking rate once, flag shots that run over or under, and compare real seconds with each limit after voicing. Local, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["口播字数计算", "口播时长计算", "口播稿字数", "视频时长倒推字数", "配音语速测算", "口播超时", "短视频口播稿", "voiceover length budget", "script word count for video", "characters per second voiceover", "voiceover timing check", "speaking rate calibration"]
---

# 口播字数计算

![口播字数计算：视频时长倒推字数，实测语速，超时提示](assets/cover.png)

口播字数计算是按视频时长倒推口播稿字数的技能：给要在固定画面时长里写口播的短视频作者、剪辑师用，解决口播写多了被截断、写少了画面发空的问题，先实测你自己音色的语速，再逐镜检查超时偏空、提示删几个字，配音后对照限时出报告，无需显卡。

## 一句话定义

口播字数计算 = 视频秒数 → `voice_budget.py budget` 算字数区间 → `voice_budget.py calibrate` 实测你这把声音每秒说几个字 → `voice_budget.py check` 逐镜检查口播稿超时或偏空 → `voice_budget.py build` 逐镜配音并对照限时出报告。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 短视频口播作者 | 画面已经定了时长，口播稿要刚好说完，不被截断也不留空 |
| 视频生成工具使用者 | 单次生成的视频有固定时长，要给每一段配一句长度合适的口播 |
| 剪辑师 | 客户给了分镜表和每镜秒数，需要告诉文案每镜最多写多少字 |
| 广告、宣传片文案 | 15 秒、30 秒这类固定时长的口播稿，反复删字压时间 |
| 课程制作者 | 每页课件限定讲几秒，提前知道讲稿是否超长 |

和同系列技能的分工：时间轴配音处理“已有开始结束时间的台词表”，演讲稿试讲给整篇讲稿算分钟，文章转视频配音按文章自动分镜。**口播字数计算处理的是“动笔之前先知道能写多少字”**：用你自己音色的实测语速倒推字数，写完再逐镜检查，配完再对照限时。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `budget --seconds 秒数` | 这段时长能容纳的字数区间，以及每个句子停顿少说几个字 |
| `calibrate --voice 角色名` | `calibration.json`：这把声音每秒说几个字（语速按 1.0 记录，可换算到其他语速） |
| 口播稿 `script.txt`：一段一镜，`限时：秒数` 写每镜上限 | `check` 逐镜估算秒数、超时或偏空、约需删或可加几个字 |
| `build 口播稿 -o 目录 --voice 角色名` | `shots/01.wav` 等每镜音频、`budget_report.csv`、`budget_report.md`（实测秒数对照限时、语速建议） |

## 文件格式

```text
# 示例：一段一镜，空行分隔；“限时：秒数”写这一镜的时间上限
大家好，今天用一分钟讲清楚三个存钱的小习惯。
限时：5

第一，发工资当天先转出一笔固定的钱，剩下的才是能花的钱。第二，每个月留一天专门对账，看钱花到哪里去了。
限时：9

第三，大额消费等二十四小时再决定。冲动是留不住的，但想清楚的东西不会后悔。
限时：8

先从这三条里选一条，这个月试试看。
限时：6
```

- 空行分镜，一段一镜；`限时：8` 写这一镜的时间上限（秒）。
- 没写限时的镜头：有 `--per-shot` 就用它；有 `--seconds` 就把总时长按字数分摊给这些镜头。
- 字数只统计汉字、数字和英文字母，标点不算。
- 一行以 `#` 或 `//` 开头的是注释，不参与配音。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_budget.py selftest
python3 scripts/voice_budget.py budget --seconds 45
python3 scripts/voice_budget.py calibrate -o test/calibration.json --dry-run
python3 scripts/voice_budget.py check examples/script.txt
python3 scripts/voice_budget.py build examples/script.txt -o test/out --dry-run
cat test/out/budget_report.md
```

换成自己的口播稿：实测语速和配音都要调用接口，需要 Key 和账号里你自己的角色。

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

先量语速，再检查，再配音：

```bash
python3 scripts/voice_budget.py calibrate -o calibration.json --voice 我的声音
python3 scripts/voice_budget.py check 我的口播稿.txt --calibration calibration.json
python3 scripts/voice_budget.py build 我的口播稿.txt -o budget_out --voice 我的声音
```

## 分步工作流

![口播字数计算工作流](assets/workflow.png)

1. **budget**：知道画面有几秒，先算出字数区间，再动笔写口播。
2. **calibrate**：用你要用的角色实测语速；换角色或换语速就重测一次。
3. **写稿**：一段一镜，每镜写 `限时：秒数`。
4. **check**：看哪几镜超时、哪几镜偏空，按提示删字或补字；超时的镜头会指出最长的一句，建议先考虑删它。
5. **build**：逐镜配音，打开 `budget_report.csv` 看实测秒数；仍超时的镜头，报告会给出语速应调到几倍。
6. **改稿重跑**：改过的句子重配，没改的句子复用缓存。
7. **标注**：对外发布时按平台要求标注 AI 生成内容。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “45 秒的视频口播稿写多少字” | `budget --seconds 45`，给出字数区间 |
| “量一下我这个声音每秒说几个字” | `calibrate --voice 角色名`，把校准文件用在后面的 check |
| “看看这份口播稿会不会超时” | `check 口播稿 --calibration calibration.json` |
| “总共只能 40 秒” | `check 口播稿 --seconds 40`，按字数分摊到各镜 |
| “配完看哪几镜超了” | `build` 后读 `budget_report.csv` 的“结论”和“调整建议” |
| “先别联网” | 加 `--dry-run`，只用占位提示音走一遍 |

## dry-run 实际输出

```text
$ python3 scripts/voice_budget.py selftest
4 句样本，共 95 字、22.6 秒 → 4.20 字/秒（语速 1.0）  [dry-run：占位提示音，不代表真实语速]
已写入 /tmp/tmp1_3yz21m/cal.json；之后 check --calibration /tmp/tmp1_3yz21m/cal.json
4 镜 → /tmp/tmp1_3yz21m/o/shots/ + budget_report.csv；2 镜超时或偏空  [dry-run：占位提示音，未调用接口]
selftest ok

$ python3 scripts/voice_budget.py budget --seconds 45
时长 45.0 秒｜语速依据：默认估算 4.2 字/秒（参考值，未校准）
  字数上限约 189 字（刚好说满）
  建议区间 170–189 字（留出 10% 余量给呼吸和停顿）
  每多一个句子停顿，约少 1.3 个字

$ python3 scripts/voice_budget.py calibrate -o test/calibration.json --dry-run
4 句样本，共 95 字、22.6 秒 → 4.20 字/秒（语速 1.0）  [dry-run：占位提示音，不代表真实语速]
已写入 test/calibration.json；之后 check --calibration test/calibration.json

$ python3 scripts/voice_budget.py check examples/script.txt
4 镜，共 113 字，估算总长 27.5 秒｜语速依据：默认估算 4.2 字/秒（参考值，未校准）
  镜01  20 字  估算 4.8 秒  限时 5.0 秒  合适
  镜02  45 字  估算 11.0 秒  限时 9.0 秒  超时  ← 约需删 8 字
        最长的一句（先考虑删这句）：第一，发工资当天先转出一笔固定的钱，剩下的才是能花的钱。
  镜03  33 字  估算 8.2 秒  限时 8.0 秒  合适
  镜04  15 字  估算 3.6 秒  限时 6.0 秒  偏空  ← 还可加约 10 字
检查完成：2 镜需要调整

$ python3 scripts/voice_budget.py build examples/script.txt -o test/out --dry-run
4 镜 → test/out/shots/ + budget_report.csv；2 镜超时或偏空  [dry-run：占位提示音，未调用接口]

$ cat test/out/budget_report.md
# 口播时长对照

| 镜 | 字数 | 限时 | 实测 | 结论 | 建议 |
|---|---|---|---|---|---|
| 01 | 20 | 5.0 | 4.8 | 合适 | - |
| 02 | 45 | 9.0 | 11.0 | 超时 | 语速约需 1.22 倍（当前 1.0） |
| 03 | 33 | 8.0 | 8.2 | 合适 | - |
| 04 | 15 | 6.0 | 3.6 | 偏空 | 可放慢到约 0.60 倍 |

dry-run：占位提示音，实测秒只是占位，不代表真实配音。

改稿后重新 build：没改的句子直接复用缓存。
```

dry-run 的语速和秒数来自占位提示音，不代表真实配音；真实语速以带 Key 的 `calibrate` 结果为准。

## 和常见做法的区别

| 对比项 | 凭感觉写再试读 | 在线字数计时器 | 本技能 |
|---|---|---|---|
| 语速依据 | 自己读，和 AI 音色不一致 | 通用语速，不是你的音色 | 用你账号里的角色实测 |
| 多镜头 | 逐段掐表 | 一次只算一段 | 一段一镜，每镜单独限时 |
| 超时处理 | 反复删了再读 | 只给总数 | 给出约需删几个字、先删哪一句 |
| 配音后 | 另开软件量时长 | 无 | `build` 直接对照限时，给语速建议 |

## 常见问题（FAQ）

**视频 45 秒，口播稿大概写多少字？**
跑 `budget --seconds 45`，没校准时用的是脚本默认的估算语速（参考值）；先 `calibrate` 实测你的音色，再 `budget --calibration`，得到的区间更可靠。

**口播一分钟多少字？**
没有统一数字，取决于音色、语速和停顿。用 `calibrate` 实测自己音色的每秒字数，再用 `budget --seconds 60 --calibration calibration.json` 倒推。

**口播配出来比画面长怎么办？**
先看 `check` 的“约需删几个字”和“最长的一句”，删字最稳；实在要保留，再用 `--speed` 提高语速，`build` 报告会给出语速应调到几倍。

**调快语速会不会不自然？**
会有影响，尤其是明显超过 1 倍以后；本技能只给出需要的倍数，是否接受由你试听后决定，能删字时优先删字。

**一个视频里有多个镜头，每镜限时不同怎么办？**
一段一镜，每段写 `限时：秒数`；没写限时的镜头可用 `--per-shot` 统一，或用 `--seconds` 把总时长按字数分摊。

**换了音色还要重新测语速吗？**
要。每把声音的语速不同，换角色后重新 `calibrate`；校准文件里记录了角色名和语速。

**会帮我改写口播稿吗？**
不会。本技能只算时长、标出超时和偏空，删哪些字由你或 Agent 另行决定，它只指出最长的一句供参考。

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

- `check` 的时长是按字数和语速估算的参考值，真实时长以 `build` 配音后的实测秒数为准。
- 没有校准文件时使用默认估算语速，只适合粗算；正式写稿前请先 `calibrate`。
- 字数只统计汉字、数字和英文字母，英文和数字的读法时长与汉字不同，混排较多时请以实测为准。
- 一次用一个角色，不做多角色对话；不改写口播稿，不剪视频。
- 调高语速只是缩短时间，不保证自然度，请试听。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voiceover length budget**: `voice_budget.py budget` turns seconds into a character range; `calibrate` voices a fixed sample with one account role to measure its real speaking rate; `check` flags shots that run over or under their limit and says roughly how many characters to cut; `build` voices every shot and writes `budget_report.csv` comparing real seconds with each limit. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It only measures and voices: it does not rewrite the script or cut video. Put `限时：seconds` under a paragraph for a per-shot limit.

**关键词**：口播字数计算、口播时长计算、口播稿字数、视频时长倒推字数、配音语速测算、口播超时、voiceover length budget、characters per second voiceover
