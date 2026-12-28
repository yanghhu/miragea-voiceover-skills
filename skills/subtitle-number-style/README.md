# 字幕数字写法统一

![字幕数字写法统一](assets/cover.png)

字幕数字写法统一是校对字幕数字的文字技能：给做口播、课程、财经资讯和视频翻译、想让一份字幕里数字写法前后一致的人用，解决百分之三十五和35%混用、全角数字混在半角里、六十五万和65万并存的麻烦，输出 fixed.srt、changes.csv 改动明细和 flags.csv 标记表，每条起止时间原样保留，原字幕文件一字不改。

- 给一份 SRT 或 WebVTT 字幕，`scan` 统计阿拉伯数字、汉字数字加单位、百分之加汉字、全角数字各出现几次，`fix` 写出统一成阿拉伯数字的 `fixed.srt`
- `changes.csv` 记录每一条的改前改后，`flags.csv` 只标记“十几个、三五个、两、一”这类口语数量，不替你修改
- 没有字幕时 `transcribe` 用官方客户端把音视频识别成 `recognized.srt`；`verify` 核对 `fixed.srt` 与时间轴，脚本不改原字幕、不联网、无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-number-style/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_numstyle.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_numstyle.py demo -o num_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
