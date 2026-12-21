# 口播稿口语化检查

![口播稿口语化检查](assets/cover.png)

口播稿口语化检查是配音前的文字技能：给做短视频口播、课程讲解和有声内容的人用，解决稿子读着顺、配音出来却像在念文章的问题，让你给一份台词本，就查出过长的句子、因此然而此外这类书面连接词、的字串、分号和括号旁白，并逐条给出口语说法，台词一字不改。

- 给一份台词本（每行一句，可写“角色：台词”），`check` 查出过长句、书面连接词、“的”字串、分号、括号旁白，输出 `review.csv`、`report.md`、`suggestions.txt`
- `verify` 核对每条提示都对得上台词本原文，数量与重新检查一致；单句字数上限 `--max-chars` 可调
- 脚本只提示不改写，不听音频，不联网，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-colloquial-check/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_colloq.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_colloq.py demo -o colloq_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
