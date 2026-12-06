# 选角试音

![选角试音](assets/cover.png)

选角试音是给多角色配音挑音色的技能：给做有声剧、短剧配音、小说推文和课程旁白的人用，解决每个角色有好几个候选音色却不知道选哪个的问题，让每个候选音色念同一句试音台词，生成对比音频和试听表，打分选中后一键定稿，本地无需显卡。

- `audition` 让每个候选音色念同一句试音台词：每个角色一条对比音频（提示音数量标出候选序号）、逐条试听 WAV、`audition_sheet.csv` 试听表
- 试听表留好“打分1-5”“选中”“备注”三列，试听完直接在表里填
- `lock` 读回试听表，输出 `cast.txt` 和可粘贴到台词分轨导出技能的 `--cast` 参数；`--best` 可按最高分自动选

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-casting-audition/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/casting_audition.py selftest     # 离线自检，不需要 Key
python3 scripts/casting_audition.py check examples/roles.txt --voices 声音A,声音B,声音C
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
