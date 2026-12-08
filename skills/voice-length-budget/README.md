# 口播字数计算

![口播字数计算](assets/cover.png)

口播字数计算是按视频时长倒推口播稿字数的技能：给要在固定画面时长里写口播的短视频作者、剪辑师用，解决口播写多了被截断、写少了画面发空的问题，先实测你自己音色的语速，再逐镜检查超时偏空、提示删几个字，配音后对照限时出报告，无需显卡。

- `budget` 输入视频秒数，直接给出能容纳的字数区间
- `calibrate` 用账号里的角色配一段固定样句，实测这把声音每秒说几个字，存成校准文件
- `check` 逐镜估算时长，标出超时和偏空，提示约需删几个字、先删哪一句
- `build` 逐镜配音，`budget_report.csv` 对照实测秒数与限时，给出语速应调到几倍；`--dry-run` 不用 Key、不联网也能跑通

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-length-budget/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_budget.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_budget.py budget --seconds 45 && python3 scripts/voice_budget.py check examples/script.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
