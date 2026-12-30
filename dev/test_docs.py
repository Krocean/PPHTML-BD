"""The documents an agent follows stay true to the files next to them, and the sources that only Windows reads keep its rules.
Nothing is built here: no browser, no PowerPoint."""

import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path
from urllib.parse import unquote

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import pages  # noqa: E402
import pptm   # noqa: E402

REFERENCES = sorted((ROOT / 'references').glob('*.md'))
SHOWN = [ROOT / 'llms.txt', *sorted(ROOT.glob('*.md')), *REFERENCES, *sorted((ROOT / 'dev').glob('*.md')), *sorted((ROOT / '.github').rglob('*.md'))]


def text(path):
    return (ROOT / path).read_text(encoding='utf-8')


def code_free(path):
    """A document without its blocks of code."""
    return re.sub(r'(?ms)^```.*?^```$', '', text(path))


def anchors(path):
    """The anchors that GitHub gives to the headings: lower case, no punctuation, a hyphen for a space."""
    heads = (re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', re.sub('[`*]', '', m[1].strip().lower())) for m in re.finditer(r'(?m)^#{1,6}\s+(.+)$', code_free(path)))
    return {re.sub(r'\s', '-', re.sub(r'[^\w\s-]', '', head)) for head in heads}


def there(folder, name):
    """Is it there, spelled like this? Windows and most Macs do not mind the case of a name, GitHub and Linux do."""
    for part in name.split('/'):
        if part == '..':
            folder = folder.parent
        elif part not in ('', '.'):
            if not folder.is_dir() or part not in os.listdir(folder):
                return False
            folder /= part
    return True


class Documents(unittest.TestCase):
    def test_the_skill_file(self):
        head = re.match(r'---\n(.*?)\n---\n', text('SKILL.md'), re.S)
        fields = dict(line.split(': ', 1) for line in head[1].splitlines())
        self.assertEqual(fields['name'], 'ppt-html')
        self.assertLessEqual(len(fields['description']), 1024, 'the limit of the format')
        self.assertNotIn('<', fields['description'])
        self.assertLessEqual(text('SKILL.md').count('\n'), 500, 'it is loaded whole every time: details belong into references/')
        listing = text('SKILL.md').split('## 참고 파일')[1]
        for path in REFERENCES:
            self.assertIn(f'`references/{path.name}`', listing)
            if text(path).count('\n') > 150:
                self.assertIn('\n## 목차', text(path), f'{path.name} is long: it needs a table of contents')

    def test_what_they_name_exists(self):
        wrong = []
        for path in SHOWN:
            if path.name == 'CHANGELOG.md':
                continue                         # it tells of files that are gone
            for m in re.finditer(r'\]\(([^)\s]+)\)', code_free(path)):
                name, _, anchor = unquote(m[1]).partition('#')
                if re.match(r'[a-z][a-z0-9+.-]*:', name, re.I):
                    continue
                if name and not there(path.parent, name):
                    wrong.append(f'{path.name}: {name}')
                elif anchor and anchor not in anchors(path.parent / name if name else path):
                    wrong.append(f'{path.name}: no heading #{anchor} in {name or path.name}')
            for m in re.finditer(r'(?<![\w/])((?:references|assets|scripts|examples|dev)[\\/][\w\\/.*<>{}…-]*\w)', text(path)):
                name = m[1].replace('\\', '/')
                if not re.search('[*<>{…]|node_modules|/out$', name) and not there(ROOT, name):
                    wrong.append(f'{path.name}: {name}')
        self.assertEqual(wrong, [])

    def test_the_options_and_keys_they_name(self):
        for keys, part in zip((pptm.JOB, pptm.PAGE), re.split(r'(?m)^## ', text('references/job-file.md'))):
            self.assertEqual(set(re.findall(r'(?m)^\| `(\w+)` \|', part)), set(keys))
        self.assertEqual(set(re.findall(r'`(perf-[\w-]+)`', text('references/smooth.md'))), {name for name, *_ in pages.HEAVY})
        shown = subprocess.run([sys.executable, '-B', str(ROOT / 'scripts/pptm.py'), '--help'], capture_output=True, text=True, encoding='utf-8', env={**os.environ, 'PYTHONUTF8': '1'}).stdout
        for path in SHOWN:
            for line in re.findall(r'pptm\.(?:py|cmd)[^`\n|]*', text(path)) if path.name != 'CHANGELOG.md' else ():
                for option in re.findall(r'(?<=\s)--[a-z][a-z-]*', line):
                    self.assertTrue(option in shown or option in ('--style', '--name', '--no-nav', '--force', '--set', '--yes', '--no'), f'{path.name}: {option}')
        for path in REFERENCES:
            for block in re.findall(r'(?ms)^```json\n(.*?)^```$', text(path)):
                json.loads(block)

    def test_the_names_of_the_kit(self):
        kit = ''.join(text(p) for p in sorted((ROOT / 'assets/kit').glob('*')) if p.suffix in ('.css', '.js'))
        for path in (ROOT / 'SKILL.md', *REFERENCES):
            for name in set(re.findall(r'(?<![\w/-])(ph-[a-z][\w-]*\w|PH\.[a-zA-Z$]+)', text(path))):
                self.assertIn(name.replace('PH.', '') if name.startswith('PH.') else name, kit, f'{path.name}: {name}')
        listed = set(re.findall(r'`([a-z]+)`', text('references/kit.md').split('## 9.')[1].split('추천 구성')[0]))
        self.assertLessEqual({p.stem for p in (ROOT / 'assets/templates').glob('*.html')}, listed)

    def test_the_version(self):
        name, version, day = re.fullmatch(r'(\S+) (\d+\.\d+\.\d+) \((\d{4}-\d\d-\d\d)\)', text('VERSION').strip()).groups()
        self.assertEqual(re.search(r'(?m)^## (\S+) — (\S+)$', text('CHANGELOG.md')).groups(), (version, day))
        self.assertEqual(json.loads(text('.claude-plugin/marketplace.json'))['plugins'][0]['name'], name)


class Sources(unittest.TestCase):
    def test_what_windows_reads(self):
        """Windows PowerShell and cmd.exe read a file without a mark in the old code page of the PC."""
        for path in [p for pattern in ('scripts/*.ps1', 'scripts/*.cmd', 'dev/*.ps1', 'dev/vba/*') for p in ROOT.glob(pattern)]:
            self.assertTrue(path.read_bytes().isascii(), f'{path.name} is not plain ASCII')
        if os.name == 'nt':
            for path in [*ROOT.glob('scripts/*.ps1'), *ROOT.glob('dev/*.ps1')]:
                parse = f"$e = $null; [void][Management.Automation.Language.Parser]::ParseFile('{path}', [ref]$null, [ref]$e); $e | ForEach-Object {{ $_.Message }}"
                self.assertEqual(subprocess.run(['powershell', '-NoProfile', '-Command', parse], capture_output=True, text=True).stdout.strip(), '', path.name)

    def test_the_macros(self):
        """A line of VBA has at most 1000 characters or so; 64-bit Office wants PtrSafe; a Mac never sees a Windows function."""
        for path in (ROOT / 'dev/vba').iterdir():
            side = []                            # of each open #If: does a Mac read it?
            for n, line in enumerate(text(path).splitlines(), 1):
                where = f'{path.name}:{n}'
                self.assertLessEqual(len(line), 1000, where)
                word = line.strip().lower()
                if word.startswith('#if '):
                    side.append(word == '#if mac then')
                elif word.startswith('#else'):
                    side[-1] = not side[-1] if word == '#else' else side[-1]
                elif word.startswith('#end if'):
                    side.pop()
                if re.search(r'\bDeclare\b.*\b(Lib)\b', line):
                    self.assertRegex(line, r'\bDeclare PtrSafe\b', where)
                    self.assertTrue(side and not side[0], f'{where}: a Mac would read it')
            self.assertEqual(side, [], f'{path.name}: #If without #End If')

    def test_every_host_says_when_a_page_shows(self):
        """A page starts its loops on pptshow: where nobody sends it, it would stay dead."""
        for name in ('assets/js/page-tail.js', 'assets/js/block-shim.js'):
            for event in ('pptshow', 'ppthide'):
                self.assertRegex(text(name), rf"""['"]{event}['"]""", name)
        # the way to the Windows host is taken before the page runs: a page may have a global of its own named chrome
        self.assertIn('window.chrome', text('assets/js/page-head.js'))
        self.assertNotIn('window.chrome', text('assets/js/page-tail.js'))


if __name__ == '__main__':
    unittest.main()
