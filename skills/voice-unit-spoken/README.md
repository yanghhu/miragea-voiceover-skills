# 配音单位符号读法

![配音单位符号读法](assets/cover.png)

配音单位符号读法是配音前的文稿处理技能：给要把含单位、符号和简单公式的稿子交给 AI 配音的人用，解决 km/h 被念成字母、平方米的上标被忽略、零下温度被念成减号、公式读不通顺的问题，把它们改成人会说的中文读法，不认识的单位只登记不乱改，改完可以重新核对。

- `convert` 把数字后的单位（千米每小时、平方米、摄氏度、吉字节、兆比特每秒等）、符号（± × ÷ ≥ ≤ ² ³ √ π）和简单公式（x²+y²=z²）改成中文口语读法
- 输出 spoken.txt、original.txt、changes.csv、skipped.csv、report.md；不认识或有歧义的单位（5G、3A）只登记在 skipped.csv，不乱改；`verify` 重新计算核对
- 只改文字，不调用接口；本地只需 Python 3.9+ 标准库，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-unit-spoken/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_units.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_units.py demo -o units_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
