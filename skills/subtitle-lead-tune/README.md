# 字幕提前量调整

![字幕提前量调整](assets/cover.png)

字幕提前量调整是给 SRT 或 WebVTT 字幕统一设置“早出现、晚消失”的文字技能：给做口播、教程、视频翻译和配音视频、想让观众读字幕更舒服的创作者用，解决字幕和声音同一时刻出现导致眼睛慢半拍、整体平移又让前后两句叠在一起的麻烦，让每句字幕比声音早出现一点点、读完再多停一会儿，同时保证相邻两句至少相隔你设定的秒数，并指出显示太短或每秒字数太多的句子，字幕文字一字不改。

- 给字幕（SRT 或 WebVTT），`tune` 把每句开始提前 `--lead` 秒、结束延后 `--hold` 秒，并保持前后两句至少相隔 `--min-gap` 秒，生成 `tuned.srt`
- `check` 只检查不改：时间重叠、显示太短、每秒字数太多；`tune` 还会在 `ideas.txt` 里写出提前量没能用满和调整后仍偏快的句子，`changes.csv` 逐条列新旧时间
- 没有字幕时 `transcribe` 用官方客户端把音视频识别成 `recognized.srt`；`verify` 核对文字不变、时间在范围内，脚本不改字幕文字，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-lead-tune/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_lead.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_lead.py demo -o lead_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
