#!/usr/bin/env python3
"""The look of a reference, as a theme of the design kit.

  python3 pptm.py style https://example.com            a web page, HTML files, a presentation or a picture: how it looks
                                                       is measured and written to the folder style-<name>
  python3 pptm.py style --set accent=#E11D48 radius=8  a theme from values alone
  python3 pptm.py style style-x --set bg=#0B1020       what was measured, with some values changed

In the folder: theme-<name>.css (for the pages), design.md (the look in words: a draft to correct), style.json (what was
measured), pictures of the reference, preview.png (the kit in this theme).

Values: bg surface ink accent good bad warn (#RRGGBB) - colors ("#0EA5A4,#F59E0B", for charts) - display body (fonts, "Inter,
Pretendard") - displayWeight strongWeight (100-900) - tracking (em) - radius (px) - buttonRadius (px or pill) - shadow (soft,
lift, border, none) - button (accent, ink) - labelCase (none, uppercase)
"""

import argparse
import base64
import colorsys
import datetime
import json
import math
import re
import shutil
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fonts                                        # noqa: E402
import page_prep                                    # noqa: E402
import web                                          # noqa: E402
from browser import ORIGIN, Browser, BrowserError, Tool     # noqa: E402
from deck import ASSETS, A, P, PT, R, Deck, kid, kids       # noqa: E402
from pages import Page                              # noqa: E402

VALUES = {'bg', 'surface', 'ink', 'accent', 'good', 'bad', 'warn', 'colors', 'display', 'body', 'displayWeight', 'strongWeight', 'tracking', 'radius', 'buttonRadius',
          'shadow', 'button', 'labelCase'}
WHITE, BLACK = '#FFFFFF', '#000000'


# ---------------------------------------------------------------- colours

def rgb(text):
    m = re.fullmatch(r'#?([0-9a-f]{6}|[0-9a-f]{3})', str(text or '').strip(), re.I)
    return tuple(int(h, 16) for h in (re.findall('..', m[1]) if len(m[1]) == 6 else [c * 2 for c in m[1]])) if m else None


def name_of(colour):
    return '#%02X%02X%02X' % tuple(max(0, min(255, round(v))) for v in colour)


def mix(a, b, t):
    return name_of([p + (q - p) * t for p, q in zip(rgb(a), rgb(b))])


def light(c):
    r, g, b = (v / 12.92 if v <= .03928 else ((v + .055) / 1.055) ** 2.4 for v in (x / 255 for x in rgb(c)))
    return .2126 * r + .7152 * g + .0722 * b


def contrast(a, b):
    low, high = sorted((light(a), light(b)))
    return (high + .05) / (low + .05)


def vivid(c):
    return (max(rgb(c)) - min(rgb(c))) / max(1, *rgb(c))


def near(a, b):
    """Would the two be hard to tell apart in a chart?"""
    far = math.dist(rgb(a), rgb(b))
    turn = abs(colorsys.rgb_to_hsv(*rgb(a))[0] - colorsys.rgb_to_hsv(*rgb(b))[0]) * 360
    return far < 48 or vivid(a) > .3 and vivid(b) > .3 and min(turn, 360 - turn) < 16 and far < 110


def shade(c, a):
    return 'rgba(%d,%d,%d,%s)' % (*rgb(c), f'{a:g}')


# ---------------------------------------------------------------- the theme

def number(value, low, high):
    return max(low, min(high, float(re.sub(r'(px|em)$', '', str(value)))))


def theme(s):
    """The whole theme from a few values (all may be missing): (tokens, notes, dark)."""
    notes = []

    def colour(key, other):
        return name_of(rgb(s[key])) if rgb(s.get(key)) else other
    bg = colour('bg', WHITE)
    dark = light(bg) < .2
    ink = colour('ink', plain := '#F2F4F7' if dark else '#111827')
    if contrast(ink, bg) < 4.5 and ink != plain:
        notes.append(f'text colour {ink} has too little contrast on {bg} ({contrast(ink, bg):.1f}:1): {plain} is used instead')
        ink = plain
    accent = colour('accent', '#7C8CFF' if dark else '#2563EB')
    if contrast(accent, bg) < 1.6:
        notes.append(f'accent {accent} is hard to see on {bg} ({contrast(accent, bg):.1f}:1)')
    surface = colour('surface', mix(bg, WHITE, .06) if dark else WHITE)
    ink2, line, soft = mix(ink, bg, .34), mix(ink, bg, .82 if dark else .87), .8 if dark else .88
    if contrast(ink2, bg) < 4:
        notes.append('secondary text is light on this background: keep it for short labels only')
    on_accent = WHITE if contrast(accent, WHITE) >= contrast(accent, '#111111') else '#111111'
    deep, steps = accent, 0
    while contrast(deep, bg) < 4.5 and steps < 14:
        deep, steps = mix(deep, ink, .12), steps + 1
    if not dark and not steps:
        deep = mix(accent, BLACK, .14)
    chart = [accent]
    for c in [*s.get('colors', ()), *(('#2DD4BF', '#FBBF24', '#A78BFA', '#F87171', '#94A3B8', '#4ADE80', '#F472B6') if dark else
                                      ('#0EA5A4', '#F59E0B', '#8B5CF6', '#EF4444', '#64748B', '#22C55E', '#EC4899'))]:
        if len(chart) < 6 and rgb(c) and contrast(c, surface) >= 1.35 and not any(near(c, e) for e in chart):
            chart.append(name_of(rgb(c)))
    weight, strong = (round(number(s.get(k) or d, low, 900) / 100) * 100 for k, d, low in (('displayWeight', 700, 100), ('strongWeight', 600, 400)))
    tracking = number(s['tracking'] if s.get('tracking') not in (None, '') else -.01 if weight < 500 else -.02, -.06, .1)
    radius = round(number(s['radius'] if s.get('radius') not in (None, '') else 14, 0, 36))
    small = round(radius * .6)
    button = s.get('buttonRadius')
    button = '999px' if button == 'pill' else f'{small}px' if button in (None, '') else f'{round(number(button, 0, 60))}px'
    kind, under, edge = s.get('shadow') or ('border' if dark else 'soft'), BLACK if dark else ink, '0 solid transparent'
    shadow = {'none': '0 0 0 0 transparent', 'border': '0 0 0 0 transparent', 'lift': f'0 1px 2px {shade(under, .1)}, 0 6px 16px -6px {shade(under, .22)}',
              'soft': f'0 0 0 1px {shade(ink, .06)}, 0 2px 6px -2px {shade(under, .14)}'}[kind]
    if kind == 'border' or kind == 'none' and surface == bg:
        edge = f'1px solid {line}'
    upper = s.get('labelCase') == 'uppercase'
    t = {'bg': bg, 'bg2': mix(bg, WHITE, .035) if dark else mix(bg, ink, .045), 'surface': surface, 'ink': ink, 'ink2': ink2, 'ink3': mix(ink, bg, .56), 'line': line,
         'accent': accent, 'accent-ink': on_accent, 'accent-soft': mix(accent, bg, soft), 'accent-deep': deep}
    for key, own in zip(('good', 'bad', 'warn'), ('#4ADE80', '#F87171', '#FBBF24') if dark else ('#15803D', '#DC2626', '#B45309')):
        t[key] = colour(key, own)
        t[key + '-soft'] = mix(t[key], bg, soft)
    t.update({f'c{i + 1}': chart[min(i, len(chart) - 1)] for i in range(6)})
    pressed = (ink, bg) if s.get('button') == 'ink' else (accent, on_accent)
    fallback = '"Pretendard", sans-serif'
    t.update({'hover': shade(ink, .07 if dark else .05), 'hover2': shade(ink, .12 if dark else .09), 'press': pressed[0], 'press-ink': pressed[1],
              'display': s.get('display') or fallback, 'display-weight': str(weight), 'display-tracking': f'{round(tracking, 3):g}em' if abs(tracking) >= .0005 else '0',
              'body': s.get('body') or fallback, 'strong-weight': str(strong), 'label-tracking': '0.08em' if upper else '0.04em', 'label-case': 'uppercase' if upper else 'none',
              'radius': f'{radius}px', 'radius-s': f'{small}px', 'radius-btn': button, 'card-border': edge, 'shadow': shadow,
              'shadow-pop': f'0 0 0 1px {shade(ink, .08)}, 0 12px 28px -8px {shade(under, .7 if dark else .28)}'})
    return t, notes, dark


def stack(wanted, maker, notes, serif=False):
    """A font stack that can go into the pages: what is wanted and there, a family with Hangul, the general one."""
    kept, hangul = [], False
    for name in dict.fromkeys(n.strip('"\' ').replace('_', ' ') for n in wanted):
        low = name.lower()
        if not low or low in fonts.GENERIC or low.startswith('+m') or low.endswith(' fallback'):
            continue
        serif = serif or bool(re.search('serif|myeongjo|명조|batang|바탕|times|georgia|garamond|playfair|didot|bodoni|mincho', low)) and 'sans' not in low
        faces = fonts.packed().get(low) or maker.installed(low)
        if any(f['free'] for f in faces) or low in fonts.BOTH or low in fonts.ONE:
            kept.append(name)
            hangul = hangul or any(f['hangul'] for f in faces)
            if len(kept) == 2:
                break
        elif not kept:
            notes.append(f'{name}: ' + ('its licence does not let it be embedded' if faces else 'neither on this computer nor in assets/fonts') + ', so it is replaced')
    spare = 'Noto Serif KR' if serif else 'Pretendard'
    if not hangul and spare not in kept:
        kept.append(spare)
    return ', '.join(f'"{n}"' for n in kept) + (', serif' if serif else ', sans-serif')


# ---------------------------------------------------------------- reading a reference: s gets values, d what design.md says, raw the lines of its appendix

def top(counter, count=6):
    return ', '.join(str(k) for k, _ in counter.most_common(count)) or '-'


def strongest(colours, bg, least, share):
    """The text colour: the strongest of the greys that carry a fair share of the text (the most used one is often that of descriptions)."""
    most = max(colours.values(), default=0)
    good = [(contrast(c, bg), c) for c, w in colours.items() if rgb(c) and w >= most * share and vivid(c) < .5]
    return max((g for g in good if g[0] >= least), default=(0, None))[1]


# A bot check, a refusal or an empty screen is measured like any page, and would be taken for the look of the site.
STANDS_IN = re.compile(r'just a moment|verif(?:y|ying) (?:that )?you are (?:a )?human|checking your browser|attention required|access (?:to this page has been )?denied|have permission to access|'
                       r'you have been blocked|request (?:was |has been )?blocked|(?:are you|not) a robot|unusual traffic|captcha|enable javascript and cookies|pardon our interruption|'
                       r'security check|403 forbidden|error 1020', re.I)
SCREEN = '''(()=>{const n=performance.getEntriesByType("navigation")[0]||{},t=document.body?document.body.innerText||"":"";
return{status:n.responseStatus||0,at:location.href,title:document.title,text:t.replace(/\\s+/g," ").slice(0,1500),size:t.replace(/\\s+/g,"").length}})()'''


def not_the_site(tab):
    seen = tab.run(SCREEN)
    word = seen['size'] < 1500 and STANDS_IN.search(seen['title'] + ' | ' + seen['text'])
    return ('no page came from the server' if seen['at'].startswith('chrome-error:') else f'the server answered with HTTP {seen["status"]}' if seen['status'] >= 400
            else f'it says "{word[0]}"' if word else 'it shows almost no text' if seen['size'] < 60 else '')


def from_pages(sources, browser, out, s, d, raw, notes):
    measure = (ASSETS / 'tools/style.js').read_text(encoding='utf-8')
    count, found = {k: Counter() for k in ('bg', 'text', 'vivid', 'fonts', 'sizes', 'radius', 'shadows', 'borders')}, []
    stacks = {}
    for n, source in enumerate(sources, 1):
        with browser.tab() as tab:
            tab.size(1280, 720, 1)
            tab.open(source if page_prep.is_web(source) else Path(source).resolve().as_uri(), 40)
            time.sleep(1.8)
            why = page_prep.is_web(source) and not_the_site(tab)
            if why:             # a page that draws itself by script, or a check that passes by itself, may only need longer
                time.sleep(6)
                why = not_the_site(tab)
            if why:
                notes.append(f'{source} did not give its real page ({why}): these values describe that screen, NOT the site. Save the site as a picture in a browser and give that, or set the values with --set')
            one = json.loads(tab.run(measure))
            (out / f'ref_{n:02}.png').write_bytes(tab.picture(kind='png'))
        for key, counter in count.items():
            for x in one[key]:
                counter[x['v']] += x['w']
        stacks.update({x['v']: x['x'] for x in reversed(one['fonts']) if x.get('x')})
        found.append(one)
    head = next((f['h1'] or f['largest'][0] for f in found if f['h1'] or f['largest']), None)
    text = next((f['body'] for f in found if f['body']), None)
    buttons, cards = ([x for f in found for x in f[k]] for k in ('buttons', 'cards'))
    s['bg'] = bg = Counter(f['pageBg'] for f in found).most_common(1)[0][0]
    # the colour of the largest heading when it is a strong one
    s['ink'] = head['c'] if head and rgb(head['c']) and contrast(head['c'], bg) >= 7 else strongest(dict(count['text'].most_common(8)), bg, 4.5, .2)
    faces = Counter(c['bg'] for c in cards if c['bg'] and c['bg'] != bg).most_common(1)
    if faces and faces[0][1] > 1:
        s['surface'] = faces[0][0]
    bright = [c for c, _ in count['vivid'].most_common(12) if contrast(c, bg) >= 1.6]
    coloured = [b['bg'] for b in buttons if b['bg'] and vivid(b['bg']) >= .25]
    if sum(1 for b in buttons if b['bg'] and vivid(b['bg']) < .25 and contrast(b['bg'], bg) >= 4.5) > len(coloured):
        s['button'] = 'ink'
    s['accent'], s['colors'] = Counter(coloured).most_common(1)[0][0] if coloured else next(iter(bright), None), bright
    if head:
        s['displayWeight'] = {'bold': 700, 'normal': 400}.get(head['w']) or int(head['w'])
        if str(head['ls']).endswith('px'):
            s['tracking'] = round(float(head['ls'][:-2]) / head['px'], 3)
    body = text['f'] if text else next(iter(count['fonts']), '')
    families = [stacks.get(f, f).split(',') if f else [] for f in (head['f'] if head else body, body)]
    corner = Counter(c['r'] for c in cards).most_common(1) or [(float(k[:-2]), 1) for k, _ in count['radius'].most_common(4) if k != 'pill'][:1]
    if corner:
        s['radius'] = corner[0][0]
    if buttons:
        s['buttonRadius'] = 'pill' if sum(b['pill'] for b in buttons) * 2 > len(buttons) else Counter(b['r'] for b in buttons).most_common(1)[0][0]
    if cards:
        deep = [re.search(r'(?:-?[\d.]+px\s+){2}([\d.]+)px', c['sh']) for c in cards if c['sh']]
        s['shadow'] = (('lift' if deep[0] and float(deep[0][1]) >= 12 else 'soft') if len(deep) * 2.5 > len(cards)
                       else 'border' if sum(bool(c['bd']) for c in cards) * 2.5 > len(cards) else 'none')
    if max(f['upperShare'] for f in found) > .03:
        s['labelCase'] = 'uppercase'
    d.update(DISPLAY_SIZE=f'{head["px"]:.0f}px' if head else '-', BODY_SIZE=f'{text["px"]:.0f}px' if text else '-', M_BG=top(count['bg']), M_TEXT=top(count['text']), M_VIVID=', '.join(bright[:6]) or '-',
             M_FONTS=top(count['fonts'], 5), M_SIZES=top(count['sizes'], 8), M_RADIUS=top(count['radius'], 5), M_SHADOW=top(count['shadows'], 2), M_BORDER=top(count['borders'], 3),
             M_PAD=top(Counter(c['p'] for c in cards), 1), M_VIEW='1280 x 720 px')
    raw += [f'{k:<16} {top(v, 10)}' for k, v in count.items()]
    raw += [f'button           bg {b["bg"]} text {b["c"]} radius {b["r"]}px height {b["h"]}px weight {b["w"]}' for b in buttons[:4]]
    raw += [f'card             bg {c["bg"]} radius {c["r"]}px border [{c["bd"]}] padding {c["p"]}px size {c["w"]}x{c["h"]}{" shadow" if c["sh"] else ""}' for c in cards[:4]]
    raw += [f'{word:<16} {t["px"]}px weight {t["w"]} font {t["f"]} line {t["lh"]} colour {t["c"]}' for word, t in (('largest heading', head), ('running text', text)) if t]
    raw += [f'css variable     {k}: {v}' for f in found for k, v in list(f['vars'].items())[:24]]
    return found, families


def from_deck(path, out, s, d, raw, notes):
    """From the parts of the file, not from a running PowerPoint: what its slides say themselves, and what they get from layout, master and theme."""
    deck = Deck(path)
    count = {k: Counter() for k in ('bg', 'text', 'fill', 'line', 'radius', 'titleFont', 'bodyFont', 'titleSize', 'bodySize')}
    sizes, boxes, shadows, bold = {}, 0, 0, Counter()

    def parts(slide):
        layout = deck.linked(slide, R + '/slideLayout')
        master = deck.linked(layout, R + '/slideMaster')
        return [slide, layout, master]

    def elements(node):
        return [n for n in node.childNodes if n.nodeType == 1] if node else []
    master = parts(deck.slides[0])[2]
    look = deck.dom(deck.linked(master, R + '/theme')).documentElement
    scheme = {c.localName: '#' + (elements(c)[0].getAttribute('lastClr') or elements(c)[0].getAttribute('val')) for c in elements(kid(look, A, 'themeElements', 'clrScheme'))}
    swap = kid(deck.dom(master).documentElement, P, 'clrMap')
    given = {}
    for place, key in (('majorFont', '+mj'), ('minorFont', '+mn')):
        node = kid(look, A, 'themeElements', 'fontScheme', place)
        given[key + '-lt'] = kid(node, A, 'latin').getAttribute('typeface')
        given[key + '-ea'] = kid(node, A, 'ea').getAttribute('typeface') or next((f.getAttribute('typeface') for f in kids(node, A, 'font') if f.getAttribute('script') == 'Hang'), '')

    def colour(node):
        """Of a fill or a line: "#RRGGBB", or None."""
        for c in elements(node):
            key = c.getAttribute('val')
            value = {'srgbClr': '#' + key, 'sysClr': '#' + c.getAttribute('lastClr'), 'schemeClr': scheme.get(swap.getAttribute(key) or key)}.get(c.localName)
            if not rgb(value):
                continue
            for m in elements(c):
                v = int(m.getAttribute('val') or 0) / 1e5
                if m.localName == 'alpha' and v < .5:
                    return None
                if m.localName in ('lumMod', 'lumOff'):
                    h, bright, sat = colorsys.rgb_to_hls(*(x / 255 for x in rgb(value)))
                    value = name_of([x * 255 for x in colorsys.hls_to_rgb(h, min(1, bright * v if m.localName == 'lumMod' else bright + v), sat)])
                elif m.localName in ('shade', 'tint'):
                    value = mix(BLACK if m.localName == 'shade' else WHITE, value, v)
            return name_of(rgb(value))
        return None

    def styles(shape, where):
        """Where the text of a shape gets what it does not say itself."""
        ph = next(iter(shape.getElementsByTagNameNS(P, 'ph')), None)
        kind = ph.getAttribute('type') if ph else ''
        same = [shape]
        for part in where[1:] if ph else ():
            same += [o for o in deck.dom(part).getElementsByTagNameNS(P, 'sp') for q in o.getElementsByTagNameNS(P, 'ph')
                     if (q.getAttribute('idx') == ph.getAttribute('idx') if ph.getAttribute('idx') and part == where[1] else q.getAttribute('type') == kind)]
        found = [kid(kid(o, P, 'txBody'), A, 'lstStyle', 'lvl1pPr', 'defRPr') for o in same]
        title = kind in ('title', 'ctrTitle')
        found.append(kid(kid(deck.dom(where[2]).documentElement, P, 'txStyles', 'titleStyle' if title else 'bodyStyle' if ph else 'otherStyle'), A, 'lvl1pPr', 'defRPr'))
        found.append(kid(kid(deck.pres, P, 'defaultTextStyle'), A, 'lvl1pPr', 'defRPr'))
        return title, [f for f in found if f]
    for slide in deck.slides[:40]:
        where = parts(slide)
        behind = next(filter(None, (kid(deck.dom(p).documentElement, P, 'cSld', 'bg') for p in where)), None)
        fill = kid(behind, P, 'bgPr')
        grade = kid(fill, A, 'gradFill', 'gsLst')
        count['bg'][colour(kid(behind, P, 'bgRef') or kid(fill, A, 'solidFill') or (elements(grade)[0] if grade else None)) or 'picture'] += 1
        for shape in deck.dom(slide).getElementsByTagNameNS(P, 'sp'):
            looks = kid(shape, P, 'spPr')
            size = kid(looks, A, 'xfrm', 'ext')
            w, h = (int(size.getAttribute(k)) / PT for k in ('cx', 'cy')) if size else (0, 0)
            paint = colour(kid(looks, A, 'solidFill'))
            if paint and w * h > 400:
                count['fill'][paint] += w * h
                boxes += 1
                shadows += bool(kid(looks, A, 'effectLst', 'outerShdw'))
                form = kid(looks, A, 'prstGeom')
                bend = kid(form, A, 'avLst', 'gd')
                if form:
                    kind = form.getAttribute('prst')
                    count['radius']['round' if kind == 'ellipse' else 0 if kind == 'rect' else round((int(bend.getAttribute('fmla').split()[-1]) if bend else 16667) / 1e5 * min(w, h) * 4 / 3) if kind == 'roundRect' else None] += 1
            edge = kid(looks, A, 'ln')
            if colour(kid(edge, A, 'solidFill')):
                count['line'][f'{colour(kid(edge, A, "solidFill"))} {int(edge.getAttribute("w") or 9525) / PT:g}pt'] += 1
            title, chain = styles(shape, where)
            for run in shape.getElementsByTagNameNS(A, 'r'):
                words = ''.join(t.firstChild.data for t in kids(run, A, 't') if t.firstChild).strip()
                own = [n for n in [kid(run, A, 'rPr'), *chain] if n]
                if not words:
                    continue

                def first(read):
                    return next(filter(None, map(read, own)), None)
                pt = int(first(lambda n: n.getAttribute('sz')) or 1800) / 100
                east = bool(re.search('[ᄀ-ᇿ぀-ヿ㄰-㆏一-鿿가-힣]', words))
                font = first(lambda n: (kid(n, A, 'ea') if east else None or kid(n, A, 'latin')) and (kid(n, A, 'ea') if east else kid(n, A, 'latin')).getAttribute('typeface')) or ('+mn-ea' if east else '+mn-lt')
                font, thick = given.get(font) or font, first(lambda n: n.getAttribute('b')) in ('1', 'true')
                count['text'][first(lambda n: colour(kid(n, A, 'solidFill'))) or scheme.get('dk1')] += len(words)
                count['titleFont' if title else 'bodyFont'][font] += len(words)
                count['titleSize' if title else 'bodySize'][pt] += len(words)
                sizes.setdefault(pt, Counter())[font] += len(words)
                bold[pt] += len(words) * thick
    del count['radius'][None]
    s['bg'] = bg = next((c for c, _ in count['bg'].most_common() if rgb(c)), WHITE)
    s['ink'] = strongest(count['text'], bg, 4.5, .15)
    use = Counter({c: w / 2000 * vivid(c) for c, w in count['fill'].items() if vivid(c) >= .25 and contrast(c, bg) >= 2})
    use.update({c: w * vivid(c) for c, w in count['text'].items() if rgb(c) and vivid(c) >= .25 and contrast(c, bg) >= 2})
    s['colors'] = [c for c, _ in use.most_common(8)] + [scheme[f'accent{i}'] for i in range(1, 7)]
    s['accent'] = s['colors'][0]
    s['surface'] = next((c for c, _ in count['fill'].most_common() if c != bg and 1.03 < contrast(c, bg) < 1.8), None)
    if not count['titleFont'] and sizes:        # text boxes only: the largest size with a fair share of the text is the headline
        total = sum(sum(c.values()) for c in sizes.values())
        head = next((pt for pt in sorted(sizes, reverse=True) if sum(sizes[pt].values()) >= total * .04), max(sizes))
        count['titleFont'], count['titleSize'] = sizes[head], Counter({head: 1})
        rest = [pt for pt in sizes if pt < head]
        if rest:
            most = max(rest, key=lambda pt: sum(sizes[pt].values()))
            count['bodyFont'], count['bodySize'] = sizes[most], Counter({most: 1})
    heads = list(count['titleSize'])
    if heads:
        s['displayWeight'] = 700 if sum(bold[pt] for pt in heads) * 2 >= sum(sum(sizes[pt].values()) for pt in heads if pt in sizes) else 400
    k = 720 / (deck.height / PT)
    if count['radius']:
        most = count['radius'].most_common(1)[0][0]
        s['radius'] = 24 if most == 'round' else round(most * k * .75)
    s['shadow'] = 'soft' if boxes and shadows / boxes >= .3 else 'border' if count['line'] else 'none'
    for key, name in (('titleSize', 'DISPLAY_SIZE'), ('bodySize', 'BODY_SIZE')):
        d[name] = '%.0fpx (%gpt)' % (count[key].most_common(1)[0][0] * k, count[key].most_common(1)[0][0]) if count[key] else '-'
    d.update(M_BG=top(count['bg']), M_TEXT=top(count['text']), M_VIVID=top(use), M_FONTS=top(count['titleFont'], 3) + ' / ' + top(count['bodyFont'], 3), M_SIZES=f'{top(count["titleSize"], 3)} / {top(count["bodySize"], 5)} pt',
             M_RADIUS=top(count['radius'], 4), M_SHADOW=f'{100 * shadows // max(1, boxes)}%', M_BORDER=top(count['line'], 3), M_VIEW=f'{deck.width / PT:.0f} x {deck.height / PT:.0f} pt ({len(deck.slides)} slides)')
    raw += ['theme colours    ' + ', '.join(f'{k} {v}' for k, v in scheme.items()), 'theme fonts      ' + ', '.join(f'{k} {v}' for k, v in given.items() if v)]
    raw += [f'{k:<16} {top(v, 10)}' for k, v in count.items()]
    shots = web.pictures(deck)
    for n in sorted(shots)[:6]:
        (out / f'ref_{n:02}.png').write_bytes(base64.b64decode(shots[n].split(',')[1]))
    if not shots:
        notes.append('pictures of the slides are made by PowerPoint for Windows only: save some yourself (PowerPoint: File, Export, PNG) to compare the theme with')
    return {'theme': scheme, 'fonts': given, **{k: v.most_common(10) for k, v in count.items()}}, [[f for f, _ in count[k].most_common(3)] or list(filter(None, (given[g + '-lt'], given[g + '-ea']))) for k, g in (('titleFont', '+mj'), ('bodyFont', '+mn'))]


COLOURS = '''(async()=>{const p=await createImageBitmap(await(await fetch("picture")).blob()),k=Math.min(1,240/p.width),w=Math.max(1,Math.round(p.width*k)),h=Math.max(1,Math.round(p.height*k)),
x=new OffscreenCanvas(w,h).getContext("2d");x.drawImage(p,0,0,w,h);const d=x.getImageData(0,0,w,h).data,m={};for(let i=0;i<d.length;i+=4){if(d[i+3]<128)continue;const o=m[d[i]>>4<<8|d[i+1]>>4<<4|d[i+2]>>4]??=[0,0,0,0];
o[0]++;for(let j=0;j<3;j++)o[j+1]+=d[i+j]}const out=[];for(const o of Object.values(m).sort((a,b)=>b[0]-a[0])){const c=[o[1]/o[0],o[2]/o[0],o[3]/o[0]],n=out.find(e=>Math.hypot(...e.c.map((v,i)=>v-c[i]))<24);
n?n.n+=o[0]:out.push({c,n:o[0]})}return out.sort((a,b)=>b.n-a.n).slice(0,12).map(e=>[e.c,e.n*100/(w*h)])})()'''


def from_picture(path, browser, out, s, d, raw, notes):
    data = Path(path).read_bytes()
    with browser.tab(lambda url, _: ('image/png', data) if url.endswith('picture') else ('text/html', b' ')) as tab:
        tab.open(ORIGIN)
        found = Counter({name_of(c): round(w, 1) for c, w in tab.run(COLOURS)})
    shutil.copy(path, out / ('ref_01' + Path(path).suffix.lower()))
    s['bg'] = bg = found.most_common(1)[0][0]
    s['ink'] = strongest(found, bg, 7, 0)       # thin text blends with what is behind it: only a clearly strong colour counts
    s['colors'] = sorted((c for c, w in found.items() if vivid(c) >= .3 and w >= .2 and contrast(c, bg) >= 2), key=lambda c: -found[c] * vivid(c))
    s['accent'] = next(iter(s['colors']), None)
    d.update(M_BG=top(found, 4), M_VIVID=', '.join(s['colors']) or '-')
    raw.append('colours (share of the picture %)  ' + ', '.join(f'{c} {w}' for c, w in found.most_common()))
    notes.append('a picture gives colours only: read fonts, corners and layout from it by eye (design.md, sections 3 to 5)')
    return dict(found), [[], []]


# ---------------------------------------------------------------- the result

def css(tokens, name, source):
    return (f'/* ppt-html design kit - theme "{name}": {source}\n   Made by "pptm.py style" from a few values; change any of them by hand. Link one theme before kit.css. */\n:root {{\n'
            + ''.join(f'  --ph-{k}: {v};\n' for k, v in tokens.items()) + '}\n')


def preview(file, out, browser, tool, maker):
    """The specimen page, with every part of the kit, in this theme."""
    with tempfile.TemporaryDirectory() as folder:
        shutil.copytree(ASSETS / 'kit', Path(folder, 'kit'))
        shutil.copy(file, Path(folder, 'kit/theme-own.css'))
        at = Path(folder, 'pages/specimen.html')
        at.parent.mkdir()
        at.write_bytes((ASSETS / 'specimen.html').read_bytes().replace(b'theme-cobalt.css', b'theme-own.css'))
        page = Page('preview', 1, (0, 0, 960, 540), at)
        page.read()
        page.dress(maker, tool)
        page.look(browser, {'id': 'preview', 'total': 1, 'slides': []}, tool)
        out.write_bytes(page.still)


def main(args=None):
    parser = argparse.ArgumentParser(prog='pptm.py style', description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('reference', nargs='*', help='web addresses, HTML files, one presentation, one picture, or a folder this command has written')
    parser.add_argument('--set', nargs='+', default=[], metavar='VALUE', help='name=value, see above')
    parser.add_argument('--name', help='the name of the theme')
    parser.add_argument('-o', '--out', help='the folder to write to')
    args = parser.parse_args(args)
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    s, d, raw, notes, measured, families = {}, {}, [], [], None, [[], []]
    own = dict(v.partition('=')[::2] for v in args.set)
    first = args.reference[0] if args.reference else ''
    kind = Path(first).suffix.lower()
    name = re.sub(r'[^a-z0-9]+', '-', (args.name or (re.sub(r'^https?://(www\.)?|[/?#].*', '', first) if page_prep.is_web(first) else Path(first).stem) or 'own').lower()).strip('-')[:24].strip('-') or 'own'
    try:
        if own.keys() - VALUES or args.set and not all(own.values()):
            raise ValueError('--set takes name=value with the names ' + ', '.join(sorted(VALUES)))
        for source in args.reference:
            if not page_prep.is_web(source) and not Path(source).exists():
                raise ValueError(f'{source}: not found')
        again = Path(first) / 'style.json' if first and Path(first).is_dir() else Path(first)
        if first and again.name == 'style.json':
            old = json.loads(again.read_text(encoding='utf-8'))
            s, name, args.out = dict(old['values']), args.name or old['name'], args.out or again.parent
        elif not first and not own:
            raise ValueError('give a reference, or values with --set')
        out = Path(args.out or f'style-{name}')
        out.mkdir(parents=True, exist_ok=True)
        with Browser() as browser:
            tool = Tool(browser)
            maker = fonts.Fonts(tool)
            if again.name == 'style.json' or not first:
                pass
            elif page_prep.is_web(first) or kind in ('.html', '.htm'):
                measured, families = from_pages(args.reference, browser, out, s, d, raw, notes)
            elif kind in ('.pptx', '.pptm', '.potx', '.potm', '.ppsx', '.ppsm'):
                measured, families = from_deck(first, out, s, d, raw, notes)
            elif kind in ('.png', '.jpg', '.jpeg', '.bmp', '.gif', '.webp'):
                measured, families = from_picture(first, browser, out, s, d, raw, notes)
            else:
                raise ValueError(f'{first}: neither a page, a presentation nor a picture' + ('. Read it and set the values it names with --set (references/design-from-reference.md)' if kind in ('.md', '.txt') else ''))
            s.update({k: re.findall(r'#\w+', v) if k == 'colors' else v for k, v in own.items() if k not in ('display', 'body')})
            for key, wanted in zip(('display', 'body'), families):
                wanted = own[key].split(',') if key in own else wanted or key == 'display' and families[1]
                if wanted or key not in s:
                    s[key] = stack(wanted or [], maker, notes)
            s = {k: v for k, v in s.items() if v not in (None, [])}
            tokens, more, dark = theme(s)
            file = out / f'theme-{name}.css'
            source = ', '.join(r if page_prep.is_web(r) else Path(r).name for r in args.reference) or 'own values'
            file.write_bytes(css(tokens, name, source).encode())
            preview(file, out / 'preview.png', browser, tool, maker)
        notes = list(dict.fromkeys(notes + more))
        if measured is not None:
            refs = sorted(p.name for p in out.glob('ref_*'))
            words = {'soft': '옅은 그림자', 'lift': '떠 보이는 그림자', 'border': '가는 테두리(그림자 없음)', 'none': '경계 없음(면의 색 차이만)'}
            d.update({k.upper().replace('-', '_'): v for k, v in tokens.items()}, NAME=name, SOURCE=source, DATE=datetime.date.today().isoformat(), REFS=', '.join(f'`{r}`' for r in refs) or '-', CHART=' '.join(dict.fromkeys(f'`{tokens[f"c{i}"]}`' for i in range(1, 7))),
                     MODE='어두운 바탕' if dark else '밝은 바탕', LABEL_CASE='영문은 대문자로' if tokens['label-case'] == 'uppercase' else '대소문자 그대로', FONT_NOTES='; '.join(n for n in notes if 'replaced' in n) or '없음(레퍼런스의 글꼴을 그대로 쓴다)',
                     RADIUS_BTN='알약 모양(끝까지 둥글게)' if tokens['radius-btn'] == '999px' else tokens['radius-btn'], SHADOW=words[s.get('shadow') or ('border' if dark else 'soft')],
                     BUTTON=('글자색 바탕(검정·흰색 단추)' if s.get('button') == 'ink' else '강조색 바탕') + f' ({tokens["press"]})', THEME_FILE=file.name, RAW='```\n' + '\n'.join(raw) + '\n```')
            draft = (ASSETS / 'design-template.md').read_text(encoding='utf-8')
            (out / 'design.md').write_bytes(re.sub(r'\{\{(\w+)\}\}', lambda m: str(d.get(m[1]) or '-'), draft).encode())
        (out / 'style.json').write_bytes(json.dumps({'name': name, 'source': source, 'values': s, 'notes': notes, 'measured': measured}, ensure_ascii=False, indent=1).encode())
    except (ValueError, OSError, BrowserError) as error:
        print(f'error: {error}', file=sys.stderr)
        return 1
    print(f'{out}: theme-{name}.css, style.json, preview.png' + (', design.md' if measured is not None else ''))
    print(f'  page {tokens["bg"]}  card {tokens["surface"]}  text {tokens["ink"]} ({contrast(tokens["ink"], tokens["bg"]):.1f}:1)  accent {tokens["accent"]}  headlines {tokens["display"]} / {tokens["display-weight"]}  text {tokens["body"]}  corners {tokens["radius"]}')
    for n in notes:
        print('  note: ' + n)
    return 0


if __name__ == '__main__':
    sys.exit(main())
