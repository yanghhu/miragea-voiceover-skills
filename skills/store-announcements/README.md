# 门店广播

![门店广播](assets/cover.png)

门店广播是把广播稿批量做成店内播报音频的 Agent 技能：给便利店、超市、连锁门店和商场运营者用，填一次店名和营业时间，就把每条促销、会员日、闭店提醒配成独立 WAV 和一条循环文件，本地无需显卡。

- 广播稿 `标题 | 文案 | 标签`（一行一条，文案里可写 `{店名}`、`{闭店时间}`）→ `check` 估时长、查漏填 → `build` 逐条配音，输出 `clips/` 每条一个 WAV、`loop.wav` 循环文件、`manifest.csv`、`playlist.m3u`、`loop.lrc`
- `--set 店名=某某超市` 一次填好占位符，漏填会拒绝生成；连锁多店只换参数重跑，未改的句子走缓存
- `--only 闭店` 只生成某类标签，`--chime` 每条前加提示音，`--gap` 调条间停顿，`--phone-yao` 把电话号码逐位读（一读幺）

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `store-announcements/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/store_broadcast.py selftest     # 离线自检，不需要 Key
python3 scripts/store_broadcast.py check examples/store_sample.txt --set 店名=某某超市 --set 开门时间=8:00 --set 闭店时间=21:30 --set 电话=4001234567
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
