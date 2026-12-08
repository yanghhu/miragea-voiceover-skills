# 字幕断句

![字幕断句](assets/cover.png)

字幕断句是把过长的字幕重新排成短行的技能：给做短视频、课程、口播和访谈的创作者用，解决一条字幕塞二三十个字、一秒要读十几个字、数字和英文单词被拆开的问题，先按每行字数、行数、语速检查，再在标点处断行并重新分配时间，一个字都不改，无需显卡。

- `check` 逐条检查每行字数、行数、语速、最短和最长显示时间，指出哪一条哪一行有问题
- `reflow` 在标点处优先断行，不拆英文单词和数字，按宽度比例重新分配时间，文字一字不改
- 写出 `subtitles_reflow.srt` 和 `reflow_report.md`，报告含前后对照，断句解决不了的语速问题单独列出
- `transcribe` 可把音视频识别成 SRT 再断句；`--dry-run` 不用 Key、不联网也能跑通

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-reflow/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_reflow.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_reflow.py check examples/subtitles_demo.txt ; echo "退出码 $?"
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
