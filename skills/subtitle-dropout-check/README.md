# 字幕漏识别检查

![字幕漏识别检查](assets/cover.png)

字幕漏识别检查是给做会议纪要、访谈、课程和长视频字幕的人用的文字技能：解决语音转文字显示完成、中间却少了一段的问题，读入一份 SRT 或 WebVTT 字幕，找出超过你设定秒数没有任何字幕的空档（包括第一条出现得太晚、最后一条结束得太早），按时间块统计字幕覆盖率，并生成回听片段清单，原字幕不改，空档只是线索，是否真的漏识别要回听确认。

- `scan` 找出超过设定秒数的空档（中间、开头、结尾），写出 `gaps.csv`（每段的起止时间、前后两条字幕原文）、`blocks.csv`（按时间块的覆盖率和字数）、`report.md`
- `recheck` 给每个空档前后各留余量，写出 `recheck.csv` 和可复制的 `recheck.txt`（ffmpeg 切片命令文本，脚本本身不调用 ffmpeg），方便回听或只重新识别这几段
- 阈值可调（`--max-gap`、`--total`、`--block`、`--pad`）；只读原字幕，`verify` 核对输出与重新计算一致；不联网、无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-dropout-check/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_dropout.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_dropout.py demo -o dr_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
