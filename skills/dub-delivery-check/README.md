# 配音版本验收

![配音版本验收](assets/cover.png)

配音版本验收是多语言配音交付前的检查技能：给做短剧出海、课程本地化的创作者和运营用，解决译配句子比原片长、漏句、多句、静音的问题，在本地对照原片字幕的时间槽位逐个语言版本检查，给出合格或待修，并只打包合格的版本，不联网、无需显卡。

- `check` 对照原片 SRT 的时间槽位，逐语言报告超出槽位（附提速倍数）、缺句、多句、静音、削波和过短的句子
- `pack` 只复制合格的语言版本，写 manifest.csv（秒数和 SHA256），待修版本不会被打包
- 不翻译、不判断译文、不对口型；不联网、无需 Key、无需显卡，可离线试跑

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `dub-delivery-check/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/dub_delivery.py selftest     # 离线自检，不需要 Key
python3 scripts/dub_delivery.py check --source source.srt --versions versions -o accept_out
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
