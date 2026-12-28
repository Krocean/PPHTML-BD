"""assets/vbaProject.bin, the macros of the Windows host, from the sources in dev/vba. Any system, nothing to install.

  python3 dev/vba.py          writes it anew, after a change in dev/vba (the names of the modules stay as they are)
  python3 dev/vba.py check    is it what the sources say? (dev/test_deck.py asks the same)

The project holds nothing but its source, packed as [MS-OVBA] 2.4.1 says, in a compound file [MS-CFB]: PowerPoint compiles it
when it opens the deck. Everything else in it (names, references, the empty form) is taken over from the file that is there."""

import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT, SOURCES = ROOT / 'assets/vbaProject.bin', ROOT / 'dev/vba'
END, FREE, FAT = 0xFFFFFFFE, 0xFFFFFFFF, 0xFFFFFFFD


def read(data):
    """{path: bytes} of the streams of a compound file, folders with a / at the end."""
    size, small = 1 << struct.unpack_from('<H', data, 30)[0], 1 << struct.unpack_from('<H', data, 32)[0]
    first, limit, first_small = (struct.unpack_from('<I', data, at)[0] for at in (48, 56, 60))
    found, table = {}, [v for n in struct.unpack_from('<109I', data, 76) if n != FREE for v in struct.unpack_from(f'<{size // 4}I', data, size * (n + 1))]

    def chain(n, table, source, size, start):
        out = b''
        while n < FAT:
            out, n = out + source[start + size * n:start + size * (n + 1)], table[n]
        return out
    entries, shorts = chain(first, table, data, size, size), chain(first_small, table, data, size, size)
    shorts, pool = struct.unpack(f'<{len(shorts) // 4}I', shorts), chain(struct.unpack_from('<I', entries, 116)[0], table, data, size, size)

    def walk(n, path):
        if n != FREE:
            row = entries[128 * n:128 * n + 128]
            left, right, child, at, length = *struct.unpack_from('<3I', row, 68), *struct.unpack_from('<2I', row, 116)
            name = path + row[:struct.unpack_from('<H', row, 64)[0] - 2].decode('utf-16-le')
            walk(left, path)
            if row[66] == 2:
                found[name] = (chain(at, shorts, pool, small, 0) if length < limit else chain(at, table, data, size, size))[:length]
            else:
                found[name + '/'] = b''
                walk(child, name + '/')
            walk(right, path)
    walk(struct.unpack_from('<I', entries, 76)[0], '')
    return found


def write(streams):
    """The compound file with these streams."""
    rows, body, table, pool, shorts = [['Root Entry', 5, FREE, FREE, FREE, END, 0]], bytearray(), [], bytearray(), []

    def store(data, body, table, size):
        first, count = len(table), -(-len(data) // size)
        table.extend([*range(first + 1, first + count), END] if count else [])
        body.extend(data.ljust(count * size, b'\0'))
        return first if count else END

    def folder(path):
        """The number of the row at the top of the tree of what is in this folder."""
        rest = [name for name in streams if name.startswith(path) and name != path and '/' not in name[len(path):-1]]
        names = sorted(rest, key=lambda name: (len(name.strip('/')), name.upper()))
        deepest = len(names).bit_length()

        def tree(names, depth):
            if not names:
                return FREE
            middle, n = len(names) // 2, len(rows)
            name, data = names[middle], streams[names[middle]]
            rows.append([name[len(path):].strip('/'), 1 if name.endswith('/') else 2, FREE, FREE, FREE, 0, len(data), depth == deepest and depth > 1])
            if name.endswith('/'):
                rows[n][4] = folder(name)
            else:
                rows[n][5] = store(data, pool, shorts, 64) if len(data) < 4096 else store(data, body, table, 512)
            rows[n][2], rows[n][3] = tree(names[:middle], depth + 1), tree(names[middle + 1:], depth + 1)
            return n
        return tree(names, 1)
    rows[0][4] = folder('')
    rows[0][5:] = store(bytes(pool), body, table, 512), len(pool), False
    packed = b''.join(name.encode('utf-16-le').ljust(64, b'\0') + struct.pack('<HBB3I36xIII', 2 * len(name) + 2, kind, not red, left, right, child, at, length, 0) for name, kind, left, right, child, at, length, red in rows)
    packed += (b'\0' * 68 + struct.pack('<3I', FREE, FREE, FREE) + b'\0' * 48) * (-len(rows) % 4)
    first, first_short = store(packed, body, table, 512), store(struct.pack(f'<{len(shorts)}I', *shorts).ljust(-(-len(shorts) // 128) * 512, b'\xff'), body, table, 512)
    count = next(n for n in range(1, 110) if 128 * n >= len(table) + n)
    fats = range(len(table), len(table) + count)
    table = [*table, *[FAT] * count]
    head = struct.pack('<8s16x5H6x9I', b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1', 0x3E, 3, 0xFFFE, 9, 6, 0, count, first, 0, 4096, first_short, -(-len(shorts) // 128), END, 0)
    return head + struct.pack('<109I', *fats, *[FREE] * (109 - count)) + bytes(body) + struct.pack(f'<{128 * count}I', *table, *[FREE] * (128 * count - len(table)))


def pack(text):
    out = bytearray(b'\1')
    for start in range(0, len(text), 4096):
        part, seen, done, at = text[start:start + 4096], {}, bytearray(), 0
        while at < len(part):
            done.append(0)
            flags = len(done) - 1
            for bit in range(8):
                if at >= len(part):
                    break
                bits = max(4, (at - 1).bit_length())
                most, best, back = min((0xFFFF >> bits) + 3, len(part) - at), 2, 0
                for there in reversed(seen.get(part[at:at + 3], ())):
                    n = next((n for n in range(3, most) if part[there + n] != part[at + n]), most)
                    if n > best:
                        best, back = n, at - there
                    if n == most:
                        break
                step = best if back else 1
                done += struct.pack('<H', back - 1 << 16 - bits | best - 3) if back else part[at:at + 1]
                done[flags] |= bool(back) << bit
                for at in range(at, at + step):
                    seen.setdefault(part[at:at + 3], []).append(at)
                at += 1
        if len(done) > 4096:
            done, sort = part.ljust(4096, b'\0'), 0x3000
        else:
            sort = 0xB000
        out += struct.pack('<H', sort | len(done) - 1) + done
    return bytes(out)


def unpack(data):
    out, at = bytearray(), 1
    while at < len(data):
        head, start = struct.unpack_from('<H', data, at)[0], len(out)
        at, end = at + 2, at + (head & 0xFFF) + 3
        if not head & 0x8000:
            out, at = out + data[at:end], end
        while at < end:
            flags, at = data[at], at + 1
            for bit in range(8):
                if at < end and flags >> bit & 1:
                    token, bits, at = struct.unpack_from('<H', data, at)[0], max(4, (len(out) - start - 1).bit_length()), at + 2
                    for _ in range((token & 0xFFFF >> bits) + 3):
                        out.append(out[-(token >> 16 - bits) - 1])
                elif at < end:
                    out.append(data[at])
                    at += 1
    return bytes(out)


def made():
    """The streams of the project, with the modules as the sources are now: behind the properties that they have there."""
    streams = read(PROJECT.read_bytes())
    for file in SOURCES.iterdir():
        head = re.match(rb'(Attribute .*\r\n)+', unpack(streams['VBA/' + file.stem]))[0]
        streams['VBA/' + file.stem] = pack(head + file.read_bytes().replace(b'\r\n', b'\n').replace(b'\n', b'\r\n'))
    return streams


if __name__ == '__main__':
    if sys.argv[1:] == ['check']:
        same = made() == read(PROJECT.read_bytes())
        print('the project is what the sources say' if same else 'the sources have changed: python3 dev/vba.py')
        sys.exit(not same)
    if sys.argv[1:]:
        sys.exit(__doc__)
    PROJECT.write_bytes(write(made()))
    print(f'{PROJECT}: {PROJECT.stat().st_size} bytes')
