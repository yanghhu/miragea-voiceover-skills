# 配音返修单

![配音返修单](assets/cover.png)

配音返修单是整理配音听感问题的文字技能：给做口播、教程、广告和讲解视频、听完 AI 配音要返工的创作者用，解决听出的问题只记了时间、回头找不到是哪一句、不知道先改哪个的麻烦，让你把“几分几秒 什么问题”的听感记录和带时间的字幕放在一起，每个问题自动对到它所在的那句话，按读错和数字、声音、措辞排好先后，同时导出需要重配的句子清单，并提示时间不在字幕里、同一句问题太多的情况，字幕文字一字不改。

- 给字幕（SRT 或 WebVTT）和听感记录（每行“时间 类别 说明”），`build` 把每个问题对到所在字幕句，生成按级别排序的 `fix_list.txt` 和 `fix.csv`
- 自动汇总要重配的句子到 `redo_lines.txt`（一行一句，按视频先后），并提示时间落在字幕之外、同一句有几个问题、问题句占一半以上时整段重配更省事
- 没有字幕时 `transcribe` 用官方客户端把配音识别成 `recognized.srt`；`verify` 核对返修单与字幕一致，脚本不改字幕文字，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-fix-ticket/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_fix.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_fix.py demo -o fix_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
