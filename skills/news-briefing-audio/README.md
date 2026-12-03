# 新闻播报

![新闻播报](assets/cover.png)

新闻播报是把一份资讯文字稿变成语音简报的 Agent 技能：给社区号、公司内刊、行业资讯和自媒体用，先检查稿子哪里不适合念，再自动加开场和结束语、逐条配音，输出章节时间轴和字幕，本地无需显卡。

- 资讯稿 `# 栏目名`、`@日期`、`## 标题` + 正文 → `check` 查长句、大数字、英文、网址、括号、重复标题 → `build` 逐条配音，输出 `briefing.wav`、`chapters.txt`、`briefing.srt`、`transcript.txt`
- 日期、钟点、百分数先转成口语读法（12月3日、上午8:30、12.5%），年份按位读；`--lexicon 读音表.txt` 用 原词=读法 修正读错的名字，用过的词记在 `lexicon_used.txt`
- `--numbered` 每条前报“第几条”，`--split` 每条另存 `items/NN.wav`，`--only 2,3` 只重做指定条目

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `news-briefing-audio/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/news_brief.py selftest     # 离线自检，不需要 Key
python3 scripts/news_brief.py check examples/brief_sample.txt --lexicon examples/lexicon.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
