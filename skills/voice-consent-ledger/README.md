# 配音授权台账

![配音授权台账](assets/cover.png)

配音授权台账是在配音前后留下授权记录的技能：给多角色配音、使用他人授权音色或自己克隆音色的创作者和团队用，解决说不清每个声音是谁授权的、授权过期还在用、交付时拿不出记录的问题，先登记每个角色的声音所有人和有效期，检查通过才配音，再导出台账、授权摘要和 AI 标识文案，无需显卡。

- `check` 配音前检查：角色没有授权记录、字段为空、有效期已过都会拦下
- `build` 通过后才调用接口，按角色音色配音，输出分角色音轨、`mix.wav` 和 `ledger.csv` 台账
- 同时写 `consent_summary.md` 授权摘要、`ai_label.txt` AI 标识文案，台账记录每条音轨的 SHA256
- `verify` 交付前核对文件有没有被改动；`--dry-run` 不用 Key、不联网也能跑通

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-consent-ledger/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_ledger.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_ledger.py check examples/script.txt --consent examples/consent.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
