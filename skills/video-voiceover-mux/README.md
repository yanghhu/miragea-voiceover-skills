# 配音合成进视频

![配音合成进视频](assets/cover.png)

配音合成进视频是把现成的配音 WAV 放回本地视频的技能：给手里有口播、短剧、解说或翻配配音、却不知道怎么合进视频的人用，解决原声盖住配音、配音比视频长被截掉、合完不知道对不对的问题，先检查长度和原声，再写出可读的 ffmpeg 命令，合成时画面不重编码，并回读核对结果。

- `probe` 和 `check` 先读视频时长、有无原声，报告配音超长、无原声、削波、太小声；`build` 写出可改的 mux.sh，加 `--run` 才合成
- keep 模式保留原声并在配音说话时自动压低，replace 模式只留配音；画面流直接复制，音频转 AAC；`verify` 回读核对
- 本地需要 Python 3.9+ 标准库和 ffmpeg；自带示例视频和测试配音，可离线跑通，不需要 Key

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `video-voiceover-mux/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_mux.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_mux.py demo -o mux_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
