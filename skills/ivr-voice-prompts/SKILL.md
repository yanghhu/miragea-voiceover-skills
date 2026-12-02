---
name: "ivr-voice-prompts"
description: "IVR语音提示、电话语音导航、热线话术音频制作技能：把一份“提示编号 | 话术”脚本，用 Miragea 账号里你自己的角色配成每条一个的 WAV 文件，可直接交给呼叫中心、电话机或 IVR 平台；配音前先检查话术：单条是否太长、一次报的按键是否太多、按键顺序和重复、是否先说功能再说按键、整份脚本有没有转人工的出口；再把“按1”写成“按一”、400 热线和手机号逐位读（1 读幺）、9:00-18:00 写成九点到十八点；`build` 输出每条提示的 WAV（默认 8000 Hz 单声道，可选 16000 / 24000）、manifest.csv 和 spoken_text.txt，`--only` 只重做改过的几条，`--ai-notice` 另出一条“本服务由智能语音提供”的提示。适用于中小企业客服热线、社区和门店电话、预约电话、客服外包团队。只生成提示音，不做电话呼叫、不对接线路、不做语音识别。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。IVR voice prompts, phone menu audio, hotline scripts, 8 kHz WAV."
version: "1.0.0"
display_name: "IVR语音提示｜电话语音导航·热线话术·8kHz提示音"
display_name_en: "IVR Voice Prompts · Phone Menu · 8 kHz WAV"
description_zh: "IVR语音提示：把电话热线的欢迎语、按键菜单、转人工和非服务时间话术写成脚本，先检查再配成8kHz电话WAV，每条提示一个文件，用账号里你自己的角色配音，本地无需显卡可离线试跑。"
description_en: "IVR voice prompt maker: a script of greetings, key-press menus, agent transfer and after-hours messages is checked for long prompts, too many options and missing agent routes, then voiced with your own account role into one telephone-ready WAV per prompt, plus a manifest."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["IVR语音提示", "电话语音导航", "热线话术", "电话提示音", "语音导航配音", "按键菜单语音", "转人工提示", "非服务时间提示", "AI配音", "声音克隆", "IVR voice prompts", "phone menu audio", "IVR prompt recording", "8kHz WAV", "voice cloning"]
---

# IVR语音提示

![IVR语音提示：电话菜单话术检查与提示音文件](assets/cover.png)

IVR语音提示是一个把电话热线话术做成提示音文件的 Agent 技能：给中小企业客服热线、社区和门店电话、客服外包团队用，先检查按键菜单是否太长太多、有没有转人工出口，再配成每条一个的电话规格 WAV，本地无需显卡。

## 一句话定义

IVR语音提示 = 一份 `提示编号 | 话术` 脚本 → `ivr_prompts.py build 脚本.txt --voice 角色名` → 先检查话术（时长、按键数量与顺序、转人工出口）、把按键和号码改成读法，再逐条配音，得到 `prompts/welcome.wav`、`prompts/main_menu.wav` 等电话规格提示音文件，另有 `manifest.csv` 和 `spoken_text.txt`。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 中小企业客服负责人 | 热线要上线或改版，需要欢迎语、按键菜单、转接提示、忙线提示一整套提示音 |
| 社区、门店、诊所行政 | 预约电话、咨询电话的自动应答提示，非服务时间提示 |
| 客服外包和呼叫中心运营 | 多个项目的提示音要按统一编号交付，改一条重做一条 |
| 电话机、总机、语音网关的集成人员 | 需要 8 kHz 单声道 WAV，文件名就是提示编号，方便导入 |
| 产品经理 | 先把菜单话术跑一遍检查，再决定要不要拆层 |

本技能只生成提示音文件，不拨打电话、不对接线路和呼叫中心系统、不做按键识别和语音识别，也不改写你的话术。和同系列技能的分工：文字转语音是单段文本转换；广告配音卡的是时长和混音；**IVR语音提示专做电话菜单：先检查再批量生成，一条提示一个文件**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `脚本.txt`：每行 `提示编号 \| 话术`，`#` 开头为注释；编号只用字母、数字、下划线、短横线 | `prompts/编号.wav`：每条提示一个文件，默认 8000 Hz 单声道 16 位，首尾静音已修剪，结尾留白可调 |
| `--voice` 或 `--actor-id`：账号里的角色 | `manifest.csv`：编号、文件名、时长、实际朗读的文字 |
| `--rate 8000 \| 16000 \| 24000`、`--tail`、`--speed` | `spoken_text.txt`：每条实际朗读的文字，便于和话术核对 |
| `--ai-notice`、`--only` | `ai_notice.wav`：“本服务由智能语音提供。”；只重做指定几条 |

## 能力一览

| 项目 | 说明 |
|---|---|
| 话术检查 | `check` 估算每条时长（默认超过 20 秒提醒，`--max-seconds` 可调）；一条里报超过 5 个按键提醒（`--max-options` 可调）；按键重复、顺序不是由小到大（转人工的 0 放最后除外）、写成“按1查询”这种先按键后功能，都会提醒；整份脚本没有“人工”出口也会提醒 |
| 按键读法 | “按1”读“按一”，“按#”读“按井号键”，“按*”读“按星号键” |
| 号码读法 | 400 热线、手机号、区号电话逐位读，数字 1 读“幺”；`9:00-18:00` 读“九点到十八点”；`7×24` 读“七乘二十四”；其余整数、百分比、范围按常见读法改写 |
| 电话规格 | 默认 8000 Hz、单声道、16 位 PCM WAV；也可选 16000 或 24000；峰值默认 -3 dBFS |
| 预览 | `preview` 打印每条实际朗读的文字并统计改动处数 |
| 重做 | `--only welcome,main_menu` 只重做这两条；句子按内容缓存，改一条只重配改过的句子 |
| 语速与模型 | `--speed` 0.25–4；`--model expressive\|standard`；`--language` 为语言提示 |
| 本地依赖 | Python 3.9+ 标准库，无需显卡 |

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/ivr_prompts.py selftest
python3 scripts/ivr_prompts.py check examples/ivr_script.txt
python3 scripts/ivr_prompts.py preview examples/ivr_script.txt
python3 scripts/ivr_prompts.py build examples/ivr_script.txt -o test --voice 我的声音 --dry-run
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
python3 scripts/ivr_prompts.py build 我的话术.txt -o out --voice 我的声音 --ai-notice
python3 scripts/ivr_prompts.py build 我的话术.txt -o out --voice 我的声音 --only main_menu
```

## 分步工作流

![IVR语音提示工作流](assets/workflow.png)

1. **画出菜单**：先在纸上写清楚欢迎语、一级菜单、二级菜单、转人工、忙线、非服务时间、结束语各是哪一条，给每条起一个编号。
2. **写脚本**：每行 `编号 | 话术`，先说功能再说按键，例如“查询订单请按1”。
3. **检查**：`check 脚本.txt`，按提醒拆分过长的提示、减少一次报的选项，确认脚本里有转人工的出口。
4. **预览读法**：`preview 脚本.txt`，核对按键、热线号码、时间的读法。
5. **试听**：先 `build --only main_menu` 生成菜单提示，听音色、语速和停顿，再整份生成。
6. **交付**：把 `prompts/` 里的 WAV 按编号导入电话机或 IVR 平台；按要求另配 `ai_notice.wav`。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “帮我做一套客服热线的语音提示” | 先和你确认菜单结构，写成脚本，`check` → `preview` → `build --voice 我的声音` |
| “菜单是不是太长了” | `check`，按提醒的条目调整 |
| “热线号码别读错” | `preview` 核对，号码默认逐位读、1 读幺 |
| “只重做主菜单” | 改脚本后 `build --only main_menu` |
| “要电话机能用的格式” | 默认 8000 Hz 单声道 WAV；平台要求别的采样率用 `--rate` |
| “开头加一句是智能语音” | `--ai-notice` 另出 `ai_notice.wav`，由你放在欢迎语之前 |

## dry-run 实际输出

```text
$ python3 scripts/ivr_prompts.py selftest
3 条提示 → /tmp/tmpy_ykrs90/o/prompts/（每条一个 8000 Hz 单声道 WAV）+ manifest.csv + spoken_text.txt，读法改动 2 处  [dry-run：占位音频，未调用接口]
selftest ok

$ python3 scripts/ivr_prompts.py check examples/ivr_script.txt
welcome         35 字  约  7.2 秒  
main_menu       39 字  约  8.6 秒  含按键 1230
guide_menu      26 字  约  6.2 秒  含按键 12#
transfer        15 字  约  3.3 秒  
busy            33 字  约  6.9 秒  
after_hours     38 字  约  7.4 秒  
retry           18 字  约  3.8 秒  
goodbye         17 字  约  3.6 秒  
共 8 条提示，合计约 47 秒（粗估，以 build 实际结果为准）
话术检查：无提醒

$ python3 scripts/ivr_prompts.py check examples/ivr_script_bad.txt
main_menu       44 字  约  9.1 秒  含按键 1234567
second          16 字  约  3.6 秒  含按键 12
long           125 字  约 27.4 秒  
共 3 条提示，合计约 40 秒（粗估，以 build 实际结果为准）
提醒：main_menu 一次报了 7 个按键，超过 5 个：来电者记不住，建议分层或合并选项
提醒：second 写成了“按键在前、功能在后”：先说功能再说按键，来电者才知道该不该按
提醒：long 约 27 秒，超过 20 秒：来电者容易走神，建议拆成两条或删去次要信息
提醒：整份脚本没有出现“转人工”选项：菜单里应给来电者一条能找到人工服务的路
话术检查：4 条提醒（只是建议，不影响 build）

$ python3 scripts/ivr_prompts.py preview examples/ivr_script.txt
== welcome
您好，欢迎致电阳光社区服务热线。本热线服务时间为九点到十八点。

== main_menu
咨询办事指南请按一，预约上门服务请按二，查询办理进度请按三，转人工服务请按零。

== guide_menu
办理居住证请按一，办理社保请按二，返回上一级请按井号键。

== transfer
正在为您转接人工服务，请稍候。

== busy
当前人工服务繁忙，请稍后再拨，或拨打热线四零零八零零幺二三四。

== after_hours
现在是非服务时间，请在工作日九点到十八点再来电，感谢您的来电，再见。

== retry
抱歉，没有收到您的按键，请重新选择。

== goodbye
感谢您的来电，祝您生活愉快，再见。

读法改动：时间 2 处、按键 7 处、号码 1 处

$ python3 scripts/ivr_prompts.py build examples/ivr_script.txt -o test --voice 我的声音 --ai-notice --dry-run
9 条提示 → test/prompts/（每条一个 8000 Hz 单声道 WAV）+ manifest.csv + spoken_text.txt，读法改动 10 处  [dry-run：占位音频，未调用接口]

$ cat test/manifest.csv
id,file,seconds,spoken_text
welcome,welcome.wav,7.6,您好，欢迎致电阳光社区服务热线。本热线服务时间为九点到十八点。
main_menu,main_menu.wav,9.0,咨询办事指南请按一，预约上门服务请按二，查询办理进度请按三，转人工服务请按零。
guide_menu,guide_menu.wav,6.6,办理居住证请按一，办理社保请按二，返回上一级请按井号键。
transfer,transfer.wav,3.7,正在为您转接人工服务，请稍候。
busy,busy.wav,7.3,当前人工服务繁忙，请稍后再拨，或拨打热线四零零八零零幺二三四。
after_hours,after_hours.wav,7.8,现在是非服务时间，请在工作日九点到十八点再来电，感谢您的来电，再见。
retry,retry.wav,4.2,抱歉，没有收到您的按键，请重新选择。
goodbye,goodbye.wav,4.0,感谢您的来电，祝您生活愉快，再见。
ai_notice,ai_notice.wav,3.0,本服务由智能语音提供。
```

## 示例脚本（examples/）

```text
# 示例：某社区服务热线的电话语音提示（虚构，仅作演示）
welcome | 您好，欢迎致电阳光社区服务热线。本热线服务时间为9:00-18:00。
main_menu | 咨询办事指南请按1，预约上门服务请按2，查询办理进度请按3，转人工服务请按0。
guide_menu | 办理居住证请按1，办理社保请按2，返回上一级请按#。
transfer | 正在为您转接人工服务，请稍候。
busy | 当前人工服务繁忙，请稍后再拨，或拨打热线400-800-1234。
after_hours | 现在是非服务时间，请在工作日9:00-18:00再来电，感谢您的来电，再见。
retry | 抱歉，没有收到您的按键，请重新选择。
goodbye | 感谢您的来电，祝您生活愉快，再见。
```

`examples/ivr_script_bad.txt` 是故意写得有问题的脚本，用来演示 `check` 会提醒什么。示例中的热线、号码和机构均为虚构。

## 和常见做法的区别

| 对比项 | 真人录音 | 在线 TTS 网页逐条转换 | 本技能 |
|---|---|---|---|
| 话术检查 | 无 | 无 | 先检查时长、按键数量与顺序、转人工出口 |
| 按键和号码读法 | 靠录音者 | 引擎自行决定 | 先改成读法，`preview` 可核对 |
| 文件规格 | 另行转换 | 另行转换 | 默认直接出 8 kHz 单声道 WAV，文件名即编号 |
| 改一条 | 重新约录音 | 重新操作一遍 | `--only` 只重做这一条，其余按缓存复用 |
| 声音 | 录音者本人 | 通用音色 | 账号里你自己的角色 |

## 常见问题（FAQ）

**IVR语音提示怎么做？**
把菜单拆成一条条提示，写成 `编号 | 话术` 脚本，运行 `check` 检查，再 `build 脚本.txt --voice 角色名`，每条提示得到一个 WAV 文件；先加 `--dry-run` 可离线试跑。

**电话语音导航的话术怎么写才清楚？**
先说功能再说按键，例如“查询订单请按1”；一次别报太多选项，`check` 默认超过 5 个就提醒；菜单里给出转人工的出口；单条尽量短，`check` 默认超过 20 秒提醒。这些阈值只是提醒线，可以用参数调整。

**电话提示音要用什么格式？**
很多电话设备和 IVR 平台使用 8000 Hz 单声道 16 位 WAV，所以本技能默认这样输出；你的平台要求不同时用 `--rate` 选 16000 或 24000，具体以所用平台的说明为准。

**热线号码和按键怎么读才不会错？**
本技能把“按1”读成“按一”，400 热线和手机号逐位读、数字 1 读“幺”。读法用 `preview` 核对；想用别的读法时，直接把话术里的数字改成汉字写法。

**改了一条提示要全部重做吗？**
不用。`build --only 编号` 只重做指定的提示，已生成的句子按内容缓存，重跑不会重复配音。

**能直接用在电话线路上或对接呼叫中心吗？**
不能。本技能只生成提示音文件，不拨打电话、不接入线路或呼叫中心系统；你把 WAV 导入自己的电话机或 IVR 平台即可。

**需要在提示里说明是智能语音吗？**
按《人工智能生成合成内容标识办法》和各平台、行业规则，需要标注的场合请标注；`--ai-notice` 会另出一条“本服务由智能语音提供。”的提示音，放在哪里由你决定。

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

- 只生成提示音文件，不拨打电话、不对接线路和呼叫中心、不做按键识别和语音识别、不改写话术。
- `check` 的时长按字数粗估，阈值是提醒线不是标准；实际时长以 `manifest.csv` 为准。
- 号码读法规则覆盖常见写法（400 热线、手机号、区号电话、时间、范围、整数、百分比）；英文、字母、分机号格式请按需要写成汉字读法。
- 采样率转换是简单的重采样，对音质有要求的场合请用专业音频软件复核；以接入平台的实际要求为准。
- `--dry-run` 输出占位音频，只用于检查结构、文件名和规格。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **IVR voice prompts**: a script of `id | prompt text` lines → `ivr_prompts.py build script.txt --voice RoleName` → each prompt is checked (length, number of key options, option order, a route to a human agent), key presses and phone numbers are written out as they are read, and one telephone-ready WAV per prompt is produced (8000 Hz mono 16-bit by default).
- **Outputs**: `prompts/id.wav`, `manifest.csv`, `spoken_text.txt`; `--only` re-voices selected prompts, `--ai-notice` adds a short synthetic-voice notice prompt. It makes prompt audio only; it does not place calls or connect to a contact centre.
- Uses roles from your own account. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：IVR语音提示、电话语音导航、热线话术、电话提示音、语音导航配音、按键菜单语音、转人工提示、非服务时间提示、AI配音、IVR voice prompts、phone menu audio、8kHz WAV
