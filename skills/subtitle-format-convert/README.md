# 字幕格式转换

![字幕格式转换](assets/cover.png)

字幕格式转换是在 SRT、VTT、ASS、LRC 之间互转字幕的技能：给做视频和播客的创作者用，解决剪辑软件或播放器不认字幕格式、ASS 带样式标记、想要 LRC 滚动歌词的问题，保留每条文字和起止时间，转完自动回读核对条数、文字和时间，本地运行无需显卡。

- `inspect` 先看格式、条数、重叠、结束不晚于开始、样式标记处数，不写文件
- `convert` 在 SRT、WebVTT、ASS/SSA、LRC 间互转，`--to all` 一次输出 VTT、ASS、LRC、TXT；格式按内容识别
- 默认清掉 ASS 样式标记和 VTT 标签，`--keep-tags` 保留；`--offset` 整体平移；ASS 字体、字号、画布可设
- 写完回读核对条数、文字和时间，不一致就报错；`transcribe` 可把音视频识别成 SRT 再转；`--dry-run` 不用 Key

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-format-convert/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_convert.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_convert.py convert examples/ass_demo.txt --to srt -o sub_out
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
