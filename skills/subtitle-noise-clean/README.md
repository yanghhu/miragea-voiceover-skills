# 字幕杂音条目清理

![字幕杂音条目清理](assets/cover.png)

字幕杂音条目清理是整理机器识别字幕的文字技能：给做口播、课程、访谈和视频翻译、发布前想清掉杂音的人用，解决识别结果里整条只有音乐、掌声、笑声、咳嗽标记，或台词前后夹着【笑声】（咳嗽），以及字幕里混进“以下是为您生成的”这类AI提示语的麻烦，输出 clean.srt、changes.csv 改动明细和 flags.csv 标记表，保留条的起止时间原样不动，原字幕文件一字不改。

- 给一份 SRT 或 WebVTT 字幕，`scan` 列出整条只有音效标记、音符、纯笑声咳嗽的条目，`clean` 写出删除后的 `clean.srt`
- 台词开头或结尾夹着的 `【笑声】`、`(咳嗽)` 会被去掉，有台词的文字不改；`changes.csv` 记录每一条的改前改后和原因
- 像 AI 提示语的句子写进 `flags.csv`，只标记不删除；没有字幕时 `transcribe` 识别，脚本不改原字幕、不联网、无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-noise-clean/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_noise.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_noise.py demo -o nz_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
