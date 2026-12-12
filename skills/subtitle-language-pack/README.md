# 多语言字幕交付包

![多语言字幕交付包](assets/cover.png)

多语言字幕交付包是把同一视频的多份语言字幕先验收、再打包的技能：给做了中文、英文、日文等多个 SRT 版本、要一次交付或上传的人用，解决某个语言少了几条、译文时间轴和原片对不上、文件名没写语言代码、交付前要逐个打开检查的问题，每个语言和基准语言逐条核对，合格的才打包并附带 SHA256 清单，本地完成。

- `check` 把每个语言和基准语言核对条数、空字幕、重叠和开始时间，提醒行太宽与读速过快，写出 pack_report.md 和 pack_report.csv
- `pack` 只打包通过的语言：统一 UTF-8 无 BOM 与 LF，写出带条数和 SHA256 的 manifest.csv，压成 subtitles_pack.zip
- 本地只需 Python 3.9+ 标准库；自带示例，可离线跑通 check 和 pack，不需要 Key

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-language-pack/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_pack.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_pack.py demo -o pack_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
