# 景区讲解

![景区讲解](assets/cover.png)

景区讲解是一个把按点位编号写好的讲解词配成语音导览的 Agent 技能：给景区、古镇、博物馆、展馆的讲解员和运营用，每个点位单独输出一个按编号命名的音频，并附全程音频、点位清单和二维码地址表，改某个点位只重配这一个，本地无需显卡。

- 讲解词 TXT（`## 点位01 名称` 分点位）→ `points/01-名称.wav` + `tour.wav` + `tour.srt` + `guide.csv` + `qr_list.csv`
- `check` 离线检查每个点位字数和预估时长，提示偏长点位；`plan` 预估全程；`--only 1,3` 只重配指定点位
- 音频文件按编号命名，`--url-prefix` 生成二维码或讲解器要用的地址表；按句缓存，断网后重跑续做

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `scenic-guide-audio/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/scenic_guide.py selftest     # 离线自检，不需要 Key
python3 scripts/scenic_guide.py check examples/guide.txt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
