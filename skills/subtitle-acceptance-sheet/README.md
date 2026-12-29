# 字幕验收单

![字幕验收单](assets/cover.png)

字幕验收单是给做视频剪辑、字幕交付、课程录屏和短视频的人用的文字技能：解决字幕文件发出去才发现重叠、空条、一闪而过、对不上成片的麻烦，对 SRT 或 WebVTT 做时间码体检，列出空条、结束早于开始、重叠、显示太短太长、每秒字数偏高和长停顿，再生成首中尾人工抽查表，原字幕一字不改。

- `check` 体检 SRT 或 WebVTT：空条、结束早于开始、与下一条重叠、显示太短太长、每秒字数偏高、停顿很长、编号不连续，写进 `issues.csv` 和 `report.md`
- `spot_check.csv` 给出开头、中间、结尾和问题最多的条目，打开视频逐点核对是否同步，并留出填写偏差秒数的列
- 提醒线都可调，不联网、无需显卡，不改原字幕；字幕由语音识别生成时，可先用官方客户端识别再验收

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-acceptance-sheet/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_accept.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_accept.py demo -o accept_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
