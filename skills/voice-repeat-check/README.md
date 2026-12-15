# 配音重复旁白检查

![配音重复旁白检查](assets/cover.png)

配音重复旁白检查是整轨配音交付前核对字幕的技能：给做视频配音、多语言配音和短剧译制的人用，解决同一句旁白被配了两遍、译文被重复贴入、一句话里同一个词组连说两遍而没人发现的问题，读取字幕列出重复句清单，有配音轨时再对照两段声音，由你决定删哪一句。

- `check` 读入 SRT，列出文字完全重复和相近的字幕条，以及一条字幕内部连说两遍的片段；相似度、最短字数、向后比较条数可调
- 再给一条整轨 WAV 时，对照两段声音的响度起伏，看重复句是不是真的配了两遍；`--strict` 发现重复时返回非零，方便接进交付流水线
- `verify` 重新比较并与报告核对；本地只需 Python 3.9+ 标准库，无需显卡，不需要 ffmpeg

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-repeat-check/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_repeat.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_repeat.py demo -o repeat_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
