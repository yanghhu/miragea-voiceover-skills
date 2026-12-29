# 旁白字幕双栏稿

![旁白字幕双栏稿](assets/cover.png)

旁白字幕双栏稿是给短视频、课程、讲解和带货视频写稿用的文字技能：给希望旁白念完整句、字幕只显示关键短句的人用，解决字幕和旁白混写成一份、字幕太长挤满屏幕、改了旁白忘改字幕数字的麻烦，每行写成“旁白 || 字幕”，拆出直接送去配音的 speak.txt 和观众看的 subtitle.txt，检查字幕偏长、比旁白长、数字不一致，原稿一字不改。

- 每行写 `旁白 || 字幕`，字幕留空就用旁白；`build` 拆出 `speak.txt`（纯旁白，一行一句）和 `subtitle.txt`（字幕），行号一一对应
- `check` 列出字幕偏长、字幕比旁白长、字幕里的数字旁白里没有的行，写进 `issues.csv` 和 `report.md`
- 配音只送 `speak.txt`，用官方客户端交给账号里自己的角色；检查与拆分不联网、无需显卡，不改原稿

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-dual-script/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_dual.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_dual.py demo -o dual_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
