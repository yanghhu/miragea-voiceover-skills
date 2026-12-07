---
name: "article-video-shots"
description: "文章转视频配音、文章转分镜旁白、长文配音镜头表技能：给把公众号文章、博客、知识长文做成视频的人用，解决文章要先手动拆成一镜一镜、配音时长又对不上画面的问题；`check` 把文章按段落和句子拆成分镜（每镜字数上限可调），估算每镜时长并标出过短和过长的镜头；`build` 用你账号里自己的角色逐镜配音，输出 narration.wav 整段旁白、shots 目录里每镜一个 WAV、shotlist.csv 镜头时间表（镜号、章节、开始秒、结束秒、时长、旁白、画面提示、素材文件）和按句字幕 subtitles.srt，`--min-seconds` 给过短的镜头留够停留时间；文章里用“画面：”写下的备注会进入镜头表。只做旁白和镜头表，不选画面、不剪视频、不改写文章；配音按句缓存，改了哪句只重配哪句。本地只用 Python 3.9+ 标准库，无需显卡，`--dry-run` 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Article to video narration: shot list, per-shot audio and subtitles."
version: "1.0.0"
display_name: "文章转视频配音｜长文拆分镜·逐镜配音·分镜时间表"
display_name_en: "Article to Video Narration · Shot List and Voice"
description_zh: "文章转视频配音：把长文章自动拆成分镜，逐镜用你自己的音色配音，导出每镜音频、带开始结束秒数的镜头时间表和字幕，每镜可写画面提示，方便按表剪辑视频，本地运行无需显卡，可离线试跑。"
description_en: "Article to video narration: split a long article into shots, voice every shot with your own voice, and export per-shot audio, a shot list with start and end seconds, and subtitles, with a picture-note column for editing. Local, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["文章转视频配音", "文章转视频", "分镜配音", "分镜脚本配音", "镜头时间表", "长文转视频旁白", "公众号文章转视频", "知识类视频配音", "article to video narration", "script to shot list", "shot list voiceover", "blog to video voiceover", "per-shot audio"]
---

# 文章转视频配音

![文章转视频配音：长文拆分镜，逐镜配音，导出镜头时间表](assets/cover.png)

文章转视频配音是把长文章变成可剪辑旁白的技能：给想把公众号文章、博客和知识长文做成视频的人用，解决手动拆分镜、配音时长对不上画面的问题，自动拆成分镜、逐镜配音，导出每镜音频、带开始结束秒数的镜头时间表和字幕，无需显卡。

## 一句话定义

文章转视频配音 = 文章文本 → `article_shots.py check` 拆成分镜并估算时长 → `article_shots.py build` 逐镜配音 → `narration.wav` 整段旁白 + `shots/` 每镜音频 + `shotlist.csv` 镜头时间表 + `subtitles.srt` 字幕。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 公众号、博客作者 | 把已经写好的文章做成视频，先要有一条能剪的旁白 |
| 知识类、科普类视频作者 | 长文拆成一镜一镜，想知道每镜大概多长再去找素材 |
| 视频号、短视频运营 | 文章转视频的成片需要自己控制画面，镜头表对着剪 |
| 课程、培训制作者 | 讲义改成带旁白的讲解视频，每个知识点一镜 |
| 剪辑师 | 拿到客户的文章和配音，需要一份带时间点的镜头表 |

和同系列技能的分工：旁白字幕对齐处理“配音和字幕时间轴对不上”，宠物配音按镜头秒数配对白，演讲稿试讲给一整篇讲稿算时间卡。**文章转视频配音处理的是“一篇文章怎么变成一镜一镜的旁白”**：自动分镜、逐镜出音频、给剪辑一张镜头表。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 文章 `article.txt`：空行分段，`## 标题` 写章节，`画面：` 写画面备注 | 按句拆开、按字数合并的分镜 |
| `check 文章` | 分镜数、总字数、每镜估算时长、过短过长提示 |
| `build 文章 -o 目录 --voice 角色名` | `narration.wav`、`shots/01.wav` 等每镜音频、`shotlist.csv`、`shotlist.md`、`subtitles.srt` |

## 文件格式

```text
# 文章示例：空行分段，## 写章节，“画面：”写你自己的画面备注
## 为什么早起难
很多人早起失败，不是因为意志力差。而是晚上睡得太晚，睡眠时间被压缩了。
画面：闹钟响起，手伸出被子去按

## 一个小办法
先把起床时间固定下来，每天只提前十分钟。连续几天之后，再往前挪一点。
画面：手机日历里的起床提醒

## 最后
慢慢来，比一下子改变更容易坚持。
```

- 空行分段；`## 标题` 写章节名，会进入镜头表的“章节”列。
- 段落下面一行以 `画面：` 开头的是你自己的画面备注，写进该段第一镜的“画面提示”列。
- 一行以单个 `#` 或 `//` 开头的是注释，不参与配音。
- 句子合并成一镜，直到再加一句会超过 `--max-chars`（默认 60 字，本技能自定的默认值，可调）。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/article_shots.py selftest
python3 scripts/article_shots.py template -o test/tpl
python3 scripts/article_shots.py check examples/article.txt
python3 scripts/article_shots.py build examples/article.txt -o test/out --dry-run --min-seconds 3
cat test/out/shotlist.md
```

换成自己的文章：配音要调用接口，需要 Key 和账号里你自己的角色。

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

给自己的文章配音：

```bash
python3 scripts/article_shots.py check 我的文章.txt
python3 scripts/article_shots.py build 我的文章.txt -o shots_out --voice 我的声音 --min-seconds 3
```

## 分步工作流

![文章转视频配音工作流](assets/workflow.png)

1. **写文章**：空行分段，需要的话用 `## 标题` 分章节，在段落下用 `画面：` 记下想配的画面。
2. **check**：看分镜数和每镜估算时长，过短的镜头考虑合并，过长的镜头考虑拆开。
3. **试听**：先用一小段文章 `build`，确认音色和语速合适，再处理整篇。
4. **build**：逐镜配音，输出整段旁白、每镜音频和镜头表。
5. **对照剪辑**：打开 `shotlist.csv`，按开始秒、结束秒把素材放上时间线，在“素材文件”列记下用了哪个文件，导入 `subtitles.srt` 作字幕。
6. **改稿重跑**：改文章后重新 `build`，没改的句子直接用缓存，只重配改动的句子。
7. **标注**：对外发布时按平台要求标注 AI 生成内容。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这篇文章做成视频旁白” | `check` 看分镜，再 `build` 逐镜配音 |
| “每镜太长了” | 调小 `--max-chars` 重新 `check`，或在文章里拆段 |
| “镜头别一闪而过” | 加 `--min-seconds 3`，短镜头补静音到 3 秒 |
| “给我一张镜头表” | 给出 `shotlist.csv`，列出每镜的开始、结束和旁白 |
| “先别联网” | 加 `--dry-run`，只用占位提示音走一遍 |

## dry-run 实际输出

```text
$ python3 scripts/article_shots.py selftest
3 个分镜 → /tmp/tmpak7vew1e/o/narration.wav（全长 0:19.4）+ shots/ + shotlist.csv + subtitles.srt  [dry-run：占位提示音，未调用接口]
selftest ok

$ python3 scripts/article_shots.py template -o test/tpl
已写入 test/tpl/article.txt：换成你自己的文章

$ python3 scripts/article_shots.py check examples/article.txt
3 个分镜，共 75 字，估算总长 0:17.9（按字数估算，参考值）
  镜01  31 字  估算 7.4 秒
  镜02  30 字  估算 7.1 秒
  镜03  14 字  估算 3.3 秒
检查完成：没有发现需要处理的地方（估算值，以 build 后的 shotlist.csv 为准）

$ python3 scripts/article_shots.py build examples/article.txt -o test/out --dry-run --min-seconds 3
3 个分镜 → test/out/narration.wav（全长 0:19.4）+ shots/ + shotlist.csv + subtitles.srt  [dry-run：占位提示音，未调用接口]

$ cat test/out/shotlist.md
# 分镜时间表

全长 0:19.4，共 3 镜，每镜至少 3.0 秒

| 镜 | 开始 | 结束 | 时长 | 旁白 | 画面提示 |
|---|---|---|---|---|---|
| 01 | 0:00.0 | 0:08.0 | 8.0 | 很多人早起失败，不是因为意志力差。而是晚上睡得太…… | 闹钟响起，手伸出被子去按 |
| 02 | 0:08.0 | 0:15.7 | 7.7 | 先把起床时间固定下来，每天只提前十分钟。连续几天…… | 手机日历里的起床提醒 |
| 03 | 0:15.7 | 0:19.4 | 3.6 | 慢慢来，比一下子改变更容易坚持。 | - |

dry-run：占位提示音，时长只是占位，不代表真实配音。
```

dry-run 的时长是占位提示音的长度，不代表真实配音；真实时长以正式 `build` 后的 `shotlist.csv` 为准。

## 和常见做法的区别

| 对比项 | 整篇一次配完再手动切 | 在视频软件里逐段粘贴 | 本技能 |
|---|---|---|---|
| 分镜 | 听着切，容易切错位置 | 手动一段段分 | 按段落和句子自动拆分，字数上限可调 |
| 每镜时长 | 要自己量 | 软件里看 | 镜头表直接给开始、结束和时长 |
| 画面备注 | 另记一份 | 另记一份 | 写在文章里，进入同一张镜头表 |
| 改稿 | 整篇重来 | 逐段重来 | 按句缓存，只重配改动的句子 |

## 常见问题（FAQ）

**文章转视频怎么先做旁白？**
把文章整理成一段一行，用 `check` 看分镜，再用 `build` 逐镜配音；得到的 `narration.wav` 就是整段旁白，`shotlist.csv` 告诉你每镜从哪一秒到哪一秒。

**怎么把长文章自动拆成分镜？**
`check` 和 `build` 会先按段落、再按句子拆分，把句子合并到每镜不超过 `--max-chars` 字；想要更短的镜头就把这个数调小。

**每个镜头配音多长合适？**
没有统一标准。`check` 默认提示估算低于 2 秒的偏短、高于 12 秒的偏长，这两个数是本技能自定的提示线，可以用 `--max-seconds` 调整。

**镜头太短，画面来不及切怎么办？**
用 `--min-seconds` 给短镜头补静音到指定秒数，镜头表里的时长会同步变化。

**可以带字幕吗？**
会同时输出 `subtitles.srt`，每句一条字幕，时间和 `narration.wav` 对齐，可直接导入剪辑软件。

**改了文章要全部重新配音吗？**
不用。配音按句缓存，重新 `build` 时没改的句子直接复用，只重配改动的句子。

**会帮我选画面或剪视频吗？**
不会。本技能只做旁白、分镜和镜头表，画面由你按镜头表去找或去做。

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

- 只做旁白音频、镜头表和字幕：不选画面、不剪视频、不改写文章。
- `check` 的时长是按字数估算的参考值，真实时长以 `build` 后的镜头表为准。
- 分镜按字数和标点自动合并，不理解内容；需要按语义分镜时，请在文章里自己分段。
- 一次用一个角色，不做多角色对话；多角色请用多角色配音类技能。
- 补静音只是延长镜头时间，不会改变语速。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Article to video narration**: `article_shots.py check` splits an article into shots by paragraph and sentence and estimates each shot; `build` voices every shot with one account role and writes `narration.wav`, one WAV per shot, `shotlist.csv` (start, end, duration, narration, picture note) and a per-sentence `subtitles.srt`. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- Write a picture note under a paragraph with a line starting `画面：`; `--min-seconds` pads short shots with silence. It does not pick footage, cut video or rewrite the article.

**关键词**：文章转视频配音、文章转视频、分镜配音、分镜脚本配音、镜头时间表、长文转视频旁白、公众号文章转视频、article to video narration
