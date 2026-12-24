# 配音画面提示点对照表

![配音画面提示点对照表](assets/cover.png)

配音画面提示点对照表是处理视频字幕的文字技能：给先配音、后排画面的讲解、教程、广告和口播视频创作者用，解决每个画面该放在旁白的第几秒、第几帧要靠人听着记、画面总是比声音早或晚的问题，让你用带时间的字幕和一张画面提示表，按关键词找到每个画面对应的那句话，算出秒、帧号和时间码，生成可按行放进剪辑软件的对照表，并检查没找到的画面和挤在一起的画面，字幕文字一字不改。

- 给字幕（SRT 或 WebVTT）和画面提示表，`build` 按关键词找到每个画面的那句话，生成带时间码、秒、帧号的 `cue_sheet.txt` 和 `cues.csv`
- 检查哪个画面的关键词没找到、哪两个画面相隔不到 0.5 秒，输出 `report.md` 和 `ideas.txt`；`--fps` 设帧率，`--lead` 让画面整体提前一点
- 没有字幕时 `transcribe` 用官方客户端把配音识别成 `recognized.srt`；`verify` 核对对照表与字幕一致，脚本不改字幕文字，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-cue-sheet/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_cues.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_cues.py demo -o cue_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
