# 配音语速检查

![配音语速检查](assets/cover.png)

配音语速检查是整轨配音交付前核对语速的技能：给做视频配音、多语言配音和课程旁白的人用，解决有的句子念得太急、有的句子拖得太慢而试听时听不出来的问题，对照字幕逐条测出每秒说多少字，找出比全轨偏快或偏慢的句子，并给出重配时可以先试的 speed 值，由你决定改哪几句。

- `check` 读入 SRT 和整轨 WAV，逐条算有声秒数和每秒字数，以全轨中位数为参照标出偏快、偏慢的句子；偏快线、偏慢线、最少字数可调
- 按生成时用的 `--base-speed` 推算重配可以先试的 speed 值，落在客户端支持的 0.25 到 4 之内；`--strict` 发现问题时返回非零，方便接进交付流水线
- `verify` 重新测量并与报告核对；本地只需 Python 3.9+ 标准库，无需显卡，不需要 ffmpeg

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-speed-check/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_speed.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_speed.py demo -o speed_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
