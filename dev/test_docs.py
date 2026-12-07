"""The documents an agent follows must stay true to the files next to them.

SKILL.md is loaded whole every time the skill runs and its description decides whether the skill is picked
at all, so both have a size limit. A path or script that a document names must exist, a reference document
must be reachable from SKILL.md, and the promises the documents make about every host (pptshow / ppthide,
ASCII-only sources) are checked where they can be read from the files.
"""

import os
from pathlib import Path
import re
import unittest
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
SKILL = (ROOT / 'SKILL.md').read_text(encoding='utf-8')
DOCS = [ROOT / 'SKILL.md'] + sorted((ROOT / 'references').glob('*.md'))
READMES = sorted(ROOT.glob('README*.md'))
# every document of the repository, also the ones GitHub shows (CONTRIBUTING.md, the issue templates)
EVERY_DOC = sorted(ROOT.glob('*.md')) + sorted((ROOT / 'references').glob('*.md')) + sorted((ROOT / 'dev').glob('*.md')) \
    + sorted((ROOT / '.github').rglob('*.md'))
# `scripts\html2ppt.ps1`, `assets/kit/themes.png`, [text](references/kit.md): a repository path as a document writes it
PATH = re.compile(r'`((?:references|assets|scripts|examples|dev)[\\/][^`\s]+)`|\]\(((?:\.\./)?(?:references|examples|assets)/[^)#\s]+)')
SCRIPT = re.compile(r'`(?:scripts[\\/])?([A-Za-z0-9_-]+\.(?:ps1|py))\b')


def slug(heading):
    """The anchor GitHub gives a heading: lower case, punctuation dropped, spaces to hyphens."""
    text = re.sub(r'[`*]', '', heading.strip().lower())
    text = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text)
    return re.sub(r'\s', '-', re.sub(r'[^\w\s-]', '', text))


def anchors(path):
    return {slug(m[1]) for m in re.finditer(r'^#{1,6}\s+(.+)$', path.read_text(encoding='utf-8'), re.M)}


class SkillFile(unittest.TestCase):
    def test_frontmatter_and_size(self):
        front = re.match(r'---\n(.*?)\n---\n', SKILL, re.S)
        self.assertTrue(front, 'SKILL.md starts with a frontmatter block')
        fields = dict(line.split(': ', 1) for line in front[1].splitlines())
        self.assertEqual(fields['name'], 'ppt-html')
        # the limit of the skill format; the description is what decides whether the skill is used
        self.assertLessEqual(len(fields['description']), 1024)
        self.assertNotIn('<', fields['description'])
        self.assertLessEqual(SKILL.count('\n'), 500, 'move detail into references/ instead of growing SKILL.md')

    def test_purpose_and_the_choice_of_builder_come_first(self):
        head = SKILL.split('\n## ')[:2]
        self.assertIn('scripts/portable_pptm.py', head[1])
        self.assertIn('html2ppt.ps1', head[1])
        self.assertIn('references/mac-powerpoint.md', head[1])

    def test_every_reference_is_listed(self):
        listing = SKILL.split('## 참고 파일')[1]
        for doc in (ROOT / 'references').glob('*.md'):
            self.assertIn(f'references/{doc.name}', listing, f'{doc.name} is not in the list of reference files')
            lines = doc.read_text(encoding='utf-8').count('\n')
            if lines > 150:
                self.assertTrue(re.search(r'(?m)^## 목차', doc.read_text(encoding='utf-8')),
                                f'{doc.name}: a long reference needs a table of contents')


class NamedFiles(unittest.TestCase):
    def test_paths_exist(self):
        missing = []
        for doc in DOCS + READMES:
            for m in PATH.finditer(doc.read_text(encoding='utf-8')):
                name = (m[1] or m[2]).replace('\\', '/').rstrip('.,:;')
                if any(c in name for c in '*<>…{') or name.startswith('dev/mac-lab') or name.startswith('dev/out'):
                    continue    # a pattern, a placeholder, or a folder of the mac-lab branch
                target = (doc.parent / name) if name.startswith('../') else (ROOT / name)
                if not target.exists():
                    missing.append(f'{doc.name}: {name}')
        self.assertEqual(missing, [])

    def test_links_are_spelled_as_the_files_are(self):
        # GitHub and Linux tell README.md from Readme.md. Windows and the usual Mac disk do not, so a link with
        # the wrong case works on the computer of whoever wrote it and is broken for everyone else.
        wrong = []
        for doc in EVERY_DOC:
            for m in re.finditer(r'\]\(([^)\s]+)\)', doc.read_text(encoding='utf-8')):
                link = unquote(m[1].split('#')[0])
                if not link or re.match(r'[A-Za-z][A-Za-z0-9+.-]*:', link):
                    continue    # a heading of the same document, or an address
                folder = doc.parent
                for part in Path(link).parts:
                    if part == '..':
                        folder = folder.parent
                    elif folder.is_dir() and part in os.listdir(folder):
                        folder = folder / part
                    else:
                        wrong.append(f'{doc.relative_to(ROOT).as_posix()}: {link}')
                        break
        self.assertEqual(wrong, [])

    def test_scripts_exist(self):
        have = {p.name for folder in ('scripts', 'scripts/lib', 'dev') for p in (ROOT / folder).iterdir()}
        missing = sorted({f'{doc.name}: {m[1]}' for doc in DOCS for m in SCRIPT.finditer(doc.read_text(encoding='utf-8'))
                          if m[1] not in have})
        self.assertEqual(missing, [])

    def test_links_into_the_mac_guide_hit_a_heading(self):
        have = anchors(ROOT / 'references' / 'mac-powerpoint.md')
        for doc in DOCS + READMES:
            for m in re.finditer(r'mac-powerpoint\.md#([^)\s]+)', doc.read_text(encoding='utf-8')):
                self.assertIn(m[1], have, f'{doc.name} links to a heading that is gone')
        own = (ROOT / 'references' / 'mac-powerpoint.md').read_text(encoding='utf-8')
        for m in re.finditer(r'\]\(#([^)\s]+)\)', own):
            self.assertIn(m[1], have)


class Promises(unittest.TestCase):
    def test_every_host_sends_the_show_and_hide_events(self):
        # modern-web.md: "pptshow / ppthide come in the modern engine, the classic engine, the web version and
        # the content block". A page that starts its loops on pptshow would stay dead where one is missing.
        for name in ('harness-tail-wv.txt', 'harness-tail-ppt.txt', 'harness-tail-web.txt', 'harness-native.txt'):
            text = (ROOT / 'assets' / name).read_text(encoding='utf-8')
            for event in ('pptshow', 'ppthide'):
                self.assertIn(f'"{event}"', text, f'{name} never sends {event}')

    def test_the_modern_engine_takes_the_way_to_the_host_before_the_page_runs(self):
        # At the top level of a script "var chrome = ..." is window.chrome, the object through which WebView2 lets
        # a page talk to PowerPoint. The block at the end of the page looked for window.chrome.webview only there,
        # after the scripts of the page: "ready" never arrived and the slide stayed a still picture in the show,
        # while every check in a browser passed (dev/show-cases/chrome-global runs it in a real show).
        head = (ROOT / 'assets' / 'harness-head-wv.txt').read_text(encoding='utf-8')
        tail = (ROOT / 'assets' / 'harness-tail-wv.txt').read_text(encoding='utf-8')
        self.assertIn('window.chrome.webview', head)
        self.assertIn('"__ihWv"', head, 'the block at the start of the page keeps the way to the host')
        self.assertIn('window.__ihWv', tail)
        self.assertNotIn('window.chrome', tail, 'the block at the end of the page runs after the scripts of the page')

    def test_sources_read_by_windows_powershell_are_ascii(self):
        # Windows PowerShell 5.1 reads a script without a byte order mark in the old code page of the PC.
        for pattern in ('scripts/*.ps1', 'scripts/lib/*.ps1', 'scripts/cs/*.cs', 'scripts/vba/*', 'dev/*.ps1'):
            for path in ROOT.glob(pattern):
                data = path.read_bytes()
                self.assertTrue(all(b < 128 for b in data), f'{path.relative_to(ROOT)} has a non-ASCII byte')

    def test_version_has_a_changelog_entry(self):
        version = (ROOT / 'VERSION').read_text(encoding='utf-8').split()[1]
        self.assertIn(f'\n## {version} ', (ROOT / 'CHANGELOG.md').read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
