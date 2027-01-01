# 字幕高频词统计

![字幕高频词统计](assets/cover.png)

字幕高频词统计是给做口播、课程、访谈和短视频的人用的文字技能：解决整段字幕里哪些词说得最多、自己的口头禅一分钟说几次看不出来的问题，读入一份 SRT 或 WebVTT 字幕，统计 2 到 4 个字的高频词和短语、英文单词、最早出现的时间，再数出然后、就是说、其实、那个、对吧等口头语的次数和每分钟次数，输出词频表和口头语表，原字幕不改，没有用分词器，短语是候选，最终以人工确认为准。

- `count` 统计出现至少 N 次（默认 3 次）的 2 到 4 字词语和短语、英文单词，写出 `words.csv`：词语、次数、出现在几条字幕、最早时间
- 同时统计然后、就是说、就是、其实、那个、对吧等 14 个口头语的次数和每分钟次数，写出 `habits.csv`，不改写字幕
- 只读原字幕，`verify` 核对输出与重新计算一致；没有分词器，规则会有不成词的片段，只统计词表里的口头语；不联网、无需显卡，字幕由语音识别生成时可先用官方客户端识别再统计

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-word-freq/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_wordfreq.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_wordfreq.py demo -o wf_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
