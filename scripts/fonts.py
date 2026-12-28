"""Fonts for the pages: a page that names a font of the pack (assets/fonts), or one installed on this computer, gets it
inside, cut down to the characters of the page. So it looks the same on every computer and loads at once.

A CSS stack is read from the front up to the first family with Hangul: what stands behind that one is never drawn."""

import base64
import html
import re
import struct
import threading

import page_prep
from browser import BrowserError

FOLDER = page_prep.ASSETS + '/fonts'
GENERIC = {'serif', 'sans-serif', 'monospace', 'cursive', 'fantasy', 'system-ui', 'ui-serif', 'ui-sans-serif', 'ui-monospace',
           'ui-rounded', 'math', 'emoji', 'fangsong', '-apple-system', 'blinkmacsystemfont'}
BOTH = {'arial', 'helvetica', 'times', 'times new roman', 'georgia', 'verdana', 'courier', 'courier new', 'tahoma', 'trebuchet ms'}
ONE = {'malgun gothic': 'Windows', '맑은 고딕': 'Windows', 'segoe ui': 'Windows', 'segoe ui variable': 'Windows', 'consolas': 'Windows',
       'calibri': 'Windows', 'cambria': 'Windows', 'batang': 'Windows', 'gulim': 'Windows', 'dotum': 'Windows', '굴림': 'Windows',
       '돋움': 'Windows', '바탕': 'Windows', 'apple sd gothic neo': 'Mac', '애플 sd 산돌고딕 neo': 'Mac', 'applegothic': 'Mac',
       'applemyungjo': 'Mac', 'helvetica neue': 'Mac', 'sf pro display': 'Mac', 'sf pro text': 'Mac', 'sf pro': 'Mac', 'menlo': 'Mac',
       'monaco': 'Mac', 'sf mono': 'Mac', 'sfmono-regular': 'Mac', 'avenir': 'Mac', 'avenir next': 'Mac'}
NOT_NAMES = {'inherit', 'initial', 'unset', 'revert', 'revert-layer', 'caption', 'icon', 'menu', 'message-box', 'small-caption', 'status-bar'}
RULE = re.compile(r'(?<![\w-])(font-family|fontFamily|font|--[\w-]+)\s*[:=]\s*([^;{}<>]+)')
FACE = re.compile(r'@font-face\s*\{([^}]*)\}', re.I)
SIZE = re.compile(r'[\d.]|.*/|(?:xx?-)?(?:small|large)$|medium$|smaller$|larger$', re.I)
DATA = re.compile(r'data:(text/[\w.+-]+|application/(?:json|xml|[\w.]+\+json|javascript))?[^,"\')\s]{0,80};base64,([A-Za-z0-9+/=]{40,})')
ALWAYS = ''.join(map(chr, range(32, 127))) + '·•–—‘’“”…₩€°±×÷→←↑↓'


def read_sfnt(data):
    """[{names, weight, hangul, free, variable, index}] of the font (or collection) in data."""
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
        if b'fvar' in table:
            at, _, count, size = struct.unpack_from('>4H', table[b'fvar'], 4)
            for i in range(count):
                tag, a, _, b = struct.unpack_from('>4s3i', table[b'fvar'], at + size * i)
                if tag == b'wght':
                    low, high = round(a / 65536), round(b / 65536)
        found.append({'names': set(names) - {''}, 'weight': (low, high), 'index': index, 'free': not struct.unpack_from('>H', os2, 8)[0] & 2,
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
        if 'var(' not in item and re.fullmatch(r'-?[^\W\d_][\w .-]*', name) and name not in NOT_NAMES:
            yield name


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


class Fonts:
    def __init__(self, tool):
        self.tool, self.lock, self.local, self.pack = tool, threading.Lock(), None, {}
        import glob
        for path in sorted(glob.glob(FOLDER + '/*.[ot]tf')):
            with open(path, 'rb') as file:
                self._add(self.pack, file.read())

    @staticmethod
    def _add(index, data, only=None):
        for face in read_sfnt(data):
            for name in face['names'] if only is None else {only} & face['names']:
                index.setdefault(name, []).append(dict(face, data=data, key=None))

    def _installed(self, family):
        """The faces of a family installed on this computer (Chrome and Edge can hand their files out)."""
        with self.lock:
            if self.local is None:
                self.local = {}
                try:
                    self.tool.allow('localFonts')
                    self.known = {f.lower() for f in self.tool.run('queryLocalFonts().then(l=>[...new Set(l.map(f=>f.family))])', 120)}
                except BrowserError:
                    self.known = set()
            if family not in self.local:
                self.local[family] = []
                if family in self.known:
                    ask = '(async()=>{for(const f of await queryLocalFonts())if(f.family.toLowerCase()===%s)O.push(b64(new Uint8Array(await(await f.blob()).arrayBuffer())));return O})()'
                    try:
                        for data in {base64.b64decode(d) for d in self.tool.run(ask.replace('(async()=>{', '(async()=>{const O=[];') % page_prep.js_string(family), 120)}:
                            self._add(self.local, data, family)
                    except (BrowserError, KeyError, struct.error):
                        pass
            return self.local[family]

    def embed(self, doc, notes):
        """[{family, weight, data}] for the fonts the page needs and does not have; data: WOFF, base64."""
        plain = DATA.sub('', doc).replace('&quot;', '"')
        own = {n for m in FACE.finditer(plain) for r in re.findall(r'font-family\s*:\s*([^;]+)', m[1], re.I) for n in names(r)}
        weights = {int(w) if w.isdigit() else 700 for w in re.findall(r'(?:font-weight|fontWeight)["\']?\s*[:=]\s*["\']?(\d{3}|bold)\b', plain)} | {400, 700}
        chosen, one, unknown = {}, {}, set()
        for m in RULE.finditer(FACE.sub('', plain)):
            stack = list(names(m[2], m[1].lower() == 'font'))
            # a custom property is a font stack only when it says so ("--accent: red" is none)
            if m[1].startswith('--') and not (stack and (re.search(r'["\']', m[2]) or stack[-1] in GENERIC)):
                continue
            for name in stack:
                if name in GENERIC or name in BOTH or name in own:
                    break
                if name in ONE:
                    if len(stack) > 0 and not chosen.keys() & set(stack):
                        one[name] = ONE[name]
                    break
                faces = self.pack.get(name) or [f for f in self._installed(name) if not f['italic']]
                if not faces:
                    unknown.add(name)
                    continue
                for face in faces if len(faces) < 4 else {min(faces, key=lambda f: abs(f['weight'][0] - w))['index']: min(faces, key=lambda f: abs(f['weight'][0] - w)) for w in weights}.values():
                    if face['free']:
                        chosen.setdefault(name, []).append(face) if face not in chosen.get(name, []) else None
                if any(f['hangul'] for f in faces):
                    break
        if one:
            notes.append('font of ' + ' and '.join(sorted(set(one.values()))) + ' only: ' + ', '.join(sorted(one)) + '. The other system draws its own; '
                         'Pretendard, Noto Sans KR or another font of assets/fonts looks the same on both')
        if unknown and not chosen:
            notes.append('font not found on this computer: ' + ', '.join(sorted(unknown)))
        text = characters(doc) if chosen else ''
        return [{'family': name, 'weight': '%d %d' % face['weight'] if face['weight'][0] < face['weight'][1] else str(face['weight'][0]),
                 'data': self.tool.cut(face, text)} for name, faces in chosen.items() for face in faces]


def css(faces):
    return ''.join(f'@font-face{{font-family:"{f["family"]}";font-weight:{f["weight"]};font-display:block;'
                   f'src:url(data:font/woff;base64,{f["data"]}) format("woff")}}\n' for f in faces)
