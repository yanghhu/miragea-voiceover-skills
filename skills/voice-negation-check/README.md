# 口播否定词检查

![口播否定词检查](assets/cover.png)

口播否定词检查是配音之前的文字技能：给做短视频口播、通知公告和课程讲解的人用，解决稿子读起来没问题、配成声音后听众却把不少于听成不多于或把双重否定听反的问题，让你给一份台词本，就按双重否定、一行多个否定词和界限词加数字列出需要留意的行，并给出可参考的改写思路，台词一字不改。

- 给一份台词本，`check` 列出容易听反的行，输出 `neg_list.csv`、`report.md`、`ideas.txt`
- `verify` 核对清单里每一行与台词本一字不差、命中规则的行都在清单里
- 脚本只读文字，不联网，无需显卡，不改你的台词

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-negation-check/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_neg.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_neg.py demo -o neg_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
