# 重点字幕挑选

![重点字幕挑选](assets/cover.png)

重点字幕挑选是给做探店、教程、带货和口播短视频的人用的文字技能：解决整段字幕太满遮住画面、只留重点又怕漏掉数字和提醒的取舍，先给完整字幕的每一条按数字金额日期、否定和警告、英文名称、操作步骤打分，再每分钟最多挑出设定条数，生成只留重点的 SRT 和挑选清单，时间轴不变、原字幕不改，规则会漏会多选，最终以人工确认为准。

- `scan` 给每条字幕打分：含数字、金额、日期、否定和警告词各加 2 分，含英文名称、操作步骤词各加 1 分，`scores.csv` 写出原因
- `pick` 每分钟最多挑 N 条（默认 6），写出 `key.srt`、`picks.csv` 和 `skipped.csv`，挑中的条目时间轴保持原样，没挑中的写明原因
- 只读原字幕、不改原字幕；规则会漏会多选，听障观众需要完整字幕；不联网、无需显卡，字幕由语音识别生成时可先用官方客户端识别再挑选

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-key-lines/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_keylines.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_keylines.py demo -o kl_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
