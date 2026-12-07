# 宠物配音

![宠物配音](assets/cover.png)

宠物配音是给萌宠短剧写好对白后的配音技能：给拍猫狗短视频的人用，解决每只宠物要用固定的声音、台词一句句配太费事、台词比镜头长的问题，每只宠物绑定账号里的一个角色和语速，按镜头秒数逐句配音并排好顺序，生成对白音轨、镜头表和超镜头提示，无需显卡。

- 演员表一行一只宠物：宠物名、账号里的角色名称（或 id:角色ID）、语速；同一只宠物每句都用同一个声音
- 台词表一行一句：宠物名、台词、可选的镜头秒数；`check` 先估算每句能否放进镜头，提示未登记的宠物
- `build` 逐句配音并按顺序排成 `pets_mix.wav`，同时输出 `clips/` 单句文件和 `shots.csv` 镜头表；`--fit` 对超镜头的句子提高语速重配
- `template` 生成起步的演员表和台词表；`--dry-run` 不用 Key、不联网也能跑通

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `pet-dialogue-dubbing/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/pet_dub.py selftest     # 离线自检，不需要 Key
python3 scripts/pet_dub.py check examples/script.txt --cast examples/cast.txt && python3 scripts/pet_dub.py build examples/script.txt --cast examples/cast.txt -o test/out --dry-run
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
