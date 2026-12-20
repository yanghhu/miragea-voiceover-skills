# 配音译文时长预算核对

![配音译文时长预算核对](assets/cover.png)

配音译文时长预算核对是翻译配音前的文字处理技能：给做视频翻译配音、短剧出海和课程本地化的人用，解决译文翻好后比原句长很多、配出来拖出镜头或压住下一句的问题，让你在逐句生成之前按每秒字数或词数估算每条译文要说几秒，找出超出时间窗口和明显偏短的句子，并拿到每句的字数预算。

- 翻译表每行写 `开始-结束 | 原文 | 译文`，`check` 估算每条译文说完要几秒，与原句窗口比较，输出 `report.md`、`fit.csv`、`shorten.txt`
- 提醒译文超出窗口、译文明显偏短，缩短清单给出每句的字数预算；`verify` 重新统计核对
- 脚本只做文字处理，不听音频，不联网，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-translation-fit/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_tfit.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_tfit.py demo -o tfit_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
