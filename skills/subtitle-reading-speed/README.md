# 字幕阅读速度检查

![字幕阅读速度检查](assets/cover.png)

字幕阅读速度检查是给做教程、课程、口播和短视频的人用的文字技能：解决字幕一闪而过、观众来不及读的问题，读入一份 SRT 或 WebVTT 字幕，逐条算出每秒字数、单行最长字数和显示时长，标出超过你设定阈值的字幕，还能只延长结束时间来缓解，原字幕不改，阈值是工作参考值，最终以人工判断为准。

- `scan` 逐条计算每秒字数、单行最长字数、显示时长，写出 `cues.csv`（全部条目）、`flags.csv`（超限条目和原因）、`report.md`
- `extend` 只把过快字幕的结束时间往后延（不越过下一条前 0.08 秒），文字一字不改，延不够的写入 `remaining.csv` 等你精简
- 阈值可调（`--max-cps`、`--max-cpl`、`--min-dur`、`--max-dur`）；只读原字幕，`verify` 核对输出与重新计算一致；不联网、无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-reading-speed/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_speed.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_speed.py demo -o sp_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
