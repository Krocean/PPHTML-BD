"""film.py FILM.mov SHEET.jpg NAME... : what is seen on the screen after each key? The deck "film" fills the screen; at the foot of its pages stand four squares with the
number of the slide, one that changes with each picture of the page and one that is black once the page lives. The first moment of a slide is its still picture.
How far a page has come in: how much of what is new since its first moment is there. Written down: every step of it, and how long the screen stood still."""
import subprocess
import sys
from PIL import Image, ImageChops, ImageDraw, ImageStat
W, H = 320, 180
RATE = int(sys.argv.pop(1)) if sys.argv[1].isdigit() else 60          # pictures a second: each stands as long as it stood on the screen
film, sheet, names = sys.argv[1], sys.argv[2], sys.argv[3:]
pipe = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', film, '-vf', f'fps={RATE},scale={W}:{H}:flags=area', '-pix_fmt', 'gray', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
frames = []
while len(data := pipe.stdout.read(W * H)) == W * H:
    frames.append(Image.frombytes('L', (W, H), data))
times = [i / RATE for i in range(len(frames))]
print(f'{len(frames)} pictures, {times[-1]:.2f} s')
square = lambda im, x: ImageStat.Stat(im.crop((x // 4 + 2, 171, x // 4 + 8, 177))).mean[0]        # noqa: E731
number = lambda im: sum((square(im, 600 + 44 * k) < 110) << k for k in range(4))        # noqa: E731
apart = lambda a, b: ImageStat.Stat(ImageChops.difference(a, b)).mean[0]        # noqa: E731
rows, at = [], [number(im) for im in frames]
begin = next((i for i in range(len(at)) if at[i:i + 9] == [1] * 9), 0); at = [0] * begin + at[begin:]          # before that: PowerPoint's window
for n, name in enumerate(names, 1):
    mine = [i for i, m in enumerate(at) if m == n]
    if not mine:
        print(f'{n:2} {name}: not seen'); continue
    a, b = mine[0], mine[-1]; t0 = times[a]; page = [frames[i].crop((0, 0, W, 168)) for i in range(a, b + 1)]; t = [round((times[i] - t0) * 1000) for i in range(a, b + 1)]
    lives = next((k for k in range(len(page)) if square(frames[a + k], 864) < 110), None)
    end = next((k for k in range(len(page)) if t[k] > (t[lives] if lives is not None else 0) + 3500), len(page) - 1)
    first = page[lives] if lives is not None else page[0]; whole = apart(first, page[end]) or 1; far = [1 - apart(im, page[end]) / whole for im in page[:end + 1]]
    clock = [round(square(frames[a + k], 820)) for k in range(end + 1)]; seen = [k for k in range(1, end + 1) if apart(page[k], page[k - 1]) > .02 or abs(clock[k] - clock[k - 1]) > 9]
    gaps = sorted(((t[q] - t[p], t[p]) for p, q in zip(seen, seen[1:])), reverse=True)[:3]
    steps = [k for k in range(lives or 0, end + 1) if .02 < far[k] < .97 and apart(page[k], page[k - 1]) > .02]
    when = lambda x: next((t[k] - t[lives or 0] for k in range(lives or 0, end + 1) if far[k] >= x), None)        # noqa: E731
    print(f'{n:2} {name}: lives {t[lives] if lives is not None else None} ms after its first moment; came in by 10/50/90 %: {when(.1)} {when(.5)} {when(.9)} ms, seen in {len(steps)} pictures, longest wait between them '
          f'{max([t[q] - t[p] for p, q in zip(steps, steps[1:])] or [0])} ms; the screen stood still: {", ".join(f"{d} at {w}" for d, w in gaps)}; before it lived it changed by {max([apart(page[0], im) for im in page[:(lives or 0) + 1]] or [0]):.2f}')
    print('   ', ' '.join(f'{t[k]}:{round(far[k] * 100)}' for k in range(end + 1) if (k == 0 or apart(page[k], page[k - 1]) > .02 or k == lives) and t[k] < (t[lives or 0]) + 2600)[:900])
    start = t[lives or 0] - 120; row = Image.new('RGB', (12 * 213, 134), 'white'); draw = ImageDraw.Draw(row)
    for j in range(12):
        k = max((k for k in range(len(page)) if t[k] <= max(0, start + j * 120)), default=0)
        row.paste(frames[a + k].resize((211, 119)), (j * 213, 13)); draw.text((j * 213 + 2, 0), f'{name} {start + j * 120}', fill='black')
    rows.append(row)
if rows:
    big = Image.new('RGB', (rows[0].width, sum(r.height for r in rows)), 'white')
    for i, r in enumerate(rows):
        big.paste(r, (0, i * r.height))
    big.save(sheet, quality=60)
