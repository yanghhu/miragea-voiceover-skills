# 配音接缝爆音处理

![配音接缝爆音处理](assets/cover.png)

配音接缝爆音处理是检查并消除逐句配音拼接处咔哒声的技能：给把一句一句生成的 WAV 拼成整轨的人用，解决句与句之间啪一声、像卡带的问题，先量出每个接缝的采样跳变，再用淡入淡出加固定间隔或交叠拼轨，写出后回读核对。

- `check` 报告每个接缝直接拼接的采样跳变和每段头尾电平，超过阈值的标为疑似爆音
- `join` 给每段头尾升余弦淡入淡出，用固定间隔或交叠拼成 joined.wav，并写出 seams.csv
- `verify` 回读整轨核对最大相邻采样跳变；本地只需 Python 3.9+ 标准库，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-seam-declick/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_seam.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_seam.py demo -o seam_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
