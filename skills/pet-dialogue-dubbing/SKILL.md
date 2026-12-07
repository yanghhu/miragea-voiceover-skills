---
name: "pet-dialogue-dubbing"
description: "宠物配音、萌宠短剧配音、猫狗说话视频配音技能：给拍宠物短视频的人用，解决“给自家猫狗编了对白，却要一句句配、每只宠物声音要固定、台词比镜头长”的问题；演员表里一行一只宠物（宠物名 = 账号里的角色名称 | 语速），台词表里一行一句（宠物名：台词 | 镜头秒数），`check` 先按字数估算每句能否放进镜头并检查宠物名；`build` 逐句用该宠物的角色配音，按镜头顺序排成 pets_mix.wav，再给 shots.csv 镜头表，`--fit` 可把超镜头的句子提高语速重配（不超过上限）；`template` 生成起步的演员表和台词表。只处理对白音轨，不处理画面、不做口型、不改变任何人的声音；角色须是你本人或已获授权的声音。本地只用 Python 3.9+ 标准库，无需显卡，`--dry-run` 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Pet short drama dubbing: one role per pet, lines fitted to video shots."
version: "1.0.0"
display_name: "宠物配音｜萌宠短剧对白·一宠一声·按镜头配音"
display_name_en: "Pet Dialogue Dubbing · One Voice per Pet, Per Shot"
description_zh: "宠物配音：给猫狗等萌宠短剧写好对白，每只宠物绑定账号里的一个角色和语速，按镜头秒数逐句配音并排好顺序，生成对白音轨、镜头表和超镜头提示，改一句只重配一句，本地运行无需显卡。"
description_en: "Pet dialogue dubbing: give every pet in a cat or dog short drama its own account role and speed, voice the lines in order against the length of each video shot, and get one dialogue track, a shot list and overrun warnings. Local, no GPU."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["宠物配音", "萌宠短剧配音", "猫狗说话视频怎么配音", "AI给宠物配音", "宠物短视频对白", "宠物短剧台词", "多只宠物不同声音", "镜头秒数配音", "pet voiceover", "talking pet video voice", "cat dog short drama dubbing", "AI pet dialogue", "per-shot voiceover"]
---

# 宠物配音

![宠物配音：每只宠物一个角色，按镜头秒数逐句配音，输出对白音轨和镜头表](assets/cover.png)

宠物配音是给萌宠短剧写好对白后的配音技能：给拍猫狗短视频的人用，解决每只宠物要用固定的声音、台词一句句配太费事、台词比镜头长的问题，每只宠物绑定账号里的一个角色和语速，按镜头秒数逐句配音并排好顺序，生成对白音轨、镜头表和超镜头提示，无需显卡。

## 一句话定义

宠物配音 = 演员表（宠物名 = 角色 | 语速）+ 台词表（宠物名：台词 | 镜头秒数）→ `pet_dub.py check` 估算每句能否放进镜头 → `pet_dub.py build` 逐句用该宠物的角色配音并按镜头顺序排好 → `pets_mix.wav` 对白音轨 + `shots.csv` 镜头表 + `clips/` 单句文件。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 拍猫狗日常短视频的人 | 给自家猫和狗编了一段斗嘴对白，两只宠物各用一个固定的声音 |
| 做萌宠短剧系列的人 | 一个系列几十集，每只宠物的声音每集都要一样 |
| 宠物账号的运营 | 先把对白音轨做出来，再去剪辑软件里按镜头摆放 |
| 带货和宣传短片的人 | 宠物做“代言”的小广告，台词要卡在几秒的镜头里 |
| 想试玩的新手 | 用起步模板改几句，十分钟内得到一条对白音轨 |

和同系列技能的分工：想先试听几个音色选角用选角试音；要把多角色台词按角色分轨用台词分轨导出；要按秒卡点的通用时间轴用时间轴配音。**宠物配音专门处理“一只宠物一个声音、台词跟着镜头走”的短剧对白**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 演员表 `cast.txt` | 宠物与账号角色、语速的对应关系 |
| 台词表 `script.txt` | 每句的宠物、台词和可选的镜头秒数 |
| `check` | 屏幕上每句的估算秒数、镜头秒数和提示 |
| `build -o 目录` | `pets_mix.wav` 对白音轨、`clips/` 单句 WAV、`shots.csv` 镜头表、`info.json` |

## 文件格式

演员表，一行一只宠物，语速可不写：

```text
# 宠物名 = 角色名称（账号里已有的角色，名称要完全一致）| 语速（可选，0.25–4）
# 也可以写 id:角色ID，角色ID 用 python3 scripts/miragea_audio.py actors 查看
旺财 = 我的声音A | 1.1
团子 = 我的声音B | 0.9
```

台词表，一行一句，镜头秒数可不写：

```text
# 宠物名：台词 | 镜头秒数（可选，这一句所在镜头的长度）
旺财：主人回来了！快看快看，我一直坐在门口！ | 4
团子：哦，是吗。我可没有等你。 | 3
旺财：那个是你的碗，我只是帮你检查一下里面还有没有饭。 | 2.5
团子：检查完了就放下，那是我的晚饭。 | 3.5
旺财：好吧。可是你为什么一直盯着我？
团子：因为你站在我的碗边上。
```

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/pet_dub.py selftest
python3 scripts/pet_dub.py check examples/script.txt --cast examples/cast.txt
python3 scripts/pet_dub.py build examples/script.txt --cast examples/cast.txt -o test/out --dry-run --fit
python3 scripts/pet_dub.py template -o test/mine
```

换成自己的宠物：先看账号里有哪些角色，把名称填进演员表，再去掉 `--dry-run`。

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

正式配音：

```bash
python3 scripts/pet_dub.py build 我的台词.txt --cast 我的演员表.txt -o out --fit
```

## 分步工作流

![宠物配音工作流](assets/workflow.png)

1. **登记宠物**：`template` 生成起步文件，演员表里一行一只宠物，写上账号里的角色名称和语速。
2. **写台词**：一行一句，句子要短、口语化；知道镜头长度的句子在后面写 `| 秒数`。
3. **check**：看每句估算秒数和提示，太长的先精简台词。
4. **build**：逐句配音，按镜头顺序排好，需要时加 `--fit`。
5. **看镜头表**：打开 `shots.csv`，“状态”列为“超出镜头”的句子再精简或把镜头拉长。
6. **去剪辑**：把 `pets_mix.wav` 或 `clips/` 里的单句放进剪辑软件，按镜头摆放。
7. **标注**：发布时按平台要求标注 AI 生成内容。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我给猫和狗配一段对话” | `template` 起步，让你确认角色名称，再 `check` 和 `build` |
| “这句太长放不进镜头” | 看 `check` 提示，先精简台词，再用 `--fit` 重配 |
| “旺财说话快一点” | 改演员表里旺财的语速，重新 `build`，没改的句子读缓存 |
| “只想要某一句” | 到 `clips/` 取对应编号的 WAV |
| “别联网” | 加 `--dry-run`，只生成占位提示音 |

## dry-run 实际输出

```text
$ python3 scripts/pet_dub.py selftest
6 句台词 → /tmp/tmp9th3gd2k/o/pets_mix.wav（全长 21.7 秒）+ clips/ + shots.csv；0 句超出镜头  [dry-run：占位提示音，未调用接口]
selftest ok

$ python3 scripts/pet_dub.py check examples/script.txt --cast examples/cast.txt
2 只宠物，6 句台词，最大加速倍数 1.30（--max-speed，自定默认值，不是行业标准）
  01 旺财  镜头 4.0 秒  估算 3.5 秒  19 字
  02 团子  镜头 3.0 秒  估算 2.4 秒  12 字
  03 旺财  镜头 2.5 秒  估算 4.8 秒  24 字  ← 估算约 4.8 秒，镜头只有 2.5 秒，加速到 1.3 倍也放不下，建议精简台词或把镜头拉长
  04 团子  镜头 3.5 秒  估算 3.4 秒  15 字
  05 旺财  估算 2.8 秒  15 字
  06 团子  估算 2.6 秒  11 字
检查完成：1 句需要处理

$ python3 scripts/pet_dub.py build examples/script.txt --cast examples/cast.txt -o test/out --dry-run --fit
6 句台词 → test/out/pets_mix.wav（全长 23.0 秒）+ clips/ + shots.csv；1 句超出镜头  [dry-run：占位提示音，未调用接口]

$ python3 scripts/pet_dub.py template -o test/mine
已写入 test/mine/cast.txt 和 test/mine/script.txt：把演员表里的角色名称换成账号里已有的角色，台词换成你自己的
```

## 和常见做法的区别

| 对比项 | 一句句手动配 | 通用文字转语音 | 本技能 |
|---|---|---|---|
| 宠物声音一致 | 容易选错、忘记 | 每次重新选 | 演员表固定宠物与角色，每句自动对应 |
| 台词卡镜头 | 配完才发现太长 | 不关心镜头 | `check` 先估算，`--fit` 超出时提速重配 |
| 交付物 | 零散音频 | 一段音频 | 对白音轨、单句文件、镜头表 |
| 改一句 | 全部重来 | 全部重来 | 按句缓存，只重配改动的句子 |

## 常见问题（FAQ）

**猫狗说话视频怎么配音？**
先给每只宠物选一个账号里已有的角色，写进演员表；再把对白一行一句写进台词表，运行 `build` 得到对白音轨，最后在剪辑软件里按镜头摆放。

**AI给宠物配音要用什么声音？**
只能用账号里已有的角色，也就是你本人或已获授权的声音；本技能不做变声，也不模仿他人。试听选角可以先用选角试音技能。

**多只宠物不同声音怎么做？**
演员表里一行一只宠物，各自写不同的角色名称，台词表里每句写上宠物名，`build` 会按宠物自动换角色。

**台词比镜头长怎么办？**
先看 `check` 的提示，精简台词最稳；仍想保留就加 `--fit`，脚本会对超出的句子提高语速重配，不超过 `--max-speed`，仍放不下会在镜头表里标“超出镜头”。

**镜头秒数一定要写吗？**
不用。没写的句子按实际配音长度顺排，写了才会参与超出检查。

**能让宠物嘴巴跟着动吗？**
不能。本技能只生成对白音轨，不处理画面、不做口型；嘴型请交给视频工具或剪辑软件。

**需要联网和 Key 吗？**
`selftest`、`check`、`template` 和 `build --dry-run` 都不联网；正式配音要 Key，并按账号规则计费。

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

- `check` 的秒数按字数估算，是参考值，不是实测；以 `build` 后 `shots.csv` 的“实际秒”为准。
- 只生成对白音轨：不处理画面、不做口型、不加背景音乐，也不会把宠物叫声变成人话。
- 演员表里的角色必须已在账号里；名称要和 `actors` 列表完全一致，同名时改用 `id:角色ID`。
- 同一句在不同宠物或语速下会各自生成，缓存按文字、角色和语速区分。
- 本技能不提供角色，也不做变声；示例里的“我的声音A”“我的声音B”只是占位名。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Pet dialogue dubbing**: a cast file maps every pet to one account role and speed, a script file has one line per sentence with an optional video shot length; `pet_dub.py check` estimates whether each line fits its shot.
- `pet_dub.py build` voices each line with that pet's role, lays the lines out in order in `pets_mix.wav` and writes `clips/` and `shots.csv`; `--fit` re-requests lines that overrun at a higher speed up to `--max-speed`. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- Dialogue track only: no picture, no lip sync, no voice changing; use roles that are yours or authorised.

**关键词**：宠物配音、萌宠短剧配音、猫狗说话视频怎么配音、AI给宠物配音、宠物短视频对白、多只宠物不同声音、镜头秒数配音、pet voiceover
