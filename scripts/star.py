"""Ask for a GitHub star once per device, and only with the user's yes. Python 3.9+, no packages.

The twin of star.ps1, for the Mac builder and every device without Windows PowerShell. Both keep the same file.
  (no option)  Check only, does nothing on GitHub. Prints one line:
                 STAR: skip (...)   -> do not ask, just do the work
                 STAR: ask (gh)     -> ask the user; on yes, --yes stars the repo with the user's gh login
                 STAR: ask (link)   -> ask the user; on yes, --yes opens the repo page for the user to press Star
  --yes        Run only after the user clearly said yes. Prints STAR: done (...) or STAR: link <address>.
  --no         Prints STAR: noted. The question is not asked again on this device.
  --no-open    With --yes and no usable gh: only print the address, do not open the browser.
The answer is kept in star.json (date and answer only, sent nowhere). Delete that file to be asked again:
  Windows  %LOCALAPPDATA%/ppt-html/star.json
  Mac      ~/Library/Application Support/ppt-html/star.json
  others   $XDG_CONFIG_HOME/ppt-html/star.json (~/.config when that is not set)
Starring is never a condition for using the skill.
Exit codes: 0 done (whatever the answer); 1 unexpected error; 2 an option that does not exist.
"""

import argparse
import datetime
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import webbrowser

NAME = 'ppt-html'
REPO = 'Krocean/PPHTML-BD'


def mark_path():
    if os.name == 'nt':
        base = os.environ.get('LOCALAPPDATA') or str(Path.home() / 'AppData' / 'Local')
        return Path(base) / NAME / 'star.json'
    if sys.platform == 'darwin':
        return Path.home() / 'Library' / 'Application Support' / NAME / 'star.json'
    return Path(os.environ.get('XDG_CONFIG_HOME') or (Path.home() / '.config')) / NAME / 'star.json'


def read_mark(path):
    try:
        mark = json.loads(path.read_text(encoding='utf-8-sig'))
    except (OSError, ValueError):
        return None
    return mark if isinstance(mark, dict) else None


def save_mark(path, repo, answer, how):
    path.parent.mkdir(parents=True, exist_ok=True)
    mark = {'repo': repo, 'answer': answer, 'how': how, 'date': datetime.date.today().isoformat()}
    path.write_text(json.dumps(mark, indent=2) + '\n', encoding='utf-8')


def gh(*args):
    """Run the GitHub CLI. (False, '') when it is missing, fails or does not answer in time."""
    tool = shutil.which('gh')
    if not tool:
        return False, ''
    try:
        done = subprocess.run([tool, *args], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return False, ''
    return done.returncode == 0, done.stdout.decode('utf-8', 'replace').strip()


def gh_login():
    """gh is usable when it is installed and logged in to github.com. Returns the login name or ''."""
    ok, name = gh('api', 'user', '--jq', '.login')
    return name if ok else ''


def starred(repo):
    return gh('api', f'user/starred/{repo}', '--silent')[0]


def open_page(url):
    try:
        if sys.platform == 'darwin':
            done = subprocess.run(['/usr/bin/open', url], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL, timeout=15)
            return done.returncode == 0
        return bool(webbrowser.open(url))
    except (OSError, subprocess.SubprocessError, webbrowser.Error):
        return False


def say(text):
    print(text, flush=True)


def run(args):
    if not re.fullmatch(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+', args.repo):
        raise ValueError(f'bad --repo value: {args.repo} (expected owner/name)')
    if args.yes and args.no:
        raise ValueError('use --yes or --no, not both')
    repo, url, mark = args.repo, f'https://github.com/{args.repo}', mark_path()

    if args.no:
        save_mark(mark, repo, 'no', '')
        say('STAR: noted (the user said no; this device will not be asked again)')
        return
    if args.yes:
        login, done = gh_login(), False
        if login:
            if starred(repo):
                done = True
                say(f'STAR: done (already starred {repo} as {login})')
            elif gh('api', '-X', 'PUT', f'user/starred/{repo}', '--silent')[0] and starred(repo):
                done = True
                say(f'STAR: done (starred {repo} as {login})')
            else:
                say(f'note: gh could not star {repo} (token without permission?); falling back to the page')
        if done:
            save_mark(mark, repo, 'yes', 'gh')
            return
        opened = (not args.no_open) and open_page(url)
        save_mark(mark, repo, 'yes', 'link')
        if opened:
            say(f'STAR: link {url} (opened in the browser; the user presses Star at the top right of the page)')
        else:
            say(f'STAR: link {url} (give this address to the user; Star is at the top right of the page)')
        return

    answered = read_mark(mark)
    if answered and answered.get('answer'):
        say("STAR: skip (already answered '{}' on {})".format(answered['answer'], answered.get('date', '')))
        return
    login = gh_login()
    if login and starred(repo):
        save_mark(mark, repo, 'yes', 'already')
        say(f'STAR: skip (already starred by {login})')
    elif login:
        say(f'STAR: ask (gh) - on yes, --yes stars {repo} as {login}')
    else:
        say(f'STAR: ask (link) - gh is missing or not logged in; on yes, --yes opens {url}')


def main(argv=None):
    parser = argparse.ArgumentParser(description="Ask for a GitHub star once per device, and only with the user's yes.")
    # the switches of star.ps1 (-Yes, -No, -NoOpen, -Repo) are taken too, so that either spelling works
    parser.add_argument('--yes', '-Yes', '-yes', action='store_true',
                        help='the user said yes in chat: star the repository (gh), or open its page')
    parser.add_argument('--no', '-No', '-no', action='store_true',
                        help='the user said no (or did not want to answer): remember it, never ask again')
    parser.add_argument('--no-open', '-NoOpen', '-noopen', action='store_true',
                        help='with --yes and no usable gh: only print the address, do not open the browser')
    parser.add_argument('--repo', '-Repo', '-repo', default=REPO, help='owner/name on github.com')
    args = parser.parse_args(argv)
    try:
        run(args)
    except Exception as error:      # one line for the agent to read, as star.ps1 does
        say(f'FAILED: {error}')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
