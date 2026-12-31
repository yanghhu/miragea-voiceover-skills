---
name: "subtitle-privacy-mask"
description: "字幕隐私信息打码、视频字幕发布前手机号身份证号怎么遮住、语音转文字字幕里的银行卡号邮箱怎么批量打码的文字技能：给做口播、客服培训、访谈和直播回放字幕的人用，解决“字幕里带着客户手机号、证件号，发布或交给第三方前通读容易漏”的风险；`scan` 按格式找出手机号、身份证号、银行卡号（Luhn 校验）、邮箱和口述数字串，报告只写打码预览，不写完整号码；`fix` 换成 [手机号] 这样的固定占位符或实心方块，写出 `masked.srt`，所有起止时间不变；`verify` 核对已无命中。只按格式匹配，找不到姓名和住址，不是合规检查，发布前请通读；本地只用 Python 3.9+ 标准库，无需显卡，不联网。Mask phone and ID numbers in subtitles."
version: "1.0.0"
display_name: "字幕隐私信息打码｜发布前遮住手机号身份证号等"
display_name_en: "Subtitle Privacy Mask"
description_zh: "字幕隐私信息打码：发布前把字幕里的手机号、身份证号、银行卡号、邮箱和口述数字串找出来，报告只显示打码预览，再换成固定占位符，时间轴不变，原文件不改，不是合规检查，发布前请通读。"
description_en: "Subtitle privacy masker for SRT: before publishing, find mobile numbers, ID card numbers, bank card numbers, e-mail addresses and spoken digit strings, show them only in masked form in every report, then replace them with solid placeholders or block characters. Timestamps stay unchanged and the input file is never modified. Pattern matching only, it cannot find names or addresses and is not a compliance check. Runs offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["字幕隐私信息打码", "视频字幕发布前手机号身份证号怎么遮住", "语音转文字字幕银行卡号邮箱批量打码", "字幕脱敏", "访谈字幕隐私检查", "客服录音字幕脱敏", "字幕手机号打码", "subtitle privacy mask", "redact phone numbers in SRT", "mask PII in subtitles"]
---

# 字幕隐私信息打码

![字幕隐私信息打码：发布前遮住手机号身份证号等](assets/cover.png)

字幕隐私信息打码是给做口播、客服培训、访谈和直播回放字幕的人用的文字技能：解决字幕里带着手机号、身份证号、银行卡号、邮箱，发布或交给第三方前通读容易漏的风险，先按格式逐条找出来，报告里只显示打码预览，再换成固定占位符，时间轴一律不变，原文件一字不改，只按格式匹配，不是合规检查。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。打码字幕本身不需要 Key，只有用官方客户端把音频识别成字幕时才需要。

## 一句话定义

字幕隐私信息打码 = 一份 SRT 或 WebVTT + `subtitle_privacy.py scan` → `flags.csv`（哪一条、哪一类、打码后的预览）和 `report.md`；确认后 `fix` → `masked.srt`（命中处换成固定占位符）和 `changes.csv`；`verify` 核对已无命中、时间不变。脚本不联网，不改原字幕，报告里不写完整号码。它只按格式匹配，找不到姓名和住址，也不是合规检查。

## 为什么发布前要单独处理字幕里的隐私信息

客服培训、电话访谈、直播回放和课程答疑的录音里，常有人口头报手机号、核对证件号、念银行卡号，语音识别会把它们原样写进字幕。字幕几百条时，靠通读很容易漏；而字幕一旦发布或交给第三方，就很难收回。本技能先把疑似隐私信息逐条列出来，让你只需要确认和替换。

关于“怎么遮”：打码后的信息可能被还原，最稳妥的做法是用纯色块或固定占位符整体盖住，不要保留前后几位以外的线索。本技能默认整段换成占位符；报告里的预览也只保留前三位和后两位，且预览只用于核对，不要把报告当成可对外发布的文件。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做客服和销售培训的人 | 通话录音转成字幕后，发给新人学习前遮住客户号码 |
| 做访谈和纪录片的人 | 受访者口述联系方式，成片字幕里不应出现 |
| 做直播回放和课程的人 | 答疑环节观众报的手机号、邮箱不应进入公开字幕 |
| 做字幕外包和校对的人 | 交给第三方之前先自查，留一份打码后的版本 |

和同类技能的分工：subtitle-banned-words 找广告极限词；subtitle-name-consistency 找写法不一的名称；subtitle-acceptance-sheet 做交付前时间码体检；subtitle-repair 修复字幕格式问题。**字幕隐私信息打码解决的是字幕里的号码和邮箱：发布前找出来，只显示打码预览，再整体换成占位符。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一份 UTF-8 的 SRT 或 WebVTT 字幕文件 | `flags.csv`：条号、起始秒、类型、打码预览、校验说明 |
| 命令：`scan` 只扫、`fix` 打码、`verify` 核对、`demo` 示例、`transcribe` 识别 | `report.md`：各类数量和前 15 处预览 |
| 可选 `--style tag`（默认，换成占位符）或 `--style block`（实心方块） | `masked.srt`、`changes.csv`；原字幕不改 |

识别范围：11 位手机号（可带 86 前缀、空格或短横线）；18 位身份证号（核对校验位，不通过的也按疑似处理并写明）；13 到 19 位银行卡号（要求通过 Luhn 校验，普通长数字不会被误标）；邮箱；连续 11 位以上的中文口述数字（零一二三四五六七八九幺两）。已知限制：只按格式匹配，找不到姓名、住址、车牌和夹在多条字幕之间被拆开的号码；“一二三”这样短的数字不会标出。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/subtitle_privacy.py selftest
python3 scripts/subtitle_privacy.py demo -o pv_demo
python3 scripts/subtitle_privacy.py scan pv_demo/raw.srt -o pv_out
cat pv_out/flags.csv
python3 scripts/subtitle_privacy.py fix pv_demo/raw.srt -o pv_out
python3 scripts/subtitle_privacy.py verify pv_demo/raw.srt -o pv_out
cat pv_out/masked.srt
```

示例字幕是虚构的，号码都是虚构的。正式使用把示例换成你自己的文件：

```bash
python3 scripts/subtitle_privacy.py scan 我的字幕.srt -o pv_out
python3 scripts/subtitle_privacy.py fix 我的字幕.srt -o pv_out --style block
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
python3 scripts/subtitle_privacy.py scan 识别结果.srt -o pv_out
```

## 分步工作流

![字幕隐私信息打码工作流](assets/workflow.png)

1. **准备**：拿到字幕 SRT 或 WebVTT，确认是 UTF-8；原字幕只放在受控位置，不要和打码版混着发。
2. **scan 扫描**：看 `report.md` 知道每类有几处，打开 `flags.csv` 按条号核对。
3. **fix 打码**：默认换成 [手机号] 等占位符；想要视觉上是方块就加 `--style block`。
4. **通读抽查**：打开 `masked.srt`，通读命中的条目，确认句子仍然通顺；再人工找一遍姓名、住址、车牌。
5. **verify 核对**：确认已无命中、条数和所有起止时间不变。
6. **交付留档**：只交付 `masked.srt`；`flags.csv` 和 `report.md` 只含预览，也建议仅内部留存。

## 场景示例

**场景一：客服培训录音转字幕。** 示例字幕 6 条，`scan` 标出 5 条：手机号、邮箱、身份证号、银行卡号和口述数字串；第 6 条没有联系方式，不动。`fix` 后这 5 处换成占位符，其余条目和全部时间不变。

**场景二：访谈成片交付。** 受访者口述了联系方式，成片字幕要公开。先 `scan` 看有几处，`fix --style block` 换成方块，`verify` 通过后只交付 `masked.srt`，再人工检查姓名和地名是否需要处理。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这份字幕里有没有手机号、身份证号” | 运行 `scan`，读 `report.md` 汇报各类数量，不复述完整号码 |
| “把这些都打码，用方块” | 运行 `fix --style block`，汇报 `changes.csv` |
| “检查一下打码有没有漏、时间动没动” | 运行 `verify`，汇报是否通过 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/subtitle_privacy.py selftest
已写出示例：/tmp/tmpg8sebcit/raw.srt（虚构字幕，号码均为虚构）
已写出 /tmp/tmpg8sebcit/o/masked.srt（6 条，替换 5 处）；原文件未改动
核对通过：masked.srt 共 6 条，已无命中，所有起止时间不变
selftest ok

$ python3 scripts/subtitle_privacy.py demo -o pv_demo
已写出示例：pv_demo/raw.srt（虚构字幕，号码均为虚构）

$ python3 scripts/subtitle_privacy.py scan pv_demo/raw.srt -o pv_out
字幕 6 条，5 条含疑似隐私信息，共 5 处
  第 1 条：手机号 138******00
  第 2 条：邮箱 d***@e***
  第 3 条：身份证号 110*************2X
  第 4 条：银行卡号 622**************03
  第 5 条：口述数字串 幺三*********
明细见 pv_out/flags.csv（只含打码预览）

$ cat pv_out/flags.csv
cue,start_sec,type,masked_preview,note
1,0.00,手机号,138******00,
2,3.10,邮箱,d***@e***,
3,6.10,身份证号,110*************2X,校验位通过
4,9.10,银行卡号,622**************03,Luhn 通过
5,12.10,口述数字串,幺三*********,

$ python3 scripts/subtitle_privacy.py fix pv_demo/raw.srt -o pv_out
已写出 pv_out/masked.srt（6 条，替换 5 处）；原文件未改动

$ python3 scripts/subtitle_privacy.py verify pv_demo/raw.srt -o pv_out
核对通过：masked.srt 共 6 条，已无命中，所有起止时间不变

$ cat pv_out/masked.srt
1
00:00:00,000 --> 00:00:03,000
有问题可以加我微信，手机号是[手机号]

2
00:00:03,100 --> 00:00:06,000
邮箱写 [邮箱] 就行

3
00:00:06,100 --> 00:00:09,000
核对身份请报身份证号 [身份证号]

4
00:00:09,100 --> 00:00:12,000
卡号是 [银行卡号]，别外传

5
00:00:12,100 --> 00:00:15,000
语音留言是[数字串]

6
00:00:15,100 --> 00:00:18,000
这节课只讲剪辑，没有联系方式

$ cat pv_out/changes.csv
cue,type,replaced_with
1,手机号,[手机号]
2,邮箱,[邮箱]
3,身份证号,[身份证号]
4,银行卡号,[银行卡号]
5,口述数字串,[数字串]

$ cat pv_out/report.md
# 字幕隐私信息打码报告

字幕 6 条；5 条含疑似隐私信息，共 5 处。

- 银行卡号：1 处
- 邮箱：1 处
- 身份证号：1 处
- 手机号：1 处
- 口述数字串：1 处

- 第 1 条（0.0 秒）：手机号 138＊＊＊＊＊＊00
- 第 2 条（3.1 秒）：邮箱 d＊＊＊@e＊＊＊
- 第 3 条（6.1 秒）：身份证号 110＊＊＊＊＊＊＊＊＊＊＊＊＊2X
- 第 4 条（9.1 秒）：银行卡号 622＊＊＊＊＊＊＊＊＊＊＊＊＊＊03
- 第 5 条（12.1 秒）：口述数字串 幺三＊＊＊＊＊＊＊＊＊

所有报告只显示打码后的预览，不写出完整号码。脚本只按格式匹配，找不到姓名、住址和不规则写法，不是合规检查；发布前请通读一遍。字幕时间不变，原字幕没有被修改。

$ python3 scripts/subtitle_privacy.py fix pv_demo/raw.srt -o pv_block --style block
已写出 pv_block/masked.srt（6 条，替换 5 处）；原文件未改动

$ python3 scripts/subtitle_privacy.py verify pv_demo/raw.srt -o pv_block --style block
核对通过：masked.srt 共 6 条，已无命中，所有起止时间不变
```

路径以你运行时的目录为准。示例字幕和号码都是虚构的。

## 和常见做法的区别

| 对比项 | 通读加手改 | 编辑器正则替换 | 本技能 |
|---|---|---|---|
| 知道哪几条含号码 | 靠眼力，容易漏 | 要自己写正则 | 一次扫完，列出条号和类型 |
| 银行卡号误标 | 不涉及 | 长数字都会命中 | 要求通过 Luhn 校验 |
| 口述数字（幺三八……） | 容易漏 | 正则抓不到 | 连续 11 位以上口述数字单独标出 |
| 报告里是否泄露号码 | 取决于做法 | 取决于做法 | 只写打码预览 |
| 时间轴 | 不涉及 | 不涉及 | 一律不变，`verify` 核对 |
| 字幕是否上传 | 本地 | 本地 | 本地运行，不联网 |

## 常见问题（FAQ）

**视频字幕发布前怎么遮住手机号和身份证号？**
先用 `scan` 按格式找出，再用 `fix` 整体换成占位符或方块，最后 `verify` 核对，只交付 `masked.srt`。

**语音转文字的字幕里银行卡号、邮箱能批量打码吗？**
能。银行卡号要求通过 Luhn 校验才会标出，邮箱按地址格式识别，`fix` 一次替换全部命中处。

**口述的“幺三八零零……”也能找到吗？**
能找到连续 11 位以上的中文口述数字，标成“口述数字串”；夹了别的字、被拆在两条字幕里的口述数字发现不了，请人工通读。

**打码后能保证不泄露吗？**
不能保证。脚本只按格式匹配，找不到姓名、住址、车牌，也不是合规检查；发布前请通读，必要时请专业人士确认。

**为什么报告里还留着前三位和后两位？**
预览只用来核对是哪一处，且仍属于敏感信息，请只在内部留存，不要对外发布 `flags.csv`。需要对外的只有 `masked.srt`。

**会改时间轴吗？**
不会。`fix` 只替换命中处的文字，条数和每个起止时间保持不变，`verify` 会逐条核对。

**要 Key 吗？**
打码不需要 Key、不联网；只有用官方客户端把音频识别成字幕时才需要。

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

- 只按格式匹配：找不到姓名、住址、车牌，也找不到被拆在多条字幕里的号码。
- 11 位以上、符合手机号格式的数字都会标出，可能包含不是手机号的编号，请看 `flags.csv` 核对。
- 身份证号校验位不通过也按疑似处理，并在说明里写明。
- 这不是合规检查，不替代隐私评估和法律意见；发布前请通读并人工抽查。
- 报告里的预览仍属敏感信息，请只在内部留存。
- 字幕必须是 UTF-8 编码，时间码为 `00:00:01,000 --> 00:00:03,000` 格式（也读 WebVTT 的点号毫秒）。
- 示例字幕和号码是虚构的。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- subtitle-banned-words：发布前标出字幕里的广告极限词
- subtitle-name-consistency：找出字幕里写法不一的名称
- subtitle-acceptance-sheet：交付前给字幕做时间码体检
- subtitle-repair：修复字幕文件格式问题
- transcript-proofread：整篇文字稿通读校对

**关键词**：字幕隐私信息打码、视频字幕发布前手机号身份证号怎么遮住、语音转文字字幕银行卡号邮箱批量打码、字幕脱敏、subtitle privacy mask
