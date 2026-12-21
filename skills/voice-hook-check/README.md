# 口播开头钩子检查

![口播开头钩子检查](assets/cover.png)

口播开头钩子检查是配音前的文字技能：给做短视频口播、课程讲解和带货口播的人用，解决稿子开头全是大家好和铺垫、第一句太长观众直接划走的问题，让你给一份台词本，就查出开头套话、按字数估算第一句几秒说完，并标出提问、数字、反常识、场景、结果先说这几类钩子，台词一字不改。

- 给一份台词本（每行一句，可写“角色：台词”），`check` 查开头套话、估算第一句时长、标出钩子类型，输出 `hook.csv`、`report.md`、`ideas.txt`
- `verify` 核对 `hook.csv` 与台词本原文一致；目标秒数 `--seconds`、语速 `--cpm`、检查行数 `--lines` 可调
- 脚本只提示不改写，不听音频，不联网，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-hook-check/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_hook.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_hook.py demo -o hook_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
