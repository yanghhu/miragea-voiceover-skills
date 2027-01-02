---
name: "subtitle-edit-diff"
description: "字幕改稿对比、字幕改前改后怎么对比、AI润色字幕有没有改坏的文字技能：给校对语音识别字幕、AI润色字幕、多人接力改字幕的人用，解决“改完了，却说不清到底改了哪里、有没有误改数字和否定句”的问题；`compare` 读入原始 SRT 和改稿 SRT，逐条列出改字、改时间、合并、缺失、新增，写出 `changes.csv`、`risks.csv`（数字、否定词、英文名称被改的条目）和 `report.md`；`lock` 检查这一轮是否只改了文字、条数和时间都没动；`verify` 核对输出与重新计算一致、两份字幕没被改。风险只是提示，改得对不对要回听原音确认；时间容差是可调的工作参考值；本地只用 Python 3.9+ 标准库，无需显卡，不联网。Subtitle edit diff."
version: "1.0.0"
display_name: "字幕改稿对比｜改了哪里一目了然"
display_name_en: "Subtitle Edit Diff"
description_zh: "字幕改稿对比：把识别出的原始字幕和改过的字幕逐条对比，列出改了哪些字、时间动没动、哪几条被合并或漏掉，数字、否定词、英文名称被改的条目单独标风险，不联网，适合校对交付前留痕。"
description_en: "Subtitle edit diff for SRT: compare the raw recognised subtitles with the edited version cue by cue and list text edits, moved timing, merged, missing and added cues, and flag risky edits where a number, a negation word or an English name changed. A lock check confirms an edit round touched text only. Read-only on both inputs. Runs offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕改稿对比", "字幕改前改后对比", "字幕修改记录", "AI润色字幕有没有改坏", "两份字幕对比差异", "SRT字幕对比", "字幕校对留痕", "字幕时间轴有没有被改", "subtitle diff", "compare two srt files", "srt edit history"]
---

# 字幕改稿对比

![字幕改稿对比：改了哪里一目了然](assets/cover.png)

字幕改稿对比是给校对语音识别字幕、AI 润色字幕和多人接力改字幕的人用的文字技能：解决改完字幕却说不清到底改了哪里、有没有误改数字和否定句的问题，读入一份原始 SRT 和一份改稿 SRT，逐条列出改了哪些字、时间有没有动、哪几条被合并或漏掉，把数字、否定词和英文名称被改动的条目单独标成风险，两份字幕都不改，风险只是提示，改得对不对要回听原音确认。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。对比字幕本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

字幕改稿对比 = 原始 SRT + 改稿 SRT + `subtitle_diff.py compare` → `changes.csv`（每处变化的前后文字、时间偏移）、`risks.csv`（数字、否定词、英文名称被改的条目）和 `report.md`；`lock` 再确认这一轮有没有动过时间。

## AI润色字幕有没有改坏：它解决什么问题

语音识别出字幕后，要经过人工校对或 AI 润色才能交付。改稿的麻烦是：改完看着更通顺，却很难说清到底改了哪里。常见翻车有几种：AI 润色时顺手把“不需要”改成“需要”；“0.5千克”被改成“5千克”；英文产品名被换了写法；两条字幕被合并、结束时间被悄悄改动，播放时口型对不上；多人接力改稿，最后没人知道谁动过什么。把原始版和改稿版逐条对比，列出全部变化，再把数字、否定词和英文名称的改动挑出来，你就只需要回听这几处，而不是把整份字幕重读一遍。

## 字幕时间轴有没有被改：lock 怎么用

有些交付要求“只改字、不动时间”。`lock` 只回答这一件事：两份字幕条数是否相同、每一条的开始和结束时间是否一致（默认容差 0.05 秒，可用 `--tol` 调整）。通过时退出码为 0，不通过时列出被改动时间的条号，退出码为 1，可以直接放进你的交付检查步骤里。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 校对语音识别字幕的人 | 识别初稿和校对稿对比，留一份改动记录 |
| 用大模型润色字幕的人 | 确认模型没有改数字、没有把否定句改成肯定句、没有动时间轴 |
| 多人接力改字幕的团队 | 每一轮改稿都和上一轮对比，说清这一轮改了什么 |
| 做字幕交付的人 | 给客户一份“改了哪些、哪些已回听确认”的清单 |

和同类技能的分工：subtitle-negation-check 专门核对否定句；subtitle-number-check 对照参考稿核对数字；subtitle-typo-check 按对照表改错别字；subtitle-acceptance-sheet 交付前做整体体检。**字幕改稿对比只回答一个问题：这一版和上一版相比，到底变了什么。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 原始字幕和改稿字幕，都是 UTF-8 的 SRT 或 WebVTT | `changes.csv`：变化类型、原条号、改稿条号、时间、改前文字、改后文字、开始和结束时间偏移 |
| 命令：`compare`、`lock`、`verify`、`demo`、`transcribe` | `risks.csv`：数字、否定词、英文名称被改动或整条缺失的条目和说明 |
| `--tol`（时间容差，默认 0.05 秒） | `report.md`：变化统计和风险清单 |

已知限制：按时间重叠把两份字幕的条目配对；整份字幕被整体平移超过条目长度时无法配对，请先用 drift-check 处理；标点和空白的改动算“改字”，但不算风险；否定词按字面统计，不理解语义。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_diff.py selftest
python3 scripts/subtitle_diff.py demo -o df_demo
python3 scripts/subtitle_diff.py compare df_demo/raw.srt df_demo/edited.srt -o df_out
cat df_out/risks.csv
python3 scripts/subtitle_diff.py verify df_demo/raw.srt df_demo/edited.srt -o df_out
```

示例字幕是虚构的。正式使用换成你自己的两份文件：

```bash
python3 scripts/subtitle_diff.py compare 原始.srt 改稿.srt -o df_out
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

原始字幕如果是用官方客户端从音频识别出来的，识别完成后再做对比：

```bash
python3 scripts/miragea_audio.py recognize --file 我的录音.wav --subtitle-format srt --wait --output 识别结果.srt
python3 scripts/subtitle_diff.py compare 识别结果.srt 改稿.srt -o df_out
```

## 分步工作流

![字幕改稿对比工作流](assets/workflow.png)

1. **留底**：识别完成先把原始字幕另存一份，不要在上面直接改。
2. **改稿**：人工或 AI 在副本上校对、润色。
3. **compare 对比**：看变化有几处、分哪几类。
4. **看风险**：打开 `risks.csv`，数字、否定词、英文名称的改动逐条回听原音，确认改对了。
5. **lock 锁时间**：如果交付要求不动时间，运行 `lock`，不通过就按条号回查。
6. **verify 留档**：核对后把原始字幕、改稿、`changes.csv` 和 `report.md` 一起留档或交付。

## 场景示例

**场景一：校对一份课程字幕。** 示例是 8 条虚构字幕，改稿 7 条，`compare` 找到 8 处变化：5 条只改了文字和标点；第 6、7 条被合并成一条；第 8 条开始时间后移 0.5 秒。风险清单有 4 项：“5千克”改成“0.5千克”、“需要提前预约”改成“不需要提前预约”、“data partner”改成“DataPartner”、“50元”改成“30元”，这几处要回听原音，确认是改对而不是改错。

**场景二：检查 AI 润色有没有动时间。** 只让模型改文字的一轮改稿，交付前运行 `lock`：条数相同且每条时间一致才算通过，不通过会列出被改动时间的条号。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这两份字幕改了哪些地方” | 运行 `compare`，汇报各类变化数量 |
| “有没有改坏数字和否定句” | 读 `risks.csv`，逐条列出前后文字 |
| “这一轮有没有动时间轴” | 运行 `lock`，汇报是否通过 |
| “确认没改我的字幕文件” | 运行 `verify`，汇报是否通过 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_diff.py selftest
已写出示例：/tmp/tmpehyr1o_u/raw.srt（8 条）和 /tmp/tmpehyr1o_u/edited.srt（7 条），内容虚构
原始 8 条，改稿 7 条；有变化 8 处，风险改动 4 处
  合并：2
  改字：5
  改字改时间：1
  风险 数字（原第 3 条 0:00:07）：这门课每人5千克陶泥 → 这门课每人0.5千克陶泥。
  风险 否定词（原第 4 条 0:00:11）：体验课需要提前预约 → 体验课不需要提前预约。
  风险 英文名称（原第 5 条 0:00:15）：我们用 data partner 管理资产 → 我们用 DataPartner 管理资产。
  风险 数字（原第 8 条 0:00:25）：报名费用是50元 → 报名费用是30元。
明细见 /tmp/tmpehyr1o_u/o/changes.csv、risks.csv、report.md
核对通过：变化 8 处，风险 4 处，两份字幕都未被修改（指纹 f402609728e75910 / cd817cfbd4fa0172）
未通过：条数不同（原始 8 条，改稿 7 条）
selftest ok

$ python3 scripts/subtitle_diff.py demo -o df_demo
已写出示例：df_demo/raw.srt（8 条）和 df_demo/edited.srt（7 条），内容虚构

$ python3 scripts/subtitle_diff.py compare df_demo/raw.srt df_demo/edited.srt -o df_out
原始 8 条，改稿 7 条；有变化 8 处，风险改动 4 处
  合并：2
  改字：5
  改字改时间：1
  风险 数字（原第 3 条 0:00:07）：这门课每人5千克陶泥 → 这门课每人0.5千克陶泥。
  风险 否定词（原第 4 条 0:00:11）：体验课需要提前预约 → 体验课不需要提前预约。
  风险 英文名称（原第 5 条 0:00:15）：我们用 data partner 管理资产 → 我们用 DataPartner 管理资产。
  风险 数字（原第 8 条 0:00:25）：报名费用是50元 → 报名费用是30元。
明细见 df_out/changes.csv、risks.csv、report.md

$ cat df_out/changes.csv
kind,raw_cue,edited_cue,time,raw_text,edited_text,start_shift,end_shift
改字,1,1,0:00:00,大家好欢迎来到本期课程,大家好，欢迎来到本期课程。,0.00,0.00
改字,2,2,0:00:03,今天讲数据分析的入门方法,今天讲数据分析的入门方法。,0.00,0.00
改字,3,3,0:00:07,这门课每人5千克陶泥,这门课每人0.5千克陶泥。,0.00,0.00
改字,4,4,0:00:11,体验课需要提前预约,体验课不需要提前预约。,0.00,0.00
改字,5,5,0:00:15,我们用 data partner 管理资产,我们用 DataPartner 管理资产。,0.00,0.00
合并,6,6,0:00:19,先看第一步,先看第一步，再看第二步。,0.00,3.00
合并,7,6,0:00:22,再看第二步,先看第一步，再看第二步。,'-3.00,0.00
改字改时间,8,7,0:00:25,报名费用是50元,报名费用是30元。,0.50,0.00

$ cat df_out/risks.csv
risk,raw_cue,edited_cue,time,raw_text,edited_text,detail
数字,3,3,0:00:07,这门课每人5千克陶泥,这门课每人0.5千克陶泥。,改前 5 → 改后 0.5
否定词,4,4,0:00:11,体验课需要提前预约,体验课不需要提前预约。,否定词个数 0 → 1
英文名称,5,5,0:00:15,我们用 data partner 管理资产,我们用 DataPartner 管理资产。,改前 data、partner → 改后 datapartner
数字,8,7,0:00:25,报名费用是50元,报名费用是30元。,改前 50 → 改后 30

$ cat df_out/report.md
# 字幕改稿对比报告

原始 8 条（指纹 f402609728e75910），改稿 7 条（指纹 cd817cfbd4fa0172）；有变化 8 处，需要复核的风险改动 4 处。
时间容差 0.05 秒（工作参考值，可用 --tol 调整）。

变化统计：合并 2、改字 5、改字改时间 1

- 风险 数字（原第 3 条，0:00:07）：这门课每人5千克陶泥 → 这门课每人0.5千克陶泥。（改前 5 → 改后 0.5）
- 风险 否定词（原第 4 条，0:00:11）：体验课需要提前预约 → 体验课不需要提前预约。（否定词个数 0 → 1）
- 风险 英文名称（原第 5 条，0:00:15）：我们用 data partner 管理资产 → 我们用 DataPartner 管理资产。（改前 data、partner → 改后 datapartner）
- 风险 数字（原第 8 条，0:00:25）：报名费用是50元 → 报名费用是30元。（改前 50 → 改后 30）

风险只是提示：数字、否定词、英文名称被改动时，请回听原音确认改对了，脚本不判断对错，也不改任何字幕。

$ python3 scripts/subtitle_diff.py lock df_demo/raw.srt df_demo/raw.srt
通过：8 条，条数和时间都没变，只改了文字

$ python3 scripts/subtitle_diff.py verify df_demo/raw.srt df_demo/edited.srt -o df_out
核对通过：变化 8 处，风险 4 处，两份字幕都未被修改（指纹 f402609728e75910 / cd817cfbd4fa0172）

$ python3 scripts/subtitle_diff.py transcribe 我的录音.wav -o df_in --dry-run
wrote df_in/recognized.srt（8 条，示例字幕）  [dry-run：未调用接口]
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 肉眼逐条重读 | 编辑器自带文本比较 | 本技能 |
|---|---|---|---|
| 是否按字幕条目配对 | 靠人 | 按行比，合并或拆分后整段错位 | 按时间重叠配对，认得出合并和缺失 |
| 能否单独挑出数字和否定词 | 靠人 | 不能 | 自动标成风险 |
| 能否检查时间有没有动 | 很难 | 不能 | `lock` 直接给结论 |
| 是否要上传字幕 | 不涉及 | 看工具 | 不联网，本地处理 |
| 是否改原字幕 | 不涉及 | 可能 | 只读，另写文件 |

## 常见问题（FAQ）

**两份字幕怎么对比出差异？**
运行 `subtitle_diff.py compare 原始.srt 改稿.srt -o df_out`，打开 `changes.csv` 看每一处变化的前后文字。

**AI 润色字幕有没有改坏，怎么查？**
看 `risks.csv`：数字、否定词、英文名称被改动的条目都在里面，逐条回听原音确认。

**怎么确认改稿没有动时间轴？**
运行 `subtitle_diff.py lock 原始.srt 改稿.srt`，通过表示条数和每条的开始结束时间都在容差内没变。

**两条字幕被合并了能认出来吗？**
能。原始的两条都落在改稿的同一条里，会标成“合并”；原始条在改稿里找不到时间重叠的条，标成“缺失”。

**只改了标点算改动吗？**
算“改字”，但不会标成风险。风险只针对数字、否定词和英文名称。

**它能判断改得对不对吗？**
不能。脚本只列出变化，对错要回听原音或对照参考稿确认。

**要 Key 吗？**
对比字幕不需要 Key、不联网；只有用官方客户端把音频识别成字幕时才需要。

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

- 按时间重叠配对，不理解语义；否定词按字面统计。
- 整体平移过大的两份字幕无法配对，请先处理漂移。
- 时间容差是工作参考值，请按你的交付要求调整。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）。
- 示例字幕是虚构的。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-negation-check：核对字幕里的否定句
- subtitle-number-check：对照参考稿核对数字和单位
- subtitle-typo-check：按对照表改常见错别字
- subtitle-drift-check：检查字幕时间轴漂移
- subtitle-acceptance-sheet：交付前给字幕做体检

**关键词**：字幕改稿对比、字幕改前改后对比、AI润色字幕有没有改坏、字幕修改记录、subtitle diff
