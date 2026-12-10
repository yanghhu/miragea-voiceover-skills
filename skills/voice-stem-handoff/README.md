# 配音干声交付

![配音干声交付](assets/cover.png)

配音干声交付是配音交给后期混音前的整理技能：给做短剧、课程和视频配音的创作者与剪辑师用，解决逐句配音文件对不上时间线、后期要干声整轨和标记点的问题，在本地按字幕起点把每句配音放到同一条纯人声整轨，导出 Audacity 标签、时间码标记表和 EDL，并回读核对，不联网、无需显卡。

- `build` 按原片 SRT 的开始时间，把逐句配音放进同一条纯人声整轨，导出 labels.txt、markers.csv、cues.edl 和报告
- `verify` 读回写出的文件，核对标签数量、EDL 起点时间码和整轨每句起点处是否有声音
- 不混音乐音效、不改声音；不联网、无需 Key、无需显卡，可离线试跑

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-stem-handoff/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/stem_handoff.py selftest     # 离线自检，不需要 Key
python3 scripts/stem_handoff.py build --source source.srt --lines lines -o stem_out
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
