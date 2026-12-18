# 多语言配音版本核对

![多语言配音版本核对](assets/cover.png)

多语言配音版本核对是视频本地化交付前的自查技能：给做视频出海、课程多语种版本和短剧译制的人用，解决同一条视频配了好几个语种、却不知道每个语种缺了哪几句、哪几句比原片时间槽长、哪个版本采样率不一致的问题，把所有语种对照同一份字幕，逐句测量后汇成一张表。

- `check` 以源字幕为准，每种语言一个文件夹，逐句测量有声长度与字幕时间槽的比值，标出 OK、超长、偏短、缺、空
- 写出 `matrix.csv`（一行一句、一列一个语种）、`lang_summary.csv`、`redo_by_lang.txt` 和 `report.md`，并提示采样率不一致
- `verify` 重新测量核对报告；脚本只测量，不翻译、不改音频、不联网，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-lang-matrix/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_langs.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_langs.py demo -o langs_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
