# 安装系统教学 Skill

当前公开版本：v2026.12.08。

1. 从 https://github.com/luc356029-bit/systematic-teaching-skill 下载或克隆完整仓库。只安装其中的 `systematic-teaching/` 目录，保留 `SKILL.md`、`agents/`、`references/`、`assets/` 和 `scripts/` 的相对结构。
2. 使用当前 Agent 平台支持的 Skill 安装或导入方式（需要压缩包时，将整个 `systematic-teaching/` 目录压缩为 ZIP），不要只复制 SKILL.md。若已有同名版本，先确认版本再更新。
3. 在一个可运行 Python 3 的环境执行：
   ```bash
   python3 systematic-teaching/scripts/check.py --help
   ```
4. 确认已安装技能名称为 `systematic-teaching`，并可访问全部资源。示例提示词：「使用系统教学 Skill，结合我的基础与目标，为我制作一份完整的教程。」

完整流程需要独立子代理或独立上下文审查能力。若已有教学进度，按技能中的接续规则继续；若平台不能独立审查，保留待审状态，不声称验收通过。

生成的 HTML 可以离线打开；需要外部资料时由 Agent 按任务检索。形式检查程序使用 Python 标准库，不需要额外 Python 包。
