# 新年祝福语音

![新年祝福语音](assets/cover.png)

新年祝福语音是把名单和祝福模板批量做成一人一条拜年语音的 Agent 技能：给要在元旦、春节前问候客户、长辈、同事和老师的人用，解决逐条录音太慢又不想群发同一段的问题，先预览、再检查、最后批量生成，本地无需显卡。

- 名单 `contacts.csv`（称呼、关系、事）加模板 `templates.txt`（关系 | 模板），用 `{称呼}`、`{事}` 占位，每人按自己的关系取模板
- `preview` 逐人看成稿，`check` 查占位符没替换、关系没有模板、重名、超时长、夹带长数字
- `build` 每人一个 WAV 加 `manifest.csv`，可加落款、`--only` 只重做某几个人，已生成的句子自动复用

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `new-year-greeting-voice/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/greeting_batch.py selftest     # 离线自检，不需要 Key
python3 scripts/greeting_batch.py check examples/contacts.csv --templates examples/templates.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
