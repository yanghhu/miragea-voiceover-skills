# 配音数字口语读法

![配音数字口语读法](assets/cover.png)

配音数字口语读法是把配音文稿里的数字写法改成中文口语读法的技能：给做口播、广告、播报和课程配音的人用，解决日期、金额、百分比、电话被读错的问题，先列出每处改动，再写出配音用文稿和字幕原稿，回读核对后交给配音。

- `scan` 列出每一处数字写法会被改成什么读法，只看不写
- `convert` 写出配音用 spoken.txt、字幕用 original.txt、改动表和未改写清单；字母数字混写不乱改
- `verify` 回读核对可复现、行数一致、已无遗漏的阿拉伯数字；本地只需 Python 3.9+ 标准库，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-number-spoken/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_spoken.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_spoken.py demo -o spoken_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
