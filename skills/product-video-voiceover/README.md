# 商品主图视频配音

![商品主图视频配音](assets/cover.png)

商品主图视频配音是配音之前的文字技能：给淘宝、抖音小店、拼多多和跨境电商卖家、代运营用，解决主图视频只有十几秒、卖点写多了念不完、改一次价格或促销就整条重配的麻烦，把开场、卖点、价格、促销和行动语整理成按秒数排好的编号台词本，放不下的卖点提示舍去，改价后只列出要重配的句子，你的原文一字不改。

- 给一份商品表（开场、卖点、价格、促销、行动），`build` 按目标秒数生成一句一行的 `script.txt` 和带编号的 `lines.csv`
- 卖点按你写的先后顺序放进预算，放不下的写进 `ideas.txt`；绝对化说法和含数字的句子也会提示，改不改由你决定
- 改价或换促销后 `diff` 只列出要重配的句子，其余沿用旧音频；脚本不联网，无需显卡，不改你的文字

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `product-video-voiceover/` 复制到 Agent 的 skills 目录（如 `~/.claude/skills/`、`~/.codex/skills/`），或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/voice_product.py selftest     # 离线自检，不需要 Key
python3 scripts/voice_product.py demo -o pd_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
