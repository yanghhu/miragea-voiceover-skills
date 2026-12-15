---
name: "voice-ad-wordcheck"
description: "配音文案违禁词检查、口播稿违禁词自查、广告配音极限词检查技能：给做带货口播、直播话术、广告配音和 AI 主播脚本的人用，解决“稿子配完音才发现有第一、顶级、保证有效这类说法”“AI 主播话术没人审”的问题；`list` 显示内置词表；`check` 扫描文稿，把命中的绝对化用语、功效与医疗词、保证与承诺、第一人称体验、背书与特供原位标出，写出 marked.txt、report.csv 和 report.md；`verify` 回读核对去掉标记后与原文一致、标记数与报告一致。内置词表只是示例，不是法律清单，可用 --words 补充自己的词和正则；命中只表示这句话需要复核，不表示违法，是否可以说取决于法律法规、平台规则和你的证据。不改写、不翻译、不提供法律意见。本地需要 Python 3.9+ 标准库，无需显卡，不需要 Key、不联网；检查后的文稿配音用官方客户端 generate，需要 Key。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Scan a Chinese voiceover script for risky ad wording before voicing it."
version: "1.0.0"
display_name: "配音文案违禁词检查｜绝对化用语·功效承诺·口播稿自查"
display_name_en: "Voiceover Ad-Wording Check"
description_zh: "配音文案违禁词检查：配音前扫描口播稿里的绝对化用语、功效医疗词、保证承诺、第一人称体验和特供背书，原位标记命中句并导出报告，不改一个字，词表可自己补充，本地运行无需显卡可离线试跑。"
description_en: "Ad-wording checker for Chinese voiceover scripts: scan a script before voicing for absolute claims, cure and efficacy claims, guarantees, first-person sensory claims and fake endorsements, mark every hit in place, write a report, and read it back. A hit means review, not illegal. Offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["配音文案违禁词检查", "口播稿违禁词自查", "广告配音极限词检查", "直播话术违禁词", "AI主播话术合规检查", "配音稿绝对化用语", "带货口播功效词检查", "视频口播违禁词检测", "voiceover script banned words check chinese", "ad copy absolute claims checker", "live commerce script compliance check", "ai host script claim review"]
---

# 配音文案违禁词检查

![配音文案违禁词检查：配音前扫一遍口播稿，把绝对化用语、功效和承诺逐句标出](assets/cover.png)

配音文案违禁词检查是配音前给口播稿做一遍用词自查的技能：给做带货口播、直播话术、广告配音和 AI 主播脚本的人用，解决稿子里混进绝对化用语、功效承诺、保证承诺而无人发现的问题，先在原文里标出命中句并写出报告，由你复核后手工改稿，再去配音。

## 一句话定义

配音文案违禁词检查 = 一份 UTF-8 口播稿 → `voice_adwords.py check` 按内置词表和你补充的词扫描，把命中的说法原位标出，写出 `marked.txt`、`report.csv`、`report.md` → 你对照法规、平台规则和证据复核并手工改稿 → `verify` 回读核对；只标记，不改字，不翻译，不给法律意见。

## 为什么配音前要查

2026 年 12 月 11 日，市场监管总局公布一批民生领域违法广告典型案例，案例里有直播间话术宣称普通食品可以治疗疾病、广告里用“最强”这类绝对化用语被处罚。同一天上海金山区的案例提醒：AI 主播的话术同样属于广告内容，商家对内容真实性负责，不能以“技术生成”为由免责。配音是把文字变成声音再发布出去的最后一步，稿子里的问题在配音之前查最省事。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做带货口播、短视频的人 | 稿子里顺手写了“行业第一”“全网最低价”，配音前想扫一遍 |
| 做直播话术、AI 主播脚本的人 | 话术由人或模型批量生成，发布前要有一道自查 |
| 做广告配音、促销广播的人 | 活动文案里有“保证”“包退”“稳赚”，需要逐句复核 |
| 食品、美妆、保健相关内容的人 | 普通商品的文案里混进了“治疗”“促进消化”“纯天然”之类的说法 |
| 团队里负责审稿的人 | 想拿到一份带行号的命中清单，按清单逐句确认 |

和同类技能的分工：voice-script-split 把长文案切成逐句；voice-number-spoken 把数字改成口语读法；voice-readback-check 把配好的音频识别回文字核对；**配音文案违禁词检查只管“配音前稿子里有没有需要复核的说法”**：纯文本、可复现、有标记和清单，不改稿，不下结论。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| UTF-8 文稿，运行 `list` | 终端按类别列出内置词表，说明这是示例清单 |
| 同一份文稿，运行 `check 文稿 -o 目录` | `marked.txt`：命中处用成对的标记符号括起来，其余字一个不动 |
| 同一份文稿 | `report.csv`：行号、类别、命中词、上下文、复核提示；`report.md`：按类别计数和待办 |
| 文稿加输出目录，运行 `verify` | 去掉标记后与原文一致、标记数与报告一致、重新扫描结果相同，退出码 0，否则 1 |

## 词表说明

- **绝对化用语**：最佳、最好、最优、行业第一、唯一、顶级、国家级、全网最低、100% 等。“第一次”“最近”这类普通说法不会命中。
- **功效与医疗**：治疗、治愈、根治、疗效、消炎、抗菌、速效、无副作用、纯天然、零添加、促进消化等。
- **保证与承诺**：保证、包退、无效退款、稳赚、即买即赚、无风险、保本、包过等。
- **第一人称体验**：“我吃了”“我戴了”“我涂了”这类以“我”开头的感官体验说法，适合提醒 AI 主播脚本复核。
- **背书与特供**：央视推荐、国家认证、特供、专供、内供。
- **补充词表**：`--words 文件.csv`，每行 `类别,词,提示`，提示可省略；词以 `re:` 开头表示正则；以 `#` 开头的行是注释。
- **重要**：这是一份常见示例词的清单，不是法律清单，也不保证完整。命中只表示这句话需要复核，不表示违法；某个说法能不能用，取决于法律法规、平台规则和你手里的证据。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_adwords.py selftest
python3 scripts/voice_adwords.py demo -o adwords_demo
python3 scripts/voice_adwords.py list
```

换成自己的文稿：把 `adwords_demo/script.txt` 换成你的 UTF-8 文稿。改好稿子后用账号里的角色配音（需要 Key）：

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
python3 scripts/miragea_audio.py capabilities
python3 scripts/miragea_audio.py generate --text "这款酸奶含有乳酸菌，每杯一百二十五克。" --actor-name 我的声音 --format wav --wait --output line001.wav
```

检查并核对：

```bash
python3 scripts/voice_adwords.py check adwords_demo/script.txt -o adwords_out --words adwords_demo/words.csv
cat adwords_out/marked.txt
cat adwords_out/report.md
python3 scripts/voice_adwords.py verify adwords_demo/script.txt adwords_out --words adwords_demo/words.csv
```

## 分步工作流

![配音文案违禁词检查工作流](assets/workflow.png)

1. **准备文稿**：保存成 UTF-8 文本，一行一句，方便报告里的行号对得上。
2. **check**：写出 `marked.txt`、`report.csv`、`report.md`；有自己的禁用词就用 `--words` 补充。
3. **复核**：逐句对照法规、平台规则和手里的证据，需要改的手工改稿，有依据的说法保留依据材料。
4. **再检查并 verify**：改完重新 `check`，直到清单里只剩你确认可以保留的句子，再用 `verify` 核对。
5. **配音**：用改好的文稿逐句或整篇生成配音，成片按平台要求标注 AI 生成内容。

命令清单见 `examples/notes.txt`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这篇带货口播稿配音前帮我查一遍有没有极限词” | `check 文稿 -o 目录`，交付 report.md 和 marked.txt |
| “看看内置了哪些词” | `list` |
| “我们品牌还有几个不能说的词” | 写 words.csv，`check` 时加 `--words` |
| “有命中就让流水线停下” | `check` 加 `--strict` |
| “确认你没动我的原稿” | `verify 文稿 目录` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_adwords.py selftest
selftest 通过：11 条用例全部一致

$ python3 scripts/voice_adwords.py demo -o adwords_demo
已写出示例文稿 adwords_demo/script.txt（6 行）和补充词表 adwords_demo/words.csv

$ python3 scripts/voice_adwords.py list
绝对化用语（16 条）：re:最(?:佳|好|优|大|强|先进|便宜|时尚|专业|权威|受欢迎|实惠|划算)、re:第一(?![次天章节步批期])、唯一、顶级、顶尖、国家级、最高级、首个、首选、独一无二、绝无仅有、全网最低、史上最低、最低价、万能、100%
功效与医疗（14 条）：治疗、治愈、根治、药到病除、疗效、消炎、抗菌、速效、立竿见影、无副作用、纯天然、零添加、促进消化、祛斑
保证与承诺（10 条）：保证、包退、无效退款、无效不要钱、稳赚、即买即赚、无风险、保本、包过、保过
第一人称体验（1 条）：re:我(?:自己)?(?:已经|也)?(?:吃|戴|涂|用|闻|喝|穿)(?:了|过|着)
背书与特供（5 条）：央视推荐、国家认证、特供、专供、内供
共 46 条。这是示例清单，不是法律清单；用 --words 补充你自己的词。

$ python3 scripts/voice_adwords.py check adwords_demo/script.txt -o adwords_out --words adwords_demo/words.csv
文稿 7 行，词表 48 条，命中 14 处（涉及 5 行）。
第1行 [第一人称体验] 我自己吃了  …荐这款风味酸奶，我自己吃了一个月，真的很舒…
第2行 [绝对化用语] 全网最低  …它是全网最低价，行业第一，品…
第2行 [绝对化用语] 第一  …全网最低价，行业第一，品质顶级，卖到…
第2行 [绝对化用语] 顶级  …，行业第一，品质顶级，卖到脱销。…
第2行 [品牌禁语] 脱销  …，品质顶级，卖到脱销。…
第3行 [功效与医疗] 促进消化  …促进消化、纯天然、零添加…
第3行 [功效与医疗] 纯天然  …促进消化、纯天然、零添加，宝宝也…
第3行 [功效与医疗] 零添加  …进消化、纯天然、零添加，宝宝也能放心喝…
第3行 [品牌禁语] 宝宝也能  …纯天然、零添加，宝宝也能放心喝。…
第4行 [保证与承诺] 无效退款  …买了无效退款，保证三天见效，…
第4行 [保证与承诺] 保证  …买了无效退款，保证三天见效，稳赚不…
第4行 [保证与承诺] 稳赚  …，保证三天见效，稳赚不赔。…
第6行 [背书与特供] 央视推荐  …本品为央视推荐的特供产品，库存…
第6行 [背书与特供] 特供  …本品为央视推荐的特供产品，库存有限，…
已写出 adwords_out/marked.txt、report.csv、report.md；命中只表示需要复核。

$ cat adwords_out/marked.txt
大家好，今天给大家推荐这款风味酸奶，⟦我自己吃了⟧一个月，真的很舒服。
它是⟦全网最低⟧价，行业⟦第一⟧，品质⟦顶级⟧，卖到⟦脱销⟧。
⟦促进消化⟧、⟦纯天然⟧、⟦零添加⟧，⟦宝宝也能⟧放心喝。
买了⟦无效退款⟧，⟦保证⟧三天见效，⟦稳赚⟧不赔。
最近天气转凉，第一次下单的朋友再送一份赠品。
本品为⟦央视推荐⟧的⟦特供⟧产品，库存有限，下单请联系客服。

$ cat adwords_out/report.md
# 配音文案违禁词检查报告

- 文稿 7 行，命中 14 处，涉及 5 行
- 命中只表示这句话需要复核，不表示违法；是否可以说取决于法律法规、平台规则和你手里的证据

## 按类别

- 第一人称体验：1 处
- 绝对化用语：3 处
- 品牌禁语：2 处
- 功效与医疗：3 处
- 保证与承诺：3 处
- 背书与特供：2 处

## 待办（逐句复核后手工改稿）

- 第1行 [第一人称体验] 我自己吃了：虚拟主播没有真实体验，改成产品参数、成分、用法等可核对的信息
- 第2行 [绝对化用语] 全网最低：改成能核实的事实（具体数据、范围、来源），或者删掉比较级和唯一性说法
- 第2行 [绝对化用语] 第一：改成能核实的事实（具体数据、范围、来源），或者删掉比较级和唯一性说法
- 第2行 [绝对化用语] 顶级：改成能核实的事实（具体数据、范围、来源），或者删掉比较级和唯一性说法
- 第2行 [品牌禁语] 脱销：不要写无法核对的销量
- 第3行 [功效与医疗] 促进消化：普通商品不写治疗、治愈等医疗词；功效说法要有依据，不确定就删掉
- 第3行 [功效与医疗] 纯天然：普通商品不写治疗、治愈等医疗词；功效说法要有依据，不确定就删掉
- 第3行 [功效与医疗] 零添加：普通商品不写治疗、治愈等医疗词；功效说法要有依据，不确定就删掉
- 第3行 [品牌禁语] 宝宝也能：涉及婴幼儿的说法请单独审核
- 第4行 [保证与承诺] 无效退款：去掉保证、包退、稳赚等结果承诺，改写成可以履行的服务说明
- 第4行 [保证与承诺] 保证：去掉保证、包退、稳赚等结果承诺，改写成可以履行的服务说明
- 第4行 [保证与承诺] 稳赚：去掉保证、包退、稳赚等结果承诺，改写成可以履行的服务说明
- 第6行 [背书与特供] 央视推荐：没有书面授权和证明就不要提机构、媒体、认证和特供字样
- 第6行 [背书与特供] 特供：没有书面授权和证明就不要提机构、媒体、认证和特供字样

$ python3 scripts/voice_adwords.py verify adwords_demo/script.txt adwords_out --words adwords_demo/words.csv
核对通过：原文未被改动，标记 14 处与 report.csv 一致，重新扫描结果相同。
```

示例文稿 6 行，命中 14 处，涉及 5 行；“最近”“第一次”没有被标出；`verify` 通过。路径以你运行时的目录为准。

## 和常见做法的区别

| 对比项 | 配完音再回头听 | 人工逐句看 | 本技能 |
|---|---|---|---|
| 发现问题的时间 | 配完音以后，要重新生成 | 靠精力，容易漏 | 配音前，纯文本一遍扫完 |
| 结果形式 | 没有清单 | 没有统一记录 | 原位标记加带行号的 CSV 和报告 |
| 自定义词 | 无 | 靠记忆 | `--words` 补充词和正则 |
| 会不会改稿 | 不涉及 | 可能顺手改乱 | 只标记，不改一个字，`verify` 核对 |
| 结论 | 无 | 看经验 | 只提示复核，不下违法结论 |

## 常见问题（FAQ）

**配音稿怎么检查有没有违禁词？**
把稿子存成 UTF-8 文本，运行 `check 文稿 -o 目录`，看 `marked.txt` 里被标记的句子和 `report.md` 的清单，再逐句复核改稿。

**口播稿里的极限词有哪些？**
常见的有“最佳”“第一”“唯一”“顶级”“国家级”“全网最低”等。内置词表列出了一部分示例，运行 `list` 可以看到；你的行业有别的词，用 `--words` 补充。

**直播话术和 AI 主播脚本也能查吗？**
能，只要是文本就行。AI 生成的话术同样需要人来复核，`check` 的第一人称体验一类会提醒“我吃了、我戴了”这类说法。

**命中就代表违法吗？**
不代表。命中只表示这句话需要复核；能不能用取决于法律法规、平台规则和你手里的证据。本技能不提供法律意见。

**内置词表是完整的吗？**
不是。它是常见示例词，不是法律清单，也不保证完整。请用 `--words` 加上你所在行业和平台的词，并以最新的法规和平台规则为准。

**会自动改我的稿子吗？**
不会。`marked.txt` 只在命中处加标记，其余文字不动，`verify` 会检查去掉标记后与原文完全一致。改稿由你手工完成。

**需要 Key、显卡或 ffmpeg 吗？**
检查和核对都不需要 Key，不联网，不需要显卡和 ffmpeg，只用 Python 3.9+ 标准库；只有用 `generate` 生成配音时需要 Key。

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

- 只做词和正则匹配，不理解上下文，可能漏报也可能多报，不能替代人工审核和法务意见。
- 只处理文本，不检查画面、字幕图片和音频里的口误。
- 标记符号使用两个不常见的括号字符，文稿里本来就有这两个字符时会提示先去掉。
- 输入输出都是 UTF-8 文本。
- 配音合成的声音是 AI 生成内容，请按平台要求做好标识；使用他人声音或形象带货必须先取得本人授权。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Ad-wording checker for Chinese voiceover scripts**: `voice_adwords.py check` marks absolute claims, cure and efficacy claims, guarantees, first-person sensory claims and endorsement or special-supply wording in place, writes report.csv and report.md, and `verify` reads the result back. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- The built-in list is a short example list, not a legal list. A hit means the sentence needs review, not that it is illegal.

**关键词**：配音文案违禁词检查、口播稿违禁词自查、广告配音极限词检查、直播话术违禁词、AI主播话术合规检查、voiceover script banned words check chinese、ad copy absolute claims checker
