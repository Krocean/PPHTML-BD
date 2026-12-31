"""places.py : do circle and lantern of the pages (deck/src/pages.js) stand where the scenes (scenes/pNN) have them?  $Y/bl/bin/python places.py
Reads both, changes nothing. A number that the scene works out itself (page 11) is left out: look at the picture there."""
import re
from pathlib import Path
Y = Path(__file__).resolve().parents[1]; pages = (Y / 'deck/src/pages.js').read_text(encoding='utf-8'); bad = 0
for n in range(1, 14):
    f = Y / f'scenes/p{n:02d}' / ('sea.py' if n == 13 else f'p{n:02d}.py'); s = f.read_text(encoding='utf-8') if f.exists() else ''
    m = re.search(rf'page\({n}, \{{ circle: \[([^\]]+)\], flame: \[([^\]]+)\]', pages); mine = [[float(x) for x in g.split(',')] for g in m.groups()]
    for name, have in (('CIRCLE', mine[0]), ('FLAME', mine[1][:2])):
        w = re.search(rf'^\s*(?:.*;\s*)?{name} *= *\(([\d., ]+)\)', s, re.M)
        if not w: print(f'page {n}: {name} is not a plain number in {f.name}'); continue
        want = [float(x) for x in w[1].split(',')]; far = max(abs(a - b) for a, b in zip(have, want)); note = ' (page 13 shows its flame itself)' if n == 13 and name == 'FLAME' else ''
        if far > 1 and not note: bad += 1; print(f'page {n}: {name} is {have} here and {want} in {f.name}')
print('all others agree' if bad else 'all agree')
