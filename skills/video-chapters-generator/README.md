# 视频章节生成

![视频章节生成](assets/cover.png)

视频章节生成是把长视频或播客整理成时间戳章节目录的技能：给 B站、YouTube 视频作者、播客主和课程制作者用，解决长视频没有章节、手写时间戳出错被平台忽略的问题，先把音视频识别成带时间轴文字稿，按停顿找出章节候选，写好标题后检查章节规则并导出，无需显卡。

- `transcribe` 把本地视频或音频识别成带时间轴的 SRT 文字稿
- `candidates` 按说话停顿找出章节候选点，列出每个点后面的第一句话，附标题待写的模板
- `check` 检查 00:00 开头、至少 3 章、时间递增、每章不少于 10 秒，并提醒不在句首的时间点
- `export` 导出 `youtube.txt`、播客章节 `chapters.json`、`chapters.vtt`，`--snap` 对齐句首；`--dry-run` 不用 Key、不联网也能跑通

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `video-chapters-generator/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/video_chapters.py selftest     # 离线自检，不需要 Key
python3 scripts/video_chapters.py transcribe --dry-run -o test && python3 scripts/video_chapters.py check examples/chapters.txt --srt test/transcript.srt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
