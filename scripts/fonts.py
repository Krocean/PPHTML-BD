"""Fonts for the pages: a page that names a font of the pack (assets/fonts), or one installed on this computer, gets it
inside, cut down to the characters of the page. So it looks the same on every computer and loads at once.

A CSS stack is read from the front up to the first family with Hangul: what stands behind that one is never drawn."""

import base64
import functools
import glob
import html
import re
import struct
import subprocess
import sys
import threading
import zlib
from concurrent.futures import ThreadPoolExecutor

import page_prep
from browser import BrowserError
from page_prep import FACE

GENERIC = {'serif', 'sans-serif', 'monospace', 'cursive', 'fantasy', 'system-ui', 'ui-serif', 'ui-sans-serif', 'ui-monospace',
           'ui-rounded', 'math', 'emoji', 'fangsong', '-apple-system', 'blinkmacsystemfont'}
BOTH = {'arial', 'helvetica', 'times', 'times new roman', 'georgia', 'verdana', 'courier', 'courier new', 'tahoma', 'trebuchet ms'}
ONE = {'malgun gothic': 'Windows', '맑은 고딕': 'Windows', 'segoe ui': 'Windows', 'segoe ui variable': 'Windows', 'consolas': 'Windows',
       'calibri': 'Windows', 'cambria': 'Windows', 'batang': 'Windows', 'gulim': 'Windows', 'dotum': 'Windows', '굴림': 'Windows',
       '돋움': 'Windows', '바탕': 'Windows', 'apple sd gothic neo': 'Mac', '애플 sd 산돌고딕 neo': 'Mac', 'applegothic': 'Mac',
       'applemyungjo': 'Mac', 'helvetica neue': 'Mac', 'sf pro display': 'Mac', 'sf pro text': 'Mac', 'sf pro': 'Mac', 'menlo': 'Mac',
       'monaco': 'Mac', 'sf mono': 'Mac', 'sfmono-regular': 'Mac', 'avenir': 'Mac', 'avenir next': 'Mac'}
NOT_NAMES = {'inherit', 'initial', 'unset', 'revert', 'revert-layer', 'caption', 'icon', 'menu', 'message-box', 'small-caption', 'status-bar'}
RULE = re.compile(r'(?<![\w-])(font-family|font|--[\w-]+)\s*:\s*([^;{}<>]+)')
SAID = re.compile(r"""\s(style|font-family)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))""", re.I)
# in a script: a text in quotes, or a style sheet in a text
TOLD = re.compile(r'''(?<![\w-])(font-family|fontFamily|font|family)["']?\s*[:=,]\s*("(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|`[^`]*`|(?:(?<=font-family:)|(?<=font-family: ))[^;{}<>"'`]+)''')
SIZE = re.compile(r'[\d.]|.*/|(?:xx?-)?(?:small|large)$|medium$|smaller$|larger$', re.I)
DATA = re.compile(r'data:(text/[\w.+-]+|application/(?:json|xml|[\w.]+\+json|javascript))?[^,"\')\s]{0,80};base64,([A-Za-z0-9+/=]{40,})')
ALWAYS = ''.join(map(chr, range(32, 127))) + '·•–—‘’“”…₩€°±×÷→←↑↓'


def read_sfnt(data):
    """[{names, weight, hangul, free, italic, rise, index}] of the font (or collection) in data. rise: the part of a line of PowerPoint that is above the baseline."""
    starts = struct.unpack_from('>%dI' % struct.unpack_from('>I', data, 8)[0], data, 12) if data[:4] == b'ttcf' else (0,)
    found = []
    for index, start in enumerate(starts):
        table = {}
        for i in range(struct.unpack_from('>H', data, start + 4)[0]):
            tag, _, at, size = struct.unpack_from('>4sIII', data, start + 12 + 16 * i)
            table[tag] = data[at:at + size]
        names, words, os2 = [], table[b'name'], table[b'OS/2']
        for i in range(struct.unpack_from('>H', words, 2)[0]):
            platform, _, _, kind, size, at = struct.unpack_from('>6H', words, 6 + 12 * i)
            if platform in (0, 3) and kind in (1, 16):
                at += struct.unpack_from('>H', words, 4)[0]
                names.append(words[at:at + size].decode('utf-16-be', 'replace').strip().lower())
        names += [re.sub(r' (variable|vf)$', '', n) for n in names]
        low = high = struct.unpack_from('>H', os2, 4)[0]
        up, down = struct.unpack_from('>2H', os2.ljust(78, b'\0'), 74)
        if b'fvar' in table:
            at, _, count, size = struct.unpack_from('>4H', table[b'fvar'], 4)
            for i in range(count):
                tag, a, _, b = struct.unpack_from('>4s3i', table[b'fvar'], at + size * i)
                if tag == b'wght':
                    low, high = round(a / 65536), round(b / 65536)
        found.append({'names': set(names) - {''}, 'weight': (low, high), 'index': index, 'rise': up / (up + down or 1), 'free': not struct.unpack_from('>H', os2, 8)[0] & 2,
                      'hangul': bool(struct.unpack_from('>I', os2, 46)[0] >> 24 & 1), 'italic': bool(struct.unpack_from('>H', os2, 62)[0] & 1)})
    return found


def names(value, short=False):
    """The families of a CSS value in order. short: a font: shorthand, whose first family follows the size."""
    value = re.sub(r'\s*!important\s*$', '', value.strip(), flags=re.I)
    if value[:1] in ('"', "'", '`') and value.count(value[0]) == 2 and value.rstrip('),').endswith(value[0]):
        value = value.strip('"\'`),')           # a script: ctx.font = "700 24px Inter, sans-serif"
    for n, item in enumerate(re.split(r',(?![^(]*\))', value)):
        quoted = re.fullmatch(r'''[^"']*(?:"([^"]+)"|'([^']+)')\s*''', item)
        if quoted:
            name = quoted[1] or quoted[2]
        else:
            words = re.sub(r'\([^()]*\)', '', item).split()
            if short and n == 0:
                sizes = [i for i, word in enumerate(words) if SIZE.match(word)]
                words = words[sizes[-1] + 1:] if sizes else words[-1:]
            name = ' '.join(words)
        name = name.strip().lower()
        if not re.search(r'\b(?:var|url)\(', item) and re.fullmatch(r'-?[^\W\d_][\w .-]*', name) and name not in NOT_NAMES:
            yield name


def named(doc):
    """Where a page names fonts: (the property with its value, whether a script says it)."""
    for s in page_prep.split(doc):
        if s.kind > 1:
            yield from ((m, s.kind == 2) for m in (TOLD if s.kind == 2 else RULE).finditer(s.text))
        elif s.kind == 0:
            for name, *value in SAID.findall(s.text):
                yield from ((m, False) for m in RULE.finditer(('' if name.lower() == 'style' else 'font-family:') + html.unescape(''.join(value))))


def characters(doc):
    """Every character a page can show without being typed: its own, and those of the text files inside it."""
    text = [ALWAYS]

    def inside(m):
        if m[1]:
            text.append(base64.b64decode(m[2] + '=' * (-len(m[2]) % 4)).decode('utf-8', 'ignore'))
        return ''
    text.append(DATA.sub(inside, doc))
    whole = html.unescape(''.join(text))
    whole += ''.join(chr(int(m, 16)) for m in re.findall(r'\\u?\{?([0-9a-fA-F]{4,5})', whole) if not 0xD800 <= int(m, 16) < 0xE000)
    return ''.join(sorted(c for c in set(whole) if c >= ' ' and not '\ud800' <= c <= '\udfff'))


def add(index, data, only=None):
    for face in read_sfnt(data):
        for name in face['names'] if only is None else {only} & face['names']:
            index.setdefault(name, []).append(dict(face, data=data))


@functools.lru_cache(None)
def packed():
    """{family: [face]} of assets/fonts."""
    index = {}
    for path in sorted(glob.glob(page_prep.ASSETS + '/fonts/*.[ot]tf')):
        add(index, page_prep.read(path))
    return index


def nearest(faces, weights):
    """The cuts of a family that the weights of a page lead to."""
    def far(face, w):
        return max(face['weight'][0] - w, w - face['weight'][1], 0)
    return [f for f in faces if any(far(f, w) == min(far(g, w) for g in faces) for w in weights)]


def unpack(data):
    """The TrueType or OpenType file in a WOFF file."""
    count, size = struct.unpack_from('>H', data, 12)[0], struct.unpack_from('>I', data, 16)[0]
    out, power = bytearray(size), 1 << count.bit_length() - 1
    struct.pack_into('>4s4H', out, 0, data[4:8], count, power * 16, count.bit_length() - 1, (count - power) * 16)
    at = 12 + 16 * count
    for i in range(count):
        tag, start, packed_size, full, check = struct.unpack_from('>4s4I', data, 44 + 20 * i)
        table = data[start:start + packed_size]
        struct.pack_into('>4s3I', out, 12 + 16 * i, tag, check, at, full)
        out[at:at + full] = zlib.decompress(table) if packed_size < full else table
        at += full + 3 & ~3
    return bytes(out)


def ranges(text):
    """The characters of a unicode-range as (first, last)."""
    for part in re.findall(r'U\+([0-9A-F?]+)(?:-([0-9A-F]+))?', text or '', re.I):
        yield int(part[0].replace('?', '0'), 16), int(part[1] or part[0].replace('?', 'F'), 16)


class Fonts:
    def __init__(self, tool):
        self.tool, self.lock, self.local, self.known = tool, threading.Lock(), {}, None

    def installed(self, family):
        """The faces of a family installed on this computer (Chrome and Edge can hand their files out)."""
        with self.lock:
            try:
                if self.known is None:
                    self.known = set()
                    if sys.platform.startswith('linux'):        # the browser takes seconds there
                        self.known = {f.strip().lower() for f in re.split('[,\n]', subprocess.run(['fc-list', ':', 'family'], capture_output=True, timeout=20).stdout.decode('utf-8', 'replace'))}
                    else:
                        self.known = {f.lower() for f in self._ask('f.family')}
                if family not in self.local:
                    self.local[family] = []
                    if family in self.known:
                        self.tool.allow('localFonts')
                        for data in set(self.tool.run('(async()=>{const O=[];for(const f of await queryLocalFonts())if(f.family.toLowerCase()===%s)'
                                                      'O.push(b64(new Uint8Array(await(await f.blob()).arrayBuffer())));return O})()' % page_prep.js(family), 120)):
                            add(self.local, base64.b64decode(data), family)
            except (BrowserError, KeyError, struct.error, OSError, subprocess.SubprocessError):
                pass
            return [f for f in self.local.get(family, []) if not f['italic']]

    def every(self):
        """The families and cuts installed on this computer. None on Linux: no PowerPoint draws with those."""
        if sys.platform.startswith('linux'):
            return []
        try:
            return self._ask('f.family,f.fullName')
        except BrowserError:
            return []

    def _ask(self, what):
        self.tool.allow('localFonts')
        return self.tool.run(f'queryLocalFonts().then(l=>[...new Set(l.flatMap(f=>[{what}]))])', 120)

    def _own(self, doc, text, weights):
        """The @font-face rules of the page: what the pack has goes out, so do cuts and parts that the page does not use; a font
        of the internet comes in, and every font is cut down to the characters of the page."""
        rules = []
        for m in FACE.finditer(doc):
            rule = page_prep.declarations(m[1])
            sources = re.findall(r'url\(\s*["\']?([^"\')]+)["\']?\s*\)', rule.get('src', ''))
            weight = [int({'normal': '400', 'bold': '700'}.get(w, w)) for w in re.findall(r'\d+|normal|bold', rule.get('font-weight', '400').lower())][:2] or [400]
            rules.append({'text': m[0], 'src': rule.get('src', ''), 'from': sources, 'web': [s for s in sources if page_prep.is_web(s)], 'weight': (weight[0], weight[-1]),
                          'name': rule.get('font-family', '').strip('"\' ').lower(), 'style': rule.get('font-style', 'normal'), 'range': list(ranges(rule.get('unicode-range')))})
        chars = [ord(c) for c in text]
        for r in rules:
            family = [o for o in rules if (o['name'], o['style']) == (r['name'], r['style'])]
            r['keep'] = not r['web'] or r['name'] not in packed() and r in nearest(family, weights) and (not r['range'] or any(a <= c <= b for a, b in r['range'] for c in chars))
        with ThreadPoolExecutor(8) as pool:         # a Korean font comes in dozens of parts
            new = dict(zip((r['text'] for r in rules), pool.map(lambda r: self._rule(r, text) if r['keep'] else '', rules)))
        return FACE.sub(lambda m: new[m[0]], doc) if rules else doc

    def _rule(self, rule, text):
        order = {'ttf': 0, 'otf': 0, 'woff': 1, 'woff2': 2}
        for source in sorted(rule['from'], key=lambda s: order.get((page_prep.kind_of(s) if page_prep.is_web(s) else s[5:].split(';')[0]).split('/')[-1].replace('x-font-', '').replace('font-', ''), 3)):
            if not page_prep.is_web(source):
                kind, _, data = source.partition(';base64,')
                data = base64.b64decode(data + '=' * (-len(data) % 4)) if data else b''
            else:
                data = page_prep.read(source) if page_prep.there(source) else b''
            if data:
                kind, packed_data = 'woff2', page_prep.b64(data)
                try:
                    plain = unpack(data) if data[:4] == b'wOFF' else data
                    if plain[:4] in (b'\0\1\0\0', b'OTTO', b'true', b'ttcf'):
                        kind, packed_data = 'woff', self.tool.cut({'data': plain, 'index': 0}, text)
                except (BrowserError, struct.error, zlib.error):
                    kind = 'truetype' if data[:4] != b'wOFF' else 'woff'
                return rule['text'].replace(rule['src'], f'url("data:font/{kind.replace("truetype", "ttf")};base64,{packed_data}") format("{kind}")')
        return rule['text']

    def embed(self, doc, notes):
        """(doc, [{family, weight, data}]): the page with its own fonts in order, and the fonts it names and does not have (WOFF, base64)."""
        text = characters(doc)
        weights = {int(w) if w.isdigit() else 700 for w in re.findall(r'(?:font-weight|fontWeight|wght)["\']?\s*[:=]\s*["\']?(\d{3}|bold)\b', DATA.sub('', FACE.sub('', doc)))} | {400, 700}
        doc = self._own(doc, text, weights)
        plain = DATA.sub('', doc)
        own = {n for m in FACE.finditer(plain) for r in re.findall(r'font-family\s*:\s*([^;]+)', m[1], re.I) for n in names(r)}
        chosen, one, unknown = {}, set(), set()
        for m, script in named(FACE.sub('', plain)):
            stack = list(names(m[2], m[1].lower() == 'font'))
            # a custom property is a font stack only when it says so ("--accent: red" is none)
            if m[1].startswith('--') and not (stack and (re.search(r'["\']', m[2]) or stack[-1] in GENERIC or stack[0] in packed())):
                continue
            for name in stack:
                if name in GENERIC or name in BOTH or name in own:
                    break
                if name in ONE:
                    if not script and not chosen.keys() & set(stack):
                        one.add(name)
                    break
                faces = packed().get(name) or 'emoji' not in name and self.installed(name)          # every system has its own emoji
                if not faces:
                    if not script and not re.search('emoji|symbol', name):      # in a script it may be a library that names it
                        unknown.add(name)
                    continue
                if name not in chosen and any(f['free'] for f in faces):
                    chosen[name] = nearest([f for f in faces if f['free']], weights)
                if any(f['hangul'] for f in faces):
                    break
        if one:
            notes.append(f'font of {" and ".join(sorted({ONE[n] for n in one}))} only: {", ".join(sorted(one))}. The other system draws its own; '
                         'Pretendard, Noto Sans KR or another font of assets/fonts looks the same on both')
        if unknown and not chosen:
            notes.append('font not found on this computer: ' + ', '.join(sorted(unknown)))
        found = []
        for name, face in ((n, f) for n, faces in chosen.items() for f in faces):
            try:
                found.append({'family': name, 'weight': '%d %d' % face['weight'] if face['weight'][0] < face['weight'][1] else str(face['weight'][0]), 'data': self.tool.cut(face, text)})
            except BrowserError as error:
                notes.append(f'font {name} is not in the file, a browser cannot read it: {error}')
        return doc, found


def css(faces):
    return ''.join(f'@font-face{{font-family:"{f["family"]}";font-weight:{f["weight"]};font-display:block;'
                   f'src:url(data:font/woff;base64,{f["data"]}) format("woff")}}\n' for f in faces)
