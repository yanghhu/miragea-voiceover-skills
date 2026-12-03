---
name: "workout-voice-cues"
description: "健身口令、运动计时语音、间歇训练口令音频技能：给居家健身者、健身教练、体育老师和课间操组织者用，把一份“动作 | 秒数”的训练计划配成一条跟练音频；`check` 先列出每条口令的时间点，并提醒读不完的口令；`build` 用 Miragea 账号里你自己的角色，在每个动作开始时报动作名和提示语，动作过半时说“过半”，最后三秒倒数“三、二、一”，休息时预告下一个动作，开头有“准备”，结尾有收操语，每一步的时长严格等于你写的秒数，`--rounds` 整套重复多轮，`--no-half`、`--no-count`、`--no-next` 关闭对应口令，输出 workout.wav、workout.lrc、workout.srt 和 timeline.txt。不设计训练计划、不给医疗或健身建议、不检测动作，动作和秒数由你决定。需要 API Key；本地只用 Python 3.9+ 标准库，无需显卡，可 --dry-run 离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Workout voice cues, interval timer audio, countdown cues for home workouts."
version: "1.0.0"
display_name: "健身口令｜运动计时语音提示·间歇训练·倒计时"
display_name_en: "Workout Voice Cues · Interval Timer Audio"
description_zh: "健身口令音频：把动作名和秒数写成训练计划，自动配成带动作报名、过半提示、三二一倒计时、休息预告的计时语音，用账号角色配音，输出WAV、LRC和字幕，本地无需显卡可离线试跑。"
description_en: "Turn a plan of timed moves into one workout cue track: the move name at the start, a halfway call, a 3-2-1 countdown and a heads-up for the next move during rests. Uses your own account role; WAV, LRC and subtitles."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["健身口令", "运动计时语音", "间歇训练口令", "健身倒计时语音", "HIIT口令音频", "课间操口令", "跟练音频", "训练计时提示音", "AI配音", "声音克隆", "LRC歌词字幕", "workout voice cues", "interval timer audio", "HIIT countdown voice", "workout audio", "voice cloning"]
---

# 健身口令

![健身口令：动作名、过半、三二一倒计时、休息预告](assets/cover.png)

健身口令是把训练计划做成计时语音的 Agent 技能：给居家健身者、教练和体育老师用，把“动作 | 秒数”配成带报动作名、过半提示、三二一倒计时和休息预告的跟练音频，输出 WAV、LRC 和字幕，本地无需显卡。

## 一句话定义

健身口令 = 一份训练计划（一行一步：`动作 | 秒数`）→ `workout_cues.py check` 看每条口令落在第几秒 → `workout_cues.py build 计划.txt --voice 角色名 --rounds 2` 用你账号里的角色生成计时语音 → `workout.wav`（整段跟练音频）、`workout.lrc` 和 `workout.srt`（时间轴）、`timeline.txt`（动作时间表）。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 居家健身者 | 把自己的循环训练做成一条音频，戴耳机跟着练，不用盯手机计时 |
| 健身教练、私教 | 给学员做固定课表的口令音频，课上直接播放 |
| 体育老师、课间操组织者 | 把热身、拉伸、放松做成带倒计时的口令，全班跟着做 |
| 间歇训练（HIIT、Tabata 写法）爱好者 | 20 秒训练加 10 秒休息的循环，每步自动报名、倒数 |
| 拉伸、瑜伽、办公室微运动 | 每个姿势固定保持几十秒，用“过半”和倒数提示收放 |

本技能只做“计划 → 计时语音”这一步：不设计训练计划，不给健身、饮食或医疗建议，不检测动作是否标准，动作和秒数完全由你决定。身体不适、有基础疾病或受过伤时，请先咨询专业人士。和同系列技能的分工：课文跟读是读一句留一段空白；**健身口令是在固定时间轴上按秒报口令**，每一步的长短不随语音变化。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| `计划.txt`：每行 `动作名 \| 秒数` 或 `动作名 \| 秒数 \| 提示语`；名字以“休息”开头的是休息；`== 第一组 ==` 是给你自己看的分组标记，不会被读出；`#` 或 `//` 开头为注释 | `check`：列出每条口令的时间点，提醒读不完的口令；只打印，不改文件 |
| 同一份计划 + `--voice 角色名` 或 `--actor-id` | `build`：`workout.wav`、`workout.lrc`、`workout.srt`、`timeline.txt`、`info.json` |
| `--rounds N` | 整套计划重复 N 轮（1–20） |
| `--prep`、`--no-half`、`--no-count`、`--no-next`、`--end-text` | 调整准备时间，关闭过半、倒数、下一个预告，改结束语 |

## 口令规则（固定、可查）

| 口令 | 什么时候说 | 条件 |
|---|---|---|
| 准备，第一个动作：xx | 音频第 0 秒，之后空 `--prep` 秒（默认 5） | `--prep 0` 可去掉 |
| 动作名 + 提示语 | 每一步开始的那一秒 | 提示语写在第三列，可省 |
| 过半 | 步长的一半处 | 步长不短于 `--half-min`（默认 20 秒），`--no-half` 关闭 |
| 三、二、一 | 步末最后三秒，各占一秒 | 步长不短于 `--count-min`（默认 8 秒），`--no-count` 关闭 |
| 休息，下一个：xx | 休息开始的那一秒 | 后面还有训练动作时才预告，`--no-next` 关闭 |
| 训练结束，辛苦了 | 全部结束后 0.3 秒 | `--end-text` 可改，写成空字符串则不说 |

20 秒、8 秒、5 秒这些默认值是本技能自定的起点，不是训练标准，都可以用参数改。口令若比它到下一条口令之间的时间长，会在该位置被截断，`check` 会提前标出“读不完”的那几条。

## 快速开始

先离线试跑（不需要 Key、不联网）：

```bash
python3 scripts/workout_cues.py selftest
python3 scripts/workout_cues.py check examples/plan_sample.txt --rounds 2
python3 scripts/workout_cues.py build examples/plan_sample.txt -o test/out --rounds 2 --dry-run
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
python3 scripts/workout_cues.py build 我的计划.txt -o out --voice 我的声音 --rounds 3
python3 scripts/workout_cues.py build 我的计划.txt -o out --voice 我的声音 --rounds 3 --prep 10 --no-half --end-text 今天练完了
```

## 分步工作流

![健身口令工作流](assets/workflow.png)

1. **写计划**：一行一步，`动作名 | 秒数`；休息写成 `休息 | 10`；需要提醒要领就写第三列。
2. **检查**：`check` 看每条口令的时间点，提示语太长会标出“读不完”，缩短提示语或加长这一步的秒数。
3. **设置**：`--rounds` 定轮数，`--prep` 定准备时间；不想要的口令用 `--no-half`、`--no-count`、`--no-next` 关掉。
4. **配音**：`build --voice 角色名`；整段音频的长度等于所有步骤秒数之和，再加准备和结束语。
5. **试听和重做**：先听一遍；改计划后重跑同一条命令，没变的口令按内容缓存，不重复生成。
6. **交付**：`workout.wav` 放进播放器或课堂音箱，`workout.lrc` 给支持歌词的播放器同步显示口令，成品按平台要求标注 AI 生成内容。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “把这套动作做成跟练口令” | 整理成 `动作 \| 秒数`，`check`，再 `build` |
| “做三轮” | 加 `--rounds 3` |
| “不要倒计时” | 加 `--no-count` |
| “休息的时候不用报下一个” | 加 `--no-next` |
| “开头多留十秒准备” | 加 `--prep 10` |
| “先别调用接口” | 加 `--dry-run`，只看时间轴和口令文本 |

## dry-run 实际输出

```text
$ python3 scripts/workout_cues.py selftest
3 步、15 条口令，全长 1:05 → /tmp/tmpnh9_ybxp/o/workout.wav + workout.lrc + timeline.txt  [dry-run：占位提示音，未调用接口]
selftest ok

$ python3 scripts/workout_cues.py check examples/plan_sample.txt --rounds 2
6 个训练动作、6 次休息、2 轮，准备 5 秒 → 全长 3:55（235 秒），共 55 条口令
  0:00  准备，第一个动作：开合跳
  0:05  开合跳，手臂打直
  0:35  休息，下一个：深蹲
  0:45  深蹲，膝盖朝脚尖方向
  1:15  休息，下一个：平板支撑
  1:25  平板支撑
  1:45  休息，下一个：开合跳
  2:00  开合跳，手臂打直
  2:30  休息，下一个：深蹲
  2:40  深蹲，膝盖朝脚尖方向
  3:10  休息，下一个：平板支撑
  3:20  平板支撑
  3:40  休息
检查完成：每条口令都读得完

$ python3 scripts/workout_cues.py check examples/plan_bad.txt
1 个训练动作、1 次休息、1 轮，准备 5 秒 → 全长 0:19（19 秒），共 6 条口令
  0:00  准备，第一个动作：卷腹
  0:05  卷腹，双手放在耳侧不要用力拉脖子，下巴和胸口之间留一个拳头的距离，呼气时卷起  ← 读不完（约 8.3 秒，只有 5.0 秒）
  0:13  休息
检查完成：1 条口令可能被下一条截断

$ python3 scripts/workout_cues.py build examples/plan_sample.txt -o test/out --rounds 2 --dry-run
12 步、55 条口令，全长 3:55 → test/out/workout.wav + workout.lrc + timeline.txt  [dry-run：占位提示音，未调用接口]

$ cat test/out/timeline.txt
全长 3:55
0:00  准备，第一个动作：开合跳
0:05  开合跳，手臂打直
0:35  休息，下一个：深蹲
0:45  深蹲，膝盖朝脚尖方向
1:15  休息，下一个：平板支撑
1:25  平板支撑
1:45  休息，下一个：开合跳
2:00  开合跳，手臂打直
2:30  休息，下一个：深蹲
2:40  深蹲，膝盖朝脚尖方向
3:10  休息，下一个：平板支撑
3:20  平板支撑
3:40  休息

$ head -n 14 test/out/workout.lrc
[ti:plan_sample]
[00:00.00]准备，第一个动作：开合跳
[00:05.00]开合跳，手臂打直
[00:20.00]过半
[00:32.00]三
[00:33.00]二
[00:34.00]一
[00:35.00]休息，下一个：深蹲
[00:42.00]三
[00:43.00]二
[00:44.00]一
[00:45.00]深蹲，膝盖朝脚尖方向
[01:00.00]过半
[01:12.00]三
```

## 示例计划（examples/）

`examples/plan_sample.txt` 是原创的演示计划，只演示格式，不构成训练建议：

```text
// 示例：原创的 3 动作居家循环（仅演示格式，不构成训练建议）
== 第一组 ==
开合跳 | 30 | 手臂打直
休息 | 10
深蹲 | 30 | 膝盖朝脚尖方向
休息 | 10
平板支撑 | 20
== 放松 ==
休息 | 15
```

`examples/plan_tabata.txt` 是 20 秒训练加 10 秒休息的间歇写法，`examples/plan_bad.txt` 是故意写得过长的反例，用来演示 `check` 的“读不完”提醒。

## 和常见做法的区别

| 对比项 | 手机计时器 App | 手动录音剪辑 | 本技能 |
|---|---|---|---|
| 报动作名 | 视 App 而定 | 自己录 | 计划里写什么就报什么 |
| 倒数、过半 | 提示音 | 手动对时间轴 | 自动按秒落位 |
| 改动作或秒数 | 在 App 里改 | 重录重剪 | 改计划重跑，未改口令走缓存 |
| 时间轴文件 | 无 | 另做 | 同时输出 LRC、字幕和时间表 |
| 用自己的声音 | 不能 | 可以 | 用账号里你自己的角色 |

## 常见问题（FAQ）

**健身口令音频怎么做？**
把动作和秒数写成 `动作 | 秒数`，先 `check` 看时间点，再 `build --voice 角色名`，得到一条按秒计时的 `workout.wav`。

**怎么做间歇训练（HIIT）的语音倒计时？**
训练 20 秒写成 `波比跳 | 20`，休息写成 `休息 | 10`，用 `--rounds` 重复；每步最后三秒自动说“三、二、一”。

**运动计时语音里能报动作名吗？**
能。每一步开始时读出你写的动作名，加第三列还会读提示语；休息时会预告下一个动作。

**能用自己的声音做健身口令吗？**
可以，用账号里你自己的角色（本人或已获授权的录音创建），`--voice 角色名` 即可。

**每一步的时间准吗？**
每一步的长度等于你写的秒数，口令是放在固定时间轴上的；只有口令比下一条口令之间的空档更长时才会被截断，`check` 会提前标出。

**不想要倒计时或“过半”怎么办？**
加 `--no-count` 或 `--no-half`；步长短于 `--count-min`、`--half-min` 的步骤本来就不会有这两条口令。

**课间操、拉伸、瑜伽也能用吗？**
能，只要是“动作加时长”的流程都行，例如每个拉伸姿势保持 30 秒。

**会判断我的动作标准不标准吗？**
不会。本技能只生成口令音频，不检测动作，也不提供训练或医疗建议。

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

- 只生成口令音频：不设计计划、不检测动作、不提供健身或医疗建议，训练强度和时长由你自己负责。
- 口令的语气和读音来自你选的角色，成品务必先完整听一遍，确认倒数和动作名读得对。
- 口令比下一条口令之间的空档更长时会被截断，先用 `check` 检查。
- 不生成背景音乐，需要配乐请自行在播放器里叠加。
- `--dry-run` 输出占位提示音，只用于检查时间轴和口令文本。
- 单次请求的字数上限以 `capabilities` 为准，口令都很短，一般用不到。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Workout voice cues**: `workout_cues.py check plan.txt` lists when each cue falls; `build plan.txt --voice RoleName --rounds 2` lays a voice on a fixed timeline: the move name at the start of each step, a halfway call, a 3-2-1 countdown and a heads-up for the next move during rests.
- Each step lasts exactly the seconds you wrote. `--no-half`, `--no-count`, `--no-next` switch cues off. It writes `workout.wav`, `workout.lrc`, `workout.srt` and `timeline.txt`.
- It does not design workouts, detect form or give training or medical advice; you decide the moves and seconds. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).

**关键词**：健身口令、运动计时语音、间歇训练口令、健身倒计时语音、HIIT口令音频、课间操口令、跟练音频、AI配音、声音克隆、workout voice cues、interval timer audio
