---
name: "product-video-voiceover"
description: "商品主图视频配音、电商主图视频配音稿的文字技能：给淘宝、抖音小店、拼多多、跨境卖家和代运营用，解决“主图视频只有十几秒，卖点写多了念不完”“改一次价格或促销就整条重配”的问题；`build` 读 `product.txt`（开场、卖点、价格、促销、行动语），按目标秒数（`--seconds`，默认 15）和你自己计时的语速（`--rate`）估算，生成一句一行的 `script.txt`、带编号和指纹的 `lines.csv`、`report.md` 和 `ideas.txt`，放不下的卖点按你写的先后顺序舍去并提示；`verify` 核对台词本每一句都是你写的原文；改价或换促销后 `diff` 比对新旧两份，只列出要重配的句子 `redo.txt`，其余沿用旧音频。脚本只读文字，不联网，不听音频，不调用接口，不会改你的文字；之后逐句配音才需要 Key。本地只需 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Fit product selling points into a 15 second video voiceover."
version: "1.0.0"
display_name: "商品主图视频配音｜卖点台词按秒数排好"
display_name_en: "Product Video Voiceover Script"
description_zh: "商品主图视频配音：电商卖家把开场、卖点、价格、促销和行动语整理成15秒配音稿，放不下的卖点会提示，改价改促销后只列出要重配的句子，原文一字不改，脚本不联网、无需显卡，可离线试跑。"
description_en: "Product video voiceover script builder: turn an opening, selling points, price, promotion and call to action into a numbered script that fits 15 or 30 seconds, flag selling points that do not fit, and after a price change list only the lines to voice again. Reads files only, never rewrites your wording, works offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["商品主图视频配音", "电商主图视频配音", "带货视频配音稿", "商品卖点配音文案", "15秒商品视频配音", "改价后重配音", "主图视频台词时长", "product video voiceover script", "ecommerce video voiceover", "15 second product video script"]
---

# 商品主图视频配音

![商品主图视频配音：卖点台词按秒数排好](assets/cover.png)

商品主图视频配音是配音之前的文字技能：给淘宝、抖音小店、拼多多和跨境电商卖家、代运营用，解决主图视频只有十几秒、卖点写多了念不完、改一次价格或促销就整条重配的麻烦，把开场、卖点、价格、促销和行动语整理成按秒数排好的编号台词本，放不下的卖点提示舍去，改价后只列出要重配的句子，你的原文一字不改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。整理配音稿本身不需要 Key。

## 一句话定义

商品主图视频配音 = 一份商品表（开场、卖点、价格、促销、行动语） → `voice_product.py build` 按目标秒数估算，生成一句一行的编号台词本，放不下的卖点提示舍去 → 改价后用 `diff` 只列出要重配的句子 → 用同一个角色逐句配音；脚本本身不联网、不听音频，也不改写你的文字。

## 为什么主图视频要先排台词再配音

主图视频通常只有 10 到 20 秒，要塞进价格、卖点和促销，而且上架后随时可能改价改文案。2026 年 12 月 24 日逗哥配音的一篇电商主图视频配音横评把难点概括为“短、密、改得勤”：十几秒里把卖点报清楚，改一处最好不用整条重来。这是第三方文章的说法，不是本技能的实测结论。

本技能只做配音之前的文字阶段：先算出十几秒放得下哪几个卖点，每一句有固定编号；价格或促销变了，只重配变化的那几句。配音本身用灵声妙语（Quips）账号里你自己的角色完成。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 淘宝、抖音小店、拼多多卖家 | 15 秒主图视频，卖点多、时间短 |
| 跨境电商卖家 | 同一款商品做多条短视频，每条挑不同卖点 |
| 电商代运营和剪辑 | 同时管多个商品，常改价、换活动 |
| 做带货短视频的人 | 开场钩子、卖点、促销、行动语固定结构 |

和同类技能的分工：voice-length-budget 按总时长倒推整篇稿子的字数；voice-shot-sheet 以镜头为单位对照台词和镜头秒数；ad-voiceover 做广告配音的整体制作；voice-ad-wordcheck 扫描违禁词。**商品主图视频配音只做一件事：把商品信息排成按秒数放得下、改价能增量重配的台词本。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `product.txt`：UTF-8，每行 `键: 内容`，键为 开场、卖点（可多条，重要的写前面）、价格、促销、行动 | `script.txt`（一句一行，可直接配音） |
| 可选 `--seconds` 目标秒数（默认 15）、`--rate` 每秒念几个单位（默认 4，请换成你自己计时的数） | `lines.csv`（编号 P-01、类型、台词、单位数、估算秒、指纹） |
| 改价后的新 `product.txt` | `report.md`、`ideas.txt`；`diff` 另出 `redo.txt` 和 `keep.txt` |

单位的算法：一个汉字、一个数字、一个英文单词各算一个，标点不算。预算 = 目标秒数 × 语速 × 0.9，留一成余量。开场、价格、促销、行动是固定句，先占预算；卖点按你写的先后顺序放，放不下的舍去并写进 `ideas.txt`。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_product.py selftest
python3 scripts/voice_product.py demo -o pd_demo
python3 scripts/voice_product.py build pd_demo/product.txt -o pd_out --seconds 15
python3 scripts/voice_product.py verify pd_demo/product.txt pd_out
cat pd_out/report.md
cat pd_out/ideas.txt
cat pd_out/script.txt
```

示例商品表是虚构的收纳袋，只用来试跑。正式使用换成自己的商品表：

```bash
python3 scripts/voice_product.py build 我的商品.txt -o pd_out --seconds 15
```

价格或促销变了：改好新的商品表再 `build` 一份，用 `diff` 比对：

```bash
python3 scripts/voice_product.py build pd_demo/product_v2.txt -o pd_out2 --seconds 15
python3 scripts/voice_product.py diff pd_out pd_out2 -o pd_diff
cat pd_diff/redo.txt
cat pd_diff/keep.txt
```

整理好之后配音，先看账号里有哪些角色，没有就先创建（本人或已获授权的录音）：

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

## 分步工作流

![商品主图视频配音工作流](assets/workflow.png)

1. **写商品表**：开场一句钩子，卖点按重要性从前往后写，价格和促销各一句，最后一句行动语。每句写成你想念出来的口语。
2. **先量语速**：自己念两三句并计时，算出每秒几个单位，用 `--rate` 传入。
3. **build**：看 `report.md` 的合计估算秒，再看 `ideas.txt` 里哪些卖点没放进来。
4. **你来改**：卖点太长就改短，或者这条视频只讲前几个、其余留给下一条；脚本只提示，不改文字。
5. **verify**：核对台词本每一句都是你写的原文，固定句都在。
6. **配音**：`script.txt` 一行一句，用同一个角色逐句生成，音频文件用 `lines.csv` 的编号命名。
7. **用真实时长复核**：把各句音频接起来量总时长，超了就回到第 4 步删字。
8. **改价改促销**：改商品表、再 `build`，`diff` 的 `redo.txt` 里才是要重配的句子，`keep.txt` 里的沿用旧音频。

## 场景示例

**场景一：15 秒收纳袋主图视频。** 商品表有 1 句开场、4 条卖点、价格、促销、行动语。`build` 估算后只放进前两条卖点，台词合计约 13.5 秒；第三、第四条卖点写进 `ideas.txt`，其中第四条太长，你把它改短后再 `build`，或者留给下一条视频。

**场景二：晚上改价。** 价格从“今天三十九块九”改成“今天三十四块九”，促销也换了。把新商品表 `build` 成第二份，`diff` 显示新稿 6 句里只有 2 句要重配、4 句沿用，你只需要重新生成价格和促销这两句。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这条 15 秒主图视频卖点放得下几个” | 整理成 `product.txt`，运行 `build` 和 `verify`，把 `ideas.txt` 讲给你 |
| “价格改了，要重配哪几句” | 对新旧两份商品表分别 `build`，再 `diff`，只报 `redo.txt` |
| “我的语速每秒大概 5 个字” | 用 `--rate 5` 重新 `build` |
| “配音吧” | 通过后用同一个角色按 `script.txt` 逐行生成，用编号命名音频 |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_product.py selftest
wrote /tmp/tmpbmcg9mox/product.txt 和 product_v2.txt（虚构，v2 改了价格和促销）
台词 6 句（卖点放进 2、放不下 2），约 13.5 秒（目标 15 秒），提示 2 条；wrote /tmp/tmpbmcg9mox/o1/script.txt, lines.csv, report.md, ideas.txt
商品表 8 条，台词本 6 行，lines.csv 6 行
verify ok：台词本每一句都是你写的原文，固定句都在
台词 6 句（卖点放进 2、放不下 2），约 12.8 秒（目标 15 秒），提示 2 条；wrote /tmp/tmpbmcg9mox/o2/script.txt, lines.csv, report.md, ideas.txt
商品表 8 条，台词本 6 行，lines.csv 6 行
verify ok：台词本每一句都是你写的原文，固定句都在
新稿 6 句：重配 2、沿用 4、旧稿不再使用 2；wrote /tmp/tmpbmcg9mox/df/redo.txt, keep.txt, report.md
selftest ok

$ python3 scripts/voice_product.py demo -o pd_demo
wrote pd_demo/product.txt 和 product_v2.txt（虚构，v2 改了价格和促销）

$ python3 scripts/voice_product.py build pd_demo/product.txt -o pd_out --seconds 15
台词 6 句（卖点放进 2、放不下 2），约 13.5 秒（目标 15 秒），提示 2 条；wrote pd_out/script.txt, lines.csv, report.md, ideas.txt

$ python3 scripts/voice_product.py verify pd_demo/product.txt pd_out
商品表 8 条，台词本 6 行，lines.csv 6 行
verify ok：台词本每一句都是你写的原文，固定句都在

$ cat pd_out/report.md
# 商品主图视频配音稿

- 目标 15 秒，按每秒 4 个单位估算，台词本约 13.5 秒（留 10% 余量后的预算是 54 个单位）；这是估算，不是音频实际时长
- 台词 6 句，其中卖点 2 条放进来、2 条放不下

## 台词清单

- P-01 开场（10 个单位，约 2.5 秒）：洗漱用品又混在一起了？
- P-02 卖点（10 个单位，约 2.5 秒）：分区设计，瓶罐各放一边
- P-03 卖点（8 个单位，约 2.0 秒）：防水面料，湿干分开
- P-04 价格（7 个单位，约 1.8 秒）：今天三十九块九
- P-05 促销（12 个单位，约 3.0 秒）：今晚八点前下单送旅行小包
- P-06 行动（7 个单位，约 1.8 秒）：点下方链接下单

## 怎么用

1. script.txt 一行一句，可直接作为台词本逐句配音；音频文件用 lines.csv 里的编号命名。
2. ideas.txt 是提示：放不下的卖点、绝对化说法、含数字的句子。改不改由你决定，脚本不改文字。
3. 改价或换促销后，再 build 一次，用 diff 命令只列出要重配的句子。

只按文字统计，不听音频；估算秒受语速和停顿影响。

$ cat pd_out/ideas.txt
卖点“带挂钩，酒店直接挂”放不进 15 秒，已不进台词本：换成更短的写法，或放到下一条视频。
卖点“折起来只有手掌大，塞进行李箱不占地方”放不进 15 秒，已不进台词本：换成更短的写法，或放到下一条视频。

$ cat pd_out/script.txt
洗漱用品又混在一起了？
分区设计，瓶罐各放一边
防水面料，湿干分开
今天三十九块九
今晚八点前下单送旅行小包
点下方链接下单

$ python3 scripts/voice_product.py build pd_demo/product_v2.txt -o pd_out2 --seconds 15
台词 6 句（卖点放进 2、放不下 2），约 12.8 秒（目标 15 秒），提示 2 条；wrote pd_out2/script.txt, lines.csv, report.md, ideas.txt

$ python3 scripts/voice_product.py diff pd_out pd_out2 -o pd_diff
新稿 6 句：重配 2、沿用 4、旧稿不再使用 2；wrote pd_diff/redo.txt, keep.txt, report.md

$ cat pd_diff/redo.txt
P-04	今天三十四块九
P-05	前一百单送旅行小包

$ cat pd_diff/keep.txt
P-01	洗漱用品又混在一起了？（沿用旧音频 P-01）
P-02	分区设计，瓶罐各放一边（沿用旧音频 P-02）
P-03	防水面料，湿干分开（沿用旧音频 P-03）
P-06	点下方链接下单（沿用旧音频 P-06）
```

路径以你运行时的目录为准。示例商品表是虚构的；估算按默认每秒 4 个单位。

## 和常见做法的区别

| 对比项 | 整条写完再配 | 凭感觉写卖点 | 本技能 |
|---|---|---|---|
| 什么时候发现念不完 | 配完剪辑时 | 看运气 | 配音前就有估算和提示 |
| 放不下的卖点 | 硬塞、加快语速 | 不确定 | 按先后顺序舍去并写进提示 |
| 改价改促销 | 整条重配 | 凭印象 | `diff` 只列变化的句子 |
| 是否改你的文字 | 不涉及 | 不涉及 | 不改，`verify` 可核对 |

## 常见问题（FAQ）

**商品主图视频配音稿怎么写？**
按开场、卖点、价格、促销、行动语五块写，每句写成口语，卖点按重要性从前往后排；写在 `product.txt` 里用 `build` 估算时长。

**15 秒的商品视频能放几个卖点？**
没有固定答案，取决于每句多长和你的语速。默认每秒 4 个单位，开场、价格、促销、行动占掉预算后，剩下的才给卖点；换成自己计时的语速结果更准。

**电商主图视频改价后怎么不整条重配？**
把改价后的商品表再 `build` 一次，用 `diff` 比对新旧两份，`redo.txt` 里是要重配的句子，`keep.txt` 里的沿用旧音频。

**卖点放不下会被自动改写吗？**
不会。放不下的卖点只是不进台词本并写进 `ideas.txt`，你的文字一字不改。

**价格里的数字怎么读？**
含阿拉伯数字的句子会被提示，请自己决定读法，比如 39.9 元读“三十九点九元”还是“三十九块九”，写成口语更稳。

**脚本会判断广告用语合不合规吗？**
不判断。只对“最、第一、唯一”这类绝对化说法给出提示，发布前请对照平台自己的广告用语规则自查。

**估算的秒数准吗？**
只是估算：按单位数除以你给的语速，不含停顿，也不是音频的实际时长。配完音以真实时长为准。

**这个技能要 Key 吗？**
`demo`、`build`、`verify`、`diff` 不需要 Key、不联网；只有配音生成音频时才需要。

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

- 只按文字统计，不听音频，也不理解卖点的语义；谁重要由你的先后顺序决定。
- 商品表每行必须是 开场、卖点、价格、促销、行动 之一加冒号；写错键会报错并指出第几行，开场、价格、促销、行动各只能写一条。
- `diff` 按台词文字比对，同一句换了编号也算沿用；沿用的前提是旧音频文件还在。
- 写入 csv 的文字若以 = + - @ 开头，会在前面加一个英文单引号，避免表格软件把它当公式；report.md 里的特殊符号会加反斜杠转义。
- 示例数据是虚构的；文中提到的第三方文章来自其公开页面，不是本技能实测。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-length-budget：按总时长倒推整篇稿子的字数
- voice-shot-sheet：以镜头为单位对照台词和镜头秒数
- ad-voiceover：广告配音的整体制作流程
- voice-ad-wordcheck：配音文案违禁词检查
- voice-number-spoken：把价格和数字改成口语读法

**关键词**：商品主图视频配音、电商主图视频配音、带货视频配音稿、商品卖点配音文案、15秒商品视频配音、product video voiceover script
