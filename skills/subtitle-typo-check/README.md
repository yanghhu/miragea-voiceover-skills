# 字幕错别字检查

![字幕错别字检查](assets/cover.png)

字幕错别字检查是给做口播、教程、短剧和课程视频字幕的人用的文字技能：解决识别或手打字幕里一如继往、己经这类常见错字漏改的返工，把对照表内的错写改成标准写法，的地得等有争议的写法只标记，时间轴一律不变，原文件一字不改。

- `scan` 列出会改正的条目，并把疑似的地得、连续两个“的”、登陆和做为这类写法写进 `flags.csv`，一眼看出哪些要人工确认
- `fix` 按内置对照表（三十多个常见成语错字和几个常见词）和你的自备对照表把错写改正并写出 `fixed.srt`，条数和所有起止时间保持不变；表外的字保持原样
- 的地得只标记不改；不联网、无需显卡，字幕由语音识别生成时可先用官方客户端识别再检查

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-typo-check/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_typo.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_typo.py demo -o ty_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
