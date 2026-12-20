---
name: "voice-cast-draft"
description: "小说角色表草稿生成、小说多角色配音前的文字整理技能：给做小说多角色配音、有声书、广播剧和小说推文的人用，解决“整本小说不知道有哪些角色、角色表要手写”的问题；`scan` 读小说，找出引号对白旁边“某某说、问、答、喊”前面的名字，统计每个名字说话几次、全文出现几次，输出 cast_draft.txt（角色表草稿）、names.csv、report.md；`verify` 核对草稿里的名字都出现在小说里；草稿改好后可直接作为 voice-novel-roles 的角色表。脚本只做文字处理，不听音频，不联网，不调用接口；之后按账号里的角色逐句生成配音才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Draft a cast list from a novel before multi-voice dubbing."
version: "1.0.0"
display_name: "小说角色表草稿生成｜小说多角色配音前从原文找出谁在说话、各说几次，自动列出角色表草稿等你修改"
display_name_en: "Novel Cast List Drafter"
description_zh: "小说角色表草稿生成：给做小说多角色配音、有声书和广播剧的人，从小说原文里找出对白旁边“某某说”的名字，统计说话次数并写出角色表草稿，供你修改后用于分角色标注，整个过程不联网。"
description_en: "Novel cast list drafter: read a novel, find the names that stand before a speech verb next to quoted lines, count how often each speaks and write a draft cast list to edit before tagging speakers. Offline text work only."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["小说角色表草稿生成", "小说角色提取", "小说人物名单提取", "有声书角色表", "小说多角色配音", "广播剧角色表", "小说里谁在说话怎么统计", "extract characters from novel", "audiobook cast list", "who speaks in a novel", "novel speaker names"]
---

# 小说角色表草稿生成

![小说角色表草稿生成：从小说里找出谁在说话并写出角色表草稿](assets/cover.png)

小说角色表草稿生成是小说多角色配音前的文字整理技能：给做小说多角色配音、有声书和广播剧的人用，解决整本小说不知道有哪些人在说话、角色表只能手写的问题，让你给一份小说文本，就从对白旁边的“某某说”里找出名字，统计各自说话次数，写出一份角色表草稿等你修改。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

小说角色表草稿生成 = 小说文本 → `voice_castdraft.py scan` 找出对白旁边“某某说”的名字并统计说话次数 → 你删掉不是人名的词、补上别名 → `verify` 核对名字都在小说里 → 得到 `cast_draft.txt`，作为小说对白分角色标注的角色表；脚本本身不联网。

## 为什么要先有一份角色表

做小说多角色配音，先要回答“这本小说里到底有哪些人会说话”。2026 年 12 月 20 日 Yandex Books 宣布上线按角色朗读：先分析文本、找出对白，再给不同角色分配声音。自己动手做同样的事，第一步也是把角色名单列出来。整本小说靠人工翻一遍再手写，既慢又容易漏掉只说过两句的配角。本技能先用一个很简单的规则给你一份草稿：对白旁边的旁白里，“说、问、答、喊”这类动词前面的名字，就是候选说话人。它不理解上下文，不是对任何厂商功能的复刻，草稿一定要你自己看一遍。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做小说多角色配音的人 | 开工前先列出要配几个角色 |
| 做有声书、广播剧的人 | 看哪些角色话多、哪些只出场一两次 |
| 做小说推文、漫剧解说的人 | 快速知道一章里有几个人在说话 |
| 准备分角色标注的人 | 拿到现成的角色表草稿，再交给 voice-novel-roles |

和同类技能的分工：voice-novel-roles 需要你先给角色表，再标出每句对白是谁说的；voice-cast-load 统计已经写成“角色：台词”的台词本；voice-casting-audition 为角色挑声音。**小说角色表草稿生成发生在这些之前，只负责把名字找出来。**

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 小说文本：对白用 “” 「」 或半角双引号 | `cast_draft.txt`（角色表草稿，按说话次数排序） |
| 可选 `--min 2`：至少说话 2 次才列入 | `names.csv`（名字、说话次数、全文出现次数、例句）、`report.md` |

## 规则说明

1. 引号里的内容是对白，引号外的是旁白，旁白不改写。
2. 对白前面或后面同一自然段的旁白里，出现“说、问、答、喊、叹、笑”等动词时，取这段旁白开头的两个字作为候选名字。
3. 以“他、她、我、这、那”等字开头的词，和“然后、于是、突然”这类连接词，不当作名字。
4. 名字按说话次数从多到少排列；只有两个字的名字能被找到，三个字的名字请自己补全。
5. 全部是规则判断，草稿里可能有不是人名的词，也可能漏掉从不在对白旁边出现的角色。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_castdraft.py selftest
python3 scripts/voice_castdraft.py demo -o draft_demo
python3 scripts/voice_castdraft.py scan draft_demo/novel.txt -o draft_out
python3 scripts/voice_castdraft.py verify draft_demo/novel.txt -o draft_out
cat draft_out/cast_draft.txt
cat draft_out/names.csv
```

示例小说是虚构的。正式使用：先看账号里有哪些角色，没有就先创建（本人或已获授权的录音）：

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

把自己的小说准备好，再生成草稿：

```bash
python3 scripts/voice_castdraft.py scan 我的小说.txt -o draft_out --min 2
```

打开 `cast_draft.txt`，删掉不是人名的词，把别名写成 `老王 = 王师傅`，再把它交给 voice-novel-roles 的 `scan --cast`，逐句标出说话人，最后把每个角色对应到账号里的一个声音角色再生成配音（生成时按账号规则计费）。

## 分步工作流

![小说角色表草稿生成工作流](assets/workflow.png)

1. **准备小说**：对白放在引号里，保存成 UTF-8 文本。
2. **scan**：找出说话人名字并统计次数。
3. **看 report.md**：名字、说话次数和例句一目了然。
4. **修改草稿**：删掉错词、补别名和三字名。
5. **verify**：确认名字都在小说里。
6. **交给分角色标注**：作为 `--cast` 角色表使用。

命令清单见 `examples/notes.txt`，示例小说见 `examples/novel.txt`。

## 场景示例

**场景一：码头小段。** `novel.txt` 是一小段虚构的码头对话。`scan` 找到 3 个说话人：阿福、小米、老周，各说了 2 次。`cast_draft.txt` 里三个名字按次数排好，直接就能用。

**场景二：长篇小说只想看主要角色。** 整本小说跑一遍，用 `--min 3` 只保留说话至少 3 次的名字，`names.csv` 里还能看到每个名字在全文里出现了多少次，便于判断谁是主角、谁只是路过。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这本小说有哪些人在说话” | 运行 `scan`，列出名字和说话次数 |
| “只要说话多的角色” | 加 `--min 3` 重新运行 |
| “把草稿给分角色标注用” | 先请你确认草稿，再把它作为角色表交给 voice-novel-roles |
| “确认名字都在小说里” | 运行 `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_castdraft.py selftest
已写出示例：/tmp/tmp6lnitul_/novel.txt（虚构的码头小段）
核对通过：草稿里 3 个名字都在小说里出现，与重新扫描一致
selftest ok

$ python3 scripts/voice_castdraft.py demo -o draft_demo
已写出示例：draft_demo/novel.txt（虚构的码头小段）

$ python3 scripts/voice_castdraft.py scan draft_demo/novel.txt -o draft_out
找到 3 个可能的说话人：阿福(2)、小米(2)、老周(2)
角色表草稿见 draft_out/cast_draft.txt；明细见 draft_out/names.csv

$ python3 scripts/voice_castdraft.py verify draft_demo/novel.txt -o draft_out
核对通过：草稿里 3 个名字都在小说里出现，与重新扫描一致

$ cat draft_out/cast_draft.txt
# 角色表草稿：按说话次数排序，请删除不是人名的词，别名写成 老王 = 王师傅
阿福
小米
老周

$ cat draft_out/names.csv
name,times_speaking,times_in_text,example
阿福,2,3,“今晚的潮水不错。”阿福说。
小米,2,2,小米提着饭盒跑过来，喊：“爸，吃饭了！”
老周,2,2,老周蹲在一边抽烟，问：“明天还出海吗？”
```

路径以你运行时的目录为准。示例小说是虚构的。

## 和常见做法的区别

| 对比项 | 手动翻小说列名单 | 让 AI 一次性列角色 | 本技能 |
|---|---|---|---|
| 是否会漏掉配角 | 容易 | 看模型 | 只要对白旁边写了“某某说”就会列出 |
| 能否看到次数和例句 | 要自己数 | 不稳定 | `names.csv` 给出次数和例句 |
| 是否改动原文 | 不涉及 | 可能改写 | 不读写原文以外的东西，不改小说 |
| 脚本是否联网 | 不涉及 | 通常要 | 不联网，只处理文字 |

## 常见问题（FAQ）

**怎么从小说里提取人物名单？**
运行 `scan`，脚本找出对白旁边“某某说、问、答、喊”前面的名字，按说话次数写进 `cast_draft.txt`。

**小说角色表怎么写？**
每行一个角色名，别名写在等号后面，例如 `老王 = 王师傅`；先用草稿，再手工修改。

**怎么知道小说里每个人说了多少句话？**
看 `names.csv` 里的“说话次数”，要统计字数和行数，再用 voice-novel-roles 和 voice-cast-load。

**有声书怎么确定要配几个角色？**
看 `cast_draft.txt` 里有几个名字、各自说话几次，再用 `--min` 去掉只说过一句的路人。

**草稿里有不是人名的词怎么办？**
直接在 `cast_draft.txt` 里删掉那一行；这是规则判断，不理解上下文。

**三个字的名字能找到吗？**
脚本只取两个字，三个字的名字请你在草稿里补全，别名也一样。

**没有引号的小说能用吗？**
不能，对白必须放在引号里；没有引号的小说请先改成带引号的版本。

**这个技能要 Key 吗？**
`scan`、`verify`、`demo` 不需要 Key，不联网；之后逐句生成配音时才需要。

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

- 只按引号和“某某说”这类写法做规则判断，不理解上下文含义，也不会识别代词或称呼（如“师傅”“老板”）。
- 只取旁白开头的两个字作为名字，复姓、三字名和别名要你自己补。
- 从不在对白旁边出现的角色不会被找到。
- 示例小说是虚构的，用于演示流程。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-novel-roles：小说对白分角色标注
- voice-cast-load：对白角色台词量统计
- voice-casting-audition：配音角色试听挑选
- novel-video-voiceover：小说视频配音
- ai-audiobook-maker：AI有声书制作

**关键词**：小说角色表草稿生成、小说角色提取、小说人物名单提取、有声书角色表、小说多角色配音、extract characters from novel
