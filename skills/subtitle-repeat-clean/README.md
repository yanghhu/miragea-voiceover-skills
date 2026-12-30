# 字幕重复条目清理

![字幕重复条目清理](assets/cover.png)

字幕重复条目清理是给做口播、课程、会议和采访视频字幕的人用的文字技能：解决语音识别把同一句话连续刷出好几条、一条里同一个短语重复十几遍的麻烦，把相邻的相同字幕合并成一条，把疑似识别循环单独标记出来，每个起止时间都取自原字幕，原文件一字不改。

- `scan` 列出相邻且文字相同、间隔不超过 1 秒的重复条，写进 `changes.csv` 和 `report.md`
- `clean` 合并重复条并写出 `clean.srt`：起点取第一条，终点取最后一条；连续三条以上标成疑似识别循环请你听原声
- 条内同一短语连续重复、相隔较远的相同句子只写进 `flags.csv`，不替你删除；不联网、无需显卡，字幕由语音识别生成时可先用官方客户端识别再清理

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-repeat-clean/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_repeat.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_repeat.py demo -o rp_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
