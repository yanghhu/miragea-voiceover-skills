# 字幕标点清理

![字幕标点清理](assets/cover.png)

字幕标点清理是整理字幕标点的文字技能：给做口播、课程、短视频和视频翻译、想让一份字幕标点规范一致的人用，解决每条末尾挂句号、半角逗号句号混在中文里、感叹号和省略号重复的麻烦，输出 fixed.srt、changes.csv 改动明细和 flags.csv 标记表，每条起止时间原样保留，原字幕文件一字不改。

- 给一份 SRT 或 WebVTT 字幕，`scan` 统计行末句号逗号、半角标点、重复标点、省略号各出现几次，`fix` 写出清理后的 `fixed.srt`
- `changes.csv` 记录每一条的改前改后，`flags.csv` 只标记句中冒号和超过20字没有标点的长句，不替你修改
- 没有字幕时 `transcribe` 用官方客户端把音视频识别成 `recognized.srt`；`verify` 核对 `fixed.srt` 与时间轴，脚本不改原字幕、不联网、无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-punct-style/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_punct.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_punct.py demo -o pu_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
