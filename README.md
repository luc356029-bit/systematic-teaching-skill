# 系统教学 Skill

根据你的基础、学习目标和已有资料，定制一份**可以在浏览器中打开的 HTML 教程**。你可以沿着目录系统学习，遇到不懂的地方，再把具体段落交给 AI 追问、补讲。

单个问题通常可以直接问 AI。系统学习的难处在于，刚接触一个领域时，你可能连自己缺了哪些基础、下一步该问什么都不清楚。这个 Skill 会先从**学完后你想独立做到什么**出发，倒推需要学哪些内容、按什么顺序学、每部分学到多深。

- **想弄懂一组概念**，教程按理解所需的先后顺序展开。例如，要理解节流过程为什么等焓，先用图看清气体流动时谁对谁做功，再从能量守恒推导结论。
- **想独立完成一个项目**，教程按实际任务安排章节。每一步都给出可以核对的结果，遇到难点时先示范，再让你尝试。想练习举一反三，还可以要求加入变式题和折叠解答。

**核心内容尽量讲全，阅读时自己决定详略**。教程优先选取对目标最重要的内容，补齐你欠缺的基础，保留关键推导。你可以通过可折叠目录跳过熟悉的部分，也可以从速查表点回某个概念或公式的讲解。

如果时间有限，目标是尽可能提高期末分数，建议优先围绕考点和题型安排复习。这个 Skill 更适合希望系统理解知识、学会独立运用的场景。

## 效果展示

物理化学教程节选，点击图片查看原图。

<p align="center">
  <a href="https://raw.githubusercontent.com/luc356029-bit/systematic-teaching-skill/main/examples/throttling.webp"><img src="examples/throttling.webp" width="43%" alt="节流过程示意图，跟踪同一摩尔气体，解释上下游分别如何做功"></a>
  <a href="https://raw.githubusercontent.com/luc356029-bit/systematic-teaching-skill/main/examples/compressibility.webp"><img src="examples/compressibility.webp" width="50%" alt="从侧栏定位压缩因子图，查看重点标注、公式推导和作业例题"></a>
</p>



## 运作逻辑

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
