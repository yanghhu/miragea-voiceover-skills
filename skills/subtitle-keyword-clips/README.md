# 字幕关键词切片

![字幕关键词切片](assets/cover.png)

字幕关键词切片是在 SRT 字幕里搜关键词、再把命中的时刻从视频里剪出来的技能：给手里有整期视频和字幕、想把讲到某个词的地方单独剪出来的人用，解决长视频里找一句话要拖进度条、同一话题分散在多处想一次剪出、剪切点靠手记的问题，先出片段清单（前后留白、相邻命中合并）再用 ffmpeg 切片，本地完成。

- `find` 按关键词在字幕里逐条匹配，前后留白，相邻命中合并，输出 clips.csv、clips.md 和 cut.sh（只生成不运行）
- `cut` 读片段清单调用本机 ffmpeg 逐个切出视频，并检查每个文件都生成；默认重新编码，`--copy` 按关键帧快切
- 本地只需 Python 3.9+ 标准库；自带示例字幕和关键词，可离线跑通 find，不需要 Key

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-keyword-clips/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_clip.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_clip.py demo -o clip_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
