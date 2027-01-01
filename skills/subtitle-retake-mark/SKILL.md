---
name: "subtitle-retake-mark"
description: "字幕口误更正标记、口播剪辑找口误、说错重说定位的文字技能：给做口播、课程录屏和访谈剪辑的人用，解决“整段字幕里哪里说错又重说了、要剪哪一句”很难找的问题；`scan` 按词表找出说错了、口误、我是说、我重说等强提示词，以及不对、应该是等弱提示词，写出 `flags.csv` 和 `report.md`，每处带上一条字幕；`verify` 核对输出与重新计算一致、原字幕没被改。只标记不改字幕也不剪视频，弱提示词也可能是正常说话，需人工确认；本地只用 Python 3.9+ 标准库，无需显卡，不联网。Mark subtitle retakes."
version: "1.0.0"
display_name: "字幕口误更正标记｜找出说错重说的位置"
display_name_en: "Subtitle Retake Marker"
description_zh: "字幕口误更正标记：在SRT字幕里找出说错了、不对、我是说、我重说这类口误更正的位置，列出该条和上一条字幕，方便剪掉说错的那一遍，只标记不改字幕，不联网，适合口播、课程和访谈剪辑使用。"
description_en: "Subtitle retake marker for SRT: find the spots where a speaker corrected themselves (for example 说错了, 不对, 我是说, 我重说), list each cue with the cue before it, and write flags.csv and a report so the editor can cut the wrong take. Rule based, so every hit is a candidate to review. Read-only: the original subtitle file is never modified. Runs offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕口误更正标记", "口播剪辑找口误", "说错了重说怎么剪", "字幕找说错的地方", "视频口误怎么快速定位", "口播字幕校对", "字幕重说标记", "subtitle retake marker", "find speaker corrections in SRT", "mark retakes in captions"]
---

# 字幕口误更正标记

![字幕口误更正标记：找出说错重说的位置](assets/cover.png)

字幕口误更正标记是给做口播、课程录屏和访谈剪辑的人用的文字技能：解决整段字幕里哪里说错又重说了、要剪掉哪一句很难找的问题，读入一份 SRT 或 WebVTT 字幕，按词表找出说错了、口误、我是说、我重说等强提示词和不对、应该是等弱提示词，输出带时间和上一条字幕的清单，原字幕不改，只标记不判断，最终以人工确认为准。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。标记本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

字幕口误更正标记 = 一份 SRT 或 WebVTT 字幕 + `subtitle_retake.py scan` → `flags.csv`（疑似口误更正的条号、时间、提示词、该条和上一条文字）和 `report.md`；`verify` 核对输出与重新计算一致、原字幕没被改。脚本不联网，不改原字幕也不剪视频。口误判断靠词表，弱提示词可能是正常说话，最终以人工确认为准。

## 口播剪辑找口误：它解决什么问题

录口播和课程时，说错了常常当场重说一遍，剪辑时要把说错的那一句找出来剪掉。靠听很费时间，一小时素材要反复拖进度条。字幕里“说错了”“我重说一遍”“不对，是……”这类话其实就是口误的路标，把它们集中列出来，剪辑就能按清单逐个跳转。本技能只找路标，不判断哪句对哪句错，也不联网。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做口播短视频的人 | 录完先扫一遍，按清单跳到每处重说的位置剪掉前一遍 |
| 做课程录屏的人 | 讲错操作步骤后更正，清单里能看到更正前的那一句 |
| 做访谈和播客剪辑的人 | 嘉宾说完“我是说”之后的更正，标出来和主持人确认 |
| 做字幕校对的人 | 交付前确认字幕里没有把说错的那遍也留着 |

和同类技能的分工：subtitle-repeat-clean 合并相邻重复条目；subtitle-filler-clean 清理口头语；subtitle-key-lines 挑重点字幕；subtitle-acceptance-sheet 做时间码体检。**字幕口误更正标记解决的是找路标：哪里说错又重说了，只标记，不改字幕。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕文件 | `flags.csv`：条号、时间、强弱、提示词、该条文字、上一条文字 |
| 命令：`scan`、`verify`、`demo`、`transcribe` | `report.md`：汇总、每处清单和输入文件指纹 |
| `--strong-only`：只看强提示词 | 终端里逐条打印，方便直接复制时间 |

强提示词 12 个：说错了、说反了、口误、我重说、重说一遍、重来一遍、重新说、不对不对、哦不、我是说、更正一下、讲错了；弱提示词 5 个：不对、不好意思、应该是、或者说、不是不是。一条字幕只标一次，强提示词优先。已知限制：只认词表里的说法；没说“路标词”的直接重说不会被找到；“应该是”等在正常语句里也会出现，所以标为弱。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_retake.py selftest
python3 scripts/subtitle_retake.py demo -o rt_demo
python3 scripts/subtitle_retake.py scan rt_demo/talk.srt -o rt_out
cat rt_out/flags.csv
python3 scripts/subtitle_retake.py verify rt_demo/talk.srt -o rt_out
```

示例字幕是虚构的。正式使用换成你自己的文件：

```bash
python3 scripts/subtitle_retake.py scan 我的字幕.srt -o rt_out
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

字幕如果是用官方客户端从音频识别出来的，识别完成后再标记：

```bash
python3 scripts/miragea_audio.py recognize --file 我的录音.wav --subtitle-format srt --wait --output 识别结果.srt
python3 scripts/subtitle_retake.py scan 识别结果.srt -o rt_out
```

## 分步工作流

![字幕口误更正标记工作流](assets/workflow.png)

1. **准备**：拿到 SRT 或 WebVTT（UTF-8）；没有字幕就先用 `transcribe` 或官方客户端识别。
2. **scan 标记**：先用 `--strong-only` 看最确定的，再去掉这个参数看弱提示词。
3. **看 flags.csv**：每处同时看“该条”和“上一条”，判断要剪的是哪一段。
4. **到剪辑软件里跳转**：按时间列逐个跳转，听一遍再决定剪不剪。
5. **剪完后**：重新导出字幕，再跑一遍 `scan`，确认路标词已经不在成片字幕里。
6. **verify 核对**：确认输出与重新计算一致、原字幕没被改，再留档。

## 场景示例

**场景一：字幕教程口播。** 示例 10 条字幕里标出 4 处：第 4 条“不对，说错了，是存成 SRT 格式”（强，上一条是“字幕文件要存成 PDF 格式”，说错的就是上一条）；第 6 条“我是说提前零点三秒”（强）；第 9 条“我重说一遍最后一步”（强，上一条就是要剪的那遍）；第 8 条“应该是”只是弱提示词，看过发现是正常说话，不剪。

**场景二：课程录屏分多条素材。** 每条素材各跑一次 `scan --strong-only`，把每份 `flags.csv` 按素材名合并成一张剪辑清单，剪辑时逐条处理，处理完的打勾。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我找出这份字幕里说错重说的地方” | 运行 `scan`，汇报每处时间和上一条文字 |
| “只看最确定的口误” | 加 `--strong-only` 运行，汇报结果 |
| “检查标记结果是不是对的” | 运行 `verify`，汇报是否通过 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_retake.py selftest
已写出示例：/tmp/tmp2td5dk3s/talk.srt（虚构，10 条字幕教程口播，含两处口误更正和两处正常说法）
字幕 10 条，标出 4 处疑似口误更正
  第 4 条 00:09 [强] 说错了：不对，说错了，是存成 SRT 格式
  第 6 条 00:15 [强] 我是说：时间轴一般提前三秒，我是说提前零点三秒
  第 8 条 00:21 [弱] 应该是：这个应该是最后一步了
  第 9 条 00:24 [强] 我重说：不好意思，我重说一遍最后一步
明细见 /tmp/tmp2td5dk3s/o/flags.csv、report.md
核对通过：字幕 10 条，标出 4 处，原字幕未被修改（指纹 d83f72f1a46fb471）
selftest ok

$ python3 scripts/subtitle_retake.py demo -o rt_demo
已写出示例：rt_demo/talk.srt（虚构，10 条字幕教程口播，含两处口误更正和两处正常说法）

$ python3 scripts/subtitle_retake.py scan rt_demo/talk.srt -o rt_out
字幕 10 条，标出 4 处疑似口误更正
  第 4 条 00:09 [强] 说错了：不对，说错了，是存成 SRT 格式
  第 6 条 00:15 [强] 我是说：时间轴一般提前三秒，我是说提前零点三秒
  第 8 条 00:21 [弱] 应该是：这个应该是最后一步了
  第 9 条 00:24 [强] 我重说：不好意思，我重说一遍最后一步
明细见 rt_out/flags.csv、report.md

$ cat rt_out/flags.csv
cue,start,level,marker,text,previous_cue
4,00:09,strong,说错了,不对，说错了，是存成 SRT 格式,字幕文件要存成 PDF 格式
6,00:15,strong,我是说,时间轴一般提前三秒，我是说提前零点三秒,第二步检查时间轴有没有错位
8,00:21,weak,应该是,这个应该是最后一步了,然后把字幕导入视频
9,00:24,strong,我重说,不好意思，我重说一遍最后一步,这个应该是最后一步了

$ cat rt_out/report.md
# 字幕口误更正标记报告

字幕 10 条（输入指纹 d83f72f1a46fb471），标出 4 处疑似口误更正。

- 第 4 条 00:09（强：说错了）：不对，说错了，是存成 SRT 格式；上一条：字幕文件要存成 PDF 格式
- 第 6 条 00:15（强：我是说）：时间轴一般提前三秒，我是说提前零点三秒；上一条：第二步检查时间轴有没有错位
- 第 8 条 00:21（弱：应该是）：这个应该是最后一步了；上一条：然后把字幕导入视频
- 第 9 条 00:24（强：我重说）：不好意思，我重说一遍最后一步；上一条：这个应该是最后一步了

强提示词基本就是口误更正，弱提示词（不对、应该是等）也可能是正常说话，都要人工看过再决定剪不剪。脚本只标记，不改字幕，不剪视频。

$ python3 scripts/subtitle_retake.py scan rt_demo/talk.srt -o rt_strong --strong-only
字幕 10 条，标出 3 处疑似口误更正
  第 4 条 00:09 [强] 说错了：不对，说错了，是存成 SRT 格式
  第 6 条 00:15 [强] 我是说：时间轴一般提前三秒，我是说提前零点三秒
  第 9 条 00:24 [强] 我重说：不好意思，我重说一遍最后一步
明细见 rt_strong/flags.csv、report.md

$ python3 scripts/subtitle_retake.py verify rt_demo/talk.srt -o rt_out
核对通过：字幕 10 条，标出 4 处，原字幕未被修改（指纹 d83f72f1a46fb471）

$ python3 scripts/subtitle_retake.py transcribe 我的录音.wav -o rt_in --dry-run
wrote rt_in/recognized.srt（10 条，示例字幕）  [dry-run：未调用接口]
```

路径以你运行时的目录为准。示例字幕是虚构的。

## 和常见做法的区别

| 对比项 | 凭耳朵反复听 | 全文搜索关键词 | 本技能 |
|---|---|---|---|
| 是否要逐段听 | 要 | 要自己想搜什么词 | 直接给清单 |
| 能否看到上一句 | 靠记忆 | 只看命中那一行 | `flags.csv` 同时给出上一条 |
| 强弱区分 | 无 | 无 | 强、弱提示词分开 |
| 是否改原字幕 | 不涉及 | 不涉及 | 只读，另写 CSV |

## 常见问题（FAQ）

**字幕口误更正标记怎么做？**
准备一份 SRT 字幕，运行 `subtitle_retake.py scan 字幕.srt -o rt_out`，打开 `flags.csv` 按时间逐个查看。

**口播说错了重说怎么快速找到要剪的位置？**
看 `flags.csv` 里强提示词的行，“上一条文字”一列通常就是说错的那一句，用时间列在剪辑软件里跳转。

**脚本能自动剪掉说错的那一句吗？**
不能。它只标记，不改字幕也不剪视频，因为哪一句该剪需要人来判断。

**为什么“应该是”“不对”也被标出来？**
这两个词在正常说话里也很常见，所以列为弱提示词；用 `--strong-only` 可以只看强提示词。

**字幕里没有“说错了”，直接重说的能找到吗？**
找不到。只认词表里的路标词；直接重说的可以配合 subtitle-repeat-clean 找相邻重复的条目。

**会改我的字幕吗？**
不会。只读原字幕，另写 `flags.csv` 和 `report.md`，`verify` 核对原字幕指纹没变。

**要 Key 吗？**
标记不需要 Key、不联网；只有用官方客户端把音频识别成字幕时才需要。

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

- 只标记，不改原字幕，不剪视频；词表有限，没说路标词的重说不会被找到。
- 弱提示词可能是正常说话，请人工确认后再剪。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）。
- 示例字幕是虚构的。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-repeat-clean：合并相邻重复字幕条目
- subtitle-filler-clean：清理字幕里的口头语
- subtitle-key-lines：挑出重点字幕
- subtitle-acceptance-sheet：交付前给字幕做时间码体检
- subtitle-word-freq：统计高频词和口头语每分钟次数

**关键词**：字幕口误更正标记、口播剪辑找口误、说错了重说怎么剪、字幕找说错的地方、subtitle retake marker
