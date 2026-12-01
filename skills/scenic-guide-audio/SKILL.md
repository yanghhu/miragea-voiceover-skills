---
name: "scenic-guide-audio"
description: "景区讲解、导览音频、博物馆语音导览技能：把按点位编号写好的讲解词（`## 点位01 古镇牌楼` 开一个点位，下面是讲解词）用 Miragea 账号里你自己的角色配成语音导览：每个点位单独输出 `01-名称.wav`，同时输出 tour.wav 全程音频、tour.srt 字幕、guide.csv 点位清单和 qr_list.csv 二维码地址表（`--url-prefix` 填你的音频地址前缀）；`check` 离线检查每个点位字数和时长、提示偏长点位，`plan` 预估全程时长，`--only 1,3` 只重配指定点位。适用于景区、古镇、博物馆、展馆、校园和社区导览的讲解员与运营，给讲解器、小程序或二维码导览准备音频。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Scenic audio guide, museum tour voiceover, QR audio guide."
version: "1.0.0"
display_name: "景区讲解｜导览音频·讲解词配音·博物馆语音导览"
display_name_en: "Scenic Audio Guide · Museum Tour Voiceover"
description_zh: "景区讲解配音工具：把按点位编号写好的景区、博物馆、古镇讲解词，配成每个点位一个音频的语音导览，文件按编号命名，附点位清单和二维码地址表，改一个点位只重配这一个，本地无需显卡。"
description_en: "Scenic and museum audio guide voiceover: commentary written by numbered stop becomes one audio file per stop named by its number, plus a full-tour audio, a stop table and a QR address list; fix one stop and only that stop is re-voiced."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["景区讲解", "导览音频", "讲解词配音", "博物馆语音导览", "景区语音导览", "二维码语音导览", "讲解器音频", "景点讲解词配音", "展馆导览", "AI配音", "声音克隆", "scenic audio guide", "museum audio guide", "QR audio guide", "tour guide voiceover", "voice cloning"]
---

# 景区讲解

![景区讲解：按点位编号的语音导览音频](assets/cover.png)

景区讲解是一个把按点位编号写好的讲解词配成语音导览的 Agent 技能：给景区、古镇、博物馆、展馆的讲解员和运营用，每个点位单独输出一个按编号命名的音频，并附全程音频、点位清单和二维码地址表，改某个点位只重配这一个，本地无需显卡。

## 一句话定义

景区讲解配音 = 按点位编号写好的讲解词 → `scenic_guide.py build 讲解词.txt --voice 角色名称` → 每个点位一个 `NN-名称.wav`，另有 `tour.wav` 全程音频、`tour.srt`、`guide.csv` 点位清单和 `qr_list.csv` 二维码地址表。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 景区、古镇的运营和讲解员 | 把讲解词做成语音导览，放到讲解器、小程序或景点二维码里 |
| 博物馆、展馆、美术馆 | 每件展品或每个展区一个音频，按展品编号命名，方便对接导览设备 |
| 校园、社区、研学基地 | 做校史馆、社区文化路线、研学路线的语音讲解 |
| 文旅内容创作者 | 给路线攻略配语音讲解，输出整条路线的全程音频和字幕 |

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `讲解词.txt`：`## 点位01 名称` 开一个点位，下面每行是讲解词；单个 `#` 开头是标题或备注 | `points/01-古镇牌楼.wav`、`02-老街.wav`……：每个点位一个文件，按编号命名 |
| `--voice 角色名称`（或 `--actor-id`）：账号里的角色 | `tour.wav`：全程音频，点位之间有停顿；`tour.srt`：每个点位的起止时间 |
| `--url-prefix`：音频地址前缀 | `guide.csv`：编号、名称、文件、时长、字数；`qr_list.csv`：编号、名称、音频地址 |
| `--only 1,3`：只重配这些点位 | `cache/`：按句缓存，改一个点位只重配改过的句子 |

## 能力一览

| 项目 | 说明 |
|---|---|
| 点位格式 | `## 点位01 名称`，也认 `## 01 名称`、`## 展品03 名称`、`## stop 1 Name`；编号必须唯一 |
| 检查 | `check` 逐点位统计字数和预估时长，超过 `--max-seconds`（默认 120 秒）提示拆分 |
| 预估 | `plan` 离线估算每个点位和全程时长，粗估，以实际生成结果为准 |
| 文件命名 | `NN-名称.wav`，名称里的空格和不能做文件名的符号自动替换 |
| 二维码地址表 | `qr_list.csv` 把文件名接在 `--url-prefix` 后面，二维码生成由你自己的工具完成，本技能不生成二维码 |
| 增量 | `--only` 只重配指定点位；其余点位的文件不动，句子缓存复用 |
| 语速与音色 | `--speed` 0.25–4，默认 1.0；`--model expressive\|standard`；音色只用账号里你自己的角色 |
| 本地依赖 | Python 3.9+ 标准库，无需显卡；输出单声道 WAV |

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/scenic_guide.py selftest
python3 scripts/scenic_guide.py check examples/guide.txt
python3 scripts/scenic_guide.py plan examples/guide.txt
python3 scripts/scenic_guide.py build examples/guide.txt -o tour --voice 默认 --url-prefix https://example.com/audio/ --dry-run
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
python3 scripts/scenic_guide.py build 我的讲解词.txt -o tour --voice 我的声音
python3 scripts/scenic_guide.py build 我的讲解词.txt -o tour --voice 我的声音 --only 2 --speed 0.95
```

## 分步工作流

![景区讲解配音工作流](assets/workflow.png)

1. **写讲解词**：每个点位一段，口语化短句，用 `## 点位01 名称` 分点位，编号和现场点位牌一致。
2. **检查**：`check 讲解词.txt` 看每个点位的字数和时长，偏长的拆成两个点位。
3. **预估**：`plan 讲解词.txt` 看全程时长，确认路线节奏。
4. **试听**：先用 `--only 1` 生成第一个点位，确认音色和语速。
5. **整条生成**：`build 讲解词.txt -o tour --voice 角色名称 --url-prefix 你的音频地址前缀`。
6. **交付**：`points/` 里的文件导入讲解器或小程序，`qr_list.csv` 交给二维码制作，`tour.wav` 和 `tour.srt` 做线上版。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这份讲解词做成语音导览” | `check` → `build --voice 你的角色` |
| “每个景点一个音频，按编号命名” | 已默认输出 `points/NN-名称.wav` |
| “第 3 个点位改了，只重做这一个” | 改稿后 `build --only 3` |
| “我要二维码用的音频地址表” | 加 `--url-prefix`，交付 `qr_list.csv` |
| “这个点位是不是太长了” | `check --max-seconds 90` |
| “再慢一点” | `--speed 0.9` |

## dry-run 实际输出

```text
$ python3 scripts/scenic_guide.py selftest
2 个点位 → /tmp/tmptlv_v_ih/o/（points/ 每点一个音频 / tour.wav / tour.srt / guide.csv / qr_list.csv）全程约 0.2 分钟  [dry-run：占位音频，未调用接口]
selftest ok

$ python3 scripts/scenic_guide.py check examples/guide.txt
点位01  古镇牌楼  44 字  约 10 秒
点位02  老街  49 字  约 12 秒
点位03  古桥  46 字  约 11 秒
共 3 个点位，0 个超过 120 秒

$ python3 scripts/scenic_guide.py plan examples/guide.txt
点位01  古镇牌楼  约 10 秒  文件 01-古镇牌楼.wav
点位02  老街  约 12 秒  文件 02-老街.wav
点位03  古桥  约 11 秒  文件 03-古桥.wav
共 3 个点位，全程约 0.5 分钟（粗估，以 build 实测为准）

$ python3 scripts/scenic_guide.py build examples/guide.txt -o tour --voice 默认 --url-prefix https://example.com/audio/ --dry-run
3 个点位 → tour/（points/ 每点一个音频 / tour.wav / tour.srt / guide.csv / qr_list.csv）全程约 0.7 分钟  [dry-run：占位音频，未调用接口]

$ cat tour/guide.csv tour/qr_list.csv
no,name,file,seconds,chars
1,古镇牌楼,01-古镇牌楼.wav,12.3,44
2,老街,02-老街.wav,13.1,49
3,古桥,03-古桥.wav,12.4,46
no,name,audio_url_or_path
1,古镇牌楼,https://example.com/audio/01-古镇牌楼.wav
2,老街,https://example.com/audio/02-老街.wav
3,古桥,https://example.com/audio/03-古桥.wav

$ python3 scripts/scenic_guide.py build examples/guide.txt -o tour_fix --voice 默认 --only 2 --dry-run
1 个点位 → tour_fix/（points/ 每点一个音频 / tour.wav / tour.srt / guide.csv / qr_list.csv）全程约 0.3 分钟  [dry-run：占位音频，未调用接口]
```

## 示例讲解词（examples/guide.txt，原创）

```text
# 青石古镇导览（原创示例）
## 点位01 古镇牌楼
欢迎来到青石古镇。眼前这座牌楼是进入古镇的第一道门。
请沿着青石板路向前走，下一站是老街。
## 点位02 老街
脚下的青石板路已有数百年历史，两旁是木结构的老铺面。
以前这里是商贩云集的主街，如今保留着手工作坊。
## 点位03 古桥
这座单孔石桥连接着两岸，桥下的河水一年四季都很清澈。
站在桥中央，可以同时看到老街和远处的山。
```

## 和常见做法的区别

| 对比项 | 请讲解员现场录音 | 网页配音工具 | 本技能 |
|---|---|---|---|
| 点位管理 | 靠人记录文件名 | 逐段手动导出 | 按点位编号自动命名，附点位清单 |
| 改一个点位 | 重录 | 整段重做 | `--only` 只重配这一个 |
| 对接二维码和讲解器 | 手动整理地址 | 手动整理 | 自动生成 `qr_list.csv` |
| 长度把控 | 凭经验 | 凭经验 | `check` 离线统计并提示偏长点位 |
| 声音 | 讲解员本人在场 | 通用音色 | 账号里你自己的角色 |

## 常见问题（FAQ）

**景区讲解词怎么配音？**
把讲解词按点位写成 TXT，用 `## 点位01 名称` 分点位，运行 `build 讲解词.txt -o tour --voice 角色名称`，每个点位得到一个音频；先加 `--dry-run` 离线试跑。

**景区语音导览音频怎么按编号命名？**
脚本默认输出 `points/01-名称.wav` 这种“编号加名称”的文件名，编号取自 `## 点位01` 里的数字，和现场点位牌对应。

**博物馆语音导览每个展品一个音频怎么做？**
把每件展品写成一个点位，标题写 `## 展品03 名称` 也能识别，每个展品输出一个单独的音频文件。

**二维码语音导览的音频地址怎么批量整理？**
build 时加 `--url-prefix https://你的域名/audio/`，`qr_list.csv` 里就有每个点位的完整音频地址；二维码图片由你自己的工具生成，本技能不生成二维码。

**景点讲解词一个点位多长合适？**
没有统一标准，取决于游客在点位的停留时间。`check` 会统计每个点位的预估时长，默认超过 120 秒提示拆分，可用 `--max-seconds` 调整。

**改了一个点位的讲解词，需要全部重做吗？**
不需要。改稿后用 `--only 3` 只重配第 3 个点位，句子也按文字、音色和语速缓存，未改动的句子直接复用。

**能做多语种讲解吗？**
音色用账号里的角色，讲解词用什么语言写就按什么语言读，`--language` 是语言提示；具体支持的语言以 `capabilities` 实时返回为准。

**能加背景音乐吗？**
不能。本技能只生成人声；需要配乐请用你自有或已授权的音乐在剪辑软件里叠加。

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

- 只生成人声讲解，不生成背景音乐、音效、二维码图片或讲解词内容。
- 时长预估按字数粗估，以 `build` 实际结果和 `guide.csv` 为准。
- 角色必须在账号里已有；没有可用角色时先 `create-actor`。
- 讲解词里的史实、数据、开放时间由你自己核对，本技能不审核内容。
- 讲解词需是你自己原创或已获授权的内容。
- `--dry-run` 输出占位音频，只用于检查流程、点位编号和文件名。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Scenic audio guide voiceover**: commentary written by numbered stop (`## stop 1 Name`) → `scenic_guide.py build guide.txt --voice RoleName` → one WAV per stop named `NN-name.wav`, plus `tour.wav`, `tour.srt`, `guide.csv` and `qr_list.csv`.
- **Check and plan offline**: `check` flags stops that are too long, `plan` estimates total duration; `--only 1,3` re-voices selected stops only.
- **QR and guide devices**: `--url-prefix` fills `qr_list.csv` with audio addresses; QR images are made with your own tool.
- Uses your own account role. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：景区讲解、导览音频、讲解词配音、博物馆语音导览、景区语音导览、二维码语音导览、讲解器音频、AI配音、scenic audio guide、museum audio guide、QR audio guide
