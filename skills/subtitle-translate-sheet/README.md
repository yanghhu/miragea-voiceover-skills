# 字幕翻译对照表

![字幕翻译对照表](assets/cover.png)

字幕翻译对照表是把 SRT 字幕导出成翻译表、译文填好后再回填成新字幕的技能：给要做外语字幕或出海字幕的人用，解决直接翻译整份 SRT 时序号和时间轴被改乱、译句太长来不及读的问题，按序号回填并沿用原时间轴，提醒译文为空、过长和数字漏掉，不翻译不评判译文，本地完成。

- `export` 把 SRT 导出为 sheet.csv 和 sheet.md：每条带序号、起止时间、秒数、原文、空的译文列和按读速算出的字数上限
- `import` 按序号读回译文，沿用原时间轴写出 translated.srt；提醒译文为空、超过字数上限、数字漏掉，并回读核对条数和时间
- `transcribe` 可从录音得到 SRT；本地只需 Python 3.9+ 标准库，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-translate-sheet/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_translate_sheet.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_translate_sheet.py demo -o sheet_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
