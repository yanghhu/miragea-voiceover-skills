# 演讲稿试讲

![演讲稿试讲](assets/cover.png)

演讲稿试讲是上台前把讲稿读给自己听的配音技能：给要述职、发言、年会致辞的人用，解决稿子读出来多长、节奏和停顿对不对、哪一节太长的问题，用账号里的一个角色逐句朗读，生成整篇试讲音频和每节起止时间的时间卡，无需显卡。

- 讲稿用 `## 小节标题` 分节，每行一段；`check` 估算每节和全文时长，提示过长句子、长数字和英文缩写
- `build` 用同一个角色逐句朗读，小节间留停顿，输出 `rehearsal.wav` 整篇音频和 `sections/` 分节音频
- `cue_card.md` 时间卡：每节起止时间、字数、每分钟字数，改稿后重跑一眼看出变化
- `--minutes` 按目标分钟数调语速，限制在 0.8–1.4 倍；`--dry-run` 不用 Key、不联网也能跑通

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `speech-rehearsal/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/speech_rehearsal.py selftest     # 离线自检，不需要 Key
python3 scripts/speech_rehearsal.py check examples/speech.txt --minutes 1 && python3 scripts/speech_rehearsal.py build examples/speech.txt -o test/out --dry-run --minutes 1
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
