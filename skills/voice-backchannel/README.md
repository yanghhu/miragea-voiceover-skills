# 对白附和语规划

![对白附和语规划](assets/cover.png)

对白附和语规划是多人对白台词的文字处理技能：给做 AI 播客、广播剧、短剧配音和多角色视频配音的人用，解决一个角色一口气说一大段、另一个角色全程没有任何反应，合成出来像两个人轮流念稿、不像真聊天的问题，让你按字数找出连说太久的地方，在句末插入嗯、是吗、然后呢这样的短附和，并确认原台词一字未改。

- 台词本每行写 `角色：台词`，`check` 按字数找出一个角色连续说太久的段落，在句末标点处给出附和点建议
- `plan` 把短附和作为独立短行插入，输出 `with_reactions.txt`、`jobs.csv`、逐行文本和只列出不运行的 `generate_jobs.sh`；`verify` 核对原台词一字未改
- 脚本只做文字处理，不听音频，不联网，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-backchannel/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_backchannel.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_backchannel.py demo -o bc_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
