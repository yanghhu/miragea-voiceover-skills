# 文章转语音

![文章转语音](assets/cover.png)

文章转语音是一个把整篇文章配成音频的 Agent 技能：给公众号运营者、博客作者和做通知播报、资料朗读的人用，先清理链接图片、把数字百分比日期改成读法，再用自己的读音表纠正多音字和人名，按小节输出音频、字幕和章节时间点，本地无需显卡。

- Markdown / TXT 文章（`#` 标题分节）→ `sections/01_标题.wav` + `article.wav` + `article.srt` + `chapters.txt` + `spoken_text.txt` + `items.csv`
- 先清理链接、图片、代码块、HTML 和表情；数字、百分比、日期、时间、手机号、单位改写成读法；`preview` 看实际要读的文字
- 读音表 `词=读法` 纠正多音字、人名、英文缩写；`--only 2` 只重做一节，按句缓存；`--ai-label` 结尾加 AI 合成说明

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `article-to-audio/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/article_audio.py selftest     # 离线自检，不需要 Key
python3 scripts/article_audio.py preview examples/article.md --lexicon examples/lexicon.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
