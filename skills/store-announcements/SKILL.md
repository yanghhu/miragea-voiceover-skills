---
name: "store-announcements"
description: "门店广播、商超循环播报、闭店提醒音频技能：给便利店、超市、连锁门店、商场和社区店的运营者用，把一份“标题 | 文案 | 标签”的广播稿配成一组广播音频；文案里用 {店名}、{闭店时间} 这样的占位符，`--set 店名=某某超市` 一次填好，漏填会拒绝生成，连锁换店只改参数；`check` 先估每条时长、提醒偏长和未填占位符；`build` 用 Miragea 账号里你自己的角色逐条配音，每条输出一个 WAV，再拼成条间停顿可调的 loop.wav，附 manifest.csv、playlist.m3u 和 LRC，`--only 闭店` 只出某类标签，`--chime` 在每条前加提示音，`--phone-yao` 把电话号码逐位读、一读作幺。只做音频文件，不做定时排期、不做播放、不生成背景音乐，播放由你的广播设备或播放器完成。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Store announcement audio, retail PA voice lines, closing-time notices."
version: "1.0.0"
display_name: "门店广播｜商超循环播报·促销与闭店提醒音频"
display_name_en: "Store Announcements · Retail PA Audio"
description_zh: "门店广播音频：把带店名、营业时间占位符的广播稿批量配成语音，每条广播一个WAV，再拼成条间留停顿的循环播放文件，另附清单和播放列表，用账号角色配音，本地无需显卡可离线试跑。"
description_en: "Turn a list of short store announcements into audio: placeholders for store name and hours are filled once, every line becomes its own WAV, and a loop track joins them with pauses, plus a manifest and playlist. Uses your own account role."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["门店广播", "商超广播", "闭店提醒", "促销广播", "循环播报", "店内广播音频", "超市广播词配音", "营业时间提醒", "AI配音", "声音克隆", "store announcements", "retail PA audio", "closing time announcement", "supermarket announcement voice", "voice cloning"]
---

# 门店广播

![门店广播：占位符一次填好，逐条配音，拼成循环播报](assets/cover.png)

门店广播是把广播稿批量做成店内播报音频的 Agent 技能：给便利店、超市、连锁门店和商场运营者用，填一次店名和营业时间，就把每条促销、会员日、闭店提醒配成独立 WAV 和一条循环文件，本地无需显卡。

## 一句话定义

门店广播 = 一份广播稿（一行一条：`标题 | 文案 | 标签`）→ `store_broadcast.py check` 估时长、查漏填的占位符 → `store_broadcast.py build 广播稿.txt --voice 角色名 --set 店名=某某超市` 用你账号里的角色逐条配音 → `clips/` 里每条一个 WAV、`loop.wav`（条间留停顿的循环文件）、`manifest.csv`（清单）、`playlist.m3u`（播放列表）。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 便利店、社区店老板 | 开门欢迎、营业时间、闭店提醒各做一条，每天直接播 |
| 超市、商场运营 | 会员日、生鲜到货、促销提醒做成一组，按标签分时段使用 |
| 连锁门店总部 | 同一份广播稿，用 `--set` 换店名、营业时间、电话，各店各出一份 |
| 节庆活动（双旦、店庆） | 活动话术写好后批量出音频，改日期只换参数重跑 |
| 景区、场馆、园区的服务点 | 开放时间、注意事项、闭园提醒等固定广播 |

本技能只做“广播稿 → 音频文件”这一步：不排期、不播放、不生成背景音乐，播放和定时由你的广播设备、播放器或系统完成。促销用语是否合规由你自己把关。和同系列技能的分工：IVR 语音提示是给电话菜单用的 8kHz 提示音；**门店广播是给店内喇叭用的短广播，重点是占位符、循环和批量**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `广播稿.txt`：每行 `标题 \| 文案` 或 `标题 \| 文案 \| 标签`；文案里可写 `{店名}` 这样的占位符；`#` 或 `//` 开头为注释 | `check`：每条的字数和估算时长，提醒偏长、未填占位符、长数字串；只打印，不改文件 |
| 同一份广播稿 + `--set 键=值`（可重复） | 占位符被替换后的播报文字；有没填的占位符时 `build` 直接拒绝并说明 |
| 以上 + `--voice 角色名` 或 `--actor-id` | `build`：`clips/NN-标题.wav`、`loop.wav`、`loop.lrc`、`manifest.csv`、`playlist.m3u`、`info.json` |
| `--only 标签` | 只处理该标签的广播，例如只出闭店类 |
| `--gap`、`--chime`、`--phone-yao`、`--speed` | 条间停顿秒数（默认 6）、每条前加提示音、数字串逐位读、整体语速 |

## 选项规则（固定、可查）

| 选项 | 作用 | 说明 |
|---|---|---|
| `--set 键=值` | 替换文案里的 `{键}` | 可写多个；没填的占位符会让 `build` 停下 |
| `--only 标签` | 只处理标签相同的广播 | 标签写在第三列，没写标签的广播不会被选中 |
| `--gap 秒` | `loop.wav` 里每条后面的静音 | 默认 6，范围 0–120，是自定默认值 |
| `--chime` | 每条前加一个两音节提示音 | 脚本自己合成，不用素材文件 |
| `--phone-yao` | 7 位及以上的连续数字逐位读，1 读作“幺” | 只处理连续数字串，金额和小数不动 |
| `--max-seconds 秒` | `check` 提示偏长的阈值 | 默认 30，是自定默认值，不是行业标准 |

时长是按字数估算的参考值，不是实测；实际时长以生成后 `manifest.csv` 里的秒数为准。

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/store_broadcast.py selftest
python3 scripts/store_broadcast.py check examples/store_sample.txt --set 店名=某某超市 --set 开门时间=8:00 --set 闭店时间=21:30 --set 电话=4001234567
python3 scripts/store_broadcast.py build examples/store_sample.txt -o test/out --set 店名=某某超市 --set 开门时间=8:00 --set 闭店时间=21:30 --set 电话=4001234567 --dry-run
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
python3 scripts/store_broadcast.py build 我的广播稿.txt -o out --voice 我的声音 --set 店名=某某超市 --set 闭店时间=21:30
python3 scripts/store_broadcast.py build 我的广播稿.txt -o out_close --voice 我的声音 --set 店名=某某超市 --set 闭店时间=21:30 --only 闭店 --chime --gap 10
```

## 分步工作流

![门店广播工作流](assets/workflow.png)

1. **写广播稿**：一行一条，一条只说一件事；店名、时间、电话这类会变的写成 `{店名}`。
2. **检查**：`check` 看每条估算时长，偏长的拆成两条，未填的占位符补上 `--set`。
3. **填参数**：`--set 店名=某某超市 --set 闭店时间=21:30`；连锁各店换一组参数。
4. **配音**：`build --voice 角色名`；电话号码加 `--phone-yao`，需要提示音加 `--chime`。
5. **试听**：逐条听 `clips/` 里的文件，重点听数字、电话和店名；改稿后重跑同一条命令，没变的句子走缓存。
6. **交付**：把 `clips/` 或 `loop.wav` 交给广播设备或播放器，`manifest.csv` 留作清单；成品按要求标注 AI 生成内容。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这几条促销做成店内广播” | 整理成 `标题 \| 文案 \| 标签`，`check`，再 `build` |
| “店名和营业时间换成新的” | 改 `--set` 参数重跑 |
| “只要闭店那几条” | 加 `--only 闭店` |
| “每条前面加个叮咚” | 加 `--chime` |
| “条与条之间停久一点” | 加 `--gap 12` |
| “电话号码要一位一位读” | 加 `--phone-yao` |
| “先别调用接口” | 加 `--dry-run`，只看清单和时间 |

## dry-run 实际输出

```text
$ python3 scripts/store_broadcast.py selftest
3 条广播 → /tmp/tmpxgk2wz66/o/clips/ + loop.wav（全长 0:21，条间停 4 秒）+ manifest.csv + playlist.m3u  [dry-run：占位提示音，未调用接口]
selftest ok

$ python3 scripts/store_broadcast.py check examples/store_sample.txt --set 店名=某某超市 --set 开门时间=8:00 --set 闭店时间=21:30 --set 电话=4001234567 --phone-yao
5 条广播，上限 30 秒（--max-seconds，自定默认值，不是行业标准）
  01 会员日（日间）  约 8 秒  36 字
  02 生鲜（日间）  约 5 秒  25 字
  03 咨询电话（日间）  约 7 秒  33 字
  04 闭店提醒（闭店）  约 8 秒  40 字
  05 闭店致谢（闭店）  约 7 秒  32 字
检查完成：每条都可以生成

$ python3 scripts/store_broadcast.py check examples/store_bad.txt
3 条广播，上限 30 秒（--max-seconds，自定默认值，不是行业标准）
  01 会员日（日间）  约 39 秒  183 字  ← 偏长，约 39 秒，建议拆成两条
  02 咨询电话  约 2 秒  12 字  ← 未填写：{电话}
  03 电话（日间）  约 4 秒  17 字  ← 含 7 位以上数字串，可加 --phone-yao 逐位读
检查完成：3 条需要处理

$ python3 scripts/store_broadcast.py build examples/store_sample.txt -o test/out --set 店名=某某超市 --set 开门时间=8:00 --set 闭店时间=21:30 --set 电话=4001234567 --phone-yao --chime --dry-run
5 条广播 → test/out/clips/ + loop.wav（全长 1:12，条间停 6 秒）+ manifest.csv + playlist.m3u  [dry-run：占位提示音，未调用接口]

$ cat test/out/manifest.csv
﻿编号,标题,标签,文件,秒数,播报文字
1,会员日,日间,clips/01-会员日.wav,9.07,本周三是会员日，结账时出示会员码，指定商品享受会员价。详情请咨询服务台。
2,生鲜,日间,clips/02-生鲜.wav,6.93,某某超市生鲜区今日新到一批蔬菜水果，欢迎前往选购。
3,咨询电话,日间,clips/03-咨询电话.wav,8.35,如需帮助，请拨打服务电话 四零零幺二三四五六七，或者到服务台咨询。
4,闭店提醒,闭店,clips/04-闭店提醒.wav,9.78,亲爱的顾客，本店将于21:30结束营业，请您抓紧时间选购，并尽快前往收银台结账。
5,闭店致谢,闭店,clips/05-闭店致谢.wav,8.12,本店营业时间已结束，感谢您的光临，请带好随身物品，欢迎下次再来。

$ cat test/out/playlist.m3u
#EXTM3U
clips/01-会员日.wav
clips/02-生鲜.wav
clips/03-咨询电话.wav
clips/04-闭店提醒.wav
clips/05-闭店致谢.wav
```

## 示例广播稿（examples/）

`examples/store_sample.txt` 是原创的演示稿，名称、时间、活动都是占位，只演示格式：

```text
// 示例：原创的门店广播稿，只演示格式；名称、时间、活动都是占位，用 --set 替换
# 开门 | 亲爱的顾客，欢迎光临{店名}。今天营业时间是{开门时间}到{闭店时间}，祝您购物愉快。 | 开门
会员日 | 本周三是会员日，结账时出示会员码，指定商品享受会员价。详情请咨询服务台。 | 日间
生鲜 | {店名}生鲜区今日新到一批蔬菜水果，欢迎前往选购。 | 日间
咨询电话 | 如需帮助，请拨打服务电话 {电话}，或者到服务台咨询。 | 日间
闭店提醒 | 亲爱的顾客，本店将于{闭店时间}结束营业，请您抓紧时间选购，并尽快前往收银台结账。 | 闭店
闭店致谢 | 本店营业时间已结束，感谢您的光临，请带好随身物品，欢迎下次再来。 | 闭店
```

`examples/store_bad.txt` 是故意写错的反例：一条过长、一条有没填的占位符、一条含长数字串，用来演示 `check` 的提醒。

## 和常见做法的区别

| 对比项 | 店员现场口头广播 | 找人录音再剪辑 | 本技能 |
|---|---|---|---|
| 换店名、时间、电话 | 每次现说 | 重录 | 改 `--set` 参数重跑 |
| 多家门店 | 各说各的 | 每店录一遍 | 同一份稿，每店一组参数 |
| 漏改信息 | 容易说错 | 容易剪错 | 占位符漏填会拒绝生成 |
| 电话号码读法 | 看个人 | 看个人 | `--phone-yao` 固定逐位读 |
| 交付文件 | 无 | 手工整理 | 每条 WAV、循环文件、清单、播放列表 |

## 常见问题（FAQ）

**门店广播音频怎么做？**
把每条广播写成 `标题 | 文案`，用 `check` 检查，再 `build --voice 角色名`，每条会生成一个 WAV，还会拼出一个循环文件。

**超市广播词怎么做成语音？**
文案里把店名、时间写成 `{店名}`、`{闭店时间}`，用 `--set` 填好，逐条配音后得到可直接交给广播设备的音频。

**闭店提醒广播怎么做？**
给闭店类广播写上标签“闭店”，运行时加 `--only 闭店`，只生成这几条，营业时间用 `--set 闭店时间=21:30` 填入。

**连锁门店怎么批量出各店的广播？**
同一份广播稿，每家店换一组 `--set` 参数和输出目录各跑一次，未改动的句子走缓存。

**电话号码能一位一位读吗？**
可以，加 `--phone-yao`，7 位及以上的连续数字逐位读，1 读作“幺”；金额和小数不受影响。

**能自动定时循环播放吗？**
不能。本技能只生成音频文件，定时、排期和播放要用你的广播设备或播放软件完成。

**能自动加背景音乐吗？**
不能。本技能不生成也不混入背景音乐，需要的话在播放器或广播系统里自行叠加。

**能用自己的声音做店内广播吗？**
可以，用账号里你自己的角色（本人或已获授权的录音创建），`--voice 角色名` 即可。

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

- 只生成音频文件：不排期、不播放、不生成背景音乐、不审核促销用语，价格、活动和宣传用语是否合规由你负责。
- 广播的语气和读音来自你选的角色，成品务必逐条听一遍，确认店名、时间、电话读对。
- 时长为按字数估算的参考值，以生成后 `manifest.csv` 的秒数为准。
- `loop.wav` 只是把各条按顺序拼接并留停顿，不会随机轮播，也不会按时段切换。
- `--dry-run` 输出占位提示音，只用于检查清单和时长。
- 单次请求的字数上限以 `capabilities` 为准，广播都很短，一般用不到。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Store announcements**: `store_broadcast.py check script.txt` estimates each line and flags unfilled placeholders; `build script.txt --voice RoleName --set 店名=MyMart` voices every line and writes one WAV per announcement, a `loop.wav` with pauses between lines, `manifest.csv`, `playlist.m3u` and `loop.lrc`.
- `--only LABEL` builds one group (for example closing-time lines), `--chime` adds a prompt tone, `--phone-yao` reads long digit strings one by one.
- It makes audio files only: no scheduling, playback or background music. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：门店广播、商超广播、闭店提醒、促销广播、循环播报、店内广播音频、AI配音、声音克隆、store announcements、retail PA audio
