# 配音批量产物检查

![配音批量产物检查](assets/cover.png)

配音批量产物检查是逐句配音拼轨之前用的核对技能：给批量生成几十上百句配音的人用，解决生成完不知道哪一句缺了、哪个文件是空的、哪句只有半截声音、哪个文件格式和别的不一样的问题，对照句子表逐个检查 WAV 文件，列出问题并写出待重配的序号清单，由你决定重配哪些。

- `check` 读入每行一句的句子表和 WAV 文件夹，按序号对应文件名，列出缺文件、空文件或读不开、全静音、每个字用时偏短（疑似被截断）或偏长、采样率声道位深与多数不一致，以及多余文件
- 输出 batch.csv、report.md 和待重配序号清单 redo.txt，`verify` 可随时重新检查并与报告比对
- 只检查文件，不改音频，不调用接口；本地只需 Python 3.9+ 标准库，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-batch-audit/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_batch.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_batch.py demo -o batch_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
