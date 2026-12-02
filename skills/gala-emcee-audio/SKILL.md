---
name: "gala-emcee-audio"
description: "年会主持串词、年会串场词、报幕词配音技能：把一份“# 编号 | 环节名”加男女轮流发言的主持稿，用 Miragea 账号里你自己的两个角色配成每个环节一个的音频，可导入你自己的播放设备；配音前先检查：单个环节是否太长、单句是否太长、是否用了套话、有没有开场和结束环节；`build` 同时输出 cuecard.md 主持手卡（每环节时长和主持词）、items.csv、transcript.txt，编号以 spare 开头的环节作为备用救场段，`--only` 只重做改过的环节；`countdown` 生成抽奖或跨年的十到一倒计时音频，可接一句祝福。适用于企业行政和人事、活动策划、学校社团、线上云年会。只生成音频和手卡，不撰写主持词、不对接音响或直播系统。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Gala emcee audio, host script voiceover, lucky draw countdown, cue card."
version: "1.0.0"
display_name: "年会主持串词｜报幕词配音·男女主持·抽奖倒计时"
display_name_en: "Gala Emcee Audio · Host Script · Countdown"
description_zh: "年会主持串词：把开场、抽奖、颁奖、致谢的主持稿写成脚本，先检查时长和长句，再用账号里你自己的角色配成男女轮流的每环节音频，另出主持手卡和抽奖倒计时，本地无需显卡可离线试跑。"
description_en: "Gala emcee audio maker: a host script with opening, lucky draw, awards and closing segments is checked for long segments, long lines and cliche phrases, then voiced with two of your own account roles taking turns, one WAV per segment, plus a cue card and a draw countdown."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["年会主持串词", "年会串场词", "年会主持词配音", "报幕词配音", "抽奖倒计时音频", "主持手卡", "迎新年会", "晚会串词", "AI配音", "声音克隆", "gala emcee audio", "host script voiceover", "event MC script", "countdown audio", "voice cloning"]
---

# 年会主持串词

![年会主持串词：主持稿检查与环节音频](assets/cover.png)

年会主持串词是一个把年会主持稿做成音频文件的 Agent 技能：给企业行政、活动策划、学校社团用，先检查环节时长、长句和套话，再配成男女主持轮流的每环节音频，另出主持手卡和抽奖倒计时，本地无需显卡。

## 一句话定义

年会主持串词 = 一份 `# 编号 | 环节名` 加男、女两位主持轮流发言的脚本 → `emcee_audio.py build 主持稿.txt --voice-a 角色名` → 先检查串词（单环节时长、过长的句子、套话、有没有开场和结束），再逐句配音，得到 `segments/open.wav`、`segments/lottery1.wav` 等每环节一个的音频文件，另有 `cuecard.md` 主持手卡；需要抽奖或跨年倒数时，用 `countdown` 生成倒计时音频。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 企业行政和人事 | 年会、迎新会、团建要有开场、抽奖、颁奖、致谢的串场音频，主持人临时缺席也能顶上 |
| 活动策划和婚庆公司 | 多场活动共用一套环节编号，改一个环节只重做这一个 |
| 学校和社团 | 元旦晚会、毕业晚会的报幕、节目串场 |
| 线上直播和云年会 | 没有真人主持时，用提前配好的音频衔接节目 |
| 兼职主持的同事 | 先听一遍成品，掐准每段时长再上台，备用段落提前备好 |

本技能只生成主持音频和手卡，不撰写主持词、不播放、不对接音响或直播系统。主持词由你或 Agent 另行写作（可以是你自己公司的真实故事）。和同系列技能的分工：文字转语音是单段转换；诗歌朗诵面向诗词；**年会主持串词专做多环节主持稿：先检查，再按环节出音频，另给手卡和倒计时**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `主持稿.txt`：`# 编号 \| 环节名` 开一个环节；下面每行一句，`男：`（甲、A）或 `女：`（乙、B）标明谁说；`[停顿 1.5]` 单独一行加停顿；`//` 开头为注释；编号以 spare 开头的是备用段 | `segments/编号.wav`：每个环节一个音频，两位主持轮流 |
| `--voice-a`、`--voice-b`：账号里的两个角色（只给一个则两位共用） | `cuecard.md`：编号、环节、时长、主持词，一页手卡；正式环节合计时长和 1.2 倍余量 |
| `--gap`、`--tail`、`--speed`、`--only` | `items.csv`、`transcript.txt`；只重做指定环节 |
| `countdown --from 10 --end-text 新年快乐！` | 一个倒计时 WAV：十、九、……、一，每个数占固定秒数，结尾可接一句话 |

## 能力一览

| 项目 | 说明 |
|---|---|
| 串词检查 | `check` 估算每个正式环节的时长（默认超过 40 秒提醒，`--max-seconds` 可调）；单句超过 40 字提醒（`--max-chars` 可调）；出现“让我们用热烈的掌声”“岁月如歌”“流年似水”这类套话提醒；没有开场或结束环节提醒；合计时长另给 1.2 倍余量 |
| 双人轮流 | 男、女（甲、乙、A、B）两种标签，各用一个账号角色；不写标签的行算主持 A |
| 读法 | `2026年` 按数字逐位读成“二零二六年”，其余数字原样交给声音引擎 |
| 备用段 | 编号以 `spare` 开头的环节标为备用，单独出音频，不计入正式时长，用于节目超时、设备故障等救场 |
| 倒计时 | `countdown` 按 `--interval` 秒数逐个报数，1 到 60 可选，结尾可接一句话 |
| 重做 | `--only open,lottery1` 只重做这两个环节；句子按内容缓存，改一句只重配这一句 |
| 语速与模型 | `--speed` 0.25–4；`--model expressive\|standard`；`--language` 为语言提示 |
| 本地依赖 | Python 3.9+ 标准库，无需显卡 |

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/emcee_audio.py selftest
python3 scripts/emcee_audio.py check examples/emcee_script.txt
python3 scripts/emcee_audio.py build examples/emcee_script.txt -o test --dry-run
python3 scripts/emcee_audio.py countdown -o test/countdown.wav --from 10 --end-text 新年快乐！ --dry-run
```

正式生成需要 Miragea 的 API Key 和账号里你自己的两个角色（https://miragea.ai）：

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
python3 scripts/emcee_audio.py build 我的主持稿.txt -o out --voice-a 男主持 --voice-b 女主持
python3 scripts/emcee_audio.py build 我的主持稿.txt -o out --voice-a 男主持 --voice-b 女主持 --only lottery1
python3 scripts/emcee_audio.py countdown -o out/countdown.wav --from 10 --voice 男主持 --end-text 新年快乐！
```

## 分步工作流

![年会主持串词工作流](assets/workflow.png)

1. **列环节**：开场、各轮抽奖、颁奖、节目串场、结束致谢，再备两三段备用，每个起一个编号。
2. **写稿**：先给每个环节写具体的事（今年公司真正发生的事），再分成短句，男女轮流接话。
3. **检查**：`check 主持稿.txt`，按提醒删减过长的环节、拆开长句、换掉套话，确认有开场和结束。
4. **试听**：先 `build --only open` 听音色和语速，再整份生成。
5. **彩排**：用 `cuecard.md` 的时长对照流程表；颁奖、合影、上下台的时间要另算，整场再乘 1.2 留余量。
6. **现场**：按编号播放对应环节；抽奖前播放 `countdown` 音频。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我做一套年会主持串词的音频” | 先和你确认环节和今年的真实事件，写成主持稿，`check` → `build` |
| “这个环节是不是太长了” | `check`，按提醒的环节删减 |
| “再来一个备用救场段” | 在脚本末尾加 `# spare_2 \| 名称` 环节，`build --only spare_2` |
| “抽奖前要十秒倒计时” | `countdown --from 10`，可加 `--end-text` |
| “只重做颁奖那一段” | 改稿后 `build --only award` |
| “男女主持用不同声音” | `--voice-a` 和 `--voice-b` 各指定一个账号角色 |

## dry-run 实际输出

```text
$ python3 scripts/emcee_audio.py selftest
2 个环节 → /tmp/tmp_ak9weu1/o/segments/（每个环节一个 WAV）+ cuecard.md + items.csv + transcript.txt  [dry-run：占位音频，未调用接口]
倒计时 3 到 1，每个数占 1.0 秒，结尾：新年快乐！ → /tmp/tmp_ak9weu1/c.wav（4.0 秒）  [dry-run：占位音频，未调用接口]
selftest ok

$ python3 scripts/emcee_audio.py check examples/emcee_script.txt
open         开场          64 字  约   15 秒  
lottery1     三等奖抽奖       46 字  约   12 秒  
award        年度团队颁奖      33 字  约    8 秒  
spare_1      备用：节目超时救    31 字  约    7 秒  备用
close        结束致谢        24 字  约    6 秒  
共 5 个环节（备用 1 段），串词合计约 0.7 分钟；按 1.2 倍留机动余量约 0.8 分钟（粗估，颁奖、合影、上下台等流程时间另算）
串词检查：无提醒

$ python3 scripts/emcee_audio.py check examples/emcee_script_bad.txt
open         欢迎          61 字  约   14 秒  
lottery1     抽奖          91 字  约   19 秒  
共 2 个环节（备用 0 段），串词合计约 0.6 分钟；按 1.2 倍留机动余量约 0.7 分钟（粗估，颁奖、合影、上下台等流程时间另算）
提醒：open 有一句 56 字，超过 40 字：口播换气困难，建议拆成短句：岁月如歌，金鸡报喜，流年……
提醒：open 用了套话“让我们用热烈的掌声”：换成与你们公司今年相关的具体内容更有现场感
提醒：open 用了套话“岁月如歌”：换成与你们公司今年相关的具体内容更有现场感
提醒：open 用了套话“流年似水”：换成与你们公司今年相关的具体内容更有现场感
提醒：lottery1 有一句 87 字，超过 40 字：口播换气困难，建议拆成短句：下面进入抽奖环节，奖品一……
提醒：没有找到结束环节（编号或名称里带“结束”“闭幕”或“致谢”）
串词检查：6 条提醒（只是建议，不影响 build）

$ python3 scripts/emcee_audio.py build examples/emcee_script.txt -o test --dry-run
5 个环节 → test/segments/（每个环节一个 WAV）+ cuecard.md + items.csv + transcript.txt  [dry-run：占位音频，未调用接口]

$ python3 scripts/emcee_audio.py countdown -o test/countdown.wav --from 10 --end-text 新年快乐！ --dry-run
倒计时 10 到 1，每个数占 1.0 秒，结尾：新年快乐！ → test/countdown.wav（11.0 秒）  [dry-run：占位音频，未调用接口]

$ cat test/items.csv
id,name,kind,file,seconds
open,开场,正式,open.wav,15.6
lottery1,三等奖抽奖,正式,lottery1.wav,12.7
award,年度团队颁奖,正式,award.wav,8.3
spare_1,备用：节目超时救场,备用,spare_1.wav,8.1
close,结束致谢,正式,close.wav,6.4
```

## 示例主持稿（examples/）

```text
// 虚构星河科技有限公司年会串词（示例，公司和人物均为虚构）
# open | 开场
男：各位同事，晚上好！
女：欢迎来到星河科技2026年迎新年会。
男：今年我们把新版本按时交付了，今晚只谈开心，不看报表。
女：先请出今晚第一个节目。
# lottery1 | 三等奖抽奖
男：下面是大家最关心的抽奖环节。
女：三等奖十名，奖品是智能音箱。
[停顿 1]
男：大屏幕准备好了吗？我们倒数十秒开奖。
# award | 年度团队颁奖
女：这一年，客服组接了十万通电话，一通没落下。
男：有请客服组全体上台领奖。
# spare_1 | 备用：节目超时救场
男：节目还在准备，我们先来一个小问答。
女：谁猜对了今年公司搬了几层楼？
# close | 结束致谢
女：感谢各位这一年的付出。
男：祝大家新年快乐，明年再见！
```

`examples/emcee_script_bad.txt` 是故意写得有问题的稿子，用来演示 `check` 会提醒什么。示例中的公司和人物均为虚构。

## 和常见做法的区别

| 对比项 | 真人主持 | 在线 TTS 网页逐段转换 | 本技能 |
|---|---|---|---|
| 串词检查 | 靠彩排 | 无 | 先检查环节时长、长句、套话、开场结尾 |
| 男女接话 | 两位主持 | 手动分开合成再拼 | 一份稿子里男女标签，自动轮流 |
| 手卡和时长 | 手写 | 无 | 自动出手卡和合计时长 |
| 备用救场 | 临场发挥 | 另行准备 | 备用段单独出音频 |
| 改一段 | 重新彩排 | 重新操作 | `--only` 只重做这一段，其余复用缓存 |

## 常见问题（FAQ）

**年会主持串词的音频怎么做？**
把年会拆成开场、抽奖、颁奖、致谢等环节，写成 `# 编号 | 环节名` 加男女轮流发言的主持稿，运行 `check` 检查后用 `build --voice-a --voice-b` 生成每环节一个的音频；先加 `--dry-run` 可离线试跑。

**年会串场词一般多长合适？**
这是行业经验，不是标准：很多主持人把单次串场控制在二三十秒内。本技能的提醒线默认是单环节 40 秒、单句 40 字，可用 `--max-seconds`、`--max-chars` 调整，最终以你自己掐表试读为准。

**AI 主持词配音能用在年会现场吗？**
可以把生成的音频导入你自己的播放设备使用。本技能只出音频文件，不对接音响和直播系统；现场请先试播，并按规则标注 AI 生成内容。

**抽奖倒计时音频怎么做？**
运行 `countdown -o 倒计时.wav --from 10 --voice 角色名 --end-text 新年快乐！`，会生成十、九、……、一的倒数音频，每个数默认占 1 秒，结尾可接一句话。

**报幕词和主持手卡能一起出吗？**
能。`build` 会同时写出 `cuecard.md`：每个环节的编号、时长和男女主持词，可打印或放进提词器；颁奖、合影、上下台的时间需要另算。

**改了一段要全部重做吗？**
不用。`build --only 编号` 只重做指定环节，已生成的句子按内容缓存，重跑不会重复配音。

**男女两位主持能用不同的声音吗？**
能。`--voice-a` 给男（甲、A）、`--voice-b` 给女（乙、B）指定账号里的两个角色；只给一个时两位共用。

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

- 只生成主持音频、手卡和倒计时，不撰写主持词、不改写稿件、不播放、不对接音响或直播系统。
- 时长按字数粗估，实际以 `cuecard.md` 里 build 后的时长为准；提醒线只是建议，不是标准。
- 一个环节里只有男、女两种标签；三位以上主持请拆成多个环节或自行合并。
- 倒计时每个数占固定秒数，念得比时间槽长时会被截到槽长，请先试听。
- `--dry-run` 输出占位音频，只用于检查结构、文件名和时长。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Gala emcee audio**: a script of `# id | segment name` blocks with `男：` (host A) and `女：` (host B) lines → `emcee_audio.py build script.txt --voice-a HostA --voice-b HostB` → each segment is checked (length, long lines, cliché phrases, opening and closing present) and voiced as one WAV with the two hosts taking turns.
- **Outputs**: `segments/id.wav`, `cuecard.md` (timings and lines), `items.csv`, `transcript.txt`; `countdown --from 10 --end-text ...` makes a 10-to-1 countdown file. Segments whose id starts with `spare` are backup segments.
- It makes audio files only; it does not write the host script or connect to a sound system. Uses roles from your own account. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：年会主持串词、年会串场词、年会主持词配音、报幕词配音、抽奖倒计时音频、主持手卡、AI配音、声音克隆、gala emcee audio、host script voiceover、countdown audio
