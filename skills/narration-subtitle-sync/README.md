# 旁白字幕对齐

![旁白字幕对齐](assets/cover.png)

旁白字幕对齐是把一份旁白稿变成音频加字幕的技能：给做视频旁白、课程讲解和口播的人用，解决配音和字幕对不上、改稿后要重新手拖时间轴的问题，每一句单独配音并量出真实时长，字幕的起止时间直接来自这个时长，再附字幕检查和整体校准，本地无需显卡。

- `build` 逐句配音：每一句调用一次接口，量出真实时长，拼成 `narration.wav`，同时写出 `subs.srt`、`subs.csv`、`timeline.json`
- 长句按逗号、冒号等标点拆成多条字幕，每条尽量不超过 `--max-chars` 个字，时间按字数在这一句的时长内分配
- `audit` 检查字幕重叠、过短、每秒字数过多、超出音频长度；`shift` 把一份已有字幕整体平移或拉伸

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `narration-subtitle-sync/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/narration_sync.py selftest     # 离线自检，不需要 Key
python3 scripts/narration_sync.py check examples/narration.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
