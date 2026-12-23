# 直播问答标准语音

![直播问答标准语音](assets/cover.png)

直播问答标准语音是配音之前的文字技能：给做直播带货、门店直播和客服话术的人用，解决同一个问题每场都要重复回答、口径不统一、活动一变旧答案还在用的问题，让你拿一张问答表，生成问句、答句交替的编号句条，查出空答案、过长答句和会过期的口径，再用同一个角色批量配音，文字一字不改。

- 给问答表（问题、答案、可选复核日期），`build` 生成问句、答句交替的 `script.txt` 和带编号的 `lines.csv`
- 提示空答案、重复问句、过长答句、含时间词或复核日期已过的答案，输出 `report.md` 和 `ideas.txt`
- `verify` 核对台词与问答表一字不差；脚本不联网，无需显卡，不改你的文字

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-live-qa/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_qa.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_qa.py demo -o qa_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
