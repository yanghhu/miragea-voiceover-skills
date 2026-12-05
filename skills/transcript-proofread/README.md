# 转写校对

![转写校对](assets/cover.png)

转写校对是把录音识别出的文字稿和字幕校到可以定稿的 Agent 技能：给做字幕、会议记录、访谈整理的人用，解决专有名词和英文大小写被识别写错、重复口误和字幕过长过快难发现的问题，按热词表替换并逐处记录，再标出可疑词、检查时间轴，本地无需显卡。

- `transcribe` 录音转文字：输出带时间轴的 `transcript.srt` 和 `transcript.txt`
- `fix` 按你的热词表替换错写，输出 `fixed.srt`、`fixed.txt` 和逐处记录的 `changes.md`；`scan` 标出相近的可疑词、重复口误
- `timing` 检查字幕过长、过快、时间重叠；`listen` 把改动过的句子语音试听成 `listen.wav`

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `transcript-proofread/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/transcript_proofread.py selftest     # 离线自检，不需要 Key
python3 scripts/transcript_proofread.py scan examples/sample_transcript.txt --glossary examples/glossary.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
