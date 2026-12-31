# 字幕极限词检查

![字幕极限词检查](assets/cover.png)

字幕极限词检查是给做带货、课程、口播和企业宣传视频字幕的人用的文字技能：解决字幕交稿前怕含“最、第一、顶级、100%、万能”这类广告极限词、通读又容易漏的返工，先按内置词表加你自己的补充词逐条标出来，生成待核对清单，你确认后再按替换表改写，时间轴一律不变，原文件一字不改，只标记不判断是否违规。

- `scan` 按内置极限词表加 `--words` 补充词表标出含这些词的字幕，写进 `flags.csv`、`review.txt` 和 `report.md`，每处都给出条号和原文
- `fix --map` 只改你确认的“词=替换词”，替换词留空表示删掉该词；条数和所有起止时间保持不变，没列进替换表的词保持原样
- 只标记、不判违规：同一个词在不同语境结论可能不同，是否能用对照平台规则和当地法规；不联网、无需显卡，字幕由语音识别生成时可先用官方客户端识别再检查

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-banned-words/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_banned.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_banned.py demo -o bw_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
