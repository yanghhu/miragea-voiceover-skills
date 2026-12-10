---
name: "voice-sample-check"
description: "克隆录音体检、声音克隆录音检查技能：给准备用自己的声音创建配音角色的创作者和运营用，解决“克隆声音的录音要怎么录”“录音底噪太大能不能用”“录音有没有爆音”“录多长合适”的问题；`check` 在本地读取 WAV 录音，报告时长、文件大小、采样率、峰值、语音电平、削波点数、底噪、信噪差、首尾静音、最长停顿和语音占比，给出可用、注意、建议重录三种结论并写出 sample_report.md 和 sample_report.csv；`pick` 从很长的录音里截取最干净连续的一段；`prepare` 裁掉首尾静音、转成单声道并把语音电平调到目标附近，不会去除底噪、回声和削波。检查只看声音本身，不判断声音是不是你本人或是否获得授权，也不调用接口；服务端真实的时长和大小限制以 `capabilities` 的 actors.creation 为准，可用 --min-sec、--max-sec、--max-mb 填入。本地只用 Python 3.9+ 标准库，无需显卡，无需 Key，可离线试跑。适用于 Claude Code、Codex、OpenClaw、Cursor、WorkBuddy。Voice sample check: test a recording for length, level, clipping and noise before creating a voice role."
version: "1.0.0"
display_name: "克隆录音体检｜创建声音角色前检查录音·底噪·削波·时长"
display_name_en: "Voice Sample Check · Test a Recording Before Cloning"
description_zh: "克隆录音体检：创建声音角色前，先在本地检查录音的时长、音量、削波、底噪和信噪差，给出可用、注意或建议重录的结论，还能截取最干净的片段并裁掉首尾静音，不联网、无需显卡，可离线试跑。"
description_en: "Voice sample check: before you create a private role from your own recording, test its length, level, clipping, background noise and speech-to-noise gap locally, pick the cleanest window and trim the silence. Standard library, no GPU, offline."
metadata:
  version: "1.0.0"
  author: "Miragea"
  homepage: "https://miragea.ai"
  requires: "Python 3.9+（仅标准库，无需显卡）, MIRAGEA_API_KEY"
  keywords: ["克隆录音体检", "声音克隆录音检查", "克隆声音录音要求", "声音克隆录音怎么录", "录音底噪检查", "录音爆音检查", "录音信噪比", "创建声音角色前检查", "voice clone recording check", "voice sample quality check", "check audio before voice cloning", "audio clipping noise check", "reference audio check"]
---

# 克隆录音体检

![克隆录音体检：创建声音角色之前，先检查录音能不能用](assets/cover.png)

克隆录音体检是创建声音角色之前先检查录音的技能：给准备用自己声音配音的创作者和运营用，解决录音底噪大、爆音、太短太长、音量太小的问题，在本地读取 WAV 并给出可用、注意或建议重录的结论，还能截取最干净的片段，不联网、无需显卡。

## 一句话定义

克隆录音体检 = 你的 WAV 录音 → `voice_sample.py check` 在本地量时长、音量、削波、底噪和信噪差 → 可用、注意或建议重录 → 需要时 `pick` 截取最干净的一段、`prepare` 裁静音调音量 → 再用 `miragea_audio.py create-actor` 创建私有角色。

## 适用人群与场景

| 谁在用 | 典型场景 |
|---|---|
| 想用自己声音配音的博主 | 录好一段话准备创建角色，先确认底噪、爆音不会拖累效果 |
| 课程和有声内容制作者 | 手里有一段很长的讲课录音，只想挑最干净的一段拿去建角色 |
| 团队运营 | 同事发来多段录音，批量过一遍，看哪几段要重录 |
| 声音授权的记录者 | 收到授权人发来的录音，先看技术上能不能用，再走授权记录 |
| 第一次接触声音克隆的新手 | 不知道录多长、离话筒多远、环境要多安静，先拿检查结果对照 |

和同类技能的分工：声音克隆配音管创建角色和之后的配音；配音质检检查的是已经生成的配音文件；配音授权台账记录声音有没有授权；**克隆录音体检只看你准备拿去建角色的那段原始录音，建角色之前先过一遍**。

## 输入 → 输出

| 输入 | 输出 |
|---|---|
| 一个或一批 WAV 录音（文件或文件夹） | 终端逐个文件一行结论，`sample_report.md` 和 `sample_report.csv`：时长、大小、采样率、峰值、语音电平、底噪、信噪差、削波点数、首尾静音、最长停顿、语音占比和问题说明 |
| 很长的 WAV 录音，加 `pick --seconds 30` | 截取最干净连续的 30 秒，写成 `_pick.wav` |
| 一段 WAV 录音，加 `prepare` | `_prepared.wav`：单声道、首尾静音只留 0.3 秒、语音电平调到目标附近，不超过峰值上限 |

## 检查哪些项目

- **时长和大小**：默认下限 3 秒、上限 60 秒；服务端真实限制以 `capabilities` 的 `actors.creation` 为准，用 `--min-sec`、`--max-sec`、`--max-mb` 填进去。
- **削波**：采样点贴着满幅的个数，超过 `--clip-limit`（默认 3 点）判为建议重录，削波无法事后修复。
- **底噪和信噪差**：安静帧的平均电平作为底噪，语音电平减底噪为信噪差，低于 `--min-snr`（默认 25 dB）提示，低很多判为建议重录。
- **语音电平**：只测有声部分的 RMS，单位 dBFS，不是响度单位 LUFS；偏轻或偏响提示。
- **首尾静音、最长停顿、语音占比**：停顿太多、占比太低会提示，`prepare` 可裁掉首尾静音。
- 阈值都是经验值，不是服务的验收标准，请以你自己的试听为准。

## 快速开始

先离线试跑，不需要 Key、不联网：

```bash
python3 scripts/voice_sample.py selftest
python3 scripts/voice_sample.py demo -o demo_samples
python3 scripts/voice_sample.py check demo_samples -o sample_out --max-mb 20
```

换成自己的录音：只有最后的 `create-actor` 要调用接口、需要 Key；`check`、`pick`、`prepare` 只读本地文件，不联网。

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
python3 scripts/voice_sample.py check 我的录音.wav -o sample_out
python3 scripts/voice_sample.py pick 我的长录音.wav -o picked --seconds 30
python3 scripts/voice_sample.py prepare 我的录音.wav -o prepared
```

## 分步工作流

![克隆录音体检工作流](assets/workflow.png)

1. **录音**：照 `examples/record_script.txt` 自然地读一遍，安静房间，嘴离话筒一拳左右，存成 WAV。
2. **check 体检**：看每个文件的结论和问题说明。
3. **按结论处理**：建议重录的回到第 1 步；录音太长用 `pick` 截取；首尾静音长或音量偏小用 `prepare`。
4. **再 check 一次**：处理后的文件重新体检，确认结论变成可用。
5. **创建角色**：本人或已获授权的录音，用 `create-actor --file 录音.wav --name 我的声音 --language zh` 创建私有角色，按账号规则计费。
6. **试听**：用 `generate --actor-name` 读一句话，用耳朵确认音色。

## 你说什么 → Agent 执行

| 你说 | Agent 执行 |
|---|---|
| “这段录音能不能拿去克隆声音” | `check`，把结论和问题说明告诉你 |
| “录音太长了，挑最好的一段” | `pick --seconds 30`，再对结果 `check` |
| “声音太小、前后空白太多” | `prepare`，再 `check` |
| “服务限制是多少秒” | 运行 `capabilities` 读 `actors.creation`，再把数值填进 `--min-sec`、`--max-sec`、`--max-mb` |
| “先别调用接口” | 只用 `check`、`pick`、`prepare`，这三个本来就不联网 |

## dry-run 实际输出

```text
$ python3 scripts/voice_sample.py selftest
selftest ok

$ python3 scripts/voice_sample.py demo -o demo_samples
wrote 6 demo WAV files to demo_samples (stand-in tones, not speech)

$ python3 scripts/voice_sample.py check demo_samples -o sample_out --max-mb 20
checked 6 files
sample_clipped.wav redo    12.9s level   -3.6 noise  -64.0 gap-to-noise  60.4 dB  削波 71676 点（声音爆了，需重录）；语音偏响（-4 dBFS）
sample_good.wav    ok      14.9s level  -17.1 noise  -66.3 gap-to-noise  49.2 dB  ok
sample_long.wav    redo    72.9s level  -17.1 noise  -59.8 gap-to-noise  42.7 dB  太长（72.9 秒，上限 60.0，可用 pick 截取）
sample_noisy.wav   redo    14.9s level  -23.7 noise  -29.3 gap-to-noise   5.6 dB  信噪差 6 dB 偏低（环境噪声大或说话轻）；底噪 -29 dBFS 偏高
sample_quiet.wav   watch   14.9s level  -44.9 noise  -67.0 gap-to-noise  22.0 dB  信噪差 22 dB 偏低（环境噪声大或说话轻）；语音偏轻（-45 dBFS）
sample_short.wav   redo     2.2s level  -17.1 noise  -67.1 gap-to-noise  49.9 dB  太短（2.2 秒，下限 3.0）
redo 4, watch 1, ok 1; wrote sample_out/sample_report.csv, sample_report.md

$ cat sample_out/sample_report.md
# 克隆录音体检报告

阈值是经验值，可用参数修改；服务端真实的时长和大小限制以 `capabilities` 的 `actors.creation` 为准。

| 文件 | 结论 | 时长秒 | 大小MB | 采样率Hz | 声道 | 峰值dBFS | 语音电平dBFS | 底噪dBFS | 信噪差dB | 削波点数 | 开头静音秒 | 结尾静音秒 | 最长停顿秒 | 语音占比 | 问题 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sample_clipped.wav | 建议重录 | 12.90 | 0.59 | 24000 | 1 | 0.0 | -3.6 | -64.0 | 60.4 | 71676 | 0.40 | 0.50 | 0.52 | 78% | 削波 71676 点（声音爆了，需重录）；语音偏响（-4 dBFS） |
| sample_good.wav | 可用 | 14.90 | 0.68 | 24000 | 1 | -7.1 | -17.1 | -66.3 | 49.2 | 0 | 0.40 | 1.00 | 0.50 | 77% | 未发现问题 |
| sample_long.wav | 建议重录 | 72.90 | 3.34 | 24000 | 1 | -6.9 | -17.1 | -59.8 | 42.7 | 0 | 0.40 | 0.50 | 0.52 | 82% | 太长（72.9 秒，上限 60.0，可用 pick 截取） |
| sample_noisy.wav | 建议重录 | 14.90 | 0.68 | 24000 | 1 | -11.9 | -23.7 | -29.3 | 5.6 | 0 | 0.00 | 0.00 | 0.00 | 100% | 信噪差 6 dB 偏低（环境噪声大或说话轻）；底噪 -29 dBFS 偏高 |
| sample_quiet.wav | 注意 | 14.90 | 0.68 | 24000 | 1 | -38.0 | -44.9 | -67.0 | 22.0 | 0 | 0.84 | 1.42 | 0.52 | 77% | 信噪差 22 dB 偏低（环境噪声大或说话轻）；语音偏轻（-45 dBFS） |
| sample_short.wav | 建议重录 | 2.20 | 0.10 | 24000 | 1 | -7.0 | -17.1 | -67.1 | 49.9 | 0 | 0.30 | 0.30 | 0.02 | 70% | 太短（2.2 秒，下限 3.0） |

$ python3 scripts/voice_sample.py pick demo_samples/sample_long.wav -o picked --seconds 30
picked 30.0 s from 39.0 s to 69.0 s -> picked/sample_long_pick.wav (run check on it before create-actor)

$ python3 scripts/voice_sample.py prepare demo_samples/sample_quiet.wav -o prepared
wrote prepared/sample_quiet_prepared.wav: mono, 24000 Hz, gain +24.9 dB, head trimmed 0.54 s, tail trimmed 1.12 s
noise, echo and clipping are not repaired: if check still says redo, record again

$ python3 scripts/voice_sample.py check prepared -o prepared_out
checked 1 files
sample_quiet_prepared.wav watch   13.2s level  -24.1 noise  -41.0 gap-to-noise  16.9 dB  信噪差 17 dB 偏低（环境噪声大或说话轻）；底噪 -41 dBFS 偏高
redo 0, watch 1, ok 0; wrote prepared_out/sample_report.csv, sample_report.md
```

示例用的是合成的替代音（不是人声）：`sample_good` 通过，`sample_noisy` 底噪大、`sample_clipped` 削波、`sample_short` 太短、`sample_long` 太长，`sample_quiet` 偏轻。换成自己的录音后结果以你的文件为准。

## 录音朗读稿（examples/record_script.txt）

```text
# 录音朗读稿示例：照着自然地读一遍，语速平稳，不要念得太用力
# 每段之间停一两秒；录音环境保持安静，嘴离话筒一拳左右
今天天气不错，我想和你聊聊最近的一件小事。
上周我去了一趟图书馆，借了三本书，其中一本讲的是怎么好好睡觉。
读到一半我才发现，原来很多习惯，只要每天坚持一点点，就会慢慢变好。
你可以试试看：晚上少看一会儿手机，早上早起十分钟，给自己倒一杯温水。
如果觉得难，也没关系，先从最简单的一件做起，做完了再加下一件。
谢谢你听我说完，我们下次再聊。
```

这只是帮你自然开口的示例稿，可以换成自己的话。

## 和常见做法的区别

| 对比项 | 直接上传试试看 | 凭耳朵判断 | 本技能 |
|---|---|---|---|
| 提前发现爆音和底噪 | 创建后才发现效果差 | 轻微底噪、爆音容易漏 | 建角色前量出削波点数和信噪差 |
| 很长的录音 | 整段上传，可能超限 | 手动剪 | `pick` 自动找最干净的一段 |
| 批量检查 | 一个个传 | 一个个听 | 一个命令检查整个文件夹，出 CSV |
| 费用 | 创建角色按账号规则计费 | 无 | 体检在本地完成，不调用接口 |

## 常见问题（FAQ）

**克隆声音的录音要录多长？**
以服务端 `capabilities` 的 `actors.creation` 为准；本技能默认按 3 到 60 秒检查，你可以用 `--min-sec`、`--max-sec` 改成实际限制。

**录音底噪太大还能用吗？**
先 `check` 看信噪差和底噪。信噪差低、底噪高时建议换安静的环境重录，`prepare` 不会去除底噪。

**录音有爆音（削波）怎么办？**
削波无法事后修复。降低话筒增益或拉远一点距离重录，再用 `check` 确认削波点数下降。

**手机录的 mp3 或 m4a 能直接检查吗？**
不能，本技能只读标准 PCM WAV，请先转成 WAV（例如用剪辑软件或 ffmpeg 导出）。

**这个技能会判断声音是不是我本人的吗？**
不会。它只看录音的技术指标，不判断声音是谁的，也不判断有没有授权。只用本人或已获书面授权的声音创建角色。

**检查通过就一定克隆得好吗？**
不一定。检查只排除常见的录音问题，最终效果要创建角色后用耳朵试听确认。

**需要 Key 吗？需要显卡吗？哪些 Agent 能用？**
`check`、`pick`、`prepare` 不需要 Key，不联网；只有 `create-actor` 要 Key。不需要显卡，只用 Python 标准库。Claude Code、Codex、OpenClaw、Cursor、WorkBuddy 等能运行 Python 的 Agent 都能用。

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

- 只读标准 PCM WAV；其他格式先转成 WAV。
- 阈值是经验值，不是服务端的验收标准；服务端真实限制以 `capabilities` 为准。
- 不降噪、不去回声、不修复削波，只裁静音、转单声道和调整音量。
- 本技能自己不创建角色、不调用任何接口；创建角色用官方客户端的 `create-actor`，按账号规则计费。

## 合规与 AI 生成内容标识

- 只用你本人或已获书面授权的声音创建角色和配音，不模仿他人声音；不得用于冒充、诈骗或误导。
- 按《人工智能生成合成内容标识办法》和各平台规则，在需要的场合标注 AI 生成内容。
- `scripts/miragea_audio.py` is the official client 1.3.0, shipped unchanged；`scripts/audio_kit.py` 和本技能主脚本为原创，MIT 许可（见 `LICENSE.txt`）。

## English Summary

- **Voice sample check**: `voice_sample.py check RECORDING.wav` measures length, size, sample rate, peak, speech level, clipped samples, noise floor and speech-to-noise gap locally and says ok, watch or redo before you run `create-actor`. Local requirements: Python 3.9+ standard library only, no GPU, no pip install. Every command has an offline `--dry-run` (no key, no network).
- `pick` cuts the cleanest continuous window out of a long recording and `prepare` trims head and tail silence and moves the level toward a target; it does not remove noise, echo or clipping, and it never judges whether a voice is yours or authorised.

**关键词**：克隆录音体检、声音克隆录音检查、克隆声音录音要求、声音克隆录音怎么录、录音底噪检查、录音爆音检查、voice clone recording check、voice sample quality check、check audio before voice cloning
