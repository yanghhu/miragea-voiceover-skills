# 字幕翻译错位检查

![字幕翻译错位检查](assets/cover.png)

字幕翻译错位检查是把原文字幕和译文字幕逐条对比的文字技能：给做视频翻译、双语字幕、课程出海和字幕校对、想在发布前找出译文错位的人用，解决条数对得上却读起来错位、一句话被拆成两条字幕各译各的、数字漏译、译文为空、译文太长来不及读的麻烦，输出 issues.csv 问题清单和 pairs.csv 对照表，两个字幕文件一字不改。

- 给原文字幕和译文字幕（SRT 或 WebVTT），`check` 逐条检查条数、起止时间、译文是否为空、原句是否跨两条、数字是否漏译、译文是否太长，写出 `issues.csv`
- `pairs.csv` 把同一条的原文和译文并排列出，方便对着改；`report.md` 汇总各类问题的数量
- 没有原文字幕时 `transcribe` 用官方客户端把音视频识别成 `recognized.srt`；`verify` 核对结果与文件一致，脚本不改字幕、不联网、无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-translation-check/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_align.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_align.py demo -o align_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
