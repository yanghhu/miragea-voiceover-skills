# 配音时长对齐检查

![配音时长对齐检查](assets/cover.png)

配音时长对齐检查是视频配音的交付前自查技能：给做视频翻译配音、短剧出海和课程本地化的人用，解决逐句配好的声音比原字幕时间槽更长或更短、拼进时间线会压住下一句、对口型前长度对不上的问题，读取原字幕和逐句配音文件夹，测每句有声长度，标出偏长、偏短和缺文件，给出建议语速和重配清单。

- `check` 按文件名里的数字把配音文件对上字幕序号，测有声长度并与时间槽比较，分合适、偏长、偏长但可借空隙、偏短、缺文件
- 输出 `slot_report.csv`、`redo.txt` 重配清单（含建议 speed，范围 0.25 到 4）和 `report.md`
- `verify` 重新测量核对报告；脚本只测量，不调用接口，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-slot-fit/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_slot.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_slot.py demo -o slot_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
