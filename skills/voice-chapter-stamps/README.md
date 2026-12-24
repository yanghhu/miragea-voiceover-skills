# 视频章节时间戳生成

![视频章节时间戳生成](assets/cover.png)

视频章节时间戳生成是处理视频字幕的文字技能：给做教程、课程、访谈和长视频的人用，解决章节时间要手动拖进度条去记、写好了平台却不显示章节的问题，让你用带时间的字幕和一张章节表，按每章的开头关键词找到起点，生成可以整段粘贴到视频说明里的章节列表，并检查 00:00 开头、至少三个章节、每章至少 10 秒，字幕文字一字不改。

- 给字幕（SRT 或 WebVTT）和章节表，`build` 按每章关键词找到起点，生成可粘贴的 `chapters_youtube.txt` 和带命中字幕的 `chapters.csv`
- 检查第一个时间戳是不是 00:00、是否至少三个章节、时间是否递增、每章是否至少 10 秒、哪一章的关键词没找到，输出 `report.md` 和 `ideas.txt`
- 没有字幕时 `transcribe` 用官方客户端把音视频识别成 `recognized.srt`；`verify` 核对列表时间与字幕一致，脚本不改字幕文字，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-chapter-stamps/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_chapters.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_chapters.py demo -o chap_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
