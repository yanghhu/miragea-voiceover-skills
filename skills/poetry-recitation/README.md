# 诗歌朗诵配音

![诗歌朗诵配音](assets/cover.png)

诗歌朗诵配音是一个把诗歌稿配成朗诵音频的 Agent 技能：给语文老师、朗诵会筹备者和诵读爱好者用，自动报诗名作者，按行和按节停顿，领诵与齐诵可分两个角色，还能垫上自备配乐并在人声处自动压低，输出逐首音频、整场音频、字幕和文字稿，本地无需显卡。

- 诗歌稿 TXT（`# 标题 | 作者` 分首，一行一句，空行分节，`合：` 为齐诵）→ `poems/01_静夜思.wav` + `recital.wav` + `recital.srt` + `recital.lrc` + `transcript.txt` + `items.csv`
- 自动报诗名和作者，`--line-gap`、`--stanza-gap` 控制行间和节间停顿；`check` 离线估算时长
- 领诵、齐诵各用账号里的一个角色；`--bgm` 垫自备配乐并自动压低；`--only 2` 只重做第 2 首，按句缓存

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `poetry-recitation/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/poem_recital.py selftest     # 离线自检，不需要 Key
python3 scripts/poem_recital.py check examples/poems.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
