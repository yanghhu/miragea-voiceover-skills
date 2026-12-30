# 字幕简繁统一

![字幕简繁统一](assets/cover.png)

字幕简繁统一是给做口播、课程、会议和采访视频字幕的人用的文字技能：解决语音识别输出的中文字幕里简体和繁体混在一起的麻烦，把含繁体字的条目找出来，按内置的一对一对照表转成简体，一字多读的字和日文韩文条目只标记，时间轴一律不变，原文件一字不改。

- `scan` 列出含繁体字的条目和含简体专用字的条目，判断这份字幕是否简繁混用，写进 `changes.csv` 和 `report.md`
- `fix` 把对照表内一对一的繁体字转成简体并写出 `fixed.srt`，条数和所有起止时间保持不变；表外的繁体字保持原样
- “乾”“著”这类一字多读的字、含日文假名或韩文的条目只写进 `flags.csv`，不替你转换；不联网、无需显卡，字幕由语音识别生成时可先用官方客户端识别再统一

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-hans-unify/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_hans.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_hans.py demo -o hs_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
