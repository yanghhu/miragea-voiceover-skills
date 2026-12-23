# 口播关键词重点标注

![口播关键词重点标注](assets/cover.png)

口播关键词重点标注是配音之前的文字技能：给做短视频口播、通知公告和课程讲解的人用，解决想让观众记住的词有没有说到、说得够不够早、是不是只说了一次的问题，让你拿台词本和关键词表，逐个看出现几次、第一次在哪、哪些行是重点行，并用标记标出来，台词一字不改。

- 给台词本和关键词表，`check` 统计每个关键词是否出现、出现几次、首次出现在稿内多少百分比处
- 输出 `emphasis.csv`、用【】标出重点的 `marked.txt`、`report.md` 和 `ideas.txt`
- `verify` 核对去掉标记后与台词本一字不差；脚本不联网，无需显卡，不改你的台词

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-keyword-emphasis/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_kw.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_kw.py demo -o kw_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
