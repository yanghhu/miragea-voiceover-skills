# 台词分轨导出

![台词分轨导出](assets/cover.png)

台词分轨导出是把多角色台词本变成可交付音频工程的技能：给做短剧、广播剧、有声剧和视频对白的人用，解决多角色配音只得到一条混音、改一句台词要整条重来的问题，每句台词一个干声文件，每个角色一条同起点同长度的分轨，再附分轨表，本地无需显卡。

- `build` 逐句配音：每个角色用账号里自己的角色，输出 `vo/` 下每句一个 WAV，文件名带角色序号、行号和语气标签
- 每个角色一条分轨，所有分轨同起点、同长度，没说话的地方是静音，导入剪辑软件直接对齐
- `cue_sheet.csv` 记录每句的角色、起止秒、标签、台词和文件名；`mix_review.wav` 是试听混音；`verify` 检查分轨长度一致

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `dialogue-stems/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/dialogue_stems.py selftest     # 离线自检，不需要 Key
python3 scripts/dialogue_stems.py check examples/dialogue.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
