# 角色声音档案核对

![角色声音档案核对](assets/cover.png)

角色声音档案核对是多集配音前后用的核对技能：给做短剧漫剧、广播剧、有声书和多集课程的人用，解决同一个角色在不同集数里被配成不同声音、不同语速的问题，让你先登记每个角色固定使用的声音、模式和语速，再核对剧本、写出逐条生成任务单，并对照档案检查已经配好的台词，由你决定怎么改。

- `check` 读入角色表和多集剧本，找出未登记角色、两个角色共用同一个声音、语速越界和没有台词的角色，统计每集每个角色的条数和字数
- `plan` 按档案写出每条台词的文本文件、jobs.csv 和只写不运行的生成命令清单，回读核对与剧本、档案一致；`verify` 可随时重新核对
- `audit` 读入已经配好的台词记录，列出与档案不一致的声音、模式、语速；本地只需 Python 3.9+ 标准库，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-cast-consistency/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_cast.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_cast.py demo -o cast_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
