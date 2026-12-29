# 字幕否定句核对

![字幕否定句核对](assets/cover.png)

字幕否定句核对是给做口播、课程、教程和带货视频字幕的人用的文字技能：解决语音识别把“不建议”写成“建议”、整句意思反了又很难一眼发现的麻烦，把含否定词的字幕条逐条列出，并对照参考稿标出否定丢失和疑似漏句，交出一份人工复听清单，字幕文件一字不改。

- `scan` 列出字幕里所有含否定词的条目和时间，双重否定（不得不、不能不）单独标记，写进 `negations.csv` 和 `report.md`
- `compare` 用 `--script` 参考稿逐句匹配最相近的字幕条，参考稿与字幕的否定词不一致写进 `flags.csv`，找不到对应字幕的句子标成疑似漏句
- 只读不改字幕，不联网、无需显卡；字幕由语音识别生成时，可先用官方客户端识别再核对

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-negation-check/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_negation.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_negation.py demo -o ng_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
