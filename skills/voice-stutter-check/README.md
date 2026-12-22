# 口播连读卡顿检查

![口播连读卡顿检查](assets/cover.png)

口播连读卡顿检查是配音前的文字技能：给做短视频口播、课程讲解和带货口播的人用，解决稿子没写错、AI配音一念却在某个词上卡一下的问题，让你给一份台词本，就找出在库库存这类相邻叠字、看看看这类连读、研究研究研究这类重复和没有标点的长串，给出行号和上下文，台词一字不改。

- 给一份台词本（每行一句，可写“角色：台词”），`check` 找出相邻叠字、三连同字、词语重复和无标点长串，输出 `stutter.csv`、`report.md`、`ideas.txt`
- `--allow` 加入自己允许的叠字词；`--max-run` 调整无标点长串的字数；`verify` 核对 `stutter.csv` 与台词本原文一致
- 脚本只提示不改写，不听音频，不联网，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-stutter-check/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_stutter.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_stutter.py demo -o stutter_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
