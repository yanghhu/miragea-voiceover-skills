# 口播改稿补录

![口播改稿补录](assets/cover.png)

口播改稿补录是改稿后只重配改动句的 Agent 技能：给做口播视频、课程讲解和有声稿的人用，稿子改了几句，只把改动和新增的句子重新配音，没改的句子复用，再拼成完整音轨，本地无需显卡。

- 旧稿 + 新稿 → `diff` 列出保留、改动、新增、删除的句子 → `build` 只请求改动和新增的句子，其余复用，输出 `full.wav`、`lines/` 每句一个 WAV、`report.csv`、`changes.txt`、`full.lrc`
- 裁掉每句首尾空白、按中位响度对齐（最多调整 6 dB）、淡入淡出、句间和段间补停顿，重配的句子和旧句子听起来音量接近
- 改稿后在同一输出目录重跑同一条命令即可；中途断网也是重跑，已生成的句子不会再请求

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `revision-redub/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/revision_redub.py selftest     # 离线自检，不需要 Key
python3 scripts/revision_redub.py diff examples/script_v1.txt examples/script_v2.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
