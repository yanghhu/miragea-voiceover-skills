# 字幕术语校对

![字幕术语校对](assets/cover.png)

字幕术语校对是用你自己的专有名词词表检查 SRT 字幕的技能：给手里有自动字幕或识别字幕、里面的人名、品牌、产品名和专业术语被写错的人用，解决专有名词听错、同一个词写法不统一、靠肉眼逐条找错的问题，先报告再替换，只改你列出的写法，时间轴和条数不动，并回读核对。

- `check` 按词表逐条报告：列出的错写、大小写和全半角或字母间空格不统一、没列出的疑似错写，以及整份字幕里没出现的术语
- `fix` 只替换列出的错写和写法不统一，另存 fixed.srt 和 fix_report.md，回读核对条数与时间轴不变；疑似错写只报告
- 本地只需 Python 3.9+ 标准库；自带示例字幕和词表，可离线跑通，不需要 Key

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-glossary-check/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_glossary.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_glossary.py demo -o gloss_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
