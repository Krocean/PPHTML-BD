"""pace.py COUNT SCALE LOG : turns the slides of a deck of stamped pages (decks.py, stamped) with the space bar. How long from the key until the page is seen, says
that it is shown, and has drawn? Written down for each slide; every ten slides also what the processes of the machine have used since."""
import re
import subprocess
import sys
import tempfile
import time
from statistics import median
from PIL import Image
count, scale, log = int(sys.argv[1]), float(sys.argv[2]), open(sys.argv[3], 'w'); tmp = tempfile.mktemp('.png'); C = 16 * scale
run = lambda *a: subprocess.run(a, capture_output=True, text=True, errors='replace').stdout        # noqa: E731

def stamp():
    """The six rows of squares: number, read, seen, shown, drawn, check."""
    x, y, w, h = round(40 * scale), round(400 * scale), round(24 * C), round(6 * C)
    run('screencapture', '-x', f'-R{x},{y},{w},{h}', '-t', 'png', tmp)
    im = Image.open(tmp).convert('RGB'); k = im.width / w; rows = [0] * 6
    for r in range(6):
        for c in range(24):
            p = im.getpixel((int((c + .5) * C * k), int((r + .5) * C * k)))
            if max(p) < 90: rows[r] |= 1 << c
            elif not (p[0] > 140 and p[1] < 110): return None
    a = 0xAAAAAA
    for v in rows[:5]: a ^= v
    return rows if a == rows[5] else None

used = {}
def load(when):
    sums = {}
    for line in run('ps', '-axo', 'rss=,time=,comm=').splitlines():
        try: rss, cpu, comm = line.split(None, 2)
        except ValueError: continue
        key = next((k for k in ('WebContent', 'WebKit.GPU', 'Networking', 'PowerPoint', 'WindowServer', 'screencapture', 'osascript', 'mds', 'kernel_task') if k in comm), 'others')
        s = sums.setdefault(key, [0, 0, 0]); s[0] += 1; s[1] += int(rss) / 1024; s[2] += sum(float(x) * 60 ** i for i, x in enumerate(reversed(re.split('[-:]', cpu))))
    now = time.time(); past = now - used.get('at', now) or 1
    print(when + ': ' + '; '.join(f'{k} {n} x, {mb:.0f} MB, {100 * max(0, s - used.get(k, s)) / past:.0f} %' for k, (n, mb, s) in sorted(sums.items()) if k in ('WebContent', 'WebKit.GPU', 'PowerPoint', 'WindowServer', 'others', 'kernel_task')),
          '|', run('sysctl', '-n', 'vm.swapusage').strip(), '|', run('memory_pressure', '-Q').strip().split('\n')[-1][-6:], flush=True)
    used.update({k: s for k, (n, mb, s) in sums.items()}, at=now)

load('slide 1'); ten = []; n, lost = 2, 0
while n <= count:
    time.sleep(.6); a = time.time(); run('osascript', '-e', 'tell application "System Events" to key code 49'); b = time.time(); s = None; looks = 0
    while time.time() - b < 30:
        s = stamp(); looks += 1
        if s and s[0] == n: break
        if s and s[0] == n - 1 and time.time() - b > 8: break
    c = time.time(); past = lambda t: (t - int(b * 1000) + (1 << 23)) % (1 << 24) - (1 << 23)        # noqa: E731
    if not s or s[0] != n:
        lost += 1; log.write(f'{n}: not there after {c - b:.1f} s, {looks} looks, seen {s and s[0]}\n'); log.flush()
        if lost > 4: break
        if s and s[0] > n: n = s[0] + 1
        elif not s: n += 1
        continue
    read, seen, shown, drawn = map(past, s[1:5]); ten.append((seen, shown, drawn, (c - b) * 1000))
    log.write(f'{n}: key {(b - a) * 1000:.0f} ms; read {read}, seen {seen}, shown {shown}, drawn {drawn}; on a photograph at {(c - b) * 1000:.0f} ({looks} looks)\n'); log.flush()
    if n % 10 == 0: load(f'slide {n}, of the last ten seen/shown/drawn/photographed after ' + '/'.join(f'{median(x):.0f}' for x in zip(*ten)) + f' ms, slowest drawn {max(x[2] for x in ten)}'); ten = []
    n += 1
print('lost:', lost)
