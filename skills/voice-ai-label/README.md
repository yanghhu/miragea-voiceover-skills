# AI配音标识生成

![AI配音标识生成](assets/cover.png)

AI配音标识生成是配音发布前的文字处理技能：给做完 AI 配音、准备发布短视频或音频的人用，解决 AI 生成声明不知怎么写、声音来源和授权说不清、事后找不到授权记录的问题，按作品信息生成可念的声明句、发布页简介文案、留档记录和授权记录卡，并能检查已有文案里是否带 AI 标识用词。

- `make` 按 info.json 生成 voice_notice.txt（片头片尾声明句）、caption.txt（发布页简介）、label.json（留档记录）、label_card.md（授权记录和发布前自查）
- 声音来源分本人录音、已授权录音、预置角色三种；选已授权时必须填写授权人或授权书编号，否则报错
- `check` 查文案里有没有 AI 标识用词，`verify` 重新计算核对；只生成文字，不调用接口，本地只需 Python 3.9+ 标准库，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-ai-label/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_label.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_label.py demo -o label_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
