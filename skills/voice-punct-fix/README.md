# 配音标点规范

![配音标点规范](assets/cover.png)

配音标点规范是配音前的文本规范化技能：给要把网页、聊天记录或笔记里复制的中文稿子交给 TTS 的人用，解决半角标点、三个点、双横线混用导致停顿不稳的问题，把标点统一成全角规范写法，句末缺标点和波浪号范围只登记不乱改，并输出改动清单和核对结果。

- `convert` 把汉字旁的半角标点改全角，统一省略号、破折号和引号，去掉汉字之间多余空格，输出 fixed.txt、changes.csv 和 report.md
- 句末没有结束标点、数字范围里的 ~、连续句号只登记到 review.csv，由你决定怎么改
- `verify` 重新计算并确认再跑一遍不再改动；只改文字，不调用接口，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-punct-fix/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_punct.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_punct.py demo -o punct_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
