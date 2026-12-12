# 字幕拆分合并

![字幕拆分合并](assets/cover.png)

字幕拆分合并是把长 SRT 字幕按时间拆开、截取或拼接的技能：给长视频、直播回放、多集内容的字幕要分段上传或合成一份的人用，解决一份几小时的字幕要拆成每十分钟一份、只要某一段字幕且要从零秒开始、上下集字幕要接成一份的问题，每条字幕不被切断，每份回读核对条数和时间，不改文字，本地完成。

- `split` 按每 N 秒或指定切点拆分，字幕条按开始时间归段、不切断，每份从 00:00:00 开始，写出 split_report.csv
- `cut` 截取一段并截短边缘字幕；`join` 把多份按顺序拼成 joined.srt，可填真实视频时长
- 每个输出文件回读核对条数、文字和时间；本地只需 Python 3.9+ 标准库，自带示例，不需要 Key

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-split-merge/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_split.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_split.py demo -o split_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
