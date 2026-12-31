f = '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p13/lamb13.py'; s = open(f).read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
sub("q['er'] += 34 * g + g * (", "q['er'] += -6 * g + g * ("); sub("low=(210, 600)", "low=(214, 600)"); sub("상자 가운데 (300,660)", "상자 가운데 (304,660)")
sub("    for i in range(N * a // b, N * (a + 1) // b):\n", "    half = '--half' in sys.argv; fast = '--fastloop' in sys.argv                                                                                 # --fastloop: 되풀이 토막은 한 장 걸러 그리고 사이는 두 장을 섞는다. --half: 섞어 둔 장을 제대로 그린다\n    for i in range(N * a // b, N * (a + 1) // b):\n        if (fast and i >= LOOP[0] and i % 2) or (half and not (i >= LOOP[0] and i % 2)): continue\n")
s = s.rstrip('\n') + """
    if fast:
        for n in ('lamb', 'lamb-low'):
            for i in range(LOOP[0] + 1, N, 2): p, q = [cv2.imread(f'{Y}/film/{n}/{j:04d}.png', -1).astype(np.float32) for j in (i - 1, i + 1 if i + 1 < N else LOOP[0])]; a_ = (p[..., 3:] + q[..., 3:]) / 2; m = np.where(a_ > 0, (p[..., :3] * p[..., 3:] + q[..., :3] * q[..., 3:]) / np.maximum(2 * a_, 1e-3), 0); cv2.imwrite(f'{Y}/film/{n}/{i:04d}.png', np.concatenate([m, a_], 2).round().clip(0, 255).astype(np.uint8))
        print('사이 그림을 섞었다', flush=True)
"""
open(f, 'w').write(s)
