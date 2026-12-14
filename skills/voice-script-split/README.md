# 配音文案分句

![配音文案分句](assets/cover.png)

配音文案分句是把长文案拆成带编号逐行文本文件的技能：给要把文章、讲稿或小说分句配音的人用，解决整篇一次生成太长、一句读错只能整篇重来、手工切句容易漏字的问题，按句末标点和你定的字数上限拆分，段落不合并，写出行表和生成命令清单，并回读核对一字不改，本地完成。

- `plan` 先报告会拆成多少行、最长一行和硬切数；`split` 写出 lines/line001.txt 等编号文件、lines.csv 和 generate_lines.sh
- 按句末标点拆，引号括号跟句，小数点不切；超长句优先在逗号处再切，实在没有才硬切并标出
- 写出后回读核对：所有行拼起来与原文一致；本地只需 Python 3.9+ 标准库，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-script-split/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/script_split.py selftest     # 离线自检，不需要 Key
python3 scripts/script_split.py demo -o split_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
