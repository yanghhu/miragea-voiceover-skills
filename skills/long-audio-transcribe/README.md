# 长音频转写

![长音频转写](assets/cover.png)

长音频转写是长录音转文字的分段技能：给手里有会议、讲座、访谈、播客等一小时以上录音的人用，解决录音太长不好一次交出、手工切段再对时间轴很麻烦、中途失败要从头来的问题，在停顿处切段、逐段识别、再合成一份带时间轴的 SRT 和文字稿，可断点续传。

- `plan` 在停顿处切点，`split` 写出各段，`transcribe` 逐段识别并可续传，`merge` 合成 merged.srt 和 merged.txt
- 报告列出缺文件、空结果和硬切位置；不区分说话人、不翻译、不提升识别质量
- 本地只用 Python 3.9+ 标准库；示例音频可离线试跑，不需要 Key

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `long-audio-transcribe/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/long_audio.py selftest     # 离线自检，不需要 Key
python3 scripts/long_audio.py plan 我的长录音.wav -o plan_out
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
