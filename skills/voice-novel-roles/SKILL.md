---
name: "voice-novel-roles"
description: "小说对白分角色标注、小说多角色配音前的文字整理技能：给做小说多角色配音、有声书、广播剧和小说推文的人用，解决“整本小说要分角色配音，却要一句一句手动标谁在说话”的问题；你给一份角色表（每行一个角色，可写别名），`scan` 把小说按引号拆成旁白和对白，依据对白前后旁白里的“某某说、问、喊”标出说话人，同一场景里两人轮流说话又没有标记的句子标为“推断”，认不出的标为“未识别”，输出 roles.txt（角色：台词，按阅读顺序）、lines.csv、cast_count.csv、review.csv、report.md；`verify` 把各行拼回去，证明与原文一致、一字未改。脚本只做文字处理，不听音频，不联网，不调用接口；拿到 roles.txt 后再按账号里的角色逐句生成配音才需要 Key。本地需要 Python 3.9+ 标准库，无需显卡。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Tag who speaks each dialogue line in a novel before multi-voice dubbing."
version: "1.0.0"
display_name: "小说对白分角色标注｜小说多角色配音前把旁白和对白拆开，按旁白里的某某说标出每句是谁说的，待确认的单独列出"
display_name_en: "Novel Dialogue Role Tagger"
description_zh: "小说对白分角色标注：给做小说多角色配音、有声书和广播剧的人，把小说文本按引号拆成旁白和对白，依据旁白里的“某某说”标出每句说话人，输出角色：台词清单和待确认表，全程不联网。"
description_en: "Novel dialogue role tagger: split a novel into narration and quoted dialogue, name the speaker of each quoted line from the narration beside it and a cast list you give, and write a role-and-line list plus a review list. Offline text work only."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["小说对白分角色标注", "小说多角色配音", "小说分角色朗读", "有声书分角色", "广播剧台词本整理", "小说对话提取说话人", "AI小说分角色配音怎么做", "novel dialogue speaker tagging", "multi voice audiobook script", "split narration and dialogue", "assign characters to dialogue lines"]
---

# 小说对白分角色标注

![小说对白分角色标注：把旁白和对白拆开并标出说话人](assets/cover.png)

小说对白分角色标注是小说多角色配音前的文字整理技能：给做小说多角色配音、有声书和广播剧的人用，解决整本小说要分角色配音却只能一句一句手动标“谁在说话”的问题，让你给一份角色表，就把小说按引号拆成旁白和对白，依据旁白里的“某某说”标出每句说话人，把拿不准的句子单独列出来等你确认。

官网入口：Miragea https://miragea.ai ；获取 API Key：登录后到 https://miragea.ai/workspace/api 生成，只放环境变量。

## 一句话定义

小说对白分角色标注 = 角色表 + 小说文本 → `voice_roles.py scan` 按引号拆成旁白和对白、按旁白里的“某某说”标出说话人 → 看 `review.csv` 补全“推断”和“未识别” → `verify` 证明一字未改 → 得到 `roles.txt`（角色：台词）再逐句配音；脚本本身不联网。

## 为什么要在配音前先标好谁在说话

2026 年 12 月 20 日 Yandex Books 宣布上线“按角色”朗读模式：虚拟朗读者先分析文本、找出对白，再给不同角色分配不同声音，让对白更自然、角色更容易分辨。想自己给小说做多角色配音，第一步同样是把文本里的旁白和每句对白对应到角色。不少人靠手动逐句标注，一章就要花很久，还容易漏标、标错。先在文字阶段把这件事整理好，后面逐句生成时才不会把某个角色的话配成另一个声音。注意：本技能只按“引号 + 旁白里的某某说”做规则判断，不是对任何厂商功能的复刻或评测，也不懂上下文含义，拿不准的句子会交给你确认。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 做小说多角色配音的人 | 整章小说先拆成旁白和对白，再给角色分配声音 |
| 做有声书、广播剧的人 | 把小说改成台词本，看每个角色有多少句 |
| 做小说推文、漫剧解说的人 | 挑出对白最多的角色，决定配几个声音 |
| 校对角色名的人 | 发现旁白里出现了角色表里没有的名字 |
| 想先估计工作量的人 | 看 `cast_count.csv` 里每个角色的行数和字数 |

和同类技能的分工：voice-cast-load 统计已经写成“角色：台词”的台词本；dialogue-stems 按角色出分轨；voice-casting-audition 为角色挑声音；novel-video-voiceover 做小说视频配音；**小说对白分角色标注发生在这些之前，把原始小说拆成“角色：台词”**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 小说文本：对白用 “” 「」 或半角双引号 | `roles.txt`（角色：台词，按阅读顺序）、`lines.csv`（每段一行）、`cast_count.csv`（每个角色的行数和字数） |
| 角色表 `cast.txt`：每行一个角色，可写 `老王 = 王师傅` 别名 | `review.csv`（推断、未识别、不在角色表的句子）、`report.md`（汇总） |

## 规则说明

1. 引号里的内容是对白，引号外的内容是旁白，旁白不改写，也不删减。
2. 对白前一段旁白的结尾，或后一段旁白的开头，只要同一自然段内出现角色表里的名字并带有“说、问、答、喊、笑道”等动词，就标为“明确”。
3. 一个自然段里没有旁白、两个说话人已经轮流出现的场景，下一句没有标记时，标成与上上句相同的角色，状态为“推断”。
4. 其余对白标为“未识别”，旁白里出现角色表之外的名字不会被当成角色。
5. 脚本不会改小说，`verify` 把各行拼回去与原文逐字对照。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_roles.py selftest
python3 scripts/voice_roles.py demo -o roles_demo
python3 scripts/voice_roles.py scan roles_demo/novel.txt --cast roles_demo/cast.txt -o roles_out
python3 scripts/voice_roles.py verify roles_demo/novel.txt --cast roles_demo/cast.txt -o roles_out
cat roles_out/roles.txt
cat roles_out/review.csv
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

把自己的小说和角色表准备好，再标注：

```bash
python3 scripts/voice_roles.py scan 我的小说.txt --cast 我的角色表.txt -o roles_out
```

打开 `review.csv`，把“推断”和“未识别”的句子对照原文确认，直接改 `roles.txt` 里对应行的角色名，再把每个角色映射到账号里的一个声音角色，逐句生成配音（生成时按账号规则计费）。

## 分步工作流

![小说对白分角色标注工作流](assets/workflow.png)

1. **准备角色表**：列出小说里会说话的角色和别名，一行一个。
2. **scan**：拆分旁白和对白，标出说话人。
3. **看 report.md**：每个角色的行数、字数，以及需要确认的句子数。
4. **补全**：对照 `review.csv` 改 `roles.txt`。
5. **verify**：证明各行拼回去与原文一致。
6. **分配声音并生成**：每个角色对应账号里的一个声音角色，逐句生成配音。

命令清单见 `examples/notes.txt`，示例小说见 `examples/novel.txt`。

## 场景示例

**场景一：渡口小段。** `novel.txt` 是一小段虚构的渡口对话，角色表有老王和小林。`scan` 得到 12 段：旁白 6 段、对白 6 句；其中 3 句明确、2 句推断（两人轮流说话的短句）、1 句“谁在那儿？”因为岸上的人不在角色表，标为未识别。`roles.txt` 可以直接给后面的配音步骤使用，`review.csv` 只列 3 句要确认。

**场景二：只想先数戏份。** 不打算马上配音，只想知道某个角色是不是话太多：`scan` 之后看 `cast_count.csv`，每个角色的行数和字数一目了然，再决定要配几个声音。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这章小说拆成角色台词” | 先问你要角色表，再运行 `scan`，给出 `roles.txt` 和待确认句子 |
| “哪几句没认出是谁说的” | 打开 `review.csv`，对照原文逐句给出建议 |
| “老王一共说了多少话” | 看 `cast_count.csv` 里的行数和字数 |
| “确认没有改动原文” | 运行 `verify` |

## 实测示例输出（无网、无 Key）

```text
$ python3 scripts/voice_roles.py selftest
已写出示例：/tmp/tmpy3y88fta/novel.txt（虚构的渡口小段）、cast.txt（角色表）
核对通过：12 行拼回去与小说一致，一字未改
selftest ok

$ python3 scripts/voice_roles.py demo -o roles_demo
已写出示例：roles_demo/novel.txt（虚构的渡口小段）、cast.txt（角色表）

$ python3 scripts/voice_roles.py scan roles_demo/novel.txt --cast roles_demo/cast.txt -o roles_out
共 12 段：旁白 6 段，对白 6 句
  明确 3 句、推断 2 句、未识别 1 句、不在角色表 0 句
  识别到的角色：小林、老王
角色：台词 见 roles_out/roles.txt；待确认见 roles_out/review.csv

$ python3 scripts/voice_roles.py verify roles_demo/novel.txt --cast roles_demo/cast.txt -o roles_out
核对通过：12 行拼回去与小说一致，一字未改

$ cat roles_out/roles.txt
旁白：傍晚的渡口很安静，老王把船绳绕在木桩上。
小林：今天还有人过河吗？
旁白：小林远远地问。
旁白：老王抬头看了看天，说：
老王：风大了，最后一趟。
小林：那我先上船。
老王：慢点，别踩湿的板子。
旁白：小林笑着跳上船头，
小林：我给你带了热包子。
旁白：老王没有接话，只是把桨递了过去。
未识别：谁在那儿？
旁白：岸上有人喊。

$ cat roles_out/review.csv
no,paragraph,current_role,how,text
6,4,小林,推断,那我先上船。
7,5,老王,推断,慢点，别踩湿的板子。
11,8,未识别,未识别,谁在那儿？
```

路径以你运行时的目录为准。示例小说是虚构的。

## 和常见做法的区别

| 对比项 | 手动逐句标注 | 让 AI 一次性猜 | 本技能 |
|---|---|---|---|
| 是否改动原文 | 可能误改 | 可能改写 | 不改，`verify` 逐字对照 |
| 拿不准的句子 | 靠记忆 | 悄悄猜 | 单独列进 `review.csv` |
| 角色名来源 | 手写 | 模型随意起 | 只认你给的角色表 |
| 脚本是否联网 | 不涉及 | 通常要 | 不联网，只处理文字 |

## 常见问题（FAQ）

**小说怎么分角色配音？**
先给一份角色表，用 `scan` 把小说拆成旁白和对白并标出说话人，补全待确认的句子，再把每个角色对应到账号里的一个声音，逐句生成。

**怎么把小说里的对白提取出来？**
引号里的内容就是对白，支持 “” 「」 和半角双引号，`roles.txt` 里每句对白独占一行。

**有声书怎么区分不同角色的台词？**
对白前后的旁白通常写着“某某说”，脚本按它标出说话人；没有标记的句子，如果两个人在轮流说话，会标成“推断”，请对照原文确认。

**旁白也要配音吗？**
旁白单独标成“旁白”，你可以给它分配一个叙述者声音，也可以不配。

**没有认出来的对白怎么办？**
标为“未识别”并列进 `review.csv`，你对照原文改 `roles.txt` 里的角色名即可。

**角色表怎么写？**
每行一个角色名，同一个人的别名用等号和逗号写在后面，例如 `老王 = 王师傅`。

**脚本会改小说原文吗？**
不会，`verify` 会把各行拼回去与原文逐字对照，不一致就报错。

**这个技能要 Key 吗？**
`scan`、`verify`、`demo` 不需要 Key，不联网；之后逐句生成配音时才需要。

**和对白角色台词量统计有什么区别？**
台词量统计处理已经写成“角色：台词”的台词本；本技能处理原始小说，是它前面的一步。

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

- 只按引号和“某某说”这类写法做规则判断，不理解上下文含义，倒装、省略主语、一句话里两个人的情况需要你确认。
- 对白必须放在引号里；没有引号的小说需要先改写成带引号的版本。
- 旁白里的“某某说”也会被保留为旁白，不删除。
- 示例小说是虚构的，用于演示流程。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## 相关技能

- voice-cast-load：对白角色台词量统计
- dialogue-stems：对白分角色分轨
- voice-casting-audition：配音角色试听挑选
- novel-video-voiceover：小说视频配音
- ai-audiobook-maker：AI有声书制作

**关键词**：小说对白分角色标注、小说多角色配音、小说分角色朗读、有声书分角色、广播剧台词本整理、novel dialogue speaker tagging
