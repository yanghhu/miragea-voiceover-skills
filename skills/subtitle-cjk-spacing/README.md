# 字幕中英文空格统一

![字幕中英文空格统一](assets/cover.png)

字幕中英文空格统一是给做视频剪辑、课程字幕、技术分享和短视频的人用的文字技能：解决识别字幕里汉字与英文、数字之间有的有空格有的紧贴、汉字之间莫名多出空格的麻烦，把 SRT 或 WebVTT 统一成补空格或去空格其中一种写法，网址邮箱不动，每条时间轴原样保留，原字幕一字不改。

- `scan` 统计汉字与英文数字之间有空格和紧贴各多少处，列出会改的条目，写进 `styles.csv`、`changes.csv`、`report.md`
- `fix` 按 `--style spaced`（补空格，默认）或 `--style tight`（去空格）统一，并清掉汉字之间多余空格、全角标点旁空格和连续空格，写出 `fixed.srt`
- 网址和邮箱受保护不改；不联网、无需显卡，不改原字幕；字幕由语音识别生成时，可先用官方客户端识别再统一

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-cjk-spacing/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_spacing.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_spacing.py demo -o sp_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
