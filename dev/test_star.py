"""star.py asks for a star once per device, and stars only after a yes.

No test here reaches GitHub or opens a browser: gh is a stand-in on a PATH of its own, the answer file goes
to a temporary folder, and every --yes without the stand-in carries --no-open.
"""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
STAR = ROOT / 'scripts' / 'star.py'
ADDRESS = 'https://github.com/Krocean/PPHTML-BD'

# What star.py asks of gh, answered from state.json next to it; every call is written down.
STAND_IN = r'''
import json, os, sys
path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'state.json')
with open(path, encoding='utf-8') as f:
    state = json.load(f)
args = sys.argv[1:]
state['calls'].append(args)
code = 1
if args[:2] == ['api', 'user']:
    if state['login']:
        print(state['login'])
        code = 0
elif args[:3] == ['api', '-X', 'PUT']:
    if state['may_star']:
        state['starred'] = True
        code = 0
elif args[:1] == ['api'] and args[1].startswith('user/starred/'):
    code = 0 if state['starred'] else 1
with open(path, 'w', encoding='utf-8') as f:
    json.dump(state, f)
sys.exit(code)
'''


class Star(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name) / 'home'
        self.bin = Path(self.tmp.name) / 'bin'
        self.home.mkdir()
        self.bin.mkdir()

    def stand_in(self, login='tester', starred=False, may_star=True):
        (self.bin / 'gh.py').write_text(STAND_IN, encoding='utf-8')
        state = {'login': login, 'starred': starred, 'may_star': may_star, 'calls': []}
        (self.bin / 'state.json').write_text(json.dumps(state), encoding='utf-8')
        if os.name == 'nt':
            (self.bin / 'gh.cmd').write_text(f'@"{sys.executable}" "%~dp0gh.py" %*\r\n', encoding='ascii')
        else:
            tool = self.bin / 'gh'
            tool.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{self.bin / "gh.py"}" "$@"\n', encoding='utf-8')
            tool.chmod(0o755)

    def state(self):
        return json.loads((self.bin / 'state.json').read_text(encoding='utf-8'))

    def star(self, *args):
        env = dict(os.environ)
        path = [str(self.bin)]
        if os.name == 'nt':     # the stand-in is a .cmd file: Windows needs its own folder to run one
            path.append(str(Path(os.environ.get('SystemRoot', r'C:\Windows')) / 'System32'))
        env.update(PATH=os.pathsep.join(path), HOME=str(self.home), USERPROFILE=str(self.home),
                   LOCALAPPDATA=str(self.home / 'local'), XDG_CONFIG_HOME=str(self.home / 'config'))
        env.pop('GH_TOKEN', None)
        env.pop('GITHUB_TOKEN', None)
        done = subprocess.run([sys.executable, '-B', str(STAR), *args], cwd=str(self.home), env=env,
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
        return done.returncode, done.stdout.decode('utf-8', 'replace').strip()

    def mark(self):
        found = list(self.home.rglob('star.json'))
        if not found:
            return None
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].parent.name, 'ppt-html')
        return json.loads(found[0].read_text(encoding='utf-8'))

    def test_without_gh_it_asks_with_a_link_and_keeps_nothing(self):
        code, out = self.star()
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith('STAR: ask (link)'), out)
        self.assertIn(ADDRESS, out)
        self.assertIsNone(self.mark())

    def test_a_no_is_kept_and_not_asked_again(self):
        code, out = self.star('--no')
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith('STAR: noted'), out)
        mark = self.mark()
        self.assertEqual((mark['answer'], mark['repo']), ('no', 'Krocean/PPHTML-BD'))
        self.assertRegex(mark['date'], r'^\d{4}-\d{2}-\d{2}$')
        code, out = self.star()
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith("STAR: skip (already answered 'no'"), out)

    def test_a_yes_without_gh_gives_the_address(self):
        code, out = self.star('--yes', '--no-open')
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith(f'STAR: link {ADDRESS} (give this address'), out)
        self.assertEqual((self.mark()['answer'], self.mark()['how']), ('yes', 'link'))
        self.assertTrue(self.star()[1].startswith("STAR: skip (already answered 'yes'"))

    def test_the_check_only_reads_and_a_yes_stars_once(self):
        self.stand_in()
        code, out = self.star()
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith('STAR: ask (gh)'), out)
        self.assertIn('tester', out)
        self.assertIsNone(self.mark())
        self.assertFalse(any('PUT' in call for call in self.state()['calls']), 'the check must not star')
        code, out = self.star('--yes')
        self.assertEqual(code, 0)
        self.assertEqual(out, 'STAR: done (starred Krocean/PPHTML-BD as tester)')
        state = self.state()
        self.assertTrue(state['starred'])
        self.assertEqual(sum('PUT' in call for call in state['calls']), 1)
        self.assertIn(['api', '-X', 'PUT', 'user/starred/Krocean/PPHTML-BD', '--silent'], state['calls'])
        self.assertEqual((self.mark()['answer'], self.mark()['how']), ('yes', 'gh'))
        self.assertTrue(self.star()[1].startswith('STAR: skip'))

    def test_someone_who_starred_already_is_not_asked(self):
        self.stand_in(starred=True)
        code, out = self.star()
        self.assertEqual(code, 0)
        self.assertEqual(out, 'STAR: skip (already starred by tester)')
        self.assertEqual(self.mark()['how'], 'already')
        self.assertFalse(any('PUT' in call for call in self.state()['calls']))

    def test_a_gh_that_may_not_star_falls_back_to_the_address(self):
        self.stand_in(may_star=False)
        code, out = self.star('--yes', '--no-open')
        self.assertEqual(code, 0)
        self.assertIn('note: gh could not star', out)
        self.assertIn(f'STAR: link {ADDRESS}', out)
        self.assertEqual(self.mark()['how'], 'link')

    def test_a_gh_that_is_not_logged_in_counts_as_missing(self):
        self.stand_in(login='')
        self.assertTrue(self.star()[1].startswith('STAR: ask (link)'))

    def test_the_switches_of_the_powershell_script_work_too(self):
        code, out = self.star('-Yes', '-NoOpen', '-Repo', 'someone/else')
        self.assertEqual(code, 0)
        self.assertTrue(out.startswith('STAR: link https://github.com/someone/else'), out)
        self.assertEqual(self.mark()['repo'], 'someone/else')

    def test_mistakes_fail_and_keep_nothing(self):
        for args in (('--yes', '--no'), ('--repo', 'not a repository')):
            code, out = self.star(*args)
            self.assertEqual(code, 1, out)
            self.assertTrue(out.startswith('FAILED: '), out)
        self.assertIsNone(self.mark())


class BothScripts(unittest.TestCase):
    def test_the_two_scripts_say_the_same_lines(self):
        # an agent reads these words; the Windows and the Python script must not drift apart
        ps1 = (ROOT / 'scripts' / 'star.ps1').read_text(encoding='utf-8')
        py = STAR.read_text(encoding='utf-8')
        for line in ('STAR: skip (already answered', 'STAR: skip (already starred by', 'STAR: ask (gh)',
                     'STAR: ask (link)', 'STAR: done (already starred', 'STAR: done (starred', 'STAR: link ',
                     'STAR: noted', "'star.json'"):
            self.assertIn(line, ps1)
            self.assertIn(line, py)
        self.assertIn("'Krocean/PPHTML-BD'", ps1)
        self.assertIn("'Krocean/PPHTML-BD'", py)
        self.assertIn("'ppt-html'", ps1)
        self.assertIn("'ppt-html'", py)


if __name__ == '__main__':
    unittest.main()
