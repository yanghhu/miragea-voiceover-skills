---
name: "agent-voice-notify"
description: "Agent语音播报、任务完成语音提醒、Claude Code 钩子语音通知技能：给让 Agent 跑长任务又不想一直盯屏幕的人用，解决任务完成、需要确认、出错时听不到的问题；`check` 检查短语是否够短、能不能念；`pack` 调用 Miragea 开放 API，用账号里你自己的角色把每条短语配成 WAV 并写出 manifest.json；`play` 播放语音包里的某一条，不联网、不需要 Key；`hook` 读取 Agent 钩子传来的 JSON，按事件名映射到短语并播放，带冷却时间避免连环播报；`hooks-example` 打印可参考的钩子配置；`say` 临时合成一句。不做实时对话和语音唤醒，播放依赖本机播放器。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Spoken task notifications for coding agents with hooks."
version: "1.0.0"
display_name: "Agent语音播报｜任务完成语音提醒·钩子自动播放·自己的声音"
display_name_en: "Agent Voice Notify · Spoken Task Alerts · Hook Playback"
description_zh: "Agent语音播报：用你自己的账号角色把任务完成、需要确认、出错等各类提醒配成短语音包，挂到 Claude Code 等的钩子里自动播放，播放不联网，本地无需显卡，可离线试跑。"
description_en: "Spoken alerts for coding agents: voice short phrases such as task done, need input and failed once with your own account role, then play them from an agent hook without network or key. No GPU, offline dry run."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["Agent语音播报", "任务完成语音提醒", "Claude Code 语音通知", "钩子语音播报", "AI编程语音提醒", "长任务语音提醒", "语音通知", "AI配音", "agent voice notification", "claude code hook sound", "spoken task alert", "text to speech notification", "voice alert"]
---

# Agent语音播报

![Agent语音播报：任务完成、需要确认、出错，用你自己的声音提醒](assets/cover.png)

Agent语音播报是让 AI 编程 Agent 用你自己的声音报进度的技能：给让 Agent 跑长任务、又不想一直盯着屏幕的人用，解决任务完成、需要确认、出错时没人发现的问题，先把提醒短语配成语音包，再由 Agent 钩子按事件自动播放，本地无需显卡。

## 一句话定义

Agent语音播报 = 一份短语文件 → `agent_notify.py pack` 用你自己的角色配成语音包（每条一个 WAV）→ Agent 的钩子调用 `agent_notify.py hook` → 按事件名挑出对应短语 → 本机播放。配音只在做语音包时调用一次接口，之后每次提醒都是本地播放。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 用 AI 编程 Agent 跑长任务的人 | 让 Agent 重构、跑测试、批量改文件，人去倒水或看别的窗口，完成时听到一句“任务完成了” |
| 同时开多个 Agent 会话的人 | 给不同会话做不同声音的语音包，听声音就知道是哪个会话在叫你 |
| 需要在 Agent 等待确认时被叫回来的人 | 权限确认、需要补充信息时播“我需要你确认一下”，不用一直盯终端 |
| 远程开发、夜间跑任务的人 | 出错时播“出错了，请查看终端”，比静默的系统提示音更容易注意到 |
| 做内容的人 | 渲染、转码、批量配音跑完后的语音提醒 |

本技能只在你自己的电脑上播放你自己制作的短语；不做实时语音对话，不做语音唤醒，也不替 Agent 做决定。**它负责“配好声音、挑对时机播放”，不读取也不上传你的代码和对话内容。** 和同系列技能的区别：新闻播报、门店广播是做长音频成品；Agent语音播报做的是一批很短的提醒音，重点在挂钩子和本地播放。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `check phrases.txt` | 屏幕逐条显示字数和提示：过长、含长数字、含路径或网址 |
| `pack phrases.txt -o pack --voice 角色名` | `pack/done.wav` 等每条一个文件，加 `pack/manifest.json`（文字、文件名、秒数） |
| `play done --pack pack` | 本机播放 `done.wav`，不联网、不需要 Key |
| 钩子 JSON 经标准输入交给 `hook --pack pack` | 按 `hook_event_name` 映射到短语并播放，冷却时间内重复事件跳过 |
| `say "测试通过" -o out --voice 角色名` | `out/say.wav`，临时合成一句，加 `--play` 立即播放 |
| `hooks-example --pack pack` | 打印一段钩子配置，复制后按所用 Agent 的钩子文档放到配置里 |

## 短语文件怎么写

`examples/phrases.txt`：

```text
# 每行：名称: 要说的话（名称只用小写字母、数字、- 和 _）
done: 任务完成了，可以来看看。
need-input: 我需要你确认一下。
failed: 出错了，请查看终端。
sub-done: 一个子任务完成了。
tests-pass: 测试全部通过。
```

- 每行 `名称: 文字`，名称只用小写字母、数字、`-` 和 `_`，最长 32 个字符。
- 提醒越短越好，建议不超过 40 字；`check` 会提示过长、含长数字、含路径或网址的行。
- 默认映射：`Stop` 事件播 `done`，`Notification` 事件播 `need-input`，`SubagentStop` 事件播 `sub-done`。要改映射，写一个文件，每行 `事件名 = 短语名`，用 `--map` 传给 `hook`。

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/agent_notify.py selftest
python3 scripts/agent_notify.py check examples/phrases.txt
python3 scripts/agent_notify.py pack examples/phrases.txt -o test/pack --dry-run
python3 scripts/agent_notify.py play need-input --pack test/pack --dry-run
```

正式配音需要 Miragea 的 API Key 和账号里你自己的角色（https://miragea.ai）：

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

然后做自己的语音包并试播：

```bash
python3 scripts/agent_notify.py pack examples/phrases.txt -o ~/agent-voice --voice 我的声音
python3 scripts/agent_notify.py play done --pack ~/agent-voice
python3 scripts/agent_notify.py hooks-example --pack ~/agent-voice
```

`hooks-example` 打印的是钩子配置参考：Agent 在 `Stop`、`Notification` 等事件触发时执行一条命令，并把事件的 JSON 放在标准输入里，`hook` 从中读取 `hook_event_name`。钩子的配置位置和字段以你所用 Agent 的文档为准。

## 分步工作流

![Agent语音播报工作流](assets/workflow.png)

1. **写短语**：列出你想听到的几种情况（完成、需要确认、出错），每种一句短话。
2. **check**：看提示，把过长的句子改短。
3. **pack**：用你自己的角色配成语音包，逐条试听；不满意就改文字后重跑，只重配改动的那一条。
4. **hooks-example**：拿到钩子配置参考，按 Agent 文档放进配置。
5. **hook**：事件触发时自动播放对应短语；`--cooldown` 默认 5 秒，同一条在冷却内不重复播。
6. **可选 --live**：`Notification` 事件的消息文字不超过 40 字时，临时配成语音播放（需要 Key 和网络，失败自动退回语音包里的短语）。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “任务跑完叫我一声” | 写短语文件，`pack` 后给出钩子配置，由你放进 Agent 配置 |
| “需要我确认的时候也提醒” | 在映射里把 `Notification` 对到 `need-input` |
| “换一个声音” | 换 `--voice` 再 `pack` 到另一个目录，钩子里改 `--pack` |
| “太吵了” | 加大 `--cooldown`，或在映射里删掉某个事件 |
| “先别调用接口” | 加 `--dry-run` |

## dry-run 实际输出

```text
$ python3 scripts/agent_notify.py selftest
selftest ok

$ python3 scripts/agent_notify.py check examples/phrases.txt
done         12 字  任务完成了，可以来看看。
need-input    9 字  我需要你确认一下。
failed       10 字  出错了，请查看终端。
sub-done      9 字  一个子任务完成了。
tests-pass    7 字  测试全部通过。
5 条短语，0 条需要留意

$ python3 scripts/agent_notify.py pack examples/phrases.txt -o test/pack --dry-run
5 条 → test/pack/（KEY.wav + manifest.json）  [dry-run：占位音频，未调用接口]
  done         2.4 秒  任务完成了，可以来看看。
  need-input   1.9 秒  我需要你确认一下。
  failed       1.9 秒  出错了，请查看终端。
  sub-done     1.9 秒  一个子任务完成了。
  tests-pass   1.4 秒  测试全部通过。

$ python3 scripts/agent_notify.py play need-input --pack test/pack --dry-run
[dry-run] 将播放 test/pack/need-input.wav：我需要你确认一下。

$ echo '{"hook_event_name":"Stop"}' | python3 scripts/agent_notify.py hook --pack test/pack --dry-run
[dry-run] 事件 Stop → done，将播放 test/pack/done.wav：任务完成了，可以来看看。

$ python3 scripts/agent_notify.py say '测试通过' -o test/say --dry-run
→ test/say/say.wav（1.0 秒）  [dry-run：占位音频，未调用接口]
```

## 和常见做法的区别

| 对比项 | 系统提示音 | 在线实时朗读 | 本技能 |
|---|---|---|---|
| 听到什么 | 同一个“叮” | 每次联网合成 | 一句你设计的话，区分完成、确认、出错 |
| 每次提醒要联网吗 | 不用 | 要 | 不用，语音包做好后本地播放 |
| 是不是你自己的声音 | 否 | 视服务而定 | 用账号里你自己的角色 |
| 重复事件 | 连续响 | 连续念 | 冷却时间内跳过 |
| 会读取代码吗 | 不会 | 可能要上传文字 | 默认只播预先写好的短语 |

## 常见问题（FAQ）

**怎么让 Claude Code 任务完成后自动语音提醒？**
先用 `pack` 做好语音包，再用 `hooks-example` 打印钩子配置，按 Claude Code 的钩子文档放进配置，`Stop` 事件触发时就会播放 `done`。

**Agent 等我确认的时候能提醒吗？**
能。默认把 `Notification` 事件映射到 `need-input`，播“我需要你确认一下”。具体哪些情况会触发该事件，以所用 Agent 的文档为准。

**每次提醒都要调用接口、消耗额度吗？**
不会。接口只在 `pack` 和 `say` 时调用；`play` 和 `hook` 播放语音包里的文件，不联网、不需要 Key。`--live` 是例外，会为一条消息临时合成。

**同时开多个 Agent，怎么分辨是哪个在叫我？**
用不同的 `--voice` 做多个语音包，不同会话的钩子指向各自的 `--pack` 目录。

**Windows、macOS、Linux 都能播放吗？**
脚本依次找本机播放器：macOS 的 afplay，Windows 的 powershell，Linux 的 paplay、aplay、ffplay。找不到时只打印文件位置，你可以改用自己的播放命令。

**提醒太频繁怎么办？**
`hook` 默认冷却 5 秒，用 `--cooldown` 调大；也可以在映射文件里去掉不需要的事件。

**能用我自己的声音吗？**
可以，用本人或已获授权的录音在账号里创建角色，再用 `--voice` 指定。不要用他人的声音。

**需要显卡吗？哪些 Agent 能用？**
不需要显卡，只跑 Python 标准库。任何能在事件触发时执行一条命令的 Agent 都能用，Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等以各自的钩子或通知能力为准。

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

- 只做短提醒：不做实时语音对话、语音唤醒或语音识别控制 Agent。
- 播放依赖本机播放器和系统音频，远程服务器上通常没有声卡，请在本机运行钩子。
- 钩子的触发事件和 JSON 字段由 Agent 决定，本技能只读取 `hook_event_name` 和 `message` 两个字段。
- 提醒音里不要念密码、密钥、路径或客户信息；`--live` 会把消息文字发给语音接口，敏感内容请不要开。
- `--dry-run` 只生成安静的占位音，用来检查流程。
- 钩子里的文件路径请写绝对路径，避免工作目录不同导致找不到语音包。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Agent voice notifications**: `agent_notify.py pack` voices a short phrase file once with your own account role and writes one WAV per phrase plus `manifest.json`.
- `hook` reads the JSON an agent passes to its hook command, maps `hook_event_name` (Stop, Notification, SubagentStop by default) to a phrase and plays it locally with a cooldown; playback needs no key and no network. `check` lints phrases, `say` voices one line, `hooks-example` prints a hook config sketch.
- No realtime conversation, no wake word, local playback only. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：Agent语音播报、任务完成语音提醒、Claude Code 语音通知、钩子语音播报、AI编程语音提醒、长任务语音提醒、语音通知、AI配音、agent voice notification、claude code hook sound
