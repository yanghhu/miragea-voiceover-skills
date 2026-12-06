# 配音质检

![配音质检](assets/cover.png)

配音质检是配音交付前的批量检查技能：给批量做口播、课程、有声内容和游戏语音包的人用，解决音量忽大忽小、爆音削波、首尾静音过长、句子被截断却没人发现的问题，纯本地测量一批 WAV 并标出问题文件，生成质检表和待重配清单，音量与首尾静音可输出副本修正，无需显卡。

- `check` 逐个测量时长、峰值、语音电平、削波点数、开头和结尾静音、句中最长停顿，偏离的文件在报告里标出原因
- 加 `--script` 后按每字秒数找出时长异常的句子，并把需要重配的句子写进 `redo.txt`
- `fix` 输出副本：电平调向目标值（不超过峰值上限）、裁掉首尾多余静音，原文件不动，改动写进 `fix_log.csv`
- `demo` 生成带问题的示例 WAV，不联网、不需要 Key，先试跑再用自己的音频

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-qc/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_qc.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_qc.py demo -o test/demo && python3 scripts/voice_qc.py check test/demo --script examples/script.txt -o test/qc
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
