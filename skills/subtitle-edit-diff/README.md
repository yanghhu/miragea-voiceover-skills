# 字幕改稿对比

![字幕改稿对比](assets/cover.png)

字幕改稿对比是给校对语音识别字幕、AI 润色字幕和多人接力改字幕的人用的文字技能：解决改完字幕却说不清到底改了哪里、有没有误改数字和否定句的问题，读入一份原始 SRT 和一份改稿 SRT，逐条列出改了哪些字、时间有没有动、哪几条被合并或漏掉，把数字、否定词和英文名称被改动的条目单独标成风险，两份字幕都不改，风险只是提示，改得对不对要回听原音确认。

- `compare` 逐条对比原始和改稿，分出 改字、改时间、改字改时间、合并、缺失、新增，写出 `changes.csv`（每处变化的前后文字和时间偏移）、`risks.csv`、`report.md`
- 数字、否定词（不、没、无、未、别、非、勿和英文 not、no、n't）、英文名称被改动时自动标成风险，方便只回听这几处
- `lock` 检查一轮改稿是否只动了文字（条数、开始结束时间都没变）；容差可调（`--tol`），`verify` 核对输出与重新计算一致；不联网、无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-edit-diff/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_diff.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_diff.py demo -o df_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
