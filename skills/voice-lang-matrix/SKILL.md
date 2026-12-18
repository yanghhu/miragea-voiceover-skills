---
name: "voice-lang-matrix"
description: "多语言配音版本核对、视频多语种配音检查技能：给做视频出海、课程多语种版本、短剧译制的人用，解决“同一条视频配了英文、日文、西班牙文等好几个版本，每个语种缺了哪几句、哪几句比原片长、哪个版本采样率不一样，只能一个个文件夹翻”的问题；`check` 以源字幕为准，每种语言一个文件夹（文件名里的数字对应字幕序号），逐句测量有声长度与字幕时间槽的比值，写出 matrix.csv（一行一句、一列一个语种）、lang_summary.csv（每个语种的 OK、超长、偏短、缺、空条数和采样率）、redo_by_lang.txt 和 report.md；`verify` 重新测量核对报告。脚本只测量，不翻译、不改稿、不改音频、不联网、不调用接口；生成各语种配音时才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Check every language version of a dub in one table."
version: "1.0.0"
display_name: "多语言配音版本核对｜一条视频多个语种·缺句超长静音一张表看清"
display_name_en: "Multi-language Dub Matrix Check"
description_zh: "多语言配音版本核对：同一条视频出英文、日文等多个语种配音版本后，对照同一份字幕逐句检查每个语种缺句、静音、超出时间槽和采样率不一致，汇总成一张对照表，只测量不改音频不联网。"
description_en: "Multi-language dub matrix check: line several language versions of one video up against the same SRT and see, in one table, which lines are missing, silent, longer than the time slot, or recorded at a different sample rate. Offline, measure only."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["多语言配音版本核对", "视频多语种配音检查", "AI视频翻译配音检查", "视频出海配音交付", "多语种配音缺句检查", "配音译文太长怎么办", "视频翻译配音质检", "multilingual dubbing check", "video localization audio qa", "dubbed audio longer than original", "multi language voiceover delivery"]
---

# 多语言配音版本核对

![多语言配音版本核对：每个语种对照同一份字幕](assets/cover.png)

多语言配音版本核对是视频本地化交付前的自查技能：给做视频出海、课程多语种版本和短剧译制的人用，解决同一条视频配了好几个语种、却不知道每个语种缺了哪几句、哪几句比原片时间槽长、哪个版本采样率不一致的问题，把所有语种对照同一份字幕，逐句测量后汇成一张表。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

多语言配音版本核对 = 源字幕 + 每个语种一个逐句配音文件夹 → `voice_langs.py check` 逐句测量有声长度并和字幕时间槽比较 → 一张表看清每个语种缺句、静音、超长、偏短和采样率 → 只回去处理表里标出来的那几处；脚本本身只读写本地文件，不联网。

## 为什么要把所有语种放在一张表里核对

2026 年 12 月 15 日 ElevenLabs 发布 Dubbing v2.5，官方称支持 90 多种语言；12 月 17 日又发布首个口型同步模型 Eleven Lipsync，并说明新音频里每位说话者的台词时长要和原片保持一致。视频出海、课程多语种版本、短剧译制的共同难题是：同一条视频一次出好几个语种，每个语种的译文长短不同，缺句、静音和超长很容易混在一堆文件夹里。本技能把所有语种放进同一张矩阵，哪个语种的第几句有问题一眼可见，也方便发给翻译或配音同事逐语种返工。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做视频出海的运营 | 一条产品视频出英文、日文、西班牙文三个版本，交付前核对每个版本是否齐全 |
| 做课程多语种版本的老师 | 同一门课的字幕对应多个语种逐句配音，核对哪句比原片长 |
| 做短剧译制的团队 | 每集多个语种，按语种列出需要返工的句子 |
| 剪辑师 | 拼轨之前先确认各语种采样率一致、没有静音文件 |
| 项目负责人 | 留一份“每个语种合格多少条、待处理多少条”的汇总记录 |

和同类技能的分工：voice-slot-fit 逐句核对**单个语种**的时长；voice-batch-audit 检查**单批**逐句文件的缺号和异常；quips-video-translation-dubbing 负责把视频译制出配音；**多语言配音版本核对一次比较多个语种文件夹，输出按语种汇总的矩阵**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 源字幕 `cues.srt`（UTF-8 标准 SRT，时间槽以它为准） | `matrix.csv`：一行一句、每个语种三列（状态、有声秒、比值） |
| 语言目录 `langs/`，每种语言一个子文件夹（文件夹名就是语种标签），里面是 `001.wav`、`002.wav` 这样按字幕序号命名的逐句配音 | `lang_summary.csv`、`redo_by_lang.txt`、`report.md` |

## 规则说明

1. 文件按名字里的第一个数字对应字幕序号（001.wav、line_2.wav、3-hello.wav 都可以）。
2. 有声长度是首尾两个超过阈值（默认 -45 dBFS）的 10 毫秒帧之间的长度，文件头尾的静音不计。
3. 比值 = 有声长度 ÷ 源字幕时间槽。高于 1 加容差（默认 15%）为“超长”，低于 1 减容差为“偏短”，在范围内为“OK”。
4. 找不到对应编号的文件为“缺”，整个文件没有超过阈值的声音为“空”。
5. 各语种文件夹的采样率不一致时，报告里会列出所有出现过的采样率，拼轨前统一。
6. 不同语种的译文本来就长短不一：偏短不一定是问题，超长才可能撞到下一句，请按用途自己判断。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_langs.py selftest
python3 scripts/voice_langs.py demo -o langs_demo
python3 scripts/voice_langs.py check langs_demo/cues.srt langs_demo/langs -o langs_out
python3 scripts/voice_langs.py verify langs_demo/cues.srt langs_demo/langs langs_out
```

看汇总和待处理清单：

```bash
cat langs_out/report.md
cat langs_out/redo_by_lang.txt
```

示例里的配音文件是合成的音调，只用来演示流程。正式使用：先看账号里有哪些角色，没有就先创建（本人或已获授权的录音）：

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

把自己的字幕和各语种文件夹放进来核对（各语种的逐句配音由你按自己的流程生成，生成时按账号规则计费）：

```bash
python3 scripts/voice_langs.py check 原片字幕.srt 各语种文件夹 -o langs_out --tolerance 0.2
python3 scripts/voice_langs.py verify 原片字幕.srt 各语种文件夹 langs_out --tolerance 0.2
```

## 分步工作流

![多语言配音版本核对工作流](assets/workflow.png)

1. **准备**：定稿的源字幕，每个语种一份译文，逐句生成各语种配音，按字幕序号命名。
2. **分文件夹**：每个语种一个子文件夹，文件夹名写语种，例如 en、ja。
3. **check**：生成矩阵、汇总和待处理清单。
4. **返工**：按 `redo_by_lang.txt` 逐语种处理：缺的补配、空的重配、超长的缩短译文或调高 speed 后重配。
5. **verify**：重配后再 `check` 一次，`verify` 确认报告与文件一致。
6. **交付**：各语种合格后再拼轨、混音或交给后续工具。

命令清单见 `examples/notes.txt`，示例字幕文字见 `examples/script.txt`。

## 场景示例

**场景一：产品视频出三个语种。** 一条 6 句的产品视频配了 en、ja、es 三个版本。`check` 汇总显示 en 六句全部 OK，ja 有一句超长、一句缺文件，es 有一句是静音文件，并且 es 的采样率是 16000 而其他是 24000。运营只把这三处发给对应同事返工，其他语种直接交付。

**场景二：课程多语种版本。** 一门课每课 80 句字幕，配了两个语种。老师用 `--tolerance 0.25` 放宽容差，只关注真正会撞到下一句的超长行，`redo_by_lang.txt` 一份清单按语种发给翻译缩短译文，重配后用 `verify` 留档。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我看看各语种配音版本齐不齐” | `check` 源字幕和语言目录，给出汇总表 |
| “哪个语种哪几句比原片长” | 读取 `redo_by_lang.txt` 和 `matrix.csv`，按语种列出超长行 |
| “把超长的几句重配” | 按清单用官方客户端逐句重配（会先说明要计费），再核对 |
| “确认报告和文件一致” | `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_langs.py selftest
wrote /tmp/tmpqde2pclt（cues.srt 6 条字幕；langs/en、ja、es 三个语言文件夹的合成示例：ja 第5条超长且缺第6条，es 第4条是静音文件且采样率为 16000）
selftest ok

$ python3 scripts/voice_langs.py demo -o langs_demo
wrote langs_demo（cues.srt 6 条字幕；langs/en、ja、es 三个语言文件夹的合成示例：ja 第5条超长且缺第6条，es 第4条是静音文件且采样率为 16000）

$ python3 scripts/voice_langs.py check langs_demo/cues.srt langs_demo/langs -o langs_out
en：共6条 OK 6 超长 0 偏短 0 缺 0 空 0 采样率 24000
es：共6条 OK 5 超长 0 偏短 0 缺 0 空 1 采样率 16000
ja：共6条 OK 4 超长 1 偏短 0 缺 1 空 0 采样率 24000
需要处理 3 处；输出：langs_out/matrix.csv、lang_summary.csv、redo_by_lang.txt、report.md

$ python3 scripts/voice_langs.py verify langs_demo/cues.srt langs_demo/langs langs_out
字幕 6 条，语言 3 种，报告 6 行
核对通过：重新测量的结果与报告一致

$ cat langs_out/report.md
# 多语言配音版本核对报告

源字幕 6 条，语言 3 种：en、es、ja；容差 15%，阈值 -45 dBFS。

| 语言 | 字幕条数 | OK | 超长 | 偏短 | 缺 | 空 | 采样率Hz |
|---|---|---|---|---|---|---|---|
| en | 6 | 6 | 0 | 0 | 0 | 0 | 24000 |
| es | 6 | 5 | 0 | 0 | 0 | 1 | 16000 |
| ja | 6 | 4 | 1 | 0 | 1 | 0 | 24000 |

## 需要处理

- es 第4条 空（槽位3.00秒，有声0.00秒）：第四句的长度刚好合适。
- ja 第5条 超长（槽位3.20秒，有声4.14秒）：第五句比较长，需要留意。
- ja 第6条 缺（槽位2.00秒，有声-秒）：好，今天就到这里，再见。

## 采样率不一致

- 各语言文件夹的采样率不同（16000、24000 Hz），拼轨前请统一。

说明：只测量，不翻译、不改稿、不改音频；超长的行请缩短译文或调高 speed 后重配，再核对一遍。

$ cat langs_out/redo_by_lang.txt
es 第4条 空（槽位3.00秒，有声0.00秒）：第四句的长度刚好合适。
ja 第5条 超长（槽位3.20秒，有声4.14秒）：第五句比较长，需要留意。
ja 第6条 缺（槽位2.00秒，有声-秒）：好，今天就到这里，再见。
```

路径以你运行时的目录为准。示例配音文件是合成的音调，不是真实配音。

## 和常见做法的区别

| 对比项 | 逐个文件夹手动翻 | 单语种逐句时长检查 | 本技能 |
|---|---|---|---|
| 范围 | 凭记忆 | 一个语种 | 多个语种同一份字幕 |
| 输出 | 没有记录 | 一个语种的报告 | 矩阵 + 按语种汇总 + 返工清单 |
| 检查项 | 缺文件 | 时长比值 | 缺、空、超长、偏短、采样率 |
| 脚本是否联网 | 不涉及 | 不联网 | 不联网，只测量 |

## 常见问题（FAQ）

**视频多语种配音交付前要检查什么？**
至少看四件事：每个语种是否每句都有文件、有没有静音或损坏的文件、每句有声长度是否超过原字幕时间槽、各语种文件的采样率是否一致，本技能一次性列出这些。

**配音译文太长怎么办？**
`check` 会把超长的句子列进 `redo_by_lang.txt`；可以缩短译文，或者调高 speed 后重配，重配后再核对一遍。逐句建议 speed 可以用 voice-slot-fit 算。

**AI视频翻译配音怎么做质检？**
译制出各语种逐句配音后，先用本技能对齐字幕核对数量和时长，再回听被标出的几句；如果想核对读音，可再用 voice-risk-probe。

**不同语种的配音长度本来就不一样，会不会误报？**
会有。语种不同，同一句话的口语长度本来就不同，所以容差可以用 `--tolerance` 调，超长才需要优先处理，偏短多数不是问题。

**语言文件夹怎么命名？**
子文件夹名就是语种标签，写 en、ja、es 或“英语”“日语”都行，报告里原样显示；文件名里要有数字，对应字幕序号。

**不是 WAV 文件能检查吗？**
脚本只读标准 PCM WAV；MP3 或其他格式请先转成 WAV，再放进语言文件夹。

**这个技能要 Key 吗？**
`check`、`verify`、`demo` 不需要 Key，不联网；只有你自己用官方客户端生成各语种逐句配音时才需要 Key。

**能自动翻译字幕并配音吗？**
本技能只负责核对；翻译稿由你或翻译同事准备，配音可参考 quips-video-translation-dubbing。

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

- 脚本只测量，不翻译、不改稿、不改音频、不改字幕，也不判断译文是否准确。
- 有声长度靠音量阈值判断，背景噪声很大的文件可能测长偏大，可用 `--threshold` 调整。
- 只读 PCM WAV；语言目录里的文件按文件名里的第一个数字对应字幕序号，多个文件同号时取文件名排序靠前的一个。
- 示例数据是合成的音调，用于演示流程，不代表真实配音效果。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-slot-fit：单个语种逐句时长对齐检查
- voice-batch-audit：逐句配音文件批量检查
- quips-video-translation-dubbing：视频翻译配音
- quips-subtitle-translate-sheet：字幕翻译表格
- voice-length-budget：配音字数与时长预算

**关键词**：多语言配音版本核对、视频多语种配音检查、AI视频翻译配音检查、视频出海配音交付、多语种配音缺句检查、配音译文太长怎么办、multilingual dubbing check
