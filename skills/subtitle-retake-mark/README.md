# 字幕口误更正标记

![字幕口误更正标记](assets/cover.png)

字幕口误更正标记是给做口播、课程录屏和访谈剪辑的人用的文字技能：解决整段字幕里哪里说错又重说了、要剪掉哪一句很难找的问题，读入一份 SRT 或 WebVTT 字幕，按词表找出说错了、口误、我是说、我重说等强提示词和不对、应该是等弱提示词，输出带时间和上一条字幕的清单，原字幕不改，只标记不判断，最终以人工确认为准。

- `scan` 找出说错了、说反了、口误、我是说、我重说、更正一下等 12 个强提示词，和不对、不好意思、应该是等 5 个弱提示词，写出 `flags.csv`：条号、时间、强弱、提示词、该条文字、上一条文字
- `--strong-only` 只看强提示词，误报更少；每处同时列出上一条字幕，方便判断是不是前一句说错了
- 只读原字幕，`verify` 核对输出与重新计算一致；只标记不改字幕也不剪视频；不联网、无需显卡，字幕由语音识别生成时可先用官方客户端识别再标记

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-retake-mark/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_retake.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_retake.py demo -o rt_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
