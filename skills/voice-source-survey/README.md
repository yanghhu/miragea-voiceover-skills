# 视频原声体检

![视频原声体检](assets/cover.png)

视频原声体检是配音前测量原片音轨的文字技能：给做视频配音、视频翻译、双语字幕和课程出海、想先搞清楚原声里哪里有声哪里没人说话的人用，解决静音段位置不明、底噪偏大怕影响转写、原声削波失真、译文压缩没有参照的麻烦，输出 spans.csv 时间段表和 report.md 体检报告，媒体文件一字不改。

- 给一个 WAV 或视频，`survey` 按帧测量响度，划出有声段、静音段和短停顿，写出 `spans.csv`
- `report.md` 汇总总时长、有声时长、底噪、峰值和削波点数，`ideas.txt` 给出下一步建议
- `verify` 重新测量并核对 `spans.csv`；脚本不改媒体文件、不联网、无需显卡，视频文件需要本机有 ffmpeg

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-source-survey/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_source.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_source.py demo -o source_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
