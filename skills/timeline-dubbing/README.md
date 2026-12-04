# 时间轴配音

![时间轴配音](assets/cover.png)

时间轴配音是把带时间的台词表做成对轨音频的 Agent 技能：给剪辑讲解视频、课件视频和短视频的人用，每句台词写开始和结束时间，就按起点放进同一条音轨，并告诉你哪几句超出了时间格，本地无需显卡。

- 台词表 `开始 | 结束 | 台词`（时间写秒或 分:秒）→ `check` 估时长、查超时与重叠 → `build` 逐句配音，输出 `timeline.wav`、`clips/` 每句一个 WAV、`report.csv`、`timeline.lrc`
- `--fit` 让超出时间格的句子提高语速重新生成，速度不超过 `--max-speed`；仍放不下的句子在报告里标“超出”，不会悄悄截断
- `--total 秒` 补静音到指定总长，方便和视频等长；改稿后重跑同一条命令，没变的句子走缓存

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `timeline-dubbing/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/timeline_dub.py selftest     # 离线自检，不需要 Key
python3 scripts/timeline_dub.py check examples/timeline_sample.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
