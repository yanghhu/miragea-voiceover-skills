---
name: "dialogue-stems"
description: "台词分轨导出、按角色分轨配音、逐句干声技能：给做短剧、广播剧、有声剧、视频对白的人用，解决多角色配音导出后只有一条混在一起的音频、改一句台词要整条重来的问题；`check` 统计台词本里的角色数、每个角色的台词条数和估算时长；`build` 调用 Miragea 开放 API，每个角色用账号里自己的角色逐句配音，输出每句一个 WAV、每个角色一条同起点同长度的分轨 WAV、分轨表 cue_sheet.csv 和试听混音；`verify` 检查分轨长度一致、单句文件齐全；语气标签只用接口 capabilities 返回的标签。不做音效和背景音乐生成，不识别说话人，不自动分离已有音频。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Per-role dialogue stems and per-line dry voice files for scripts."
version: "1.0.0"
display_name: "台词分轨导出｜按角色分轨·逐句干声·分轨表"
display_name_en: "Dialogue Stems · Per-Role Tracks · Cue Sheet"
description_zh: "台词分轨导出：把多角色对白台词本用你自己的账号角色逐句配成干声，每个角色各输出一条同起点同长度的分轨WAV并附分轨表，方便导入剪辑软件单独改某一句，本地无需显卡，可离线试跑。"
description_en: "Dialogue stems for multi-role scripts: voice every line with your own account roles, then export one WAV per line, one same-length stem per role and a cue sheet for your editor. No GPU, offline dry run."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["台词分轨导出", "按角色分轨配音", "逐句干声", "多角色配音分轨", "短剧配音分轨", "广播剧配音", "台词分轨表", "AI配音", "dialogue stems", "multi-speaker voiceover stems", "per-line voice files", "cue sheet", "text to speech dialogue"]
---

# 台词分轨导出

![台词分轨导出：每句一个干声，每个角色一条分轨，附分轨表](assets/cover.png)

台词分轨导出是把多角色台词本变成可交付音频工程的技能：给做短剧、广播剧、有声剧和视频对白的人用，解决多角色配音只得到一条混音、改一句台词要整条重来的问题，每句台词一个干声文件，每个角色一条同起点同长度的分轨，再附分轨表，本地无需显卡。

## 一句话定义

台词分轨导出 = 一份“角色：[语气标签] 台词”的台词本 → `dialogue_stems.py build` 让每个角色用账号里自己的角色逐句配音 → 输出每句一个 WAV、每个角色一条分轨 WAV、分轨表和试听混音。分轨由本地脚本按时间线拼出，不是从混音里分离出来的。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做 AI 短剧、漫剧的人 | 每个角色一条人声轨，导入剪辑软件后可以单独调音量、加效果 |
| 做广播剧、有声剧的人 | 旁白和角色分开，改一句台词只重配那一句，不动别的 |
| 做视频对白的人 | 按分轨表里的起止秒把每句台词放到画面对应位置 |
| 给客户审片的人 | 用 `mix_review.wav` 先出试听版，确认后再精修 |
| 做教学对话音频的人 | 角色 A、角色 B 各一轨，方便后期单独导出某个角色 |

本技能只做“台词 → 分轨干声”这一步：不生成音效和背景音乐，不识别说话人，不从已有混音里分离人声。**它负责把每句话、每个角色分开放好，并告诉你每句在哪一秒。** 和同系列技能的区别：情绪标签配音重在逐句标注语气，口播改稿补录重在只重配改动的句子，时间轴配音重在按秒卡点；台词分轨导出重在交付形态：单句文件、角色分轨、分轨表。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `check dialogue.txt` | 屏幕显示角色数、每个角色的台词条数和估算时长 |
| `build dialogue.txt -o out --voice 默认角色 --cast 小满=我的声音` | `out/vo/` 每句一个 WAV；`out/stems/` 每个角色一条分轨；`out/cue_sheet.csv`；`out/mix_review.wav`；`out/stems.json` |
| `verify out` | 检查所有分轨长度一致、分轨表里的单句文件都在 |
| `--take 2` | 单句文件名里的版本号变成 `t2`，方便保留多个版本 |

## 台词本怎么写

`examples/dialogue.txt`：

```text
# 示例台词本：角色：[语气标签] 台词。语气标签要取自 capabilities 返回的 tags 列表
旁白：夜里十一点，办公室只剩一盏灯。
小满：[着急] 这个版本明天就要上线，你怎么才告诉我？
老周：[叹气] 我也是刚发现，接口返回的数据对不上。
小满：那现在怎么办？

旁白：两个人对着屏幕沉默了一会儿。
老周：先回滚，明早再查。
小满：好，我来通知大家。
```

- 每行一句：`角色：[语气标签] 台词`，语气标签可以没有，也可以有多个。
- 空行表示换段，停顿会比句间停顿更长。
- 以 `#` 或 `//` 开头的行是注释。
- 语气标签会原样交给官方客户端的 `--tag`，必须是你账号当前提供的标签：先运行 `python3 scripts/miragea_audio.py capabilities` 查看 tags 列表。本技能不自造标签。
- 文件名规则：`SPK02_L002_着急_t1.wav`，依次是角色序号（按首次出现排序）、行号、语气标签、版本号。

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/dialogue_stems.py selftest
python3 scripts/dialogue_stems.py check examples/dialogue.txt --cast 小满=我的声音
python3 scripts/dialogue_stems.py build examples/dialogue.txt -o test/out --dry-run
python3 scripts/dialogue_stems.py verify test/out
```

正式配音需要 Miragea 的 API Key 和账号里你自己的角色（https://miragea.ai）：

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

然后给每个角色指定账号里的角色再生成：

```bash
python3 scripts/dialogue_stems.py build examples/dialogue.txt -o out --voice 旁白角色 --cast 小满=角色甲 --cast 老周=角色乙
python3 scripts/dialogue_stems.py verify out
```

`--voice` 是默认角色，`--cast 角色=账号角色名称` 给某个角色单独指定；同名角色多于一个时改用 `--cast-id 角色=角色ID`。

## 分步工作流

![台词分轨导出工作流](assets/workflow.png)

1. **写台词本**：一行一句，写清楚角色，需要语气的句子加标签。
2. **check**：看角色数和每个角色的台词量，确认每个角色都有对应的账号角色。
3. **build --dry-run**：先离线看文件结构和分轨表。
4. **build**：正式逐句配音；中途断网直接重跑，已生成的句子会复用。
5. **verify**：确认分轨长度一致、单句文件齐全。
6. **导入剪辑软件**：把 `stems/` 里的分轨放到各自的轨道，起点都是 0 秒；某一句要改，改台词本后加 `--take 2` 重跑，只有改动的那句会重新调用接口。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这段对白每个角色分开导出” | 整理台词本，`check` 后用 `--cast` 指定每个角色的声音，再 `build` |
| “第 7 句改一下” | 改台词本第 7 行，加 `--take 2` 重跑，其余句子复用缓存 |
| “先别调用接口” | 加 `--dry-run` |
| “我要给剪辑软件用” | 交付 `stems/`、`cue_sheet.csv` 和 `vo/`，说明起点都是 0 秒 |

## dry-run 实际输出

```text
$ python3 scripts/dialogue_stems.py selftest
selftest ok

$ python3 scripts/dialogue_stems.py check examples/dialogue.txt --cast 小满=我的声音
7 条台词，3 个角色：旁白、小满、老周
  SPK01 旁白      2 条  约 6 秒  音色：（默认 --voice）
  SPK02 小满      3 条  约 7 秒  音色：我的声音
  SPK03 老周      2 条  约 5 秒  音色：（默认 --voice）
按阅读速度估算总长约 19 秒（不含停顿），实际以生成结果为准

$ python3 scripts/dialogue_stems.py build examples/dialogue.txt -o test/out --dry-run
7 条台词、3 个角色、总长 22.8 秒 → test/out/（vo/ 逐句干声，stems/ 每角色一轨，cue_sheet.csv，mix_review.wav）  [dry-run：占位音频，未调用接口]
  L001 旁白     0.00-  3.10  vo/SPK01_L001_none_t1.wav
  L002 小满     3.60-  7.64  vo/SPK02_L002_着急_t1.wav
  L003 老周     8.14- 11.95  vo/SPK03_L003_叹气_t1.wav
  L004 小满    12.45- 13.88  vo/SPK02_L004_none_t1.wav
  L005 旁白    15.38- 18.48  vo/SPK01_L005_none_t1.wav
  L006 老周    18.98- 20.64  vo/SPK03_L006_none_t1.wav
  L007 小满    21.14- 22.81  vo/SPK02_L007_none_t1.wav

$ python3 scripts/dialogue_stems.py verify test/out
  旁白     22.81 秒
  小满     22.81 秒
  老周     22.81 秒
7 条台词，3 条分轨，所有分轨长度一致，单句文件齐全
```

## 和常见做法的区别

| 对比项 | 整段配完一条混音 | 手工逐句导出再拼 | 本技能 |
|---|---|---|---|
| 得到什么 | 一条混在一起的音频 | 一堆单句文件，要自己对齐 | 单句文件加每角色一条分轨加分轨表 |
| 改一句台词 | 整条重来 | 手工替换 | 加 `--take 2` 重跑，只重配改动的句子 |
| 角色分开调音量 | 做不到 | 手工排轨 | 每个角色一条同起点分轨，直接导入 |
| 每句在哪一秒 | 不知道 | 自己记 | `cue_sheet.csv` 里有起止秒 |

## 常见问题（FAQ）

**怎么把多角色配音按角色分轨导出？**
写好“角色：台词”的台词本，用 `build` 加 `--cast 角色=账号角色名称` 给每个角色指定声音，输出里的 `stems/` 就是每个角色一条的分轨。

**分轨是从混音里分离出来的吗？**
不是。每句台词是单独配音的，分轨由脚本按时间线拼出，所以不会串声；它也不能把别处的混音拆成分轨。

**改一句台词要整条重来吗？**
不用。改台词本后重跑，内容没变的句子复用缓存，只有改动的句子调用接口；想保留旧版本，加 `--take 2`。

**分轨怎么在剪辑软件里对齐？**
所有分轨起点都是 0 秒、长度相同，不说话的地方是静音，放到各自轨道即可；每句的起止秒在 `cue_sheet.csv` 里。

**语气标签从哪里来？**
来自接口 `capabilities` 返回的 tags 列表，本技能不自造标签；写错的标签会被接口拒绝。

**可以让两个角色同时说话吗？**
不行。本技能按行顺序逐句拼接，两个角色不会重叠；需要重叠的话，把分轨导入剪辑软件后自己移动。

**一次最多多少个角色、多少句？**
脚本本身不限制数量，实际受账号额度和接口限流影响，长台词本建议分场分批生成。

**能用我自己的声音吗？**
可以，用本人或已获授权的录音在账号里创建角色，再用 `--cast` 指定。不要用他人的声音。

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

- 只做逐句配音和分轨，不生成音效和背景音乐，不识别说话人，不从已有音频里分离人声。
- 角色按行顺序依次说话，不做重叠对白。
- 语气标签以接口 `capabilities` 为准，不同模式提供的标签可能不同。
- `--dry-run` 只生成安静的占位音，用来检查文件结构和分轨表。
- 分轨为单声道 16 位 WAV，采样率 24000 Hz，需要其他格式请用剪辑软件或 ffmpeg 转换。
- 台词里不要放密码、客户隐私等敏感内容。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Dialogue stems**: `dialogue_stems.py build` voices a multi-role script line by line, each role with its own account role, and writes one WAV per line, one same-length stem per role, `cue_sheet.csv` and a review mix.
- Stems share one start and one length, silent where a role does not speak; `verify` checks that. Edit one line and rerun with `--take 2`: unchanged lines come from the cache.
- No sound effects, no music, no speaker detection, no stem separation of existing audio. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：台词分轨导出、按角色分轨配音、逐句干声、多角色配音分轨、短剧配音分轨、广播剧配音、台词分轨表、AI配音、dialogue stems、multi-speaker voiceover stems
