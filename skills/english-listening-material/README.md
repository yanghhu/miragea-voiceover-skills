# 英语听力材料

![英语听力材料](assets/cover.png)

英语听力材料是一个把按题号写好的两人英语对话配成听力练习音频的 Agent 技能：给英语老师、培训机构和教研员用，每题先报题号、对话读两遍并留答题停顿，输出逐题音频、整卷音频、文字稿和答案表，改某一题只重做这一题，本地无需显卡。

- 对话脚本 TXT（`## Q1` 分题，`A:` `B:` 两位说话人）→ `items/Q01.wav` + `listening.wav` + `listening.srt` + `transcript.txt` + `answer_key.txt` + `items.csv`
- 每题报题号、对话读 `--repeat` 遍（默认 2）、播完留 `--pause` 秒答题停顿；`check` 离线检查时长和缺失答案
- A、B 两位说话人各用账号里的一个角色；`--only 2` 只重做第 2 题，按句缓存，断网后重跑续做

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `english-listening-material/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/english_listening.py selftest     # 离线自检，不需要 Key
python3 scripts/english_listening.py check examples/listening.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
