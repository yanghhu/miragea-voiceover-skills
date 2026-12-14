# 配音停顿统一

![配音停顿统一](assets/cover.png)

配音停顿统一是把逐句生成的配音 WAV 统一成均匀节奏的技能：给把长文案分句配音再拼成整轨的人用，解决每句开头结尾静音长短不一、拼起来忽快忽慢的问题，先测量句首句尾静音和句中最长停顿，再裁成同一长度并用固定间隔拼成整轨，给出时间表，只裁静音不碰人声，本地完成。

- `measure` 读取一批 WAV：每段开头静音、结尾静音、句中最长停顿，并算出相邻两句现在的停顿范围
- `tune` 把头尾静音裁成统一长度，用固定间隔拼成 joined.wav，并写出 timeline.csv；写出后回读核对头尾和总长
- 只裁静音，人声一个样本都不改；本地只需 Python 3.9+ 标准库，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-pause-tune/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_pause.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_pause.py demo -o pause_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
