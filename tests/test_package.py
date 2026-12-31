import pathlib
import re
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parents[1]
SKILL = ROOT / 'systematic-teaching'


class TestPackage(unittest.TestCase):
    def test_local_resource_links(self):
        for path in [SKILL / 'SKILL.md', *list((SKILL / 'references').glob('*.md'))]:
            for link in re.findall(r'\]\(([^)]+)\)', path.read_text(encoding='utf-8')):
                if '://' not in link and not link.startswith('#'):
                    self.assertTrue((path.parent / link.split('#')[0]).exists(), (path, link))
        for name in ['agents/openai.yaml', 'assets/icon.svg', 'assets/guide.html', 'scripts/check.py']:
            self.assertTrue((SKILL / name).is_file())

    def test_section_accept_and_reject(self):
        valid = '<section><h4>（为什么先比较两端）</h4><p><strong>差值帮助判定方向。</strong></p></section>'
        with tempfile.TemporaryDirectory() as tmp:
            target = pathlib.Path(tmp) / 'sample.html'
            cmd = [sys.executable, str(SKILL / 'scripts/check.py'), 'section', str(target)]
            target.write_text(valid, encoding='utf-8')
            ok = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
            target.write_text(valid.replace('（为什么先比较两端）', '为什么先比较两端'), encoding='utf-8')
            bad = subprocess.run(cmd, capture_output=True, text=True)
            self.assertNotEqual(bad.returncode, 0, bad.stdout + bad.stderr)

    def test_example_structure(self):
        class Parser(HTMLParser):
            def __init__(self):
                super().__init__()
                self.details = []
                self.svgs = 0
            def handle_starttag(self, tag, attrs):
                if tag == 'details':
                    self.details.append(dict(attrs))
                if tag == 'svg':
                    self.svgs += 1
        x = Parser()
        x.feed((ROOT / 'examples/phase-diagram/comparison.html').read_text(encoding='utf-8'))
        self.assertEqual(len(x.details), 2)
        self.assertTrue(all('open' not in d for d in x.details))
        self.assertEqual(x.svgs, 2)


if __name__ == '__main__':
    unittest.main()
