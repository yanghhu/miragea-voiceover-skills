# Agent语音播报

![Agent语音播报](assets/cover.png)

Agent语音播报是让 AI 编程 Agent 用你自己的声音报进度的技能：给让 Agent 跑长任务、又不想一直盯着屏幕的人用，解决任务完成、需要确认、出错时没人发现的问题，先把提醒短语配成语音包，再由 Agent 钩子按事件自动播放，本地无需显卡。

- `pack` 把一份短语文件配成语音包：每条短语一个 WAV 加 `manifest.json`，用账号里你自己的角色
- `hook` 读取 Agent 钩子传来的 JSON，按事件名播放对应短语，带冷却时间；播放不联网、不需要 Key
- `check` 检查短语长度和读法，`say` 临时合成一句，`hooks-example` 打印钩子配置参考

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `agent-voice-notify/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/agent_notify.py selftest     # 离线自检，不需要 Key
python3 scripts/agent_notify.py check examples/phrases.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
