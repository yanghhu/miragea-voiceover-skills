# 字幕转配音稿

![字幕转配音稿](assets/cover.png)

字幕转配音稿是配音前的文稿整理技能：给拿到字幕文件、想直接配音的短视频创作者、译配人员和课程制作者用，解决字幕里夹着标记和音效提示、一句话被拆成几条字幕、不知道每句有多少时间的问题，在本地把 SRT 清理并合并成整句配音稿，导出带槽位的稿件表和按句字幕，不联网、无需显卡。

- `check` 列出字幕里的标记、音效提示、说话人标签和断在句中的字幕条
- `build` 清理并合并成整句，导出 script.md、dub_lines.csv、dub_script.srt 和报告
- 不改写、不翻译、不缩句；不联网、无需 Key、无需显卡，可离线试跑

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `dub-script-from-srt/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/dub_script.py selftest     # 离线自检，不需要 Key
python3 scripts/dub_script.py build my_subtitles.srt -o script_out
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
