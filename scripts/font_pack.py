"""Embed the skill's font pack (assets/fonts) in a page, standard library only.

The Windows builder cuts each font down to the characters of the page. Without
a font library Python cannot do that, so the pack files (already cut to the
common Hangul and Latin sets) go in whole. Like the Windows builder, a CSS font
stack is read from the front up to the first family that has Hangul.
"""

import base64
from pathlib import Path
import re
import struct

FONTS = Path(__file__).resolve().parents[1] / 'assets' / 'fonts'
GENERIC = {'serif', 'sans-serif', 'monospace', 'cursive', 'fantasy', 'system-ui', 'ui-serif', 'ui-sans-serif',
           'ui-monospace', 'ui-rounded', 'math', 'emoji', 'fangsong', '-apple-system', 'blinkmacsystemfont',
           'inherit', 'initial', 'unset', 'revert', 'var'}
# Installed on every Mac, the computer a portable deck is made for: a stack that
# reaches one of these is drawn there without embedding anything.
COMMON = {'arial', 'helvetica', 'helvetica neue', 'times', 'times new roman', 'georgia', 'verdana', 'courier',
          'courier new', 'tahoma', 'trebuchet ms', 'apple sd gothic neo', 'applegothic', 'menlo', 'monaco'}
DECLARATION = re.compile(r'(?<![\w-])(font-family|font|--[\w-]+)\s*:\s*([^;{}<>]+)', re.I)
# Values of font / font-family that name no family.
KEYWORDS = {'inherit', 'initial', 'unset', 'revert', 'revert-layer', 'caption', 'icon', 'menu', 'message-box',
            'small-caption', 'status-bar'}
FACE = re.compile(r'@font-face\s*\{[^}]*?font-family\s*:\s*([^;}]+)', re.I)
_index = None


def _tables(data):
    count = struct.unpack_from('>H', data, 4)[0]
    tables = {}
    for i in range(count):
        tag, _, offset, length = struct.unpack_from('>4sIII', data, 12 + 16 * i)
        tables[tag.decode('latin-1')] = data[offset:offset + length]
    return tables


def _families(name_table):
    # Every family (1) and typographic family (16) name, as the Windows builder
    # (cs/FontKit.cs) indexes them: "IBM Plex Sans KR" groups the static weights
    # and "Pretendard Variable" is asked for as "Pretendard" in style sheets.
    _, count, start = struct.unpack_from('>HHH', name_table, 0)
    names = []
    for i in range(count):
        platform, encoding, _, name_id, length, offset = struct.unpack_from('>6H', name_table, 6 + 12 * i)
        if platform in (0, 3) and name_id in (1, 16) and length:
            text = name_table[start + offset:start + offset + length].decode('utf-16-be', 'replace').strip()
            if text and text.lower() not in (n.lower() for n in names):
                names.append(text)
    for name in list(names):
        for tail in (' Variable', ' VF'):
            short = name[:-len(tail)].strip()
            if name.lower().endswith(tail.lower()) and short and short.lower() not in (n.lower() for n in names):
                names.append(short)
    return names


def _has_char(cmap, char):
    count = struct.unpack_from('>H', cmap, 2)[0]
    subtables = {}
    for i in range(count):
        platform, encoding, offset = struct.unpack_from('>HHI', cmap, 4 + 8 * i)
        subtables[(platform, encoding)] = offset
    for key in ((3, 10), (0, 4), (3, 1), (0, 3)):
        if key not in subtables:
            continue
        table = cmap[subtables[key]:]
        kind = struct.unpack_from('>H', table, 0)[0]
        if kind == 12:
            for i in range(struct.unpack_from('>I', table, 12)[0]):
                first, last, _ = struct.unpack_from('>III', table, 16 + 12 * i)
                if first <= char <= last:
                    return True
            return False
        if kind == 4:
            segments = struct.unpack_from('>H', table, 6)[0] // 2
            ends = struct.unpack_from(f'>{segments}H', table, 14)
            starts = struct.unpack_from(f'>{segments}H', table, 16 + 2 * segments)
            deltas = struct.unpack_from(f'>{segments}h', table, 16 + 4 * segments)
            ranges_at = 16 + 6 * segments
            ranges = struct.unpack_from(f'>{segments}H', table, ranges_at)
            for i in range(segments):
                if starts[i] <= char <= ends[i]:
                    if ranges[i] == 0:
                        return (char + deltas[i]) & 0xFFFF != 0
                    at = ranges_at + 2 * i + ranges[i] + 2 * (char - starts[i])
                    return struct.unpack_from('>H', table, at)[0] != 0
            return False
    return False


def index(folder=FONTS):
    """{lower-case family name: [face]} for the pack. A face is a dict with file, weight, hangul."""
    global _index
    if _index is not None and folder == FONTS:
        return _index
    found = {}
    for path in sorted(folder.glob('*.[ot]tf')) if folder.is_dir() else []:
        try:
            data = path.read_bytes()
            tables = _tables(data)
            families = _families(tables['name'])
            os2 = tables.get('OS/2', b'')
            weight = str(struct.unpack_from('>H', os2, 4)[0]) if len(os2) >= 6 else '400'
            # fsType bit 1: restricted licence, the font must not be embedded.
            if len(os2) >= 10 and struct.unpack_from('>H', os2, 8)[0] & 0x0002:
                continue
            fvar = tables.get('fvar')
            if fvar:
                axes_at, _, axis_count, axis_size = struct.unpack_from('>HHHH', fvar, 4)
                for i in range(axis_count):
                    tag, low, _, high = struct.unpack_from('>4siii', fvar, axes_at + axis_size * i)
                    if tag == b'wght':
                        weight = f'{round(low / 65536)} {round(high / 65536)}'
            face = {'file': path, 'weight': weight, 'hangul': _has_char(tables['cmap'], 0xAC00)}
        except (KeyError, struct.error, UnicodeDecodeError):
            continue
        for family in families:
            found.setdefault(family.lower(), []).append(face)
    if folder == FONTS:
        _index = found
    return found


# The size of a font: shorthand ("16px", "1.1em/1.4", "x-large"): the family follows it.
_SIZE = re.compile(r'[\d.]|.*/|(?:xx?-)?(?:small|large)$|medium$|smaller$|larger$', re.I)


def _names(value, shorthand=False):
    """The family names of a CSS value, in order. Commas inside clamp() and the
    like do not separate families; a name has to start with a letter. In a font:
    shorthand the first family follows the size ("650 clamp(48px, 6vw, 99px)/1 Noto Sans KR")."""
    value = re.sub(r'!important\s*$', '', value, flags=re.I)
    items, depth, start = [], 0, 0
    for i, char in enumerate(value):
        depth += (char == '(') - (char == ')')
        if char == ',' and depth == 0:
            items.append(value[start:i])
            start = i + 1
    items.append(value[start:])
    for n, item in enumerate(items):
        item = item.strip()
        if 'var(' in item.lower():
            continue
        quoted = re.fullmatch(r'[^"\']*(?:"([^"]+)"|\'([^\']+)\')', item)
        if quoted:
            name = (quoted[1] or quoted[2]).strip()
        else:
            words = re.sub(r'\([^()]*\)', '', item).split()
            if shorthand and n == 0:
                sizes = [i for i, word in enumerate(words) if _SIZE.match(word)]
                words = words[sizes[-1] + 1:] if sizes else words[-1:]
            name = ' '.join(words)
        if re.fullmatch(r'-?[^\W\d_][\w .-]*', name):
            yield name


def plan(document, pack=None):
    """Return (faces to embed, families the page relies on being installed)."""
    pack = index() if pack is None else pack
    defined = {name.lower() for m in FACE.finditer(document) for name in _names(m[1])}
    chosen, missing = {}, set()
    for m in DECLARATION.finditer(document):
        value = m[2]
        stack = [name for name in _names(value, m[1].lower() == 'font') if name.lower() not in KEYWORDS]
        # font and font-family always name families ("font-family: Pretendard"). A custom property such as
        # "--ph-accent: #354dcb" is a font stack only when it names a family in quotes or ends with a generic one.
        if not stack or (m[1].startswith('--') and not (re.search(r'["\']', value) or stack[-1].lower() in GENERIC)):
            continue
        for name in stack:
            key = name.lower()
            if key in GENERIC or key in COMMON or key in defined:
                break
            if key not in pack:
                # Drawn only where it is installed; the next family is tried elsewhere.
                missing.add(name)
                continue
            if key in pack:
                # The rule carries the name the page asks for, so it wins over a local font.
                for face in pack[key]:
                    chosen[(key, str(face['file']))] = dict(face, family=name)
                if any(face['hangul'] for face in pack[key]):
                    break
    return list(chosen.values()), sorted(missing)


def embed(document, faces, insert):
    """Return the document with an @font-face rule per face, placed by insert(document, snippet)."""
    if not faces:
        return document
    rules = []
    for face in faces:
        data = base64.b64encode(face['file'].read_bytes()).decode('ascii')
        kind, fmt = ('font/otf', 'opentype') if face['file'].suffix.lower() == '.otf' else ('font/ttf', 'truetype')
        rules.append(f'@font-face{{font-family:"{face["family"]}";src:url(data:{kind};base64,{data}) format("{fmt}");'
                     f'font-weight:{face["weight"]};font-style:normal;font-display:block}}')
    return insert(document, '<style data-pphtml-fonts>' + ''.join(rules) + '</style>')
