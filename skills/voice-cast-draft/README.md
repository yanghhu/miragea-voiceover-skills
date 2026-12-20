# 小说角色表草稿生成

![小说角色表草稿生成](assets/cover.png)

小说角色表草稿生成是小说多角色配音前的文字整理技能：给做小说多角色配音、有声书和广播剧的人用，解决整本小说不知道有哪些人在说话、角色表只能手写的问题，让你给一份小说文本，就从对白旁边的“某某说”里找出名字，统计各自说话次数，写出一份角色表草稿等你修改。

- 给一份小说文本，`scan` 找出对白旁边说、问、答、喊前面的名字，输出 `cast_draft.txt`（角色表草稿）、`names.csv`（说话次数、全文出现次数、例句）、`report.md`
- `verify` 核对草稿里的名字都出现在小说里；草稿改好后可直接给 quips-voice-novel-roles 用
- 脚本只做文字处理，不听音频，不联网，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-cast-draft/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_castdraft.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_castdraft.py demo -o draft_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
