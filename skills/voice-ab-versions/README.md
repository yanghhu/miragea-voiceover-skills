# 口播多版本A/B对照

![口播多版本A/B对照](assets/cover.png)

口播多版本A/B对照是配音前的文字技能：给做短视频带货、广告投放和课程口播的人用，解决一版配音不知道好不好、换版本又怕文案悄悄变了的问题，让你给一份台词本和一张版本表，就用同一个角色排出急促、亲切、稳重这类只改语速和语气标签的版本，生成盲听评分表和生成命令，每个版本的台词一字不改。

- 给一份台词本和一张版本表（版本名、speed、model、tags），`plan` 排出每个版本的任务，输出 `jobs.csv`、`blind_key.csv`、`score_sheet.csv`、`generate_ab.sh`、`report.md`
- `verify` 核对每个版本的台词与台词本一字不差；`rank` 把填好的评分表按版本汇总并揭晓
- 脚本只排计划，生成命令只写不运行，不联网，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-ab-versions/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_abver.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_abver.py demo -o ab_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
