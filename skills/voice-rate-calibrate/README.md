# 口播语速校准

![口播语速校准](assets/cover.png)

口播语速校准是配音之前的文字技能：给做短视频口播、通知公告和课程讲解的人用，解决不知道 30 秒口播该写多少字、稿子念出来会不会超时的问题，让你拿几句自己计过时的话，算出实际语速，再换算目标时长能放多少字、整份台词本要念多久、超了该删多少，台词一字不改。

- 给几句计过时的话，`fit` 算出每秒多少个单位，输出 `rate.json`、`fit.csv`、`report.md`
- `budget` 按目标秒数给出字数范围；`check` 逐行估算整份台词本并给出需要删减的字数
- `verify` 核对估算表与台词本一字不差；脚本不联网，无需显卡，不改你的台词

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-rate-calibrate/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_rate.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_rate.py demo -o rate_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
