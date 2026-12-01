---
name: "poetry-recitation"
description: "诗歌朗诵配音、配乐朗诵、经典诵读音频制作技能：把诗歌稿（`# 静夜思 | 李白` 开一首诗，一行一句，空行分节，`合：` 标出齐诵的句子）用 Miragea 账号里你自己的角色配成朗诵音频：自动报诗名和作者，句间、节间按设定停顿，领诵和齐诵可用两个不同角色，逐首输出 `01_静夜思.wav`，同时输出整场 recital.wav、recital.srt 字幕、recital.lrc 歌词式时间轴、transcript.txt 文字稿和 items.csv 清单；`--bgm` 垫上你自己有权使用的 WAV 配乐，循环、渐入渐出并在人声处自动压低，`check` 离线估算时长，`--only 2` 只重做指定的一首。适用于语文老师、朗诵会和元旦晚会筹备者、诵读比赛选手、公众号和短视频作者。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Poetry recitation audio, lead and chorus voices, music bed ducking."
version: "1.0.0"
display_name: "诗歌朗诵配音｜配乐朗诵·经典诵读·领诵齐诵"
display_name_en: "Poetry Recitation Audio · Lead and Chorus Voices"
description_zh: "诗歌朗诵配音工具：把诗歌稿按行、按节配成朗诵音频，诗名作者自动报幕，支持领诵加齐诵两个角色，可垫自备配乐并自动压低，输出整场音频、逐首文件、字幕和文字稿，本地无需显卡运行。"
description_en: "Poetry recitation audio maker: a poem script becomes recitation audio with title and author announced, line and stanza pauses, a lead voice plus a chorus voice and an optional music bed of your own ducked under the voice; one file per poem plus a full recital audio, subtitles and transcript."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["诗歌朗诵配音", "配乐朗诵", "经典诵读", "朗诵音频制作", "领诵齐诵", "古诗朗诵", "诗朗诵稿配音", "元旦晚会朗诵", "AI配音", "声音克隆", "poetry recitation audio", "poem voiceover", "recital audio", "music bed ducking", "voice cloning"]
---

# 诗歌朗诵配音

![诗歌朗诵配音：领诵齐诵与配乐](assets/cover.png)

诗歌朗诵配音是一个把诗歌稿配成朗诵音频的 Agent 技能：给语文老师、朗诵会筹备者和诵读爱好者用，自动报诗名作者，按行和按节停顿，领诵与齐诵可分两个角色，还能垫上自备配乐并在人声处自动压低，输出逐首音频、整场音频、字幕和文字稿，本地无需显卡。

## 一句话定义

诗歌朗诵配音 = 一份诗歌稿 → `poem_recital.py build 诗稿.txt --voice-lead 领诵角色 --voice-chorus 齐诵角色` → 每首先报诗名和作者，按行、按节停顿朗诵，得到 `poems/01_静夜思.wav` 逐首音频，另有 `recital.wav` 整场音频、`recital.srt` 字幕、`recital.lrc` 歌词式时间轴、`transcript.txt` 文字稿和 `items.csv` 清单；需要配乐时加 `--bgm 你的配乐.wav`。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 语文老师 | 给古诗和课文做示范朗诵音频，课堂播放或发到班级群 |
| 朗诵会、元旦晚会筹备者 | 先把诗朗诵稿配成试听，确认节奏、分行和领诵齐诵的分工 |
| 诵读比赛选手 | 用自己的声音做跟读示范，反复对照停顿和语速 |
| 公众号、短视频作者 | 给诗歌类内容配朗诵音轨，附字幕和歌词式时间轴 |
| 家长和自学者 | 把喜欢的诗做成睡前听读音频 |

本技能只朗诵你提供的诗文：公版古诗、你自己的原创诗，或已获授权的作品。它不写诗、不生成配乐。和同系列技能的分工：AI有声书做长篇章节，睡前故事做绘本分页，**诗歌朗诵配音做短诗的行与节停顿、报幕和领诵齐诵**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `诗稿.txt`：`# 标题 \| 作者` 开一首诗；一行一句；空行分节；`合：` 为齐诵；`[停顿 1.5]` 为额外停顿 | `poems/01_静夜思.wav` 等：每首一个文件，含报幕和结尾留白 |
| `--voice-lead`、`--voice-chorus`：领诵和齐诵的账号角色 | `recital.wav`：整场音频；`recital.srt`：字幕；`recital.lrc`：歌词式时间轴 |
| `--line-gap`、`--stanza-gap`、`--speed`：行停顿、节停顿、语速 | `transcript.txt`：文字稿；`items.csv`：序号、标题、作者、文件、时长 |
| `--bgm` 自备配乐 WAV、`--only 2` 只重做第 2 首 | `cache/`：按句缓存，改一首只重配改过的句子 |

## 能力一览

| 项目 | 说明 |
|---|---|
| 脚本格式 | `# 标题 \| 作者` 分首；`领：` 或无标签为领诵，`合：` `齐：` 为齐诵；空行为节间停顿；`[停顿 秒数]` 单独一行 |
| 检查 | `check` 逐首统计行数、节数、齐诵行数和预估时长 |
| 报幕 | 默认由领诵角色读《诗名》和作者；`--no-title` 不报幕 |
| 停顿 | `--line-gap` 默认 0.8 秒，`--stanza-gap` 默认 2 秒，`--title-gap` 报幕后停顿 |
| 配乐 | `--bgm` 读取你自己有权使用的 WAV，循环铺底、渐入渐出，人声处自动压低（`--duck`、`--bgm-gain` 可调）；`demo-bgm` 只合成一段离线试跑用的和弦铺底；`mix` 可单独给已有人声加配乐 |
| 增量 | `--only` 只重做指定的一首；句子按文字、音色和语速缓存，断网后重跑续做 |
| 语速与模型 | `--speed` 0.25–4，朗诵可试 0.85–0.95；`--model expressive\|standard`；`--language` 为语言提示 |
| 本地依赖 | Python 3.9+ 标准库，无需显卡；输出单声道 WAV |

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/poem_recital.py selftest
python3 scripts/poem_recital.py check examples/poems.txt
python3 scripts/poem_recital.py build examples/poems.txt -o test --voice-lead 领诵角色 --voice-chorus 齐诵角色 --dry-run
```

正式生成需要 Miragea 的 API Key 和账号里你自己的角色（https://miragea.ai）：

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
python3 scripts/poem_recital.py build 我的诗稿.txt -o recital --voice-lead 我的声音 --voice-chorus 我的声音 --speed 0.9
python3 scripts/poem_recital.py build 我的诗稿.txt -o recital --voice-lead 我的声音 --only 2 --bgm 我的配乐.wav
```

## 分步工作流

![诗歌朗诵配音工作流](assets/workflow.png)

1. **排稿**：每首诗用 `# 标题 | 作者` 开头，一行一句，段落之间空一行；需要齐诵的句子前写 `合：`。
2. **检查**：`check 诗稿.txt` 看每首的行数、节数和大概时长。
3. **试听**：先 `--only 1` 生成第一首，确认音色、语速和停顿，朗诵一般比日常说话慢一点。
4. **整场生成**：`build 诗稿.txt -o recital --voice-lead 角色甲 --voice-chorus 角色乙`。
5. **加配乐（可选）**：加 `--bgm 配乐.wav`，配乐必须是你有权使用的文件；想先试效果可用 `demo-bgm` 生成的和弦铺底。
6. **交付**：逐首文件发给对应的人，`recital.wav` 用于整场播放，`recital.srt` 和 `recital.lrc` 做字幕。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这几首古诗配成朗诵音频” | `check` → `build --voice-lead 我的声音` |
| “最后两句用齐诵” | 在这两行前加 `合：`，用 `--voice-chorus` 指定第二个角色 |
| “节奏慢一点，更有感情” | `--speed 0.9`，必要时加大 `--line-gap`、`--stanza-gap` |
| “加一段轻音乐垫底” | `--bgm 你的配乐.wav` |
| “第 2 首改了，只重做这首” | 改稿后 `build --only 2` |
| “不要报诗名” | `--no-title` |

## dry-run 实际输出

```text
$ python3 scripts/poem_recital.py selftest
2 首 → /tmp/tmp9uc2mk52/o/（poems/ 每首一个音频 / recital.wav / recital.srt / recital.lrc / transcript.txt / items.csv）全场约 0.5 分钟  [dry-run：占位音频，未调用接口]
selftest ok

$ python3 scripts/poem_recital.py check examples/poems.txt
01  《静夜思》  李白  4 行  2 节  合诵 2 行  约 13 秒
02  《登鹳雀楼》  王之涣  4 行  1 节  合诵 2 行  约 12 秒
03  《春晓》  孟浩然  4 行  2 节  合诵 0 行  约 13 秒
共 3 首，全场约 0.6 分钟（粗估，以 build 实际结果为准）

$ python3 scripts/poem_recital.py build examples/poems.txt -o test --voice-lead 领诵角色 --voice-chorus 齐诵角色 --dry-run
3 首 → test/（poems/ 每首一个音频 / recital.wav / recital.srt / recital.lrc / transcript.txt / items.csv）全场约 0.9 分钟  [dry-run：占位音频，未调用接口]

$ cat test/items.csv
no,title,author,file,seconds
1,静夜思,李白,01_静夜思.wav,14.9
2,登鹳雀楼,王之涣,02_登鹳雀楼.wav,14.1
3,春晓,孟浩然,03_春晓.wav,14.9

$ python3 scripts/poem_recital.py demo-bgm bed.wav --seconds 20
已生成测试用配乐 bed.wav（20 秒，脚本合成的和弦铺底，仅用于试跑混音）

$ python3 scripts/poem_recital.py build examples/poems.txt -o test_bgm --voice-lead 领诵角色 --only 2 --bgm bed.wav --stanza-gap 3 --dry-run
1 首 → test_bgm/（poems/ 每首一个音频 / recital.wav / recital.srt / recital.lrc / transcript.txt / items.csv）全场约 0.3 分钟，已垫配乐  [dry-run：占位音频，未调用接口]
```

## 示例诗稿（examples/poems.txt，公版古诗）

```text
# 古诗朗诵小专场（原创编排，诗文为公版古诗）
# 静夜思 | 李白
床前明月光，
疑是地上霜。

合：举头望明月，
合：低头思故乡。
# 登鹳雀楼 | 王之涣
白日依山尽，
黄河入海流。
[停顿 0.8]
合：欲穷千里目，
合：更上一层楼。
# 春晓 | 孟浩然
春眠不觉晓，
处处闻啼鸟。

夜来风雨声，
花落知多少。
```

## 和常见做法的区别

| 对比项 | 请人现场录音 | 网页配音工具 | 本技能 |
|---|---|---|---|
| 行与节停顿 | 靠录音者把握 | 手动插入停顿 | `--line-gap`、`--stanza-gap` 统一设置，空行自动分节 |
| 领诵与齐诵 | 需要多人 | 逐句切换音色 | `合：` 标记，自动用第二个角色 |
| 报诗名作者 | 另外录制 | 另外拼接 | 自动报幕 |
| 配乐 | 后期软件处理 | 另行混音 | `--bgm` 垫自备配乐，人声处自动压低 |
| 改一首 | 重录 | 整段重做 | `--only` 只重做这一首 |
| 声音 | 录音者本人 | 通用音色 | 账号里你自己的角色 |

## 常见问题（FAQ）

**诗歌朗诵音频怎么自己制作？**
把诗按 `# 标题 | 作者` 写成 TXT，一行一句，空行分节，运行 `build 诗稿.txt --voice-lead 角色名`；先加 `--dry-run` 离线试跑。

**配乐朗诵怎么给朗诵加背景音乐？**
加 `--bgm 你的配乐.wav`：配乐会循环铺底，开头渐入、结尾渐出，人声出现时自动压低。配乐文件需要是你自己有权使用的 WAV，本技能不生成配乐。

**领诵和齐诵怎么用两个不同的声音？**
在齐诵的行前写 `合：`，再用 `--voice-lead` 和 `--voice-chorus` 分别指定账号里的两个角色；没有标签的行都是领诵。

**经典诵读怎么控制节奏，停顿多长合适？**
`--line-gap` 控制行间停顿（默认 0.8 秒），`--stanza-gap` 控制节间额外停顿（默认 2 秒），`--speed 0.9` 放慢语速；也可以在稿子里单独一行写 `[停顿 1.5]`。

**能自动报诗名和作者吗？**
可以，默认由领诵角色读《诗名》和作者；不需要就加 `--no-title`。

**改了一首诗，要整场重做吗？**
不需要。用 `--only 2` 只重做第 2 首，句子按文字、音色和语速缓存，没改的句子直接复用。

**能提供诗歌或帮我写朗诵稿吗？**
不能。本技能只负责把你提供的诗文配成音频；请使用公版作品、你自己的原创或已获授权的文字。

**元旦晚会、诵读比赛的朗诵稿能用吗？**
可以用来试听节奏和分工，成品音频按活动要求标注 AI 生成内容；比赛是否允许使用合成声音以主办方规则为准。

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

- 只生成人声，不生成配乐；`--bgm` 只混合你自己提供的 WAV 文件。
- 时长按字数粗估，以 `build` 实际结果和 `items.csv` 为准。
- 领诵和齐诵都必须是账号里已有的角色；齐诵是同一角色朗读的单声道，不是真人合唱。
- 语气由所选角色和 `--speed` 决定，本技能不做逐字重音或平仄标注。
- `--dry-run` 输出占位音频，只用于检查结构、停顿和文件名。
- 诗文版权由你负责核对，不要用于冒充他人朗诵。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Poetry recitation audio**: a poem script (`# Title | Author`, one line per poem line, blank line between stanzas, `合：` for chorus lines) → `poem_recital.py build poems.txt --voice-lead RoleA --voice-chorus RoleB` → one WAV per poem with title and author announced and line and stanza pauses.
- **Extras**: `recital.wav` for the whole recital, `recital.srt`, `recital.lrc`, `transcript.txt` and `items.csv`; `--bgm` ducks your own WAV music under the voice; `check` works offline; `--only 2` re-voices one poem.
- Uses roles from your own account. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：诗歌朗诵配音、配乐朗诵、经典诵读、朗诵音频制作、领诵齐诵、古诗朗诵、AI配音、poetry recitation audio、poem voiceover、music bed ducking
