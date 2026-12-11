# 字幕修复

![字幕修复](assets/cover.png)

字幕修复是把有问题的 SRT 字幕文件整理干净的本地技能：给手里有打不开、乱码、编号错乱、时间重叠或带空条字幕的人用，解决剪辑软件导入报错、平台上传提示格式不对、字幕叠在一起的问题，宽松读取后逐项列出问题，再写出排好序、重新编号、重叠已让开的新字幕和改动清单。

- `check` 只读不改，列出编号、空条、时间倒挂、重叠、顺序、重复、显示过久和行过长；`fix` 写出 repaired.srt 和 fix_report.md，并回读核对
- 能读 BOM、CRLF、点号毫秒、缺小时、条间缺空行和 GB18030 编码的字幕；不改措辞、不翻译、不猜读不出的时间
- 本地只用 Python 3.9+ 标准库；自带故意写坏的示例，可离线试跑，不需要 Key

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-repair/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_repair.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_repair.py check 字幕.srt
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
