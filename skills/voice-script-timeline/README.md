# 台词本估算时间轴

![台词本估算时间轴](assets/cover.png)

台词本估算时间轴是配音前的文字技能：给做视频配音、对白广播剧和有声内容的人用，解决还没生成音频就不知道一段稿子要说多久、字幕时间轴没法先排的问题，让你给一份台词本，就按字数和标点停顿估出每句的起止时间，提前写出估算字幕草稿和总时长。

- 给一份台词本（每行一句，可写“角色：台词”），`plan` 按字数和标点停顿估算每句起止时间，输出 `draft.srt`（估算字幕）、`timeline.csv`、`report.md`（总时长、最长的句子）
- `verify` 核对字幕文字与台词本逐行相同、时间递增；每秒字数、行间空隙、每行最短时长都可调
- 脚本只做文字处理，不听音频，不联网，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-script-timeline/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_timeline.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_timeline.py demo -o tl_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
