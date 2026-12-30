# 字幕英文大小写统一

![字幕英文大小写统一](assets/cover.png)

字幕英文大小写统一是给做口播、教程、产品和课程视频字幕的人用的文字技能：解决语音识别字幕里同一个品牌名或缩写大小写写法不一致的返工，把词表内的词统一成规范写法，整句全大写只标记，时间轴一律不变，原文件一字不改。

- `scan` 列出会统一写法的条目，并在 `styles.csv` 里记录每个词出现过哪几种写法、各几次，一眼看出写法是否打架
- `fix` 按内置词表（ChatGPT、GitHub、iPhone、MP4、SRT、Wi-Fi 等）和你的术语表把词改成规范写法并写出 `fixed.srt`，条数和所有起止时间保持不变；词表外的词保持原样
- 整句英文全大写的条目只写进 `flags.csv`，不替你改；不联网、无需显卡，字幕由语音识别生成时可先用官方客户端识别再统一

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-case-unify/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_case.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_case.py demo -o cs_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
