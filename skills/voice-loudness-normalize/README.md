# 配音响度统一

![配音响度统一](assets/cover.png)

配音响度统一是把一批配音 WAV 测出响度并统一到同一目标的技能：给逐句、逐章或多角色分段生成的配音连起来忽大忽小、交付前要音量一致的人用，解决不知道各段差多少 LU、手动拖音量不准、统一后又怕削波的问题，按 BS.1770 门限算法测 LUFS，只加固定增益，写出前后对照报告并回读复测，本地完成。

- `measure` 测每个 WAV 的综合响度（LUFS）、样本峰值、响度范围，并给出最响与最轻相差多少 LU
- `normalize` 给每个文件加固定增益到目标（默认 -16 LUFS），峰值有上限，达不到时如实标出；`verify` 复核一批文件
- 测量结果与 ffmpeg 的 ebur128 在示例音上一致；本地只需 Python 3.9+ 标准库，不需要 Key，不联网

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-loudness-normalize/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_loudness.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_loudness.py demo -o loud_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
