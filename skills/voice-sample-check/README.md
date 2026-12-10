# 克隆录音体检

![克隆录音体检](assets/cover.png)

克隆录音体检是创建声音角色之前先检查录音的技能：给准备用自己声音配音的创作者和运营用，解决录音底噪大、爆音、太短太长、音量太小的问题，在本地读取 WAV 并给出可用、注意或建议重录的结论，还能截取最干净的片段，不联网、无需显卡。

- `check` 报告时长、大小、采样率、峰值、语音电平、削波、底噪、信噪差、首尾静音、最长停顿、语音占比，并给出可用、注意、建议重录
- `pick` 从长录音里截取最干净连续的一段；`prepare` 裁首尾静音、转单声道、把语音电平调到目标附近
- 只看声音本身，不判断是不是本人或是否授权；不联网、无需 Key、无需显卡，可离线试跑

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-sample-check/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_sample.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_sample.py check 我的录音.wav -o sample_out
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
