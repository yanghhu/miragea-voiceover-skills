# 对白接话间隔核对

![对白接话间隔核对](assets/cover.png)

对白接话间隔核对是多人对白配音的时间线自查技能：给做广播剧、短剧配音、有声书对白和多角色视频配音的人用，解决每句配音都没问题、合起来却接话太赶像抢答、隔太久像冷场、两个人声音重叠或同一个角色连说很多条的问题，让你把对白时间线写成字幕、逐条量出接话间隔，并给每个角色统计说话时长。

- 字幕里每条写 `角色：台词`，`check` 逐条量与上一条的间隔（秒，负数是重叠），列出接得太紧、冷场、抢话、同角色重叠、同一角色连说和没写角色的条目
- 输出 `timeline.txt` 逐条间隔表、`turns.csv`、`issues.csv`、`report.md`，并统计每个角色的说话时长；`verify` 重新计算回读核对
- 脚本只量你给的时间，不听音频，不改字幕，不联网，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-turn-gap/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_turn.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_turn.py demo -o turn_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
