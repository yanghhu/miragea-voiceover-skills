---
name: "subtitle-banned-words"
description: "字幕极限词检查、视频字幕发布前违禁词自查、字幕里最第一顶级100%怎么批量找出来改的文字技能：给做带货、课程、口播和企业宣传视频字幕的人用，解决“字幕交稿前担心含极限词，通读又容易漏”的返工；`scan` 按内置极限词表加你自己的补充词表逐条标出含这些词的字幕，生成 `flags.csv` 和待核对清单 `review.txt`；你填好“词=替换词”后，`fix --map` 只改你列出的词，写出 `fixed.srt`，所有起止时间不变；`verify` 核对结果。只做标记和替换，不判断是否违规，是否能用要对照平台规则和当地法规；不是完整审核；本地只用 Python 3.9+ 标准库，无需显卡，不联网。Flag extreme words in subtitles."
version: "1.0.0"
display_name: "字幕极限词检查｜发布前标出最、第一、100%等词"
display_name_en: "Subtitle Extreme Word Check"
description_zh: "字幕极限词检查：发布前把字幕里最、第一、顶级、100%、万能这类广告极限词逐条标出来，生成待核对清单，确认后按替换表改写，时间轴不变，原文件一字不改，只标记不判断是否违规。"
description_en: "Subtitle extreme-word checker for SRT: before publishing, flag cues containing absolute advertising words such as 最, 第一, 顶级, 万能 and 100% from a built-in list plus your own word list, write a review list, then rewrite only the words you confirm with a replace table. Timestamps stay unchanged and the input file is never modified. It flags only and does not judge compliance. Runs offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕极限词检查", "视频字幕发布前违禁词自查", "字幕里最第一顶级怎么批量找出来", "广告极限词字幕检查", "带货视频字幕自查", "字幕发布前校对清单", "字幕敏感词替换", "subtitle extreme word check", "flag absolute claims in SRT", "subtitle pre-publish review"]
---

# 字幕极限词检查

![字幕极限词检查：发布前标出最、第一、100%等词](assets/cover.png)

字幕极限词检查是给做带货、课程、口播和企业宣传视频字幕的人用的文字技能：解决字幕交稿前怕含“最、第一、顶级、100%、万能”这类广告极限词、通读又容易漏的返工，先按内置词表加你自己的补充词逐条标出来，生成待核对清单，你确认后再按替换表改写，时间轴一律不变，原文件一字不改，只标记不判断是否违规。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。检查字幕本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

字幕极限词检查 = 一份 SRT 或 WebVTT + `subtitle_banned.py scan` → `flags.csv`（哪一条、哪个词、原文）和 `review.txt`（待核对的“词=替换词”清单）；你填好替换词后用 `fix --map` → `fixed.srt`（只改你列出的词）、`changes.csv` 和汇总 `report.md`。脚本不联网，不改原字幕，不改任何时间，是否违规以平台规则、当地法规和人工判断为准。

## 为什么要在发布前单独检查字幕里的极限词

口播、带货和课程视频里，“最”“第一”“顶级”“100%”“万能”这类绝对化说法很容易随口带出来，语音识别又会原样写进字幕。字幕多达几百条时，靠通读很容易漏。本技能先把含这些词的字幕逐条列出来，让你只需要决定每个词保留还是改成什么说法。

要说明的是：本技能的内置词表只是常见绝对化用词的清单，不是法规原文，也不保证覆盖所有平台规则；脚本只标记，不替你判断某一句是否违规。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做带货和产品介绍视频的人 | 口播稿识别成字幕后，发布前自查绝对化用词 |
| 做课程和培训视频的人 | 课程介绍字幕里“最好”“保证”之类的承诺性说法 |
| 做企业宣传片的人 | 对外字幕交付前，列出需要品牌方确认的说法 |
| 做字幕外包和校对的人 | 给客户一份“含极限词的条目清单”，由客户决定怎么改 |

和同类技能的分工：voice-ad-wordcheck 在配音前检查文案稿；subtitle-typo-check 改成语错字；subtitle-glossary-check 核对术语识别错误；subtitle-name-consistency 找出写法不一的名称。**字幕极限词检查解决的是已经成稿的字幕：发布前把含极限词的条目找出来，由你确认后再改。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕文件 | `flags.csv`：含极限词的条号、词、原文 |
| 命令：`scan` 只扫、`fix` 改写、`verify` 核对、`demo` 示例、`transcribe` 识别 | `review.txt`：待核对的“词=替换词”清单，供你填写 |
| 你确认后的替换表 `--map`，可选的补充词表 `--words` | `fixed.srt`、`changes.csv`、`report.md`；原字幕不改 |

查找规则：内置词表加你的补充词表，按从长到短逐个在每条字幕里查找，同一处只算一次，例如“全网最”和“最”不会重复计数。`fix` 只做你替换表里的“词=替换词”字符串替换，替换词留空就是删掉该词，改完请通读该条，保证句子通顺。已知限制：只按字面匹配，识别成同音字的词、拆在两条字幕里的词发现不了；“最近”“最后”这类普通用法不在内置词表里，但你的补充词表里写了“最”就会被标出来，请谨慎添加过短的词。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_banned.py selftest
python3 scripts/subtitle_banned.py demo -o bw_demo
python3 scripts/subtitle_banned.py scan bw_demo/raw.srt -o bw_out --words bw_demo/words.txt
cat bw_out/review.txt
python3 scripts/subtitle_banned.py fix bw_demo/raw.srt -o bw_out --map bw_demo/replace.txt
python3 scripts/subtitle_banned.py verify bw_demo/raw.srt -o bw_out --map bw_demo/replace.txt
cat bw_out/changes.csv
```

示例字幕是虚构的：含“全网最低价”“第一”“100%”“万能”等说法。正式使用把示例换成你自己的文件：先 `scan`，打开 `review.txt`，在等号右边填好替换说法，保存成自己的替换表再 `fix`：

```bash
python3 scripts/subtitle_banned.py scan 我的字幕.srt -o bw_out
python3 scripts/subtitle_banned.py fix 我的字幕.srt -o bw_out --map 我的替换表.txt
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

字幕如果是用官方客户端从音频识别出来的，识别完成后再检查：

```bash
python3 scripts/miragea_audio.py recognize --file 我的录音.wav --subtitle-format srt --wait --output 识别结果.srt
python3 scripts/subtitle_banned.py scan 识别结果.srt -o bw_out
```

## 分步工作流

![字幕极限词检查工作流](assets/workflow.png)

1. **准备**：拿到字幕 SRT 或 WebVTT，确认是 UTF-8；有平台或品牌方给的禁用词清单，整理成每行一个词的补充词表。
2. **scan 扫描**：看 `report.md` 和 `flags.csv`，知道有几条、哪些词。
3. **核对清单**：打开 `review.txt`，逐行决定：这个词在这句里要不要改；要改就在等号右边写替换说法，不改就删掉这一行。
4. **fix 改写**：用 `--map` 传入替换表，写出 `fixed.srt`，看 `changes.csv` 确认每处改前改后。
5. **通读抽查**：改过的条目通读一遍，保证意思没变、句子通顺；没列进替换表的词保持原样。
6. **verify 核对**：确认 `fixed.srt` 与重新替换一致、所有起止时间不变，再随交付留档。

## 场景示例

**场景一：带货视频发布前自查。** 示例字幕 5 条，`scan` 标出 3 条含极限词：“全网最低价”“行业第一”“100%”“万能”。你把“全网最低价=价格很有竞争力”“第一=靠前”写进替换表，`fix` 后第 1 条、第 2 条改写，其余条目和全部时间不变。

**场景二：给客户交一份待确认清单。** 外包字幕不方便替客户决定，只运行 `scan`，把 `review.txt` 和 `flags.csv` 发给客户，由客户填好替换说法后，你再 `fix`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份字幕里有没有最、第一这类词” | 运行 `scan`，读 `report.md` 汇报有几条、各是什么词 |
| “第一改成靠前，万能的改成很灵活的” | 写替换表，运行 `fix`，汇报 `changes.csv` |
| “改完检查一下有没有动时间” | 运行 `verify`，汇报是否通过 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_banned.py selftest
已写出示例：/tmp/tmprpxklfjz/raw.srt、replace.txt、words.txt（虚构字幕）
字幕 5 条，3 条含极限词，共 4 处
  第 1 条：全网最
  第 2 条：100%
  第 2 条：第一
  第 4 条：万能
待核对清单见 /tmp/tmprpxklfjz/o/review.txt，明细见 flags.csv
已写出 /tmp/tmprpxklfjz/o/fixed.srt（5 条）；原文件未改动
核对通过：fixed.srt 共 5 条，与重新替换一致，所有起止时间不变
selftest ok

$ python3 scripts/subtitle_banned.py demo -o bw_demo
已写出示例：bw_demo/raw.srt、replace.txt、words.txt（虚构字幕）

$ python3 scripts/subtitle_banned.py scan bw_demo/raw.srt -o bw_out --words bw_demo/words.txt
字幕 5 条，3 条含极限词，共 4 处
  第 1 条：全网最
  第 2 条：100%
  第 2 条：第一
  第 4 条：万能
待核对清单见 bw_out/review.txt，明细见 flags.csv

$ cat bw_out/review.txt
# 待核对清单：每行 词=替换词（先留空=删掉该词）。保留需要改的行，改好等号右边，再用 --map 传给 fix。
100%=
万能=
全网最=
第一=

$ python3 scripts/subtitle_banned.py fix bw_demo/raw.srt -o bw_out --map bw_demo/replace.txt
字幕 5 条，3 条含极限词，共 4 处
  第 1 条：全网最
  第 2 条：100%
  第 2 条：第一
  第 4 条：万能
待核对清单见 bw_out/review.txt，明细见 flags.csv
已写出 bw_out/fixed.srt（5 条）；原文件未改动

$ python3 scripts/subtitle_banned.py verify bw_demo/raw.srt -o bw_out --map bw_demo/replace.txt
核对通过：fixed.srt 共 5 条，与重新替换一致，所有起止时间不变

$ cat bw_out/fixed.srt
1
00:00:00,000 --> 00:00:03,000
这是价格很有竞争力的课程

2
00:00:03,100 --> 00:00:06,000
我们是行业靠前，效果100%有保证

3
00:00:06,100 --> 00:00:09,000
讲师讲得很清楚，适合新手

4
00:00:09,100 --> 00:00:12,000
这款软件是很灵活的剪辑助手

5
00:00:12,100 --> 00:00:15,000
你可以先试用一周再决定

$ cat bw_out/changes.csv
cue,action,before,after,reason
1,替换,这是全网最低价的课程,这是价格很有竞争力的课程,按替换表
2,替换,我们是行业第一，效果100%有保证,我们是行业靠前，效果100%有保证,按替换表
4,替换,这款软件是万能的剪辑助手,这款软件是很灵活的剪辑助手,按替换表

$ cat bw_out/flags.csv
cue,word,text
1,全网最,这是全网最低价的课程
2,100%,我们是行业第一，效果100%有保证
2,第一,我们是行业第一，效果100%有保证
4,万能,这款软件是万能的剪辑助手

$ cat bw_out/report.md
# 字幕极限词检查报告

字幕 5 条；3 条含极限词，共 4 处；按你的替换表改动 3 条。

- 第 1 条：全网最 ——这是全网最低价的课程
- 第 2 条：100% ——我们是行业第一，效果100%有保证
- 第 2 条：第一 ——我们是行业第一，效果100%有保证
- 第 4 条：万能 ——这款软件是万能的剪辑助手

脚本只标记，不判断是否违规：同一个词放在不同语境里结论可能不同，是否能用请对照平台规则和当地法规，必要时请专业人士确认。字幕时间不变，原字幕没有被修改。
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 通读加手改 | 编辑器查找替换 | 本技能 |
|---|---|---|---|
| 知道哪几条含这些词 | 靠眼力，容易漏 | 要逐个词去搜 | 一次扫完，列出条号和原文 |
| 清单可留档 | 要自己记 | 取决于软件 | `flags.csv`、`review.txt` 可直接留档或发客户 |
| 知道改了哪几条 | 要自己记 | 取决于软件 | `changes.csv` 逐条记录改前改后 |
| 时间轴 | 不涉及 | 不涉及 | 一律不变，`verify` 核对 |
| 字幕是否上传 | 本地 | 取决于软件 | 本地运行，不联网 |
| 是否判断违规 | 人工 | 不判断 | 不判断，只标记 |

## 常见问题（FAQ）

**视频字幕发布前怎么检查有没有极限词？**
先用 `scan` 按内置词表和你的补充词表扫一遍，看 `flags.csv` 里含哪些词，再逐条核对 `review.txt`，需要改的用 `fix --map` 改写。

**字幕里最、第一、顶级这些词怎么批量找出来？**
运行 `scan`，脚本把含这些词的字幕按条号列出，同一处只算一次；要查别的词，把它们每行一个写进 `--words` 的补充词表。

**能保证改完就不违规吗？**
不能。脚本只标记和替换，不判断是否违规；是否能用要看具体语境、平台规则和当地法规，必要时请专业人士确认。

**会改时间轴吗？**
不会。`fix` 只改字幕文字，条数和每个起止时间保持不变，`verify` 会逐条核对。

**替换词留空会怎样？**
会把该词直接删掉，改完请通读该条，保证句子通顺。

**识别成同音字的词能发现吗？**
发现不了。脚本只按字面匹配；可以先用 subtitle-glossary-check 或 subtitle-typo-check 处理识别错误，再做极限词检查。

**要 Key 吗？**
检查字幕不需要 Key、不联网；只有用官方客户端把音频识别成字幕时才需要。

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

- 内置词表只是常见绝对化用词的清单，不是法规原文，也不保证覆盖所有平台规则；这不是合规审核。
- 只按字面匹配，同音字、拆在两条字幕里的词发现不了。
- 补充词表里写太短的词（例如单个“最”）会标出大量普通用法，请谨慎添加。
- 替换后句子可能不通顺，改过的条目请通读。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）。
- 示例字幕是虚构的。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-ad-wordcheck：配音前检查文案稿里的广告用词
- subtitle-typo-check：改正字幕里的成语错字
- subtitle-glossary-check：核对字幕术语是否被识别成别的词
- subtitle-name-consistency：找出字幕里写法不一的名称
- transcript-proofread：整篇文字稿通读校对

**关键词**：字幕极限词检查、视频字幕发布前违禁词自查、字幕里最第一顶级怎么批量找出来、广告极限词字幕检查、subtitle extreme word check
