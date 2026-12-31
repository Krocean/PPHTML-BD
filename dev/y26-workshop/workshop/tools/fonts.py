#!/usr/bin/env python3
"""Fonts for a deck: only the glyphs the deck uses, as base64 woff2.

  fonts.py css <deck dir>                       deck.json "fonts" -> src/_fonts.css
  fonts.py outline '<font json>' 'TEXT' out.json   glyph outlines (for 3D letters, particles, SVG paths)
  fonts.py sheet out.html '<font json>' ...     specimen page

A font entry in deck.json:
  {"css": "Title", "google": "Noto Serif KR", "weight": 900}                 any Google font, static weight
  {"css": "Flex", "google": "Roboto Flex", "axes": "wdth,wght@25..151,100..1000"}   variable axes (Google css2 syntax)
  {"css": "Title", "noonnu": "tenada"}                                       npm @noonnu/<name> (678 Korean fonts)
  {"css": "Body", "npm": "pretendard", "file": "dist/web/static/woff2/Pretendard-Regular.woff2", "weight": 400}
Optional: "weight", "style" ("italic"), "text": "latin" | "all" (default) | the exact characters, "extra": more characters.
"""
import base64, hashlib, io, json, os, re, subprocess, sys, tarfile, tempfile, time, urllib.parse, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE / 'cache'
CACHE.mkdir(exist_ok=True)
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36'
ASCII = ''.join(chr(c) for c in range(0x20, 0x7f))
PUNCT = '“”‘’…–—·•×÷±→←↑↓↗↘©®™°′″№¹²³½¼¾≈≠≤≥∞€£¥₩§¶†‡«»‹›'


def get(url, ua=UA, tries=4):
    key = CACHE / ('g_' + hashlib.sha1((url + '|' + ua).encode()).hexdigest())
    if key.exists():
        return key.read_bytes()
    err = None
    for i in range(tries):
        try:
            data = urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': ua}), timeout=60).read()
            tmp = key.with_suffix('.%d' % os.getpid()); tmp.write_bytes(data); tmp.replace(key)
            return data
        except Exception as e:
            err = e
            if getattr(e, 'code', 0) == 400:
                break
            time.sleep(1.5 * (i + 1))
    raise SystemExit(f'font request failed: {url[:140]} : {err}')


def deck_chars(deck, only=None):
    """only: names of files or folders in src (an entry's "from"): the letters of the texts and not those of the program"""
    chars = set()
    for p in list((deck / 'src').rglob('*')) + [deck / 'deck.json']:
        if only and not any(str(p).startswith(str(deck / 'src' / o)) for o in only):
            continue
        if p.is_file() and p.suffix in ('.html', '.js', '.mjs', '.json', '.css', '.txt', '.svg') and not p.name.startswith('_'):
            if p.stat().st_size < 4_000_000:
                chars |= set(p.read_text(encoding='utf-8', errors='ignore'))
    return {c for c in chars if ord(c) >= 0x20 and not 0xe000 <= ord(c) <= 0xf8ff and not 0xfe00 <= ord(c) <= 0xfe0f and c != '​'}


def pick(entry, chars):
    t = entry.get('text', 'all')
    if t == 'latin':
        out = {c for c in chars if ord(c) < 0x250} | set(ASCII + PUNCT)
    elif t == 'all':
        out = set(chars) | set(ASCII + PUNCT)
    else:
        out = set(t)
    return ''.join(sorted(out | set(entry.get('extra', '')) | {' '}))


def npm_file(pkg, want=None):
    d = CACHE / ('npm_' + pkg.replace('/', '__'))
    if not (d / '.ok').exists():
        d.mkdir(exist_ok=True)
        meta = json.loads(get('https://registry.npmjs.org/' + pkg.replace('/', '%2f')))
        tgz = get(meta['versions'][meta['dist-tags']['latest']]['dist']['tarball'])
        with tarfile.open(fileobj=io.BytesIO(tgz)) as t:
            for m in t.getmembers():
                if m.isfile() and re.search(r'\.(woff2?|ttf|otf)$', m.name) and '..' not in m.name:
                    f = d / m.name.split('/', 1)[1].replace('/', '__')
                    f.write_bytes(t.extractfile(m).read())
        (d / '.ok').write_text('')
    files = sorted(f for f in d.iterdir() if f.name != '.ok')
    if want:
        hit = [f for f in files if f.name == want.replace('/', '__') or f.name.endswith(want.replace('/', '__'))]
        if not hit:
            raise SystemExit(f'{pkg}: no file {want}. It has: ' + ', '.join(f.name.replace("__", "/") for f in files[:40]))
        return hit[0]
    if not files:
        raise SystemExit(f'{pkg}: no font file inside')
    files.sort(key=lambda f: (f.suffix != '.woff2', f.name))
    return files[0]


def source_file(entry):
    if 'noonnu' in entry:
        return npm_file('@noonnu/' + entry['noonnu'], entry.get('file'))
    if 'npm' in entry:
        return npm_file(entry['npm'], entry.get('file'))
    return None


def google_css(entry, text, ua=UA):
    fam = urllib.parse.quote_plus(entry['google'])
    ital = entry.get('style') == 'italic'
    if entry.get('axes'):
        ax = entry['axes']
    elif entry.get('weight') and entry['weight'] != 400 or ital:
        w = entry.get('weight', 400)
        ax = f'ital,wght@1,{w}' if ital and w != 400 else 'ital@1' if ital else f'wght@{w}'
    else:
        ax = ''
    return get(f'https://fonts.googleapis.com/css2?family={fam}{":" + ax if ax else ""}&text={urllib.parse.quote(text, safe="")}', ua).decode()


def urange(cps):
    cps = sorted(cps); out = []; i = 0
    while i < len(cps):
        j = i
        while j + 1 < len(cps) and cps[j + 1] == cps[j] + 1:
            j += 1
        out.append(f'U+{cps[i]:X}' if i == j else f'U+{cps[i]:X}-{cps[j]:X}'); i = j + 1
    return ', '.join(out)


def subset(path, text, weight=400):
    """A variable font is fixed at its weight. Windows refused one of them (its STAT table names an axis that the font does not have) and showed another font instead"""
    from fontTools import subset as ss
    from fontTools.ttLib import TTFont
    f = TTFont(path, fontNumber=0) if path.suffix == '.ttc' else TTFont(path)
    key = CACHE / ('s_' + hashlib.sha1((str(path) + '|' + text + (f'|{weight}' if 'fvar' in f else '')).encode()).hexdigest() + '.woff2')
    cmap = f.getBestCmap()
    if not key.exists():
        o = ss.Options(); o.flavor = 'woff2'; o.layout_features = ['*']; o.name_IDs = [0, 1, 2, 13, 14]; o.notdef_outline = True; o.hinting = False
        s = ss.Subsetter(o); s.populate(text=text); s.subset(f)
        if 'fvar' in f:
            from fontTools.varLib import instancer
            if 'STAT' in f:
                del f['STAT']
            f = instancer.instantiateVariableFont(f, {a.axisTag: weight if a.axisTag == 'wght' else a.defaultValue for a in f['fvar'].axes})
        tmp = key.with_suffix('.%d' % os.getpid()); f.flavor = 'woff2'; f.save(tmp); tmp.replace(key)
    return key.read_bytes(), cmap


def css(deck):
    cfg = json.loads((deck / 'deck.json').read_text(encoding='utf-8'))
    chars = deck_chars(deck)
    hangul = {c for c in chars if '가' <= c <= '힣'}
    out, report = [], []
    for e in cfg.get('fonts', []):
        text = pick(e, deck_chars(deck, e['from']) if e.get('from') else chars); name = e['css']; w = e.get('weight', 400); st = e.get('style', 'normal'); size = 0
        if 'google' in e:
            faces = 0; got = set()
            for i in range(0, len(text), 420):
                sheet = google_css(e, text[i:i + 420])
                for face in re.findall(r'@font-face\s*{[^}]*}', sheet):
                    url = re.search(r'url\((https:[^)]+)\)', face)[1]
                    data = get(url); size += len(data); faces += 1
                    rng = re.search(r'unicode-range:\s*([^;]+);', face)
                    r = re.search(r'font-weight:\s*([^;]+);', face); wd = r[1].strip() if r else str(w)
                    sd = re.search(r'font-stretch:\s*([^;]+);', face)
                    if rng:
                        for part in rng[1].split(','):
                            a, _, b = part.strip()[2:].partition('-')
                            got |= set(range(int(a, 16), int(b or a, 16) + 1))
                    out.append(f"@font-face{{font-family:'{name}';font-style:{st};font-weight:{wd};" + (f'font-stretch:{sd[1].strip()};' if sd else '') +
                               f"font-display:block;src:url(data:font/woff2;base64,{base64.b64encode(data).decode()}) format('woff2');" + (f'unicode-range:{rng[1].strip()};' if rng else '') + '}')
            missing = {c for c in hangul if ord(c) not in got} if e.get('text', 'all') == 'all' and got else set()
        else:
            data, cmap = subset(source_file(e), text, w); size = len(data)
            missing = {c for c in hangul if ord(c) not in cmap} if e.get('text', 'all') == 'all' else set()
            have = [ord(c) for c in text if ord(c) in cmap]
            out.append(f"@font-face{{font-family:'{name}';font-style:{st};font-weight:{w};font-display:block;src:url(data:font/woff2;base64,{base64.b64encode(data).decode()}) format('woff2');unicode-range:{urange(have)};}}")
        report.append(f"{name}: {e.get('google') or e.get('noonnu') or e.get('npm')} {w}{' italic' if st == 'italic' else ''} {len(text)} chars {size / 1024:.0f} KB" + (f"  NO GLYPH FOR: {''.join(sorted(missing))[:60]}" if missing else ''))
    (deck / 'src' / '_fonts.css').write_text('\n'.join(out), encoding='utf-8')
    print('\n'.join(report))


def outline(entry, text, out):
    """units: em = 1, y up. Every glyph: {ch, adv, d: [["M",x,y],["L",x,y],["Q",cx,cy,x,y],["C",..],["Z"]]}"""
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    if 'google' in entry:
        sheet = google_css(entry, ''.join(sorted(set(text))), 'curl/8')
        f = TTFont(io.BytesIO(get(re.search(r'url\((https:[^)]+)\)', sheet)[1], 'curl/8')))
    else:
        f = TTFont(source_file(entry))
    gs, cmap, upm = f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm
    os2 = f['OS/2']; res = {'ascent': f['hhea'].ascent / upm, 'descent': f['hhea'].descent / upm, 'cap': getattr(os2, 'sCapHeight', 0) / upm, 'glyphs': []}
    r = lambda v: round(v / upm, 5)
    for ch in text:
        g = cmap.get(ord(ch))
        if g is None:
            print('no glyph for', repr(ch)); continue
        pen = DecomposingRecordingPen(gs); gs[g].draw(pen); d = []
        for op, a in pen.value:
            if op == 'moveTo': d.append(['M', r(a[0][0]), r(a[0][1])])
            elif op == 'lineTo': d.append(['L', r(a[0][0]), r(a[0][1])])
            elif op == 'qCurveTo':
                pts = list(a)
                if pts[-1] is None:
                    pts = pts[:-1]; s = ((pts[0][0] + pts[-1][0]) / 2, (pts[0][1] + pts[-1][1]) / 2); d.append(['M', r(s[0]), r(s[1])]); pts.append(s)
                for i in range(len(pts) - 1):
                    c = pts[i]; e = pts[i + 1] if i == len(pts) - 2 else ((c[0] + pts[i + 1][0]) / 2, (c[1] + pts[i + 1][1]) / 2)
                    d.append(['Q', r(c[0]), r(c[1]), r(e[0]), r(e[1])])
            elif op == 'curveTo': d.append(['C'] + [r(v) for p in a for v in p])
            elif op in ('closePath', 'endPath'): d.append(['Z'])
        res['glyphs'].append({'ch': ch, 'adv': r(gs[g].width), 'd': d})
    Path(out).write_text(json.dumps(res, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print(f'{out}: {len(res["glyphs"])} glyphs')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'css':
        css(Path(sys.argv[2]).resolve())
    elif cmd == 'outline':
        outline(json.loads(sys.argv[2]), sys.argv[3], sys.argv[4])
    else:
        print(__doc__)
