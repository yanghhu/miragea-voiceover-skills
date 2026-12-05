# 会议录音转纪要

![会议录音转纪要](assets/cover.png)

会议录音转纪要是把会议、访谈或培训录音整理成纪要的 Agent 技能：给要出纪要、盯待办的人用，解决录音听写慢、决议和待办容易漏掉的问题，先转成带时间轴的文字稿并标出候选句，定稿后检查负责人和截止日，还能语音回放，本地无需显卡。

- `transcribe` 录音转文字：输出带时间轴的 `transcript.srt` 和 `transcript.txt`
- `draft` 按停顿分段，标出可能的决议、待办、日期、数字、待确认问题，生成 `minutes_draft.md`
- `check` 检查定稿纪要里每项待办有没有负责人和有效截止日；`readback` 把决议和待办语音回放成 `recap.wav`

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `meeting-recording-minutes/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/meeting_minutes.py selftest     # 离线自检，不需要 Key
python3 scripts/meeting_minutes.py check examples/minutes.md
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
