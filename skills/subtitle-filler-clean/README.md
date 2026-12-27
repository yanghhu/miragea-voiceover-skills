# 字幕口头禅清理

![字幕口头禅清理](assets/cover.png)

字幕口头禅清理是整理语音识别字幕的文字技能：给做口播、课程、访谈和视频翻译、想把机器字幕里的嗯呃啊语气词和重复口头语去掉的人用，解决字幕满屏语气词、然后然后重复、整条字幕只有一个啊、英文 um uh 混在句子里的麻烦，输出 clean.srt、changes.csv 改动明细和 flags.csv 标记表，时间轴原样保留，原字幕文件一字不改。

- 给一份 SRT 或 WebVTT 字幕，`scan` 列出哪些条会被去掉语气词、合并重复口头语或整条删除，`clean` 写出 `clean.srt`
- `changes.csv` 记录每一条的改前改后，`flags.csv` 只标记“那个、就是、然后”这类可能是真内容的词，不替你删除
- 没有字幕时 `transcribe` 用官方客户端把音视频识别成 `recognized.srt`；`verify` 核对 `clean.srt` 与时间轴，脚本不改原字幕、不联网、无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-filler-clean/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_filler.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_filler.py demo -o filler_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
