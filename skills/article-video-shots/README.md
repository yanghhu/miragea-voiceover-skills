# 文章转视频配音

![文章转视频配音](assets/cover.png)

文章转视频配音是把长文章变成可剪辑旁白的技能：给想把公众号文章、博客和知识长文做成视频的人用，解决手动拆分镜、配音时长对不上画面的问题，自动拆成分镜、逐镜配音，导出每镜音频、带开始结束秒数的镜头时间表和字幕，无需显卡。

- `check` 把文章拆成分镜，估算每镜时长，标出过短和过长的镜头
- `build` 逐镜配音，输出 `narration.wav`、每镜一个 WAV、`shotlist.csv` 镜头时间表和 `subtitles.srt`
- 文章里用“画面：”写下的备注会进入镜头表的“画面提示”列；`--min-seconds` 给短镜头留够时间
- 配音按句缓存，改了哪句只重配哪句；`--dry-run` 不用 Key、不联网也能跑通

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `article-video-shots/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/article_shots.py selftest     # 离线自检，不需要 Key
python3 scripts/article_shots.py check examples/article.txt && python3 scripts/article_shots.py build examples/article.txt -o test/out --dry-run --min-seconds 3
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
