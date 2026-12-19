# 对白情绪节奏核对

![对白情绪节奏核对](assets/cover.png)

对白情绪节奏核对是多人对白配音生成前的自查技能：给做广播剧、短剧配音、有声书对白和游戏剧情的人用，解决每句台词都念得对、连起来却一直很激动或一直很平、情绪在前几句就爆满、后面接不住的问题，让你给每句标 1 到 5 的情绪强度，把整场戏看成一条曲线，再按强度生成带语速和语气标签的配音任务单。

- 在剧本里按 `角色：[强度] 台词` 逐句标 1 到 5，`check` 画出每句一条的强度条，并查未标强度、峰值过早、相邻句突变、连续同一强度、角色全程一个强度
- `plan` 按强度映射表把每个强度对应到 speed 和语气标签，按角色表写出 `jobs.csv` 与只写不运行的 `generate_arc.sh`，`verify` 回读核对
- 脚本只对你标的数字做检查，不判断声音好不好听，不改台词，不联网，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-emotion-arc/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_arc.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_arc.py demo -o arc_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
