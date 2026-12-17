# 配音音色试听对比

![配音音色试听对比](assets/cover.png)

配音音色试听对比是选音色的技能：给要为视频、课程或有声内容定下配音声音的人用，解决同一个账号里有好几个角色、不知道哪个最适合项目的问题，用同一份试听稿让每个角色各念一遍，随机打乱标签做盲听打分，再检查音频是否齐全、响度是否公平，最后汇总平均分揭晓排名。

- `plan` 把试听稿和角色表变成任务单、随机标签对照表、打分表和只写不运行的生成命令
- `check` 检查试听音频齐全、时长正常，并算出角色之间的响度差，太响的声音容易被打高分
- `rank` 汇总你填的 1 到 5 分，按角色揭晓排名；脚本不调用接口，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-audition/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_audition.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_audition.py demo -o audition_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
