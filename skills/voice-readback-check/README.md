# 配音核对

![配音核对](assets/cover.png)

配音核对是把配好的音频自动对照原文稿的检查技能：给做有声书、广播剧、口播和课程配音的人用，解决音频太长、不想从头听一遍才能知道有没有漏读、读错、多读的问题，识别音频后逐字比对，输出整体吻合率、待回听的句子和时间点以及待重做句清单，无需显卡。

- `transcribe` 把本地音频或视频识别成 `transcript.txt` 和带时间轴的 `transcript.srt`
- `compare` 按句比对文稿与识别文字：整体吻合率、低于阈值的句子、识别结果里多出的内容，写入 `report.md`
- `retake.txt` 导出待重做句，一句一行，可交给配音技能只重做这几句
- `verify` 一步完成识别加比对；`--dry-run` 不用 Key、不联网也能跑通

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-readback-check/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/readback_check.py selftest     # 离线自检，不需要 Key
python3 scripts/readback_check.py transcribe -o test/out --dry-run && python3 scripts/readback_check.py compare examples/script.txt test/out/transcript.srt -o test/out
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
