# 字幕人名品牌名一致性检查

![字幕人名品牌名一致性检查](assets/cover.png)

字幕人名品牌名一致性检查是给做口播、教程、访谈和课程视频字幕的人用的文字技能：解决识别字幕里同一个人名、品牌名前后写法不一（ChatGPT、Chat GPT、chatgpt，李明辉、李明晖）又没有现成词表的返工，先自动找出来并生成对照表草稿，你确认后再统一，时间轴一律不变，原文件一字不改。

- `scan` 不需要词表：英文名称只差大小写、空格、连字符的自动归成一组，中文里只差一个字的三到四字词列为疑似，写进 `groups.csv` 和 `names_draft.txt`
- `fix --names` 只改你确认的“变体=标准写法”，条数和所有起止时间保持不变；没列进对照表的写法保持原样，英文变体只替换完整单词
- 只给建议、不替你判断对错：多数写法只是建议，一字之差可能是两个不同的词；不联网、无需显卡，字幕由语音识别生成时可先用官方客户端识别再检查

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-name-consistency/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_names.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_names.py demo -o nm_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
