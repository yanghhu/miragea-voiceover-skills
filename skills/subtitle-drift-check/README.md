# 字幕不同步检查

![字幕不同步检查](assets/cover.png)

字幕不同步检查是量出字幕和声音差多少的技能：给做视频、课程和播客的创作者用，解决字幕对不上声音、越往后越不同步的问题，把你的字幕和音视频识别出的时间逐条比对，判断是整体偏移、逐渐漂移还是局部错位，再平移或按直线校正，本地运行无需显卡。

- `transcribe` 把音视频识别成带时间的 recognized.srt，作为声音的时间参照；`--dry-run` 不用 Key
- `check` 逐条配对文字相近的字幕，报告差值中位数、首尾变化和判断（整体偏移、逐渐漂移、局部错位、基本对齐），列出偏离清单
- `fix` 按判断整体平移或按直线校正，写 fixed_subs.srt 并打印校正后的最大残余差值
- 只读 SRT 和 WebVTT，不改文字、不翻译；识别时间是估计值，结论请抽查

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-drift-check/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_drift.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_drift.py check examples/drift_demo.txt recognized.srt -o drift_out
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
