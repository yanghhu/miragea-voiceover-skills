# 字幕烧录

![字幕烧录](assets/cover.png)

字幕烧录是把字幕直接写进视频画面的准备技能：给手里有 SRT 字幕、要出硬字幕视频的人用，解决字幕超出画面、竖屏字号边距不好定、不知道 ffmpeg 怎么写、烧完才发现有行太长的问题，把 SRT 按视频尺寸转成设好样式的 ASS，检查并换行，再生成 ffmpeg 烧录命令。

- `check` 按视频尺寸列出超宽行、显示太短和读速偏快的字幕；`build` 写出 subtitles.ass、burn.sh 和烧录报告，可用 `--wrap` 自动换行
- 不拆英文单词和数字；写出后回读核对条数和文字；不自动运行 ffmpeg、不翻译、不重新对时间
- 本地只用 Python 3.9+ 标准库；示例字幕可离线试跑，不需要 Key

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-burn-in/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_burn.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_burn.py check 字幕.srt --size 1080x1920
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
