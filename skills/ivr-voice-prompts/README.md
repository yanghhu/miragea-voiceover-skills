# IVR语音提示

![IVR语音提示](assets/cover.png)

IVR语音提示是一个把电话热线话术做成提示音文件的 Agent 技能：给中小企业客服热线、社区和门店电话、客服外包团队用，先检查按键菜单是否太长太多、有没有转人工出口，再配成每条一个的电话规格 WAV，本地无需显卡。

- 脚本 `提示编号 | 话术` → `prompts/编号.wav`（默认 8000 Hz 单声道 16 位）+ `manifest.csv` + `spoken_text.txt`
- `check` 先检查：单条时长、一次报几个按键、按键顺序、先功能后按键、整份脚本有没有转人工出口
- “按1”读成“按一”，热线和手机号逐位读（1 读幺），9:00-18:00 读成九点到十八点；`--only` 只重做改过的几条

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `ivr-voice-prompts/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/ivr_prompts.py selftest     # 离线自检，不需要 Key
python3 scripts/ivr_prompts.py check examples/ivr_script.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
