"""Asks for a GitHub star once per device, and gives it only after the user's yes. Prints one line for the agent to read.

  (no option)  only looks: STAR: skip (...) -> do not ask; STAR: ask (gh) or (link) -> ask the user
  --yes        after a clear yes: stars with the user's gh login (STAR: done), else opens the page (STAR: link)
  --no         after a no: this device is not asked again (STAR: noted)
  --no-open    with --yes: only prints the address
The answer and its date stay in star.json on this device and are sent nowhere; without the file the question comes again:
%LOCALAPPDATA%/ppt-html (Windows), ~/Library/Application Support/ppt-html (Mac), ~/.config/ppt-html (others).
A star is never a condition for using the skill."""

import argparse
import datetime
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import webbrowser

REPO = 'Krocean/PPHTML-BD'
PAGE = f'https://github.com/{REPO}'


def mark():
    if os.name == 'nt':
        base = os.environ.get('LOCALAPPDATA') or Path.home() / 'AppData/Local'
    elif sys.platform == 'darwin':
        base = Path.home() / 'Library/Application Support'
    else:
        base = os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config'
    return Path(base) / 'ppt-html' / 'star.json'


def keep(answer, how=''):
    mark().parent.mkdir(parents=True, exist_ok=True)
    mark().write_text(json.dumps({'repo': REPO, 'answer': answer, 'how': how, 'date': f'{datetime.date.today()}'}), encoding='utf-8')


def gh(*args):
    """What the GitHub CLI prints; None when it is missing, fails or does not answer in time."""
    try:
        done = subprocess.run([shutil.which('gh') or 'gh', 'api', *args], stdin=subprocess.DEVNULL, capture_output=True, timeout=30)
        return None if done.returncode else done.stdout.decode('utf-8', 'replace').strip()
    except (OSError, subprocess.SubprocessError):
        return None


def show():
    try:
        if sys.platform == 'darwin':
            return not subprocess.run(['/usr/bin/open', PAGE], capture_output=True, timeout=15).returncode
        return webbrowser.open(PAGE)
    except (OSError, subprocess.SubprocessError, webbrowser.Error):
        return False


def main(argv=None):
    parser = argparse.ArgumentParser(prog='pptm.py star', description="Asks for a GitHub star once per device, only with the user's yes.")
    answer = parser.add_mutually_exclusive_group()
    answer.add_argument('--yes', action='store_true', help='the user said yes: star the repository with gh, or open its page')
    answer.add_argument('--no', action='store_true', help='the user said no: do not ask on this device again')
    parser.add_argument('--no-open', action='store_true', help='with --yes: only print the address')
    args = parser.parse_args(argv)
    if args.no:
        keep('no')
        print('STAR: noted (the user said no; this device will not be asked again)')
        return 0
    if not args.yes:
        try:
            old = json.loads(mark().read_text(encoding='utf-8-sig'))
            return print(f"STAR: skip (already answered '{old['answer']}' on {old.get('date', '')})") or 0
        except (OSError, ValueError, KeyError, TypeError):
            pass
    login = gh('user', '--jq', '.login')
    has = bool(login) and gh(f'user/starred/{REPO}', '--silent') is not None
    if not args.yes:
        if has:
            keep('yes', 'already')
        print(f'STAR: skip (already starred by {login})' if has else f'STAR: ask (gh) - on yes, --yes stars {REPO} as {login}' if login
              else f'STAR: ask (link) - gh is missing or not logged in; on yes, --yes opens {PAGE}')
    elif has or login and gh('-X', 'PUT', f'user/starred/{REPO}', '--silent') is not None:
        keep('yes', 'gh')
        print(f'STAR: done ({"already starred" if has else "starred"} {REPO} as {login})')
    else:
        keep('yes', 'link')
        print(f'STAR: link {PAGE} ' + ('(give this address to the user' if args.no_open or not show() else '(opened in the browser') + '; Star is at the top right of the page)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
