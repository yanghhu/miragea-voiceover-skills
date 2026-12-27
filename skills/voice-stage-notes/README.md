# 配音台词与舞台提示分离

![配音台词与舞台提示分离](assets/cover.png)

配音台词与舞台提示分离是把配音稿里写在括号中的提示拆出去的文字技能：给写短片独白、广播剧、口播和有声稿、想让 AI 配音只念台词的人用，解决稿子里的（颤抖，带哭腔）（停顿一下）【音乐起】被一起送去配音、可能被念出声的麻烦，把台词写进 speak.txt、提示逐条写进 notes.csv，简称和年份这类句子里的括号原样保留并请你判断，原稿一字不改。

- 给台词本（`角色：台词（提示）` 或纯台词），`scan` 把括号里的语气、停顿、音乐、镜头提示拆出来，台词写入 `speak.txt`，提示写入 `notes.csv`
- 整行只有提示的行（如 `【音乐起】`）不进 `speak.txt`，`lines.csv` 对照原行号；简称、年份、单位这类括号保留并登记在 `review.csv`
- `verify` 重新分离并核对 `speak.txt` 与台词本一致、没有残留提示括号；脚本不联网，只有最后用官方客户端生成音频时才需要 Key

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-stage-notes/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_notes.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_notes.py demo -o notes_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
