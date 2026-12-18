# 配音发音风险抽查

![配音发音风险抽查](assets/cover.png)

配音发音风险抽查是配音前后的抽样自查技能：给做口播、视频配音和有声内容的人用，解决整篇稿子配完才发现英文缩写、长数字、日期、单位、多音词读错，而整稿回听又太费时间的问题，先从稿子里挑出最容易读错的片段，切成短探测句，配音识别后逐条对照，只回听没对上的那几条。

- `scan` 挑出英文、长数字、日期时间、数字加单位、多音词，各切成带前后文的短探测句，可用 `--extra-words` 加自己的词
- 写出 `probes.csv`、`probe_sentences.txt` 和只列不运行的生成、识别命令 `probe_jobs.sh`
- `compare` 对照识别文本，列出“请回听”清单；`verify` 重新对照核对；脚本不联网、不调用接口，无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `voice-risk-probe/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_probe.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_probe.py demo -o probe_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
