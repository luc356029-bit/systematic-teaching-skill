"""Check static HTML structure. Semantics and rendered navigation require review."""
import argparse
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote

HEAD = {'h1', 'h2', 'h3', 'h4', 'h5', 'h6'}
VOID = set('area base br col embed hr img input link meta param source track wbr'.split())
NUM = re.compile(r'^([0-9]+(?:\.[0-9]+)*)\s+\S')
LABEL = re.compile(r'^（\s*\S.*?）')
BOLD = {'strong', 'b'}


class Node:
    def __init__(self, tag, attrs, parent, pos, start, line):
        self.tag, self.a, self.parent, self.pos = tag, dict(attrs), parent, pos
        self.start, self.line, self.end, self.stop = start, line, start, pos + 1
        self.id = self.a.get('id') or ''
        self.classes = (self.a.get('class') or '').split()
        href = self.a.get('href') or ''
        self.dest = unquote(href[1:]) if href.startswith('#') else None

    def above(self):
        x = self.parent
        while x:
            yield x
            x = x.parent

    def has(self, x):
        return x is not None and self.pos <= x.pos < self.stop


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.nodes, self.data, self.stack = [], '', []
        self.feed(html)
        self.close()
        while self.stack:
            self.finish()
        self.ids = {x.id: x for x in self.nodes if x.id}
        self.errors = []
        for key, count in Counter(x.id for x in self.nodes if x.id).items():
            if count > 1:
                self.issue(self.ids[key], f'重复 id {key}')

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.stack[-1] if self.stack else None,
                 len(self.nodes), len(self.data), self.getpos()[0])
        self.nodes.append(n)
        if tag not in VOID:
            self.stack.append(n)

    def finish(self):
        n = self.stack.pop()
        n.end, n.stop = len(self.data), len(self.nodes)

    def handle_endtag(self, tag):
        if any(n.tag == tag for n in self.stack):
            while self.stack[-1].tag != tag:
                self.finish()
            self.finish()

    def handle_data(self, data):
        if not any(n.tag in ('script', 'style', 'head') for n in self.stack):
            self.data += data

    def text(self, x):
        return ' '.join(self.data[x.start:x.end].split())

    def inside(self, x):
        return self.nodes[x.pos + 1:x.stop]

    def issue(self, node, message):
        self.errors.append((f'行 {node.line} ' if node else '') + message)


def math_blocks(p):
    """Catch defects in the built-in display markup. Inspect other renderers visually."""
    for x in p.nodes:
        if 'formula' in x.classes:
            children = p.inside(x)
            if any(z.tag in ('math', 'svg', 'img', 'canvas') or 'katex' in z.classes
                   for z in children):
                continue
            value = p.text(x)
            if not value or re.search(r'\\(?:d?frac|tfrac)\b', value):
                p.issue(x, '数学块为空或含未排版的分式源码')
            if re.search(r'(?:^|[=＝−+])\s*(?:[A-Za-zΑ-ω][冷热]?|\d+)\s*[/／]\s*(?:[A-Za-zΑ-ω][冷热]?|\d+)(?=\s|$|[=＝])', value):
                p.issue(x, '数学块中的分式应上下排列并显示横线')
        if 'frac' in x.classes and any('formula' in a.classes for a in x.above()):
            parts = [z for z in p.inside(x) if z.parent is x]
            if len(parts) != 2 or any(c not in z.classes or not p.text(z)
                                      for c, z in zip(('num', 'den'), parts)):
                p.issue(x, '模板分式需依次提供非空分子 num 和分母 den')


def exercises(p, nodes):
    """Check the optional native-details convention, never infer exercises from prose."""
    marked = [x for x in nodes if 'data-exercise' in x.a]
    media = {'img', 'svg', 'math', 'canvas', 'audio', 'video'}

    def concealed(x):
        return 'hidden' in x.a or x.tag == 'template' or (x.tag == 'details' and 'open' not in x.a)

    for item in marked:
        children = [x for x in p.inside(item) if x.parent is item]
        prompts = [x for x in children if 'data-prompt' in x.a]
        answers = [x for x in children if x.tag == 'details']
        if any(concealed(x) for x in (item, *item.above())):
            p.issue(item, '习题整体被隐藏或折叠')
        if len(prompts) != 1:
            p.issue(item, '标记的习题应有一个独立的 data-prompt 题干区')
        else:
            prompt = prompts[0]
            parts = [prompt, *p.inside(prompt)]
            if not p.text(prompt) and not any(x.tag in media for x in parts):
                p.issue(prompt, '题干区为空')
            if any(concealed(x) for x in parts):
                p.issue(prompt, '题干区含隐藏或折叠的内容，请让作答所需材料全部可见')
        if len(answers) != 1:
            p.issue(item, '标记的习题应有一个独立的 details 答案区')
            continue
        answer = answers[0]
        if prompts and answer.pos < prompts[0].stop:
            p.issue(answer, '答案区应在完整题干之后')
        if 'open' in answer.a or 'hidden' in answer.a:
            p.issue(answer, '答案应默认收起并可就地展开')
        summary = next((x for x in p.inside(answer) if x.parent is answer and x.tag == 'summary'), None)
        if summary is None or not p.text(summary) or 'hidden' in summary.a:
            p.issue(answer, '答案区缺少可见的展开入口')
        else:
            text = p.data[answer.start:summary.start] + p.data[summary.end:answer.end]
            if not text.strip() and not any(x.tag in media and not summary.has(x) for x in p.inside(answer)):
                p.issue(answer, '展开入口之外缺少答案内容')
    if marked:
        print(f'已标记习题 {len(marked)}')


def section(p, nodes, terms=()):
    exercises(p, nodes)
    # Use explicit boundaries when available. Otherwise use leaf sections or label headings.
    parts = []
    tagged = [x for x in nodes if x.tag == 'section' or 'data-part' in x.a]
    if tagged:
        parts = [x for x in tagged if
                 not any(z.tag == 'section' or 'data-part' in z.a for z in p.inside(x))]
    bounds = [(x, x.stop) for x in parts]
    if not parts:
        parts = [x for x in nodes if (x.tag in HEAD | {'p'} or 'part-label' in x.classes) and LABEL.match(p.text(x))]
        bounds = [(x, y.pos) for x, y in zip(parts, parts[1:])]
        if parts:
            bounds.append((parts[-1], nodes[-1].stop))
    if not parts:
        p.issue(None, '未找到带全角括号标签的正文部分，请检查部分边界')
    for part, stop in bounds:
        label = LABEL.match(p.text(part))
        if not label:
            p.issue(part, '部分开头缺少全角括号标签')
        group = p.nodes[part.pos:stop]
        if not any(x.tag in BOLD and p.text(x) and 'data-term' not in x.a
                   and not any(h.tag in HEAD or h.tag == 'dfn' for h in x.above())
                   for x in group):
            p.issue(part, '未找到标签以外的核心粗句候选')
    if not nodes:
        return
    start, end = nodes[0].start, nodes[-1].end
    names = set(terms)
    for x in nodes:
        if x.tag == 'dfn' or 'data-term' in x.a:
            names.add(x.a.get('data-term') or p.text(x))
    for name in sorted(names):
        off = p.data.find(name, start, end)
        if not name or off < 0:
            p.issue(None, f'本节未找到指定概念 {name!r}')
        elif not any(x.tag in BOLD and x.start <= off and x.end >= off + len(name)
                     for x in nodes):
            p.issue(None, f'概念 {name!r} 首次出现未加粗，请核对')
    pictures = [x for x in nodes if x.tag in ('figure', 'img', 'table', 'svg', 'canvas')
                and not any(a.tag == 'figure' for a in x.above())
                and x.a.get('aria-hidden') != 'true' and x.a.get('role') != 'presentation']
    for x in pictures:
        captions = [a for a in p.inside(x) if a.tag in ('figcaption', 'caption')]
        captions.extend(p.ids[t] for t in (x.a.get('aria-labelledby') or '').split() if t in p.ids)
        adjacent = [a for a in nodes if a.parent is x.parent and
                    (a.stop == x.pos or a.pos == x.stop) and 'caption' in a.classes]
        if not any(p.text(a) for a in captions + adjacent):
            p.issue(x, '未识别图表标注，请用 figcaption、caption 或相邻的 .caption 标明')
    print(f'部分 {len(parts)}，已列待讲概念 {len(names)}，正文图表 {len(pictures)}')


def guide(p):
    anchors = [x for x in p.nodes if x.tag == 'a' and x.dest is not None]
    for x in p.nodes:
        if x.tag == 'a' and x.dest is not None and x.dest not in p.ids:
            p.issue(x, f'无效锚点 #{x.dest}')
        for key in (x.a.get('aria-controls') or '').split():
            if key not in p.ids:
                p.issue(x, f'控件目标不存在 #{key}')
    nav = next((x for x in p.nodes if x.tag == 'nav'), None)
    if not nav:
        p.issue(None, '缺少教程目录')
        return
    # Check the toolbar's actual dimensions and actions in the rendered document too.
    side = next((x for x in nav.above() if x.tag == 'aside'), None)
    if side:
        controls = [x for x in p.inside(side) if x.tag == 'button']
        toggles = []
        for ident in ('navig', 'toc-tree'):
            btn = next((x for x in controls if x.a.get('aria-controls') == ident), None)
            if btn:
                toggles.append(btn)
                if not btn.a.get('aria-label') or p.text(btn):
                    p.issue(btn, '侧栏工具按钮应有无障碍名称，只显示图标')
        if nav.id == 'navig' and ('toc-tree' in p.ids or toggles):
            if len(toggles) != 2 or toggles[0].parent is not toggles[1].parent or toggles[0].pos >= toggles[1].pos:
                p.issue(side, '侧栏工具行应左侧显示显隐按钮，右侧显示整树切换按钮')
        if any(p.text(x) == '教程目录' for x in p.inside(side) if x.pos < nav.pos):
            p.issue(side, '移除侧栏顶部的“教程目录”标题')
    links = [x for x in anchors if nav.has(x)]
    names = [p.text(x) for x in links]
    if names[:1] != ['导言'] or names[-2:] != ['速查表', '来源'] or len(names) < 4:
        p.issue(nav, '目录依次应为导言、编号章节、速查表、来源')
        return
    intro, quick, sources = (p.ids.get(links[i].dest) for i in (0, -2, -1))
    if not all((intro, quick, sources)):
        return
    for title, box in [('速查表', quick), ('来源', sources)]:
        matches = [n for n in p.nodes if n.tag in HEAD and p.text(n) == title]
        if len(matches) != 1 or not box.has(matches[0]) or names.count(title) != 1:
            p.issue(box, f'全篇应有唯一的“{title}”及对应目录入口')
    expected, last, indexed = [], -1, {}
    for i, a in enumerate(links):
        target = p.ids.get(a.dest)
        if target:
            if target.pos <= last or nav.has(target):
                p.issue(a, '目录目标重复、错序或位于目录内')
            last = target.pos
        depth = sum(h.tag == 'li' for h in a.above())
        if i == 0 or i >= len(links) - 2:
            if depth > 1:
                p.issue(a, '导言、速查表、来源应在顶层')
            continue
        label = names[i]
        m = NUM.match(label)
        if not m:
            p.issue(a, f'缺少编号或标题 {label}')
            continue
        depth = depth or len(m[1].split('.'))
        expected = expected[:depth]
        if len(expected) == depth:
            expected[-1] += 1
        else:
            expected.append(1)
        if m[1] != '.'.join(map(str, expected)) or depth != len(expected):
            p.issue(a, f'编号不连续或目录层级不符 {label}')
        if not target:
            continue
        indexed[target.pos] = label
        h = target if target.tag in HEAD else next((z for z in p.inside(target)
            if z.tag in HEAD or 'chapter-name' in z.classes or 'part-label' in z.classes), target)
        if p.text(h) not in (label, '（' + label + '）'):
            p.issue(a, f'目录与正文标题不一致 {label}')
    def in_body(x):
        return x is not None and intro.stop <= x.pos < quick.pos
    for tree in p.inside(intro):
        if 'knowledge-tree' in tree.classes and not any(
                tree.has(a) and p.text(a) and in_body(p.ids.get(a.dest)) for a in anchors):
            p.issue(tree, '知识树缺少指向正文的概念链接')
    body = p.nodes[intro.stop:quick.pos]
    if body:
        section(p, body)
    else:
        p.issue(None, '未找到正文')
    for x in body:
        if (x.tag in HEAD or 'part-label' in x.classes) and p.text(x).startswith('（') and NUM.match(p.text(x)[1:]):
            if p.text(x)[1:-1] not in names:
                p.issue(x, '已编号的括号标签缺少对应目录项')
    for row in p.inside(quick):
        if row.tag == 'tr' and not any(z.tag == 'thead' for z in row.above()):
            if not any(row.has(a) and p.text(a) and in_body(p.ids.get(a.dest)) for a in anchors):
                p.issue(row, '速查条目缺少指向正文的链接')
    calls = [a for a in anchors if in_body(a) and sources.has(p.ids.get(a.dest))]
    backs = [a for a in anchors if sources.has(a) and 'backlink' in a.classes]
    for a in body:
        if a.tag == 'a' and any('refs' in t.classes for t in a.above()) and a not in calls:
            p.issue(a, '正文引用标记未指向文末来源')
    def owner(a):
        # An unlisted sibling inherits its section heading, not the previous sibling.
        for pos in reversed(indexed):
            if pos >= a.pos:
                continue
            target = p.nodes[pos]
            if target.has(a):
                return indexed[pos]
            if target.tag in ('section', 'article'):
                continue
            scope = next((z for z in target.above() if z.tag in ('section', 'article')), None)
            if scope is None or scope.has(a):
                return indexed[pos]
        return ''
    for a in calls:
        source = p.ids[a.dest]
        back = next((b for b in backs if a.id and b.dest == a.id and source.has(b)), None)
        if back is None:
            p.issue(a, '来源未回链到这处引用')
        else:
            label = owner(a)
            if not label or label != p.text(back).removeprefix('回到').strip().strip('「」'):
                p.issue(back, '来源回链需标明对应目录编号和标题')
    for a in backs:
        if p.ids.get(a.dest) not in calls:
            p.issue(a, '来源回链未指向正文引用标记')
    print(f'目录入口 {len(links)}，正文引用 {len(calls)}，来源回链 {len(backs)}')


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('kind', choices=['section', 'guide'])
    cli.add_argument('html', type=Path)
    cli.add_argument('--term', action='append', default=[], help='本节首次讲解的概念，可重复指定')
    args = cli.parse_args()
    raw = args.html.read_text(encoding='utf-8-sig')
    page = Page(raw)
    math_blocks(page)
    if re.search(r'{{(?:TOC|TITLE|INTRO|KNOWLEDGE_TREE|BODY|QUICKREF|SOURCES)}}', raw):
        page.issue(None, '模板仍有未替换的槽位')
    if args.kind == 'section':
        section(page, page.nodes, args.term)
    else:
        guide(page)
    for message in page.errors:
        print('✗', message)
    if page.errors:
        raise SystemExit(1)
    print('已通过上述结构检查。请另行审查语义、漏项、事实与实际交互。所有习题均须逐题实测，包括未标记的题。')
