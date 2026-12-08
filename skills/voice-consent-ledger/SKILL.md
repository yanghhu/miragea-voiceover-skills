---
name: "voice-consent-ledger"
description: "配音授权台账、声音授权记录、AI配音合规台账技能：给用多个角色配音、用别人音色或自己克隆音色做视频的团队和个人用，解决“配完音说不清每个声音是谁授权的”“授权过期了还在用”“交付时拿不出记录”的问题；`template` 生成台词文件和授权清单模板；授权清单每个角色一行，记录音色、声音所有人、授权依据、用途范围、有效期和凭证文件名；`check` 在配音前检查：台词里的角色没有授权记录、字段为空、有效期已过，都会报错并拦下；`build` 通过后才逐句调用接口，按角色音色配音，输出分角色音轨、`mix.wav`、`ledger.csv` 台账（含每条音轨的 SHA256）、`consent_summary.md` 授权摘要和 `ai_label.txt` AI 标识文案；`verify` 在交付前核对音频文件有没有在 build 之后被改动。只记录你填写的内容，不核验授权真伪，不是法律意见，也不改变任何人的声音。本地只用 Python 3.9+ 标准库，无需显卡，`--dry-run` 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Voice consent ledger: consent check before voicing, ledger CSV, consent summary, AI label text, SHA-256 verify."
version: "1.0.0"
display_name: "配音授权台账｜声音授权记录·配音前检查·AI标识文案"
display_name_en: "Voice Consent Ledger · Check Before You Voice"
description_zh: "配音授权台账：给每个配音角色记下声音所有人、授权依据、用途和有效期，缺记录或已到期就拦下，配音后导出台账CSV、授权摘要和AI标识文案，用SHA256核对音轨文件，无需显卡。"
description_en: "Voice consent ledger: record the owner, basis, scope and expiry of every voice in a dub, block lines whose consent is missing or expired, then export a ledger CSV, a consent summary, an AI label text and SHA-256 hashes of each voice track. No GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音授权台账", "声音授权记录", "AI配音合规", "AI配音授权书", "声音授权管理", "配音交付台账", "AI生成声音标识", "voice consent ledger", "AI voice consent record", "voice licensing log", "AI dubbing compliance", "voiceover audit trail"]
---

# 配音授权台账

![配音授权台账：每个角色先记授权，检查通过再配音，导出台账和 AI 标识文案](assets/cover.png)

配音授权台账是在配音前后留下授权记录的技能：给多角色配音、使用他人授权音色或自己克隆音色的创作者和团队用，解决说不清每个声音是谁授权的、授权过期还在用、交付时拿不出记录的问题，先登记每个角色的声音所有人和有效期，检查通过才配音，再导出台账、授权摘要和 AI 标识文案，无需显卡。

## 一句话定义

配音授权台账 = 授权清单 `consent.txt`（每个角色一行）+ 台词文件 → `voice_ledger.py check` 拦下缺记录或已到期的角色 → `voice_ledger.py build` 按角色音色配音并写出 `ledger.csv`、`consent_summary.md`、`ai_label.txt` → `voice_ledger.py verify` 交付前核对音频没有被改。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 短视频团队 | 几个角色轮流配音，其中有真人授权给你们的音色，要留一份谁授权、用在哪、到哪天的记录 |
| 有声内容制作人 | 用自己克隆的声音做系列节目，客户要求交付时附上声音来源说明 |
| 门店、企业新媒体 | 员工把自己的声音授权给公司账号配音，需要定期查有没有过期 |
| 外包配音交付 | 交付音频时同时给甲方台账和每条音轨的文件指纹，日后好对照 |
| 担心授权过期的人 | 同一个授权音色长期反复使用，想在配音前先自动检查有效期 |

和同类技能的分工：配音质检检查的是音量、爆音、静音；配音核对检查的是读得对不对；**配音授权台账管的是“这个声音有没有授权、写在哪里”**，是配音前后的一层记录。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `script.txt`：每行 `[角色] 台词` | `audio/角色名.wav`：每个角色一条音轨；`mix.wav`：按台词顺序拼好的整段 |
| `consent.txt`：每个角色一行授权记录 | `ledger.csv`：每句台词一行，带音色、声音所有人、授权依据、用途、有效期、凭证文件名和音轨 SHA256 |
| `check` / `build` 时的检查日期 | `consent_summary.md`（授权摘要表）、`ai_label.txt`（AI 标识文案）、`info.json` |

## 文件格式

授权清单 `consent.txt`，字段用 `|` 分隔，`#` 开头是注释：

```text
# 授权清单：每行一个角色，用 | 分隔
# 角色 | 音色（账号里的角色名称，或 id:角色ID） | 声音所有人 | 授权依据 | 用途范围 | 有效期至 | 凭证文件
旁白 | 我的声音 | 本人 | 本人 | 账号自有视频的旁白 | 长期 | 无
店长 | id:YOUR_ACTOR_ID | 张三 | 书面授权 | 门店短视频配音 | 2027-12-31 | consent_zhangsan.pdf
```

- 音色写账号里的角色名称，或 `id:` 加角色 ID。
- 授权依据写你实际有的依据，比如“本人”“书面授权”；没有凭证文件就写“无”，但非本人授权建议留存书面文件。
- 有效期写 `YYYY-MM-DD` 或 `长期`。

台词文件 `script.txt`：

```text
[旁白] 欢迎来到本周的门店新品介绍。
[店长] 这款手冲咖啡豆，这周到店就能试喝。
```

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_ledger.py selftest
python3 scripts/voice_ledger.py check examples/script.txt --consent examples/consent.txt
python3 scripts/voice_ledger.py build examples/script.txt --consent examples/consent.txt -o test --dry-run
cat test/ledger.csv
cat test/consent_summary.md
python3 scripts/voice_ledger.py verify test
```

换成自己的授权清单和台词：真实配音要调用接口，需要 Key 和账号里你自己的角色。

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
python3 scripts/voice_ledger.py template -o my_ledger
python3 scripts/voice_ledger.py check my_ledger/script.txt --consent my_ledger/consent.txt
python3 scripts/voice_ledger.py build my_ledger/script.txt --consent my_ledger/consent.txt -o ledger_out
python3 scripts/voice_ledger.py verify ledger_out
```

## 分步工作流

![配音授权台账工作流](assets/workflow.png)

1. **template**：生成台词文件和授权清单模板，替换成自己的角色。
2. **填授权**：每个角色一行，写清音色、声音所有人、授权依据、用途范围、有效期和凭证文件名；凭证文件放在授权清单旁边。
3. **check**：改到没有“错误”为止；“提醒”逐条看，比如凭证文件找不到。
4. **build**：检查通过才会调用接口，按角色音色逐句配音，写出音轨、台账和摘要。
5. **看台账**：打开 `ledger.csv` 和 `consent_summary.md`，确认每个角色的信息是你填的那一份。
6. **verify**：交付前再核对一次，音频文件被改过会报出文件名。
7. **标注**：把 `ai_label.txt` 的文案按平台规则放进标题、简介或画面，具体写法以平台规则为准。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “给这个配音建一份授权台账” | `template`，帮你填 `consent.txt`，再 `check` |
| “这个音色的授权过期了没有” | `check 台词文件 --consent 授权清单` |
| “按下个月 1 号的日期检查一下” | `check ... --on 日期` |
| “配完音导出交付用的记录” | `build`，把 `ledger.csv` 和 `consent_summary.md` 一起交付 |
| “交付前确认音频没动过” | `verify 输出目录` |
| “先别联网” | `build --dry-run` |

## dry-run 实际输出

```text
$ python3 scripts/voice_ledger.py selftest
提醒：角色「乙」的凭证文件 a.pdf 不在授权清单旁边，台账只记录文件名，请自己确认它存在
2 句、2 个角色 → /tmp/tmpcs9dk06i/o/audio/*.wav + mix.wav + ledger.csv + consent_summary.md + ai_label.txt  [dry-run：占位提示音，未调用接口]
核对通过：3 个音频文件与 build 时一致
  已被改动：mix.wav
核对未通过：1 个文件与 build 时不一致，台账里的 SHA256 需要重新 build
selftest ok

$ python3 scripts/voice_ledger.py check examples/script.txt --consent examples/consent.txt
3 句台词，2 个角色（店长、旁白），授权清单 2 行
  提醒：角色「店长」的凭证文件 consent_zhangsan.pdf 不在授权清单旁边，台账只记录文件名，请自己确认它存在
检查通过：每个角色都有未过期的授权记录（有 1 条提醒）

$ python3 scripts/voice_ledger.py build examples/script.txt --consent examples/consent.txt -o test --dry-run
提醒：角色「店长」的凭证文件 consent_zhangsan.pdf 不在授权清单旁边，台账只记录文件名，请自己确认它存在
3 句、2 个角色 → test/audio/*.wav + mix.wav + ledger.csv + consent_summary.md + ai_label.txt  [dry-run：占位提示音，未调用接口]

$ cat test/ledger.csv
﻿行号,角色,音色,声音所有人,授权依据,用途范围,有效期至,凭证文件,字数,该角色音轨SHA256
1,旁白,我的声音,本人,本人,账号自有视频的旁白,长期,无,13,7bac15ccbcea577e64cc7d64946da5f39ac8a80f9b00069a4b428051f34d4641
2,店长,id:YOUR_ACTOR_ID,张三,书面授权,门店短视频配音,2027-12-31,consent_zhangsan.pdf,15,c89cc622386350247e2d794a7567ae04fc8711f82edc01c48e8e0bd1bd752176
3,旁白,我的声音,本人,本人,账号自有视频的旁白,长期,无,13,7bac15ccbcea577e64cc7d64946da5f39ac8a80f9b00069a4b428051f34d4641

$ cat test/consent_summary.md
# 授权摘要

| 角色 | 声音所有人 | 授权依据 | 用途范围 | 有效期至 | 凭证文件 | 句数 |
|---|---|---|---|---|---|---|
| 旁白 | 本人 | 本人 | 账号自有视频的旁白 | 长期 | 无 | 2 |
| 店长 | 张三 | 书面授权 | 门店短视频配音 | 2027-12-31 | consent_zhangsan.pdf | 1 |

用途范围以上表为准；超出范围使用前请重新取得授权。台账只记录你填写的内容，不核验授权真伪。

dry-run：音频是占位提示音，没有调用接口。

$ python3 scripts/voice_ledger.py verify test
核对通过：3 个音频文件与 build 时一致
```

dry-run 的音频是占位提示音，台账里的 SHA256 只对占位音频有意义；真实配音以带 Key 的 `build` 结果为准。

## 和常见做法的区别

| 对比项 | 表格里手工登记 | 合同文件夹 | 本技能 |
|---|---|---|---|
| 配音前检查 | 靠记性 | 没有 | `check` 缺记录、已到期直接拦下 |
| 与音频对应 | 要自己对 | 文件与音频分开存放 | 台账每行带该角色音轨的 SHA256 |
| 交付前核对 | 没有 | 没有 | `verify` 报出被改动的文件 |
| 标识文案 | 每次重写 | 没有 | 随台账生成 `ai_label.txt` |

## 常见问题（FAQ）

**AI 配音用别人的声音需要授权吗？**
使用他人声音通常需要对方同意，具体范围和要求以法律法规和平台规则为准；本技能只帮你把已经取得的授权记录下来，不判断是否合法。

**声音授权记录要写哪些内容？**
常见的是：声音所有人、授权依据、用途范围、有效期、凭证文件。本技能的授权清单就是这七个字段；你的实际情况请按自己的合同和平台要求补充。

**授权过期了还能配音吗？**
`check` 和 `build` 会拒绝运行并指出是哪个角色；续期或重新取得授权、更新有效期后再配音。

**自己克隆的声音也要登记吗？**
建议登记，授权依据写“本人”，这样台账里每个声音都有来源；是否需要对外说明，看交付对象和平台要求。

**台账能证明授权是真的吗？**
不能。它只记录你填写的内容，凭证文件的真伪需要你自己核对；它不是法律意见。

**ledger.csv 里的 SHA256 有什么用？**
它是该角色音轨文件的指纹，交付后文件被改动，`verify` 会报出来，方便和交付时的台账对照。

**AI 生成内容标识怎么写？**
`ai_label.txt` 给了一句通用文案，发布时按平台要求在标题、简介或画面里标注，具体写法以平台规则为准。

**需要显卡吗？哪些 Agent 能用？**
不需要显卡，只跑 Python 标准库。Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等能运行 Python 的 Agent 都能用。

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

- 只记录你填写的授权信息，不核验真伪，不判断是否合法，不是法律意见。
- 不识别声音是谁的，不做声纹比对，不改变任何人的声音。
- 授权有效期只按你填的日期和检查日期比较；检查日期默认是运行当天，可用 `--on` 指定。
- 凭证文件只记录文件名，脚本不读取内容，也不上传。
- 一个角色只对应一行授权记录；同一角色在不同用途下授权不同，请拆成不同角色名。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voice consent ledger**: `voice_ledger.py check` compares a `[role] line` script with a consent list (voice, owner, basis, scope, valid-until, evidence file name) and stops when a role has no record or its consent has expired; `build` then voices every line with the role's voice and writes per-role tracks, `mix.wav`, `ledger.csv` (with SHA-256 per track), `consent_summary.md` and `ai_label.txt`; `verify` reports files changed after the build. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- It records what you enter. It does not verify that a consent is genuine, is not legal advice and does not identify voices.

**关键词**：配音授权台账、声音授权记录、AI配音合规、AI配音授权书、声音授权管理、AI生成声音标识、voice consent ledger、AI voice consent record、AI dubbing compliance
