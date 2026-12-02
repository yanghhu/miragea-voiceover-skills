# AI配音不自然

![AI配音不自然](assets/cover.png)

AI配音不自然是口播和课件配音最常见的问题：这个 Agent 技能给自媒体、讲师和产品讲解的人用，先检查稿子里的书面语、长句和单调节奏，改成口语后按句调整停顿和语速重新配音，并出对照音频，本地无需显卡。

- 口播稿 → `diagnose` 检查念稿感原因 → `polish` 书面语换口语并拆长句（`polished.txt` + `changes.md`）→ `build` 按句调停顿和语速，出 `voiceover.wav`、`rhythm.csv`、`final.txt`
- `【重】` 标记强调句（语速放慢、前面多停一拍），问句语速略放慢，句末标点和段落决定停顿长短，`[停顿 1.2]` 手动加停顿
- `--ab` 同时输出不调整的 `flat.wav`，方便前后对照听；`--only` 只重做指定句

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `natural-voiceover/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/natural_voice.py selftest     # 离线自检，不需要 Key
python3 scripts/natural_voice.py diagnose examples/stiff_script.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
