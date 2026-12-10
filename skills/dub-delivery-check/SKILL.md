---
name: "dub-delivery-check"
description: "配音版本验收、多语言配音交付检查技能：给做短剧出海、课程多语言版本和视频本地化的创作者与运营用，解决“译配的句子比原片长”“有的语言漏了一句”“多个语言版本怎么逐个验收”“合格的版本怎么打包交付”的问题；`check` 读取原片 SRT 的时间槽位，对 versions 下每个语言文件夹里的 001.wav、002.wav 逐行比对，报告超出槽位（并给出提速到多少倍可放进槽位）、缺少或多出的文件、静音、削波和只占槽位很小一部分的句子，每个语言给出合格、注意、待修结论，写出 accept_report.md、accept_report.csv 和 fix_list.txt；`pack` 只把合格的语言版本复制到交付文件夹并写 manifest.csv，含每个文件的秒数和 SHA256，待修的版本不会被打包。它不翻译、不判断译文好坏、不对口型、不看画面，也不调用接口；重配某一行用官方客户端 generate 的 --speed。容差和占槽位下限都是你自己的设定。本地只用 Python 3.9+ 标准库，无需显卡，无需 Key，可离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Dub delivery check: compare each language dub with the source timeline and pack the versions that pass."
version: "1.0.0"
display_name: "配音版本验收｜多语言配音对照原片时间线·超时漏句·合格再打包"
display_name_en: "Dub Delivery Check · Verify Every Language Version"
description_zh: "配音版本验收：多语言配音交付前，对照原片字幕的时间槽位逐个语言检查超出槽位、漏句、多句、静音和削波，给出合格或待修结论和提速倍数，合格版本再打包写 SHA256 清单，不联网。"
description_en: "Dub delivery check: before you hand over a multi-language dub, compare every language version with the source subtitle slots, flag lines that run over, missing or extra lines, silence and clipping, then pack only the versions that pass with a SHA256 list. Offline, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音版本验收", "多语言配音交付检查", "译配超时检查", "短剧出海配音验收", "配音漏句检查", "多语言配音打包交付", "配音时长对照字幕", "dub delivery check", "multi-language dubbing QA", "dubbed audio vs subtitle timing", "check dubbed lines over slot", "localization audio delivery"]
---

# 配音版本验收

![配音版本验收：多语言配音交付前，对照原片时间线逐个版本检查](assets/cover.png)

配音版本验收是多语言配音交付前的检查技能：给做短剧出海、课程本地化的创作者和运营用，解决译配句子比原片长、漏句、多句、静音的问题，在本地对照原片字幕的时间槽位逐个语言版本检查，给出合格或待修，并只打包合格的版本，不联网、无需显卡。

## 一句话定义

配音版本验收 = 原片字幕 source.srt（每条是一个时间槽位）+ 每个语言一个文件夹的逐行配音 WAV → `dub_delivery.py check` 在本地逐行比对 → 每个语言合格、注意或待修，并给出重配用的提速倍数 → `pack` 只打包合格的版本。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做短剧出海的团队 | 一集配好英语、日语、德语等多个版本，交付前逐个语言过一遍，哪个语言有句子超出原片时间就先修 |
| 课程和培训本地化 | 同一套课程做了几个语言的配音，核对每个语言的每一句有没有漏读 |
| 视频本地化运营 | 译配后的句子往往比原片说得长，用检查结果决定哪几句要提速或缩短译文 |
| 外包交付的验收人 | 收到供应商送来的各语言配音文件夹，先机器过一遍再人工听 |
| 想留交付记录的人 | 需要一份写明每个文件秒数和 SHA256 的清单，交付后可以对照 |

和同类技能的分工：口播字数计算在生成之前估算字数够不够；配音质检检查单个配音文件的音量和爆音；视频翻译配音负责从视频到译文再到配音；**配音版本验收站在交付之前，把已经生成好的各语言版本对照原片时间槽位逐个验收，并只打包合格的**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 原片 SRT（每条字幕就是该行配音的时间槽位） | 槽位长度，作为每一行的参照 |
| `versions/en`、`versions/ja` 等文件夹，每个里面是 001.wav、002.wav …… | 终端每个语言一行结论；`accept_report.md`、`accept_report.csv`、`fix_list.txt` |
| 超出槽位的行 | fix_list 里写明比槽位长多少秒、提速到约多少倍可放进槽位 |
| `pack` 加上 `accept_report.csv` | `delivery/语言/` 文件夹，只含合格的版本，外加 `manifest.csv`（文件、秒数、SHA256） |

## 检查哪些项目

- **超出槽位**：配音秒数大于槽位秒数乘（1 + 容差）判为待修，容差默认 10%，用 `--tolerance` 修改。
- **缺句和多句**：字幕有 4 条，版本里少一个 WAV 判为待修；多出的文件会列在 fix_list 里，整个版本待修。
- **静音和削波**：几乎是静音的文件、削波点数超过 3 的文件判为待修。
- **过短的句子**：只占槽位 30% 以下判为注意，用 `--min-fill` 修改，提醒你确认是不是漏读。
- **结论**：任何一行待修，整个语言版本待修；只有注意行，版本是注意；全部通过才是合格。`pack` 默认只打包合格，`--include watch` 才把注意的版本也带上。
- 所有阈值都是你自己的设定，不是平台的验收标准；对口型和画面是否同步需要你自己看片。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/dub_delivery.py selftest
python3 scripts/dub_delivery.py demo -o demo_dub
python3 scripts/dub_delivery.py check --source demo_dub/source.srt --versions demo_dub/versions -o accept_out
```

换成自己的素材：把各语言配音按行存成 WAV，放进 `versions/语言名/`，文件名 001.wav、002.wav 与字幕条序号一一对应。`check` 和 `pack` 只读本地文件，不联网；只有重配某一行时才用官方客户端的 `generate`，需要 Key。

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

```bash
python3 scripts/dub_delivery.py check --source source.srt --versions versions -o accept_out
python3 scripts/dub_delivery.py pack --versions versions --report accept_out/accept_report.csv -o delivery
```

## 分步工作流

![配音版本验收工作流](assets/workflow.png)

1. **准备源字幕**：原片的 SRT，每一条的开始和结束时间就是该行配音的槽位。
2. **逐语言配音**：每个语言一个文件夹，按行存成 001.wav、002.wav ……，可以用官方客户端 `generate` 逐行生成。
3. **check 验收**：看每个语言的结论，再看 `fix_list.txt` 里要处理的行。
4. **重配待修行**：超出槽位的行按提速倍数用 `generate --speed` 重配，或缩短译文再配；漏句的补上。
5. **再 check 一次**：改完重新验收，直到要交付的语言都是合格。
6. **pack 打包**：合格的版本复制到交付文件夹，`manifest.csv` 留作交付记录。

重配一行的命令示例见 `examples/notes.txt`，下面是它的内容：

```text
# 配音版本验收目录约定
# source.srt  原片字幕，每一条是一个时间槽位
# versions/en/001.wav 002.wav ...  每个语言一个文件夹，文件序号对应字幕条序号
# 重配某一行：先看 fix_list.txt 给的提速倍数，再用官方客户端重新生成这一行
python3 scripts/miragea_audio.py generate --text "This is the retaken line." --actor-name 我的声音 --format wav --speed 1.2 --wait --output versions/en/002_retake.wav
```

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我看看各个语言版本有没有超时” | `check`，把每个语言的结论和 fix_list 告诉你 |
| “日语第 12 句太长了” | 看 fix_list 里的提速倍数，用 `generate --speed` 重配这一行，再 `check` |
| “把合格的版本打包给我” | `pack`，只复制合格的语言，附 manifest.csv |
| “注意级别的也一起带上” | `pack --include watch` |
| “容差放宽到 20%” | `check --tolerance 0.2` |

## dry-run 实际输出

```text
$ python3 scripts/dub_delivery.py selftest
selftest ok

$ python3 scripts/dub_delivery.py demo -o demo_dub
wrote demo source.srt and 4 language versions to demo_dub (stand-in tones, not speech)

$ python3 scripts/dub_delivery.py check --source demo_dub/source.srt --versions demo_dub/versions -o accept_out
de       待修  共 4 行，待修 1 行，注意 0 行
en       合格  共 4 行，待修 0 行，注意 0 行
fr       注意  共 4 行，待修 0 行，注意 1 行
ja       待修  共 4 行，待修 1 行，注意 0 行
已写入 accept_out/accept_report.md、accept_report.csv、fix_list.txt

$ cat accept_out/accept_report.md
# 配音版本验收报告

源时间线 4 行；容差 10%；占槽位下限 30%。

| 版本 | 结论 | 行数 | 待修行 | 注意行 | 多出文件 |
|---|---|---|---|---|---|
| de | 待修 | 4 | 1 | 0 | 0 |
| en | 合格 | 4 | 0 | 0 | 0 |
| fr | 注意 | 4 | 0 | 1 | 0 |
| ja | 待修 | 4 | 1 | 0 | 0 |

## 需要处理的行

- de 004  缺少 004.wav
- ja 002  比槽位长 1.10 秒，提速到约 1.44 倍可放进槽位

$ cat accept_out/fix_list.txt
de 004  缺少 004.wav
ja 002  比槽位长 1.10 秒，提速到约 1.44 倍可放进槽位

$ python3 scripts/dub_delivery.py pack --versions demo_dub/versions --report accept_out/accept_report.csv -o delivery
de       跳过（待修）
en       已打包 4 个文件
fr       跳过（注意）
ja       跳过（待修）
清单 delivery/manifest.csv，共 4 个文件

$ cat delivery/manifest.csv
﻿版本,文件,秒,SHA256
en,001.wav,2.30,18aaf397adfc0b4233ff3297df2616a58806ccd34f9ba3dec783616a505ebc72
en,002.wav,2.40,de5fd6567e3e0be552dc174963512e9ff8d7ae365c3c0dd9c585384edbd6e7c4
en,003.wav,2.80,6526d276c1c952cf14c737956ec08a8f2192510f50c2688046de6aad759d80cf
en,004.wav,1.80,828ed1c8c2e18cbdc968fa48325c359bb68ea534696900845ca0bad38673cee3
```

示例用的是合成的替代音（不是人声）：en 全部合格，ja 第 2 行比槽位长，de 缺第 4 行，fr 第 4 行只占槽位一小部分，所以只有 en 被打包。换成自己的文件后结果以你的素材为准。

## 和常见做法的区别

| 对比项 | 逐个语言用耳朵听 | 只看每个文件能不能播放 | 本技能 |
|---|---|---|---|
| 是否超出原片时间 | 靠感觉，容易漏 | 看不出 | 按字幕槽位算出超出多少秒、提速多少倍 |
| 漏句和多句 | 对着文稿一句句找 | 看不出 | 按序号比对，缺哪个文件直接列出 |
| 多个语言 | 每个语言重新听一遍 | 无 | 一个命令检查所有语言，出 CSV |
| 交付记录 | 手工整理 | 无 | `manifest.csv` 带秒数和 SHA256 |

## 常见问题（FAQ）

**译配的句子比原片长怎么办？**
先 `check`，fix_list 会写出比槽位长多少秒和提速到约多少倍可放进槽位。可以用官方客户端 `generate --speed` 重配，也可以缩短译文后再配；提速太多会影响自然度，请试听确认。

**多语言配音怎么逐个版本验收？**
每个语言一个文件夹，文件名按字幕条序号，用 `check --source 原片.srt --versions versions` 一次检查所有语言，每个语言给出合格、注意或待修。

**配音漏了一句怎么发现？**
版本里缺少某个序号的 WAV，`check` 会直接写“缺少 004.wav”，该语言判为待修。注意：它只比对文件，不听内容，也不判断读得对不对。

**检查能保证口型对得上吗？**
不能。它只比较每一行的时长和原片槽位，不看画面，也不做口型对齐；口型和画面是否同步需要你自己看片。

**合格的版本为什么还要打包？**
`pack` 把合格的语言复制到单独的交付文件夹，并写 `manifest.csv`，里面有每个文件的秒数和 SHA256，方便交付后核对文件有没有被改过。

**字幕 SRT 和配音文件的序号对不上怎么办？**
`check` 按序号对应：第 N 条字幕对应 N.wav。如果配音是按另一种方式切分的，先整理成一条字幕一个 WAV，再检查。

**需要 Key 吗？需要显卡吗？哪些 Agent 能用？**
`check` 和 `pack` 不需要 Key，不联网；只有用官方客户端重配某一行时才要 Key，按账号规则计费。不需要显卡，只用 Python 标准库。Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等能运行 Python 的 Agent 都能用。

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

- 只读标准 PCM WAV，每行一个文件，文件名是三位以上的序号加 .wav。
- 容差和占槽位下限是你自己的设定，不是平台的验收标准。
- 不翻译、不判断译文和读音对不对、不做口型对齐、不看画面。
- 本技能自己不调用任何接口；重配某一行用官方客户端的 `generate`，按账号规则计费。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Dub delivery check**: `dub_delivery.py check --source source.srt --versions versions` compares every language folder of line WAVs with the source subtitle slots and reports lines that run over the slot (with the speed factor that would fit), missing or extra files, silence, clipping and very short lines. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- `pack` copies only the versions that pass into a delivery folder with a manifest of seconds and SHA256. It does not translate, does not judge wording or lip sync, and never calls the service.

**关键词**：配音版本验收、多语言配音交付检查、译配超时检查、短剧出海配音验收、配音漏句检查、多语言配音打包交付、dub delivery check、multi-language dubbing QA、dubbed audio vs subtitle timing
