# 对白角色台词量统计

![对白角色台词量统计](assets/cover.png)

对白角色台词量统计是多人对白台词的文字处理技能：给做 AI 播客、广播剧、短剧配音和多角色视频配音的人用，解决台词本写完后不知道每个角色说了多少、某个角色戏份过重、有角色只有一句台词、角色名和账号里的角色对不上的问题，让你在逐句生成之前按角色数清行数、字数、占比和估算时长。

- 台词本每行写 `角色：台词`，`check` 按角色统计行数、字数、最长一行、占比和估算时长，输出 `report.md`、`roles.csv`、`lines.csv`、`flags.csv`
- 提醒某个角色占比过高、只有一句台词、单行过长、角色名不在账号角色表；`verify` 重新数一遍核对
- 脚本只做文字处理，不听音频，不联网，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-cast-load/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_castload.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_castload.py demo -o cast_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
