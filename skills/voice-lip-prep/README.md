# 口型同步前素材核对

![口型同步前素材核对](assets/cover.png)

口型同步前素材核对是视频配音的交付前自查技能：给做视频翻译配音、短剧出海和广告本地化的人用，解决新配音轨和视频长度不一致、开头结尾带多余静音、音量削波、采样率偏低，丢进对口型工具后嘴型错位或结尾被裁掉的问题，读取视频文件头时长和 WAV 配音轨，逐项核对并给出需要处理的清单。

- `check` 读取 MP4、MOV、M4V 文件头里的时长，与 WAV 配音轨比较，分合适、音轨偏长、音轨偏短
- 同时核对开头静音、结尾静音、削波、采样率、声道；长度和文件大小上限由你自己填，脚本不知道任何工具的限制
- 输出 `prep_report.csv` 和 `report.md`；`verify` 重新测量核对；只读不改文件，不调用接口，无需显卡、无需 ffmpeg

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-lip-prep/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_lipprep.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_lipprep.py demo -o lip_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
