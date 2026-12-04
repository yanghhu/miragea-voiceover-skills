# 情绪标签配音

![情绪标签配音](assets/cover.png)

情绪标签配音是给每句台词标注情绪标签再配音的 Agent 技能：给做短剧、广播剧、有声小说和角色对白的人用，解决整段配音语气一个样的问题，先试听标签、再核对标签、最后逐句配音，本地无需显卡。

- 稿子里每句行首写 `[标签]`，`check` 核对标签是否在账号可用的标签表里，写错的给出最接近的写法
- `audition` 同一句话分别带不同标签各生成一遍，拼成 `audition_all.wav` 对比听
- `build` 逐句带各自的标签配音，多说话人可用 `--cast 说话人=角色名` 分别指定账号角色，输出 `full.wav`、`lines/`、`manifest.csv`、`full.lrc`

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `emotion-tag-voiceover/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/emotion_tags.py selftest     # 离线自检，不需要 Key
python3 scripts/emotion_tags.py check examples/script.txt --tags examples/tags.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
