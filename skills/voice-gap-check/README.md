# 配音漏配检查

![配音漏配检查](assets/cover.png)

配音漏配检查是整轨配音交付前核对字幕的技能：给做视频配音、多语言配音和短剧译制的人用，解决某句字幕下面根本没有声音、配音拖出字幕结尾、字幕外多出一段声音而没人发现的问题，逐条字幕测量声音覆盖率并导出清单，由你决定补录哪几句。

- `check` 读入 SRT 和整轨 WAV，逐条字幕算覆盖率、起声延迟、超出秒数，标出漏配、偏少、超出，另列字幕外有声音的片段
- `--threshold`、`--min-cover`、`--margin` 可调；`--strict` 有问题时返回非零，方便接进交付流水线
- `verify` 重新测量并与报告比对；本地只需 Python 3.9+ 标准库，无需显卡，不需要 ffmpeg

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-gap-check/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_gap.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_gap.py demo -o gap_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
