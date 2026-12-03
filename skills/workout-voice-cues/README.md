# 健身口令

![健身口令](assets/cover.png)

健身口令是把训练计划做成计时语音的 Agent 技能：给居家健身者、教练和体育老师用，把“动作 | 秒数”配成带报动作名、过半提示、三二一倒计时和休息预告的跟练音频，输出 WAV、LRC 和字幕，本地无需显卡。

- 训练计划 `动作 | 秒数 | 提示语`（一行一步，`休息 | 10` 是休息）→ `check` 看每条口令的时间点 → `build` 配成 `workout.wav`，同时输出 `workout.lrc`、`workout.srt`、`timeline.txt`
- 每一步的时长严格等于你写的秒数：开头报动作名，过半说“过半”，最后三秒说“三、二、一”，休息时预告“下一个：深蹲”，开头“准备”、结尾收操语
- `--rounds 3` 整套重复三轮，`--no-half`、`--no-count`、`--no-next` 关掉对应口令，`--prep 10` 改准备时间

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `workout-voice-cues/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/workout_cues.py selftest     # 离线自检，不需要 Key
python3 scripts/workout_cues.py check examples/plan_sample.txt --rounds 2
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
