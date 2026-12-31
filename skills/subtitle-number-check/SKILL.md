---
name: "subtitle-number-check"
description: "字幕数字单位对稿、AI字幕数字金额日期怎么核对、语音转文字字幕0.5变成5怎么发现的文字技能：给做带货、课程、产品演示和活动通知视频的人用，解决“自动字幕把数字、单位、金额听错，发布后才被观众发现”的风险；`scan` 读出每条字幕里的数字和单位，中文数字和阿拉伯数字都认，零点五千克和 0.5 公斤算同一个值；`compare` 拿参考稿逐句对照，列出数字或单位对不上、参考稿含数字却找不到字幕的地方；`verify` 核对清单与重新计算一致、字幕没被改。只列清单不改字幕，规则匹配会漏会多标，最终以听原声和原始资料为准；本地只用 Python 3.9+ 标准库，无需显卡，不联网。Check numbers and units in subtitles."
version: "1.0.0"
display_name: "字幕数字单位对稿｜核对金额日期用量有没有错"
display_name_en: "Subtitle Number Check"
description_zh: "字幕数字单位对稿：发布前把字幕里的数字和单位逐句对照参考稿，零点五千克与5千克、百分之三与3%这类写法自动换算，找出0.5变5、50元变30元的错处，只列清单不改字幕，以听原声为准。"
description_en: "Subtitle number and unit checker for SRT: read every number with its unit out of the subtitles, understand Chinese numerals and Arabic digits alike (零点五千克 equals 0.5 kg, 百分之三 equals 3%), compare them sentence by sentence with the script, and list cues where a value or unit differs. Read-only, the subtitle file is never modified. Rule based, so always confirm against the original audio. Runs offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕数字单位对稿", "AI字幕数字金额日期怎么核对", "语音转文字字幕数字听错怎么发现", "字幕数字核对", "字幕金额检查", "字幕日期核对", "视频字幕数字错误", "subtitle number check", "check numbers in SRT subtitles", "auto caption number errors"]
---

# 字幕数字单位对稿

![字幕数字单位对稿：核对金额日期用量有没有错](assets/cover.png)

字幕数字单位对稿是给做带货、课程、产品演示和活动通知视频的人用的文字技能：解决自动字幕把数字、单位、金额和日期听错、发布后才被观众发现的风险，先把字幕里的数字和单位逐条读出来，再和参考稿逐句对照，中文数字与阿拉伯数字自动换算成同一个值，只列清单不改字幕，规则匹配会漏会多标，最终以听原声为准。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。对稿本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

字幕数字单位对稿 = 一份 SRT 或 WebVTT + 一份参考稿 + `subtitle_numcheck.py compare` → `flags.csv`（哪一句稿对不上哪一条字幕）、`compare.csv`（逐句明细）和 `numbers.csv`（字幕里全部数字）；`verify` 核对清单与重新计算一致、字幕没被改。脚本不联网，不改字幕。它按规则读数字，会漏会多标，最终以听原声和原始资料为准。

## 为什么AI字幕的数字要单独核对

自动字幕最容易出错、后果又最大的地方就是数字：“零点五千克”写成“5 千克”，“15 分钟”写成“50 分钟”，“立减 50 元”写成“立减 30 元”。错字一眼能看出，数字错了读起来依然通顺，通读很难发现。更麻烦的是写法不统一：稿里写“十二月二十五日”，字幕写“12月25日”，其实是对的，肉眼比对却要停下来换算。本技能先把这些写法换算成同一个值，再比较，只把真正不一致的地方列出来。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做带货和促销视频的人 | 价格、折扣、活动日期要和口播稿一致 |
| 做课程和教程的人 | 步骤里的用量、时长、版本号不能错 |
| 做产品演示和说明的人 | 规格、数量、尺寸单位要对得上 |
| 做字幕外包和校对的人 | 交付前给客户一张数字核对清单 |

和同类技能的分工：subtitle-number-style 统一数字的写法；subtitle-negation-check 核对否定句；subtitle-translation-check 核对译文；subtitle-typo-check 改错别字。**字幕数字单位对稿解决的是数字和单位对不对：拿参考稿逐句对照，换算后仍不一致的才列出来。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕文件 | `numbers.csv`：条号、起始秒、换算后的值、原写法、字幕原文 |
| 一份参考稿（每句一行或用句号分隔的 UTF-8 文本） | `compare.csv`：每个含数字的稿句对应哪几条字幕、是否一致 |
| 命令：`scan`、`compare`、`verify`、`demo`、`transcribe` | `flags.csv` 和 `report.md`：只列对不上的地方；字幕不改 |

识别范围：阿拉伯数字（含小数、千分位）、中文数字（零点五、一千零八十、两百、三万、二零二六）、百分之几、折扣和常见单位（千克、公斤、克、毫升、米、分钟、小时、元、块、折、%、台、个、人、次等）；“千克”和“公斤”、“元”和“块”按同一个单位。已知限制：单个中文数字没有单位时不会标出；单位不在词表里时只比较数值；稿和字幕措辞差别太大（相似度低于 0.5）的句子，含数字时会按“找不到对应字幕”提示。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_numcheck.py selftest
python3 scripts/subtitle_numcheck.py demo -o nc_demo
python3 scripts/subtitle_numcheck.py scan nc_demo/raw.srt -o nc_out
cat nc_out/numbers.csv
python3 scripts/subtitle_numcheck.py compare nc_demo/raw.srt --script nc_demo/script.txt -o nc_out
cat nc_out/flags.csv
python3 scripts/subtitle_numcheck.py verify nc_demo/raw.srt --script nc_demo/script.txt -o nc_out
```

示例字幕和参考稿是虚构的。正式使用换成你自己的文件：

```bash
python3 scripts/subtitle_numcheck.py compare 我的字幕.srt --script 我的口播稿.txt -o nc_out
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

字幕如果是用官方客户端从音频识别出来的，识别完成后再对稿：

```bash
python3 scripts/miragea_audio.py recognize --file 我的录音.wav --subtitle-format srt --wait --output 识别结果.srt
python3 scripts/subtitle_numcheck.py compare 识别结果.srt --script 我的口播稿.txt -o nc_out
```

## 分步工作流

![字幕数字单位对稿工作流](assets/workflow.png)

1. **准备**：拿到字幕 SRT 或 WebVTT（UTF-8）和一份最终口播稿；没有稿就只用 `scan` 列出全部数字，对照原始资料。
2. **scan 读数字**：打开 `numbers.csv`，看每条字幕里数字的换算值，先扫一遍价格、日期、用量。
3. **compare 对稿**：看 `flags.csv`：稿里写 0.5 千克、字幕却是 5 千克的，列在这里。
4. **听原声确认**：按条号回听音频，判断是识别错了、口播说错了还是稿子过期了；口播说错的，需要补录，只改字幕会和声音矛盾。
5. **改字幕**：在你的字幕编辑器里改，本脚本不改字幕。
6. **verify 核对**：改完重新 `compare`，再 `verify`；确认清单与重新计算一致。

## 场景示例

**场景一：带货视频价格核对。** 示例字幕 6 条，参考稿 6 句。`compare` 标出 2 处：稿“零点五千克”对字幕“5 千克”，稿“立减 50 元”对字幕“立减 30 元”；“十二月二十五日”对“12月25日”、“十五分钟”对“15分钟”、“九十九元”对“99元”写法不同但值相同，不会误报。

**场景二：课程步骤用量。** 只有字幕、没有稿子：运行 `scan`，把 `numbers.csv` 里的用量、时长和版本号对照课件，只回听有疑问的几条，不必全片重听。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份字幕里的数字对不对稿子” | 运行 `compare`，读 `flags.csv`，逐条汇报稿和字幕各是什么 |
| “字幕里都出现了哪些金额和日期” | 运行 `scan`，读 `numbers.csv` 汇总 |
| “检查一下清单是不是最新的” | 运行 `verify`，汇报是否通过 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_numcheck.py selftest
已写出示例：/tmp/tmp7ej9i98p/raw.srt 和 /tmp/tmp7ej9i98p/script.txt（虚构，字幕里“0.5 千克”被识别成“5 千克”、“50 元”写成“30 元”，参考稿最后一句没有对应字幕，字幕多出一句）
字幕 6 条，参考稿 6 句，对不上 2 处
  稿第 1 句：数字不一致：参考稿 [0.5千克] 字幕 [5千克]，请听原声确认｜稿：每人零点五千克陶泥｜字幕：每人 5 千克陶泥
  稿第 5 句：数字不一致：参考稿 [50元] 字幕 [30元]，请听原声确认｜稿：现在下单立减50元｜字幕：现在下单立减30元
明细见 /tmp/tmp7ej9i98p/o/compare.csv、flags.csv
核对通过：字幕 6 条、参考稿 6 句，三份清单与重新计算一致，字幕文件未被修改（指纹 f84915606e24697d）
selftest ok

$ python3 scripts/subtitle_numcheck.py demo -o nc_demo
已写出示例：nc_demo/raw.srt 和 nc_demo/script.txt（虚构，字幕里“0.5 千克”被识别成“5 千克”、“50 元”写成“30 元”，参考稿最后一句没有对应字幕，字幕多出一句）

$ python3 scripts/subtitle_numcheck.py scan nc_demo/raw.srt -o nc_out
字幕 6 条，含数字 6 条；清单见 nc_out/numbers.csv
  第 1 条 [5千克] 每人 5 千克陶泥
  第 2 条 [12月、25日] 活动12月25日开始
  第 3 条 [15分钟] 全程大约15分钟
  第 4 条 [99元、59元] 原价九十九元，限时五十九元
  第 5 条 [30元] 现在下单立减30元
  第 6 条 [10台] 会场共有10台设备

$ cat nc_out/numbers.csv
cue,start_s,normalized,as_written,text
1,0.0,5千克,5 千克,每人 5 千克陶泥
2,3.1,12月、25日,12月、25日,活动12月25日开始
3,6.1,15分钟,15分钟,全程大约15分钟
4,9.1,99元、59元,九十九元、五十九元,原价九十九元，限时五十九元
5,12.1,30元,30元,现在下单立减30元
6,15.1,10台,10台,会场共有10台设备

$ python3 scripts/subtitle_numcheck.py compare nc_demo/raw.srt --script nc_demo/script.txt -o nc_out
字幕 6 条，参考稿 6 句，对不上 2 处
  稿第 1 句：数字不一致：参考稿 [0.5千克] 字幕 [5千克]，请听原声确认｜稿：每人零点五千克陶泥｜字幕：每人 5 千克陶泥
  稿第 5 句：数字不一致：参考稿 [50元] 字幕 [30元]，请听原声确认｜稿：现在下单立减50元｜字幕：现在下单立减30元
明细见 nc_out/compare.csv、flags.csv

$ cat nc_out/flags.csv
script_no,reason,script,cue_text
1,数字不一致：参考稿 [0.5千克] 字幕 [5千克]，请听原声确认,每人零点五千克陶泥,每人 5 千克陶泥
5,数字不一致：参考稿 [50元] 字幕 [30元]，请听原声确认,现在下单立减50元,现在下单立减30元

$ cat nc_out/compare.csv
script_no,cue,similarity,status,script_numbers,cue_numbers,script,cue_text
1,1,0.75,数字不一致,0.5千克,5千克,每人零点五千克陶泥,每人 5 千克陶泥
2,2,0.57,一致,12月、25日,12月、25日,活动十二月二十五日开始,活动12月25日开始
3,3,0.75,一致,15分钟,15分钟,全程大约十五分钟,全程大约15分钟
4,4,0.55,一致,59元、99元,59元、99元,原价99元，限时59元,原价九十九元，限时五十九元
5,5,0.89,数字不一致,50元,30元,现在下单立减50元,现在下单立减30元

$ python3 scripts/subtitle_numcheck.py verify nc_demo/raw.srt --script nc_demo/script.txt -o nc_out
核对通过：字幕 6 条、参考稿 6 句，三份清单与重新计算一致，字幕文件未被修改（指纹 f84915606e24697d）

$ cat nc_out/report.md
# 字幕数字单位核对报告

字幕 6 条，含数字的 6 条（输入指纹 f84915606e24697d）。
- 第 1 条 0.0s [5千克] 每人 5 千克陶泥
- 第 2 条 3.1s [12月、25日] 活动12月25日开始
- 第 3 条 6.1s [15分钟] 全程大约15分钟
- 第 4 条 9.1s [99元、59元] 原价九十九元，限时五十九元
- 第 5 条 12.1s [30元] 现在下单立减30元
- 第 6 条 15.1s [10台] 会场共有10台设备

参考稿 5 句，对不上的 2 处：
- 稿第 1 句：数字不一致：参考稿 （0.5千克） 字幕 （5千克），请听原声确认；稿：每人零点五千克陶泥；字幕：每人 5 千克陶泥
- 稿第 5 句：数字不一致：参考稿 （50元） 字幕 （30元），请听原声确认；稿：现在下单立减50元；字幕：现在下单立减30元

只列清单不改字幕，字幕文件没有被修改。数字和单位按词表规则读取，会漏掉没收录的写法，也可能多标，最终以听原声和原始资料为准。

$ python3 scripts/subtitle_numcheck.py transcribe 我的录音.wav -o nc_in --dry-run
wrote nc_in/recognized.srt（6 条，示例字幕）  [dry-run：未调用接口]
```

路径以你运行时的目录为准。示例字幕和参考稿都是虚构的。

## 和常见做法的区别

| 对比项 | 通读字幕 | 编辑器查找数字 | 本技能 |
|---|---|---|---|
| 中文数字和阿拉伯数字 | 要自己换算 | 查不到中文数字 | 换成同一个值再比较 |
| 单位写法（公斤和千克、块和元） | 容易忽略 | 查不到 | 同义单位按同一个处理 |
| 是否拿稿对照 | 靠记忆 | 不涉及 | 逐句对照，列出对不上的 |
| 稿里有数字字幕里漏了 | 很难发现 | 很难发现 | 单独提示 |
| 是否改字幕 | 手改 | 可批量替换 | 只列清单，不改 |

## 常见问题（FAQ）

**AI字幕里的数字金额日期怎么核对？**
有口播稿就用 `compare` 逐句对照，没有稿就用 `scan` 列出全部数字，再对照原始资料和原声。

**语音转文字字幕把 0.5 听成 5，怎么发现？**
`compare` 会把“零点五千克”和“5 千克”换算后比较，值不同就列在 `flags.csv`，再按条号回听。

**稿里写“十二月二十五日”，字幕写“12月25日”，会误报吗？**
不会。中文数字和阿拉伯数字先换算成同一个值再比较，写法不同值相同视为一致。

**数字对不上，是改字幕还是改稿？**
先听原声。口播本身说错了，最好补录；只改字幕会让文字和声音矛盾，观众会各记住一个答案。

**能自动改字幕吗？**
不能。本技能只列清单，改字幕请在编辑器里按条号处理。

**会漏掉哪些情况？**
单个没有单位的中文数字、不在词表里的单位、稿与字幕措辞差别很大的句子，都可能漏掉或多标，请以听原声为准。

**要 Key 吗？**
对稿不需要 Key、不联网；只有用官方客户端把音频识别成字幕时才需要。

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

- 只列清单不改字幕；规则匹配会漏会多标，最终以听原声和原始资料为准。
- 单个没有单位的中文数字（如“一起”“第二”）不当作数字；稿和字幕的措辞差别太大时按“找不到对应字幕”提示。
- 数字对得上不代表内容本身是对的：价格、活动日期是否现行，请回到负责人确认。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）。
- 示例字幕和参考稿是虚构的。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-number-style：统一字幕里数字的写法
- subtitle-negation-check：核对字幕里的否定句
- subtitle-translation-check：核对译文和原文
- subtitle-typo-check：检查字幕里的错别字
- subtitle-acceptance-sheet：交付前给字幕做时间码体检

**关键词**：字幕数字单位对稿、AI字幕数字金额日期怎么核对、语音转文字字幕数字听错怎么发现、字幕数字核对、subtitle number check
