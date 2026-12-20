# 小说对白分角色标注

![小说对白分角色标注](assets/cover.png)

小说对白分角色标注是小说多角色配音前的文字整理技能：给做小说多角色配音、有声书和广播剧的人用，解决整本小说要分角色配音却只能一句一句手动标“谁在说话”的问题，让你给一份角色表，就把小说按引号拆成旁白和对白，依据旁白里的“某某说”标出每句说话人，把拿不准的句子单独列出来等你确认。

- 给一份角色表（可写别名），`scan` 把小说拆成旁白和对白，标出每句对白的说话人，输出 `roles.txt`（角色：台词）、`lines.csv`、`cast_count.csv`、`review.csv`、`report.md`
- 两人轮流说话又没有标记的句子标为“推断”，认不出的标为“未识别”，全部列进 `review.csv`；`verify` 证明各行拼回去与原文一致
- 脚本只做文字处理，不听音频，不联网，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-novel-roles/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_roles.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_roles.py demo -o roles_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
