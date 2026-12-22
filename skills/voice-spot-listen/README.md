# 配音抽听清单

![配音抽听清单](assets/cover.png)

配音抽听清单是配音之后听成品前的文字技能：给做短视频口播、课程讲解和多语种配音的人用，解决成品很长不想全篇听、又怕漏掉读错的数字和人名的问题，让你给一份台词本，就按首尾句、数字价格、品牌人名、英文字母、易读错的词和长句挑出最该先听的几行，生成一张可以边听边填的清单，台词一字不改。

- 给一份台词本（可再给一份人名品牌表），`pick` 挑出优先抽听的行，输出 `spot_list.csv`、`report.md`、`redo_lines.txt`
- `verify` 核对清单里每一行与台词本一字不差、含数字的行都在清单里；`redo` 把标成重配的行整理成重配台词
- 脚本只读文字，不听音频，不联网，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-spot-listen/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_spot.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_spot.py demo -o spot_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
