---
name: "subtitle-key-lines"
description: "重点字幕挑选、视频只加重点字幕怎么做、哪些字幕必须保留的文字技能：给做探店、教程、带货和口播短视频的人用，解决“整段字幕太满遮画面，只留重点又怕漏掉数字和提醒”的取舍；`scan` 给每条字幕按数字、否定提醒、英文名称、操作步骤打分；`pick` 每分钟最多挑 N 条，写出只留重点的 `key.srt`、`picks.csv` 和 `skipped.csv`，时间轴保持原样；`verify` 核对输出与重新计算一致、原字幕没被改。只按规则挑选、不改原字幕，听障观众仍需要完整字幕，最终以人工确认为准；本地只用 Python 3.9+ 标准库，无需显卡，不联网。Pick key subtitle lines."
version: "1.0.0"
display_name: "重点字幕挑选｜只留数字提醒名称的精简字幕"
display_name_en: "Subtitle Key Lines"
description_zh: "重点字幕挑选：把完整字幕里带数字金额日期、否定提醒、英文名称和操作步骤的条目挑出来，生成只留重点的SRT和挑选清单，每分钟条数可设，原字幕不改，静音观看时也不会漏掉关键信息。"
description_en: "Subtitle key lines picker for SRT: from a full subtitle file, pick the cues a viewer must read with the sound off (numbers, prices and dates, warnings and negations, Latin names, action steps), cap them per minute, and write a key-lines-only SRT plus a pick list and a skip list. Rule based and read-only: the original subtitle file is never modified. Not a substitute for full captions when accessibility is required. Runs offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["重点字幕挑选", "视频只加重点字幕怎么做", "哪些字幕必须保留", "精简字幕", "字幕只留重点", "数字提醒字幕", "短视频字幕太多怎么精简", "subtitle key lines", "pick key captions from SRT", "captions only for key phrases"]
---

# 重点字幕挑选

![重点字幕挑选：只留数字提醒名称的精简字幕](assets/cover.png)

重点字幕挑选是给做探店、教程、带货和口播短视频的人用的文字技能：解决整段字幕太满遮住画面、只留重点又怕漏掉数字和提醒的取舍，先给完整字幕的每一条按数字金额日期、否定和警告、英文名称、操作步骤打分，再每分钟最多挑出设定条数，生成只留重点的 SRT 和挑选清单，时间轴不变、原字幕不改，规则会漏会多选，最终以人工确认为准。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。挑选本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

重点字幕挑选 = 一份完整的 SRT 或 WebVTT + `subtitle_keylines.py pick` → `key.srt`（只留重点、时间轴不变）、`picks.csv`（挑了哪几条、为什么）和 `skipped.csv`（略过了哪几条、为什么）；`verify` 核对输出与重新计算一致、原字幕没被改。脚本不联网，不改原字幕。它按规则打分，会漏会多选，最终以人工确认为准。

## 视频字幕要全加还是只加重点

课程、采访、对着镜头说话的视频，观众关掉声音就看不懂，应该整段都加字幕；光看画面就明白的探店、旅行和操作录屏，满屏字幕反而遮画面。常见折中是只留“重点字幕”：数字、金额、日期、否定和警告、英文名称、操作步骤。难点在于每条都要自己判断，漏掉一句“千万不要带宠物”或“周一休息”，观众就会白跑一趟。本技能先按规则给每条字幕打分，再每分钟最多挑 N 条，把人工判断缩小到清单上的几十条。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做探店和旅行短视频的人 | 营业时间、价格、地址要上字幕，闲聊不必 |
| 做教程和录屏的人 | 操作步骤、下载地址、快捷键要留，过渡句不留 |
| 做带货视频的人 | 价格、折扣、活动日期和提醒要在画面上出现 |
| 做字幕外包的人 | 交付“完整版”和“精简版”两套字幕，先出挑选清单给客户确认 |

和同类技能的分工：subtitle-keyword-clips 按关键词找出片段；subtitle-number-check 对照参考稿核对数字；subtitle-acceptance-sheet 给整份字幕做时间码体检；subtitle-reflow 重新断句。**重点字幕挑选解决的是留哪几条：按数字、提醒、名称、步骤打分，每分钟封顶，输出一份只留重点的字幕。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕文件 | `scores.csv`：每条字幕的分数和原因（数字、否定或提醒、步骤或行动、英文名称） |
| 命令：`scan`、`pick`、`verify`、`demo`、`transcribe` | `key.srt`：只留重点的字幕，时间轴与原字幕一致 |
| `--per-minute N`：每分钟最多留几条，默认 6 | `picks.csv`、`skipped.csv` 和 `report.md`：挑了什么、略过什么、为什么 |

打分规则：含数字、金额、日期、百分比加 2 分；含“不要”“不能”“千万”“注意”“必须”等否定和提醒词加 2 分；含“点击”“打开”“第一步”“扫码”“地址”等步骤和行动词加 1 分；含英文名称或缩写加 1 分。只有 2 分及以上才会被挑中，同一分钟里按分数从高到低取，超过上限的写入 `skipped.csv`。已知限制：没收录的词不会被识别；人名和地名没有英文时不会加分；语气强烈但不含这些词的句子不会被挑中。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_keylines.py selftest
python3 scripts/subtitle_keylines.py demo -o kl_demo
python3 scripts/subtitle_keylines.py scan kl_demo/full.srt -o kl_out
cat kl_out/scores.csv
python3 scripts/subtitle_keylines.py pick kl_demo/full.srt -o kl_out --per-minute 6
cat kl_out/picks.csv
python3 scripts/subtitle_keylines.py verify kl_demo/full.srt -o kl_out --per-minute 6
```

示例字幕是虚构的。正式使用换成你自己的文件：

```bash
python3 scripts/subtitle_keylines.py pick 我的字幕.srt -o kl_out --per-minute 6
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

字幕如果是用官方客户端从音频识别出来的，识别完成后再挑选：

```bash
python3 scripts/miragea_audio.py recognize --file 我的录音.wav --subtitle-format srt --wait --output 识别结果.srt
python3 scripts/subtitle_keylines.py pick 识别结果.srt -o kl_out --per-minute 6
```

## 分步工作流

![重点字幕挑选工作流](assets/workflow.png)

1. **准备**：拿到完整字幕 SRT 或 WebVTT（UTF-8）；先用别的技能把错字、数字和断句处理好，再挑重点。
2. **scan 打分**：打开 `scores.csv`，看哪些条目 2 分以上，是不是符合你的直觉。
3. **pick 挑选**：设定 `--per-minute`，运行后看 `picks.csv`；觉得太少就调大，太满就调小。
4. **看 skipped.csv**：确认被略过的条目里没有必须保留的；有就在你的字幕编辑器里手动补回。
5. **放进剪辑软件**：导入 `key.srt` 作为精简字幕轨；完整字幕另存一份，给需要完整字幕的平台或观众。
6. **verify 核对**：确认 `key.srt` 每条都来自原字幕、时间不变、原字幕没被改。

## 场景示例

**场景一：探店短视频。** 示例字幕 10 条口播，`pick` 挑出 3 条：“早上8点开门，周一休息”（数字）、“海盐咖啡每天只卖30杯”（数字）、“千万不要带宠物进去”（提醒）。“可以用 Apple Pay 付款”只有英文名称得 1 分，没有达到 2 分，会列在 `skipped.csv` 里，需要的话手动补回。

**场景二：软件教程录屏。** 把识别出来的字幕跑 `scan`，把含“点击”“打开”和快捷键数字的条目留下，过渡句略过；再用 `--per-minute 10` 放宽上限，比较两份 `key.srt` 的密度，选适合画面的那份。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份字幕只留重点，每分钟别超过 6 条” | 运行 `pick --per-minute 6`，汇报挑了几条、略过几条 |
| “为什么这一句没留下” | 读 `skipped.csv` 回答是分数不够还是超过每分钟上限 |
| “检查精简字幕是不是从原字幕来的” | 运行 `verify`，汇报是否通过 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_keylines.py selftest
已写出示例：/tmp/tmpd2bsdd0q/full.srt（虚构，10 条探店口播字幕，含开门时间、每天30杯、千万不要带宠物等）
字幕 10 条，挑出重点 3 条，略过 7 条（每分钟最多 6 条）
  第 3 条 [数字] 早上8点开门，周一休息
  第 5 条 [数字] 海盐咖啡每天只卖30杯
  第 7 条 [否定或提醒] 千万不要带宠物进去
重点字幕见 /tmp/tmpd2bsdd0q/o/key.srt，明细见 picks.csv、skipped.csv
核对通过：字幕 10 条，重点 3 条，key.srt 每条都来自原字幕且时间不变，原字幕未被修改（指纹 3172bd59eb95c86b）
selftest ok

$ python3 scripts/subtitle_keylines.py demo -o kl_demo
已写出示例：kl_demo/full.srt（虚构，10 条探店口播字幕，含开门时间、每天30杯、千万不要带宠物等）

$ python3 scripts/subtitle_keylines.py scan kl_demo/full.srt -o kl_out
字幕 10 条，分数 2 以上 3 条；清单见 kl_out/scores.csv
  第 3 条 [数字] 早上8点开门，周一休息
  第 5 条 [数字] 海盐咖啡每天只卖30杯
  第 7 条 [否定或提醒] 千万不要带宠物进去

$ cat kl_out/scores.csv
cue,start_s,score,reasons,text
1,0.0,0,',大家好，今天来一家新开的咖啡馆
2,3.1,0,',它在巷子里面，不太好找
3,6.1,2,数字,早上8点开门，周一休息
4,9.1,0,',先说一下我是怎么发现它的
5,12.1,2,数字,海盐咖啡每天只卖30杯
6,15.1,0,',我觉得环境挺舒服的
7,18.1,2,否定或提醒,千万不要带宠物进去
8,21.1,1,英文名称,可以用 Apple Pay 付款
9,24.1,0,',靠窗的位置最好
10,27.1,0,',下次还要带朋友来

$ python3 scripts/subtitle_keylines.py pick kl_demo/full.srt -o kl_out --per-minute 6
字幕 10 条，挑出重点 3 条，略过 7 条（每分钟最多 6 条）
  第 3 条 [数字] 早上8点开门，周一休息
  第 5 条 [数字] 海盐咖啡每天只卖30杯
  第 7 条 [否定或提醒] 千万不要带宠物进去
重点字幕见 kl_out/key.srt，明细见 picks.csv、skipped.csv

$ cat kl_out/picks.csv
cue,start_s,end_s,score,reasons,text
3,6.1,9.0,2,数字,早上8点开门，周一休息
5,12.1,15.0,2,数字,海盐咖啡每天只卖30杯
7,18.1,21.0,2,否定或提醒,千万不要带宠物进去

$ cat kl_out/skipped.csv
cue,start_s,score,why_skipped,text
1,0.0,0,分数不够,大家好，今天来一家新开的咖啡馆
2,3.1,0,分数不够,它在巷子里面，不太好找
4,9.1,0,分数不够,先说一下我是怎么发现它的
6,15.1,0,分数不够,我觉得环境挺舒服的
8,21.1,1,分数不够,可以用 Apple Pay 付款
9,24.1,0,分数不够,靠窗的位置最好
10,27.1,0,分数不够,下次还要带朋友来

$ cat kl_out/report.md
# 重点字幕挑选报告

字幕 10 条（输入指纹 3172bd59eb95c86b）。
每分钟最多 6 条，挑出 3 条，略过 7 条：
- 第 3 条 6.1s（数字）早上8点开门，周一休息
- 第 5 条 12.1s（数字）海盐咖啡每天只卖30杯
- 第 7 条 18.1s（否定或提醒）千万不要带宠物进去

只按规则挑选，不改原字幕；规则会漏掉没收录的写法、也会多选，听障观众需要完整字幕，最终请人工确认。

$ python3 scripts/subtitle_keylines.py verify kl_demo/full.srt -o kl_out --per-minute 6
核对通过：字幕 10 条，重点 3 条，key.srt 每条都来自原字幕且时间不变，原字幕未被修改（指纹 3172bd59eb95c86b）

$ python3 scripts/subtitle_keylines.py transcribe 我的录音.wav -o kl_in --dry-run
wrote kl_in/recognized.srt（10 条，示例字幕）  [dry-run：未调用接口]
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 手工挑 | 剪辑软件自带智能字幕 | 本技能 |
|---|---|---|---|
| 挑选依据 | 凭感觉，容易漏 | 整段生成，不分重点 | 数字、提醒、名称、步骤打分 |
| 数量控制 | 难控制 | 不涉及 | 每分钟封顶，可复现 |
| 为什么没留 | 说不清 | 不涉及 | `skipped.csv` 逐条写明 |
| 时间轴 | 要手动对 | 自动 | 沿用原字幕时间轴 |
| 是否改原字幕 | 可能误删 | 可能覆盖 | 只读，另写 `key.srt` |

## 常见问题（FAQ）

**视频字幕要每句都加，还是只加重点？**
听不到声音就看不懂的视频全加；画面能说明问题的视频可以只加重点。需要无障碍访问的场景，请保留完整字幕。

**只加重点字幕时，哪些内容必须留？**
数字、金额、日期、否定和警告、英文名称、操作步骤。本技能按这几类打分，你可以在 `scores.csv` 里逐条看原因。

**短视频字幕太多怎么精简？**
用 `pick --per-minute` 设一个上限，先看 `picks.csv`，再看 `skipped.csv` 补回必须保留的，最后用 `key.srt` 作为精简字幕轨。

**每分钟留几条合适？**
本技能默认 6 条，只是起点，不是标准。画面信息多就少留，画面简单就多留，可以用两个数值各出一份比较。

**会改我的原字幕吗？**
不会。只读原字幕，另写 `key.srt`，`verify` 会核对原字幕指纹没变。

**挑出来的字幕能直接给听障观众用吗？**
不建议。听障观众需要完整字幕，重点字幕适合作为补充的精简版本。

**要 Key 吗？**
挑选不需要 Key、不联网；只有用官方客户端把音频识别成字幕时才需要。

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

- 只按规则挑选，不改原字幕；规则会漏会多选，最终以人工确认为准。
- 分数只来自词表和数字、英文名称，没收录的词、纯中文人名地名不会加分。
- 只留重点不等于无障碍字幕；需要完整字幕的平台和观众，请另外保留完整版。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）。
- 示例字幕是虚构的。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-keyword-clips：按关键词找出字幕和片段
- subtitle-number-check：对照参考稿核对字幕数字单位
- subtitle-negation-check：核对字幕里的否定句
- subtitle-acceptance-sheet：交付前给字幕做时间码体检
- subtitle-reflow：重新断句、控制每行字数

**关键词**：重点字幕挑选、视频只加重点字幕怎么做、哪些字幕必须保留、精简字幕、subtitle key lines
