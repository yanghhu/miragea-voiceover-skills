# 字幕幻觉检查

![字幕幻觉检查](assets/cover.png)

字幕幻觉检查是给做语音转字幕、短剧字幕和网课字幕的人用的文字技能：解决识别字幕里静音段落冒出台词、结尾出现点赞订阅之类套话、同一句话循环刷屏的问题，读入一份 SRT 和一份静音区间，标出可疑的字幕条并写成回听时间段清单，字幕文件不改，结果只是提示，删不删要回听原音确认。

- `scan` 标出三类可疑字幕：静音里有字（字幕大部分时间落在静音区间）、常见结尾套话（感谢观看、点赞订阅、字幕由某某提供等）、同一句连续循环三次以上，写出 `flags.csv`、`review.txt`、`report.md`
- 静音区间可以手写（每行开始秒、结束秒），也可以直接给 ffmpeg silencedetect 的日志；`review.txt` 按可疑条目前后各留 3 秒写出回听时间段
- 判定线可调（`--ratio`、`--loop`），`verify` 核对输出与重新计算一致；不联网、无需显卡

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-hallucination-check/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_halluc.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_halluc.py demo -o hc_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
