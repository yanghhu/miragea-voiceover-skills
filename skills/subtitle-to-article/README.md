# 字幕转文字稿

![字幕转文字稿](assets/cover.png)

字幕转文字稿是把视频或录音的 SRT 字幕整理成可读文章的技能：给想把字幕发公众号、做笔记或交给 Agent 改写的人用，解决字幕全是时间轴和碎句、含音效标记和重复句的问题，去掉这些噪声后按停顿自动分段并标开始时间，导出 MD 和 TXT，不改字不改写，本地完成。

- `build` 去掉音效标记（如 [音乐]、（笑））、说话人破折号和与上一条相同的重复条，把碎句连成段落，按停顿自动分段
- 导出 article.md（每段带开始时间）、article.txt、paragraphs.csv 和 build_report.txt（逐条写明去掉了什么），文字与清理后的字幕逐条核对一致
- `transcribe` 可从录音得到 SRT；本地只需 Python 3.9+ 标准库，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-to-article/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_article.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_article.py demo -o article_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
