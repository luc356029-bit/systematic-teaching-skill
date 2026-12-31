## 功能与设计理念

根据学习者已经掌握的知识、学习目标和实际用途，生成一套个性化的系统教程，既适用于理解一个领域，也适用于学习完成一个项目。

常规的 AI 教程通常按学科目录展开，容易把已掌握的内容重复讲一遍，却跳过学习者真正缺失的中间推理。这个 Skill 从学习的起点和终点倒推需要补齐的知识，再按理解的先后顺序逐个讲通。

默认输出 HTML 教程，包含可折叠的知识树、多级目录、图文讲解、公式、练习与折叠解答、速查表和来源。

## 效果展示

**物理化学：二元气液相图与杠杆规则**

来自 2026.12.12 的实际对照试读：同一模型、相同材料和教学要求、独立上下文；一组额外读取 v2026.12.08 的正文写作规则。具体模型型号及推理档位未记录。

共同提示词节选：

> 用一个具体情境讲清核心原理和公式为什么这样用，让学生能独立解同类变式。交代关键量的来历、适用条件，别跳步，别堆多余说明。

### 使用 Skill

[![Skill 版：三个组成点分别代表什么](examples/phase-diagram/skill.png)](https://raw.githubusercontent.com/luc356029-bit/systematic-teaching-skill/main/examples/phase-diagram/skill.png)

### 直接生成

[![直接生成版：定压气液图](examples/phase-diagram/direct.png)](https://raw.githubusercontent.com/luc356029-bit/systematic-teaching-skill/main/examples/phase-diagram/direct.png)

[下载完整试读对照 HTML](https://raw.githubusercontent.com/luc356029-bit/systematic-teaching-skill/main/examples/phase-diagram/comparison.html)（含公式推导、练习和折叠解答，保存后在浏览器打开）

两版均能正确讲解杠杆规则；Skill 版将图中的三个点与公式对应，直接版也有明确的物料衡算和验算。在同次小规模测试中，三份加用设计规则的大纲覆盖了全部 12 项抽查重点，三份直接生成大纲各覆盖 11–12 项。两组仍有共同遗漏。本次只对照设计与正文规则，未比较完整教学流程或真人学习成绩。

## 实现方法

- **端点建模**：通过访谈区分学习者当前的能力和希望独立做到的事。分别确定每个概念需要掌握到什么程度、用什么表现验收，以及在哪里停止。
- **知识树构建**：主模型与两个子模型独立建树，合并后选出关键能力及必要先修。结合学习者真实回答补齐缺口，再按依赖关系和用途安排章节。
- **微小闭环**：以一个能独立理解或运用的问题为单位写作，先建立具体情境，再解释量、条件与因果，接到结论和应用。每个闭环通过形式检查和两名独立审查者的检查，才生成下一个。
- **成稿核验**：由未参与写作的审查者分别顺读教程、用教程完成核心任务、带着实际问题回查；有习题时另查题目及解答。发现遗漏或推理断点，修正后从受影响的节起重新审查至末尾。
- **排版与自动检查**：内置 HTML 模板和 Python 检查程序，检查目录、锚点、概念首次加粗、数学块、题面与折叠答案等结构；语义与教学效果由独立审查负责。

[教学设计](systematic-teaching/references/design.md) · [正文与双审规则](systematic-teaching/references/section.md) · [成稿检验](systematic-teaching/references/final.md) · [Skill 源文件](systematic-teaching/SKILL.md)

## 安装与使用

把这句话发给支持安装 Skill、运行 Python 和独立子代理的 Agent：

```text
请按 https://raw.githubusercontent.com/luc356029-bit/systematic-teaching-skill/main/docs/install.md 安装系统教学 Skill。
```

安装后直接描述主题及目标即可，例如：

```text
使用系统教学 Skill，结合我的基础和目标，教我从零理解 PID 控制，并能独立分析比例、积分、微分项对系统响应的影响。
```

也可以附上教材、课程材料、论文或项目资料。Agent 会先询问学习基础与目标，再开始构建教程。
