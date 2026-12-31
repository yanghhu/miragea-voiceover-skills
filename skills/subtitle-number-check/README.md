# 字幕数字单位对稿

![字幕数字单位对稿](assets/cover.png)

字幕数字单位对稿是给做带货、课程、产品演示和活动通知视频的人用的文字技能：解决自动字幕把数字、单位、金额和日期听错、发布后才被观众发现的风险，先把字幕里的数字和单位逐条读出来，再和参考稿逐句对照，中文数字与阿拉伯数字自动换算成同一个值，只列清单不改字幕，规则匹配会漏会多标，最终以听原声为准。

- `scan` 读出每条字幕里的数字和单位，“零点五千克”“0.5 公斤”“百分之三”“3%”“3万”这类写法换算成同一个值，`numbers.csv` 写出条号和原写法
- `compare` 拿参考稿逐句对照，列出数字或单位对不上的条目，以及参考稿含数字却找不到字幕的句子，写 `compare.csv` 和 `flags.csv`
- 只列清单、不改字幕；规则匹配会漏会多标，最终以听原声和原始资料为准；不联网、无需显卡，字幕由语音识别生成时可先用官方客户端识别再检查

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-number-check/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_numcheck.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_numcheck.py demo -o nc_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
