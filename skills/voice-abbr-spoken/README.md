# 配音英文缩写读法

![配音英文缩写读法](assets/cover.png)

配音英文缩写读法是配音前的文本规范化技能：给要把含 GPU、API、CEO 等英文缩写的中文稿子交给 TTS 的人用，解决缩写被念成单词或念错的问题，把全大写缩写改成中文字母读音，支持自己的读法表，混写词只登记不乱改，并输出读法表和改动清单。

- `convert` 把 2 到 6 位全大写缩写改成中文字母读音（GPU 改成吉皮优），输出 spoken.txt、changes.csv、terms.csv 读法表和 report.md
- `--glossary` 读你自己的两列 CSV（词,读法），词表优先于内置字母读音，区分大小写
- iPhone15、4K、WiFi、单字母、罗马数字、NASA 这类只登记到 skipped.csv，`verify` 重新计算核对；不调用接口，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-abbr-spoken/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_abbr.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_abbr.py demo -o abbr_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
