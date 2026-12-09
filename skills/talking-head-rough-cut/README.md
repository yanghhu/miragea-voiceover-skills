# 口播粗剪

![口播粗剪](assets/cover.png)

口播粗剪是把口播视频的剪辑清单先做出来的技能：给录口播、网课和访谈的创作者用，解决一遍录好几次不知道删哪句、嗯啊呃占时间、停顿太长要手动找的问题，按识别出的字幕找出整句语气词、重录句和长停顿，导出剪辑清单、保留片段表和剪后字幕，只给清单不剪视频，无需显卡。

- `check` 预览会删哪几条字幕：整句语气词、重录句（保留后一遍）、长停顿，不写文件
- `cutlist` 写出 `cutlist.csv` 删除清单、`keep.csv` 保留片段（含剪后起点）、`subtitles_cut.srt` 剪后字幕、`cut_report.md` 报告
- 条内夹着的语气词只列出来，不自动删；语气词表、长停顿阈值、相似度都能自己改
- `transcribe` 可把音视频识别成 SRT 再分析；`--dry-run` 不用 Key、不联网也能跑通

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `talking-head-rough-cut/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/rough_cut.py selftest     # 离线自检，不需要 Key
python3 scripts/rough_cut.py check examples/rough_demo.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
