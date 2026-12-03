# 课文跟读

![课文跟读](assets/cover.png)

课文跟读是把一篇课文做成跟读练习音频的 Agent 技能：给老师、家长和自学者用，逐句先读、再留出与句长相当的空白让人开口跟读，可先慢读再正常读，输出 WAV、LRC 和字幕，本地无需显卡。

- 课文 `句子 | 中文意思`（一句一行，`== 段落名 ==` 分段）→ `check` 看每句读多久、留多久 → `build` 逐句配音，输出 `followreading.wav`、`followreading.lrc`、`followreading.srt`、`script.txt`
- 跟读空白 = 句子时长 × `--ratio`（默认 1.2，至少 `--min-gap` 秒）；`--slow 0.8` 先慢读再正常读，或 `--times 3` 同一句读三遍
- `--hint` 读完后读中文意思，`--recap` 段落末尾连读一遍，`--number` 报“第几句”，`--only 3,4` 只重做指定句子

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `follow-reading-audio/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/follow_read.py selftest     # 离线自检，不需要 Key
python3 scripts/follow_read.py check examples/lesson_sample.txt --slow 0.8
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
