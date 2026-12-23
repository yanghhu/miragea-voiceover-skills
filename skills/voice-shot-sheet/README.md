# 分镜配音对照表

![分镜配音对照表](assets/cover.png)

分镜配音对照表是配音之前的文字技能：给做短视频广告、产品演示和教程视频的人用，解决整段配完才发现某一镜台词念不完、声音和画面对不上的问题，让你把镜头秒数、画面和台词放进一张表，估算每镜台词放不放得下，查出超时、没有留白和一镜多句，再按镜头逐句配音，文字一字不改。

- 给分镜表（镜头秒、画面、台词），`build` 生成一镜一行的 `script.txt` 和带镜头编号的 `lines.csv`
- 按字数估算每镜台词要念几秒，提示超时、几乎没有留白、留白太多、一镜多句和没有台词的镜头，输出 `report.md` 和 `ideas.txt`
- `verify` 核对台词与分镜表一字不差；脚本不联网，无需显卡，不改你的文字

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-shot-sheet/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_shot.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_shot.py demo -o shot_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
