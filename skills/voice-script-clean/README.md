# 配音稿清理

![配音稿清理](assets/cover.png)

配音稿清理是配音前的文稿处理技能：给要把网页、笔记、公众号或 Markdown 文档里的文字交给 AI 配音的人用，解决表情符号、网址、话题标签、@提及和 Markdown 标记被读出来或被卡住的问题，把它们清掉，重复标点收成一个，括号里的内容只登记不乱删，改完可以重新核对。

- `convert` 清掉表情符号、网址、链接和图片标记、#话题标签#、@提及、标题和列表符号、**加粗**、代码反引号、不可见字符，重复的感叹号和省略号收成一个
- 输出 clean.txt、original.txt、changes.csv、review.csv、report.md；括号里的内容只登记在 review.csv，不乱删；`verify` 重新计算核对
- 只改文字，不改写不翻译，不调用接口；本地只需 Python 3.9+ 标准库，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-script-clean/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_clean.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_clean.py demo -o clean_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
