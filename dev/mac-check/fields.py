"""What the browsers of this computer make of a page, as a note on the run. Temporary."""
import sys, os
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8")
sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../scripts')]
from pathlib import Path
import browser
from browser import Browser, ORIGIN
data = Path(sys.argv[1]).read_bytes()
found = [os.environ[k] for k in ('PPTHTML_BROWSER',) if os.environ.get(k)] or [None]
if sys.platform == 'win32':
    found = [p for p in (r'C:\Program Files\Google\Chrome\Application\chrome.exe', r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe') if os.path.exists(p)] or [None]
for path in found:
    if path: os.environ['PPTHTML_BROWSER'] = path
    with Browser() as b, b.tab(lambda url, _: ('text/html; charset=utf-8', data) if url == ORIGIN else None) as tab:
        tab.size(1280, 720, 1); tab.open(seconds=30); tab.run('new Promise(r=>setTimeout(r,2500))')
        print(f'::notice title=fields {sys.platform} {os.path.basename(path or "")}::' + tab.run('document.getElementById("say").textContent').replace('%', '%25').replace('\n', '%0A'))
