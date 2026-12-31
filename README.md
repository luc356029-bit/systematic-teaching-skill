# 系统教学 Skill

根据你的基础、学习目标和已有材料，生成一份可以在浏览器中打开的 **HTML 教程**。

单个问题可以直接问 AI。想系统学一门课或完成一个项目，往往还要先弄清楚 **从哪里开始、按什么顺序学、每一步学到什么程度**。

- **学一门课**，按知识之间的先后关系安排章节。已经掌握的内容简讲，缺少的基础放在第一次用到之前。
- **做一个项目**，按实际操作顺序组织教程。每一步都说明要做什么、为什么这样做、怎样判断结果是否正确。

## 效果展示

物理化学教程节选，点击图片查看原图。

<p align="center">
  <a href="https://raw.githubusercontent.com/luc356029-bit/systematic-teaching-skill/main/examples/throttling.webp"><img src="examples/throttling.webp" width="43%" alt="节流过程示意图，跟踪同一摩尔气体，解释上下游分别如何做功"></a>
  <a href="https://raw.githubusercontent.com/luc356029-bit/systematic-teaching-skill/main/examples/compressibility.webp"><img src="examples/compressibility.webp" width="50%" alt="从侧栏定位压缩因子图，查看重点标注、公式推导和作业例题"></a>
</p>

左图跟踪同一摩尔气体，讲清节流过程中谁对谁做功。右图展示如何用压缩因子图反求压力，重点旁标明了判断依据和掌握要求。

## 如何实现

1. **确定起点和目标**。通过几轮问答，弄清你已经会什么、卡在哪里，以及学完后希望独立解决什么问题。
2. **搭建知识树**。主代理和两个子代理分别梳理资料、筛选重点，再通过问卷确认哪些基础需要补讲，据此安排章节和讲解深度。
3. **一次讲清一个问题**。从具体情境出发，用图解和推导说明结论从何而来、在什么条件下适用。两名审查者分别检查推理是否跳步、解释是否充分，通过后再写下一个问题。
4. **用教程做一遍**。未参与写作的审查者通读全文，尝试只靠教程完成目标任务，并检查能否从目录和速查表找到所需解释。

[教学设计](systematic-teaching/references/design.md) · [正文写作与审查](systematic-teaching/references/section.md) · [成稿检验](systematic-teaching/references/final.md)

## 安装与使用

将下面的指令发给支持安装 Skill、运行 Python 和调用独立子代理的 AI 助手。

```text
请按 https://raw.githubusercontent.com/luc356029-bit/systematic-teaching-skill/main/docs/install.md 安装系统教学 Skill。
```

安装后，附上教材、课件或项目资料，按需填写以下内容。

```text
使用系统教学 Skill 编写一份关于……的教程。
当前掌握程度：
期望达到的水平：
目前卡在：
已有材料：
补充要求：
交付形式：完整 HTML
```
