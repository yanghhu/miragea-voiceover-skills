# 字幕章节时间戳

![字幕章节时间戳](assets/cover.png)

字幕章节时间戳是给做教程、课程和播客视频的人用的文字技能：解决长视频简介里的章节时间戳要一条条手写的问题，读入一份 SRT 或 WebVTT 字幕，按第一步、接下来、最后等转场词和长停顿切成章节，输出可直接粘贴的 0:00 格式章节草稿，原字幕不改，标题是字幕原句草稿，最终以人工改写为准。

- `build` 按 14 个转场词和停顿（默认 2.5 秒）切章，写出 `chapters_youtube.txt`（0:00 格式）、`chapters.csv`（章节、时间、条号、原因、草稿标题）
- `--min-len` 设每章最短秒数（默认 10 秒），太短的章节并入上一章；`--gap` 设停顿秒数；章节少于 3 个会提示
- 只读原字幕，`verify` 核对输出与重新计算一致；不联网、无需显卡，字幕由语音识别生成时可先用官方客户端识别再生成章节

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-chapters/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_chapters.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_chapters.py demo -o ch_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
