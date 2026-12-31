# 字幕隐私信息打码

![字幕隐私信息打码](assets/cover.png)

字幕隐私信息打码是给做口播、客服培训、访谈和直播回放字幕的人用的文字技能：解决字幕里带着手机号、身份证号、银行卡号、邮箱，发布或交给第三方前通读容易漏的风险，先按格式逐条找出来，报告里只显示打码预览，再换成固定占位符，时间轴一律不变，原文件一字不改，只按格式匹配，不是合规检查。

- `scan` 按格式找出手机号、身份证号（校验位核对）、银行卡号（Luhn 核对）、邮箱和“幺三八……”这类口述数字串，`flags.csv` 和 `report.md` 只写打码预览，不写完整号码
- `fix` 默认换成 [手机号]、[身份证号] 这样的固定占位符，`--style block` 换成实心方块，写出 `masked.srt`；条数和所有起止时间保持不变
- 只按格式匹配：找不到姓名、住址和不规则写法，不是合规检查；不联网、无需显卡，字幕由语音识别生成时可先用官方客户端识别再检查

![工作流程 Workflow](assets/workflow.png)

## 安装

把本文件夹 `subtitle-privacy-mask/` 复制到 Agent 的 skills 目录，或在技能市场一键安装。完整用法、工作流和 FAQ 见 [SKILL.md](./SKILL.md)。

```bash
python3 scripts/subtitle_privacy.py selftest     # 离线自检，不需要 Key
python3 scripts/subtitle_privacy.py demo -o pv_demo
```

正式生成需要 Python 3.9+、环境变量 `MIRAGEA_API_KEY` 和账号里你自己的角色（Miragea：https://miragea.ai）。
