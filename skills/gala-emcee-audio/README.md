# 年会主持串词

![年会主持串词](assets/cover.png)

年会主持串词是一个把年会主持稿做成音频文件的 Agent 技能：给企业行政、活动策划、学校社团用，先检查环节时长、长句和套话，再配成男女主持轮流的每环节音频，另出主持手卡和抽奖倒计时，本地无需显卡。

- 主持稿 `# 编号 | 环节名` + 男、女轮流发言 → `segments/编号.wav`（每环节一个）+ `cuecard.md` 主持手卡 + `items.csv` + `transcript.txt`
- `check` 先检查：单环节时长、单句字数、套话、有没有开场和结束；备用段（编号以 spare 开头）单独出音频
- `countdown --from 10 --end-text 新年快乐！` 生成抽奖或跨年倒计时；`--only` 只重做改过的环节

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `gala-emcee-audio/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/emcee_audio.py selftest     # 离线自检，不需要 Key
python3 scripts/emcee_audio.py check examples/emcee_script.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
