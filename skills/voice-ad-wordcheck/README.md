# 配音文案违禁词检查

![配音文案违禁词检查](assets/cover.png)

配音文案违禁词检查是配音前给口播稿做一遍用词自查的技能：给做带货口播、直播话术、广告配音和 AI 主播脚本的人用，解决稿子里混进绝对化用语、功效承诺、保证承诺而无人发现的问题，先在原文里标出命中句并写出报告，由你复核后手工改稿，再去配音。

- `check` 扫描文稿，把绝对化用语、功效与医疗词、保证与承诺、第一人称体验、背书与特供原位标出，只标记不改字
- `list` 显示内置词表；`--words` 补充你自己的词和正则；`--strict` 可在有命中时返回非零，方便接进流水线
- `verify` 回读核对原文未被改动、标记数与报告一致；本地只需 Python 3.9+ 标准库，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-ad-wordcheck/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_adwords.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_adwords.py demo -o adwords_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
