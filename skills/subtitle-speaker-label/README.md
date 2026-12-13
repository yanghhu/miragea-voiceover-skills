# 字幕说话人标注

![字幕说话人标注](assets/cover.png)

字幕说话人标注是给访谈、对谈、播客的 SRT 字幕标上“谁在说”的技能：给识别出来的字幕里看不出说话人、两个人话赶话被合在一条的人用，解决不会按人整理发言、换人处没有拆开的问题，按你写的发言时间段加标签，跨换人的一条在换人处拆开，导出分人文字稿和发言统计，不判断说话人，本地完成。

- `label` 按你写的发言时间段给每条字幕加说话人，三种写法（前缀、方括号、破折号）；一条里换人就在换人处拆开并标明是估算
- `check` 先检查轮次文件和对照字幕：读不懂的行、重叠、没被覆盖的段落、要拆几处
- 同时导出 speaker_transcript.txt 分人文字稿、speakers.csv 发言统计，文字与原文逐条核对一致；本地只需 Python 3.9+ 标准库

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-speaker-label/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_speaker.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_speaker.py demo -o speaker_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
