# 读音校对

![读音校对](assets/cover.png)

读音校对是配音前的文稿检查技能：给做口播、广告片、新闻播报和课程配音的人用，解决品牌名、多音字、数字和英文缩写被读错的问题，先扫描文稿建立读音词表，再把原句和替换句各念一遍对比，选中读对的写法后批量替换，本地无需显卡。

- `scan` 找出文稿里的数字、年月日、百分数、手机号、字母词、单位符号和常见多音字词，按行号列出
- `draft` 把数字、日期、百分数、手机号的读法写成词表草稿，字母词和多音字词留给你自己填
- `listen` 把每个词条所在的一句话念两遍（原句、替换句），合成一条对比音频和 `listen_sheet.csv` 试听表
- `finalize` 留下你打 1 的词条，`apply` 批量替换并输出 `spoken.txt`、`original.txt` 和替换记录

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `pronunciation-fix/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/pron_fix.py selftest     # 离线自检，不需要 Key
python3 scripts/pron_fix.py scan examples/script.txt --lexicon examples/lexicon.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
