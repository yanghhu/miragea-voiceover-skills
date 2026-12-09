# 双语字幕合并

![双语字幕合并](assets/cover.png)

双语字幕合并是把原文字幕和译文字幕合成一份双语字幕的技能：给做视频出海、课程和短剧译制的创作者用，解决两份字幕条数对不上、译文漏句的问题，按序号或时间重叠配对，写出原文在上、译文在下的 SRT，并检查漏配和时间相差，本地运行无需显卡。

- `transcribe` 把音视频识别成带时间的 original.srt 原文字幕；`--dry-run` 不用 Key，同时写一份示例译文
- `check` 按序号或按时间重叠配对原文和译文，报告原文没有译文、译文没有原文、开始时间相差较大和偏宽的行，不写字幕
- `merge` 写出 bilingual.srt（原文在上、译文在下，可用 --first translated 倒过来）、bilingual.csv 和 bilingual_report.md
- 译文由你或 Agent 提供，只读 SRT 和 WebVTT，不翻译、不改文字、不重排时间

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-bilingual-merge/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_bilingual.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_bilingual.py merge 原文.srt 译文.srt -o bi_out
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
