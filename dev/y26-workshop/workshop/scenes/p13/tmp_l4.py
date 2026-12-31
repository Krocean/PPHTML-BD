f = '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p13/lamb13.py'; s = open(f).read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
sub("HOP = [(.50, .84, .62, .30, .215), (.95, 1.21, .30, .09, .150), (1.31, 1.50, .09, .0, .075)]; TURN = (3.66, 3.98, .17); LOOKME, LOOKSUN = 64., 126.", "HOP = [(.50, .82, .60, .29, .165), (.93, 1.19, .29, .09, .125), (1.29, 1.48, .09, .0, .065)]; TURN = (3.66, 3.97, .145); LOOKME, LOOKSUN = 74., 124.")
sub("REST, UP, SUNW = -56., 26., 106.", "REST, UP, SUNW = -56., 40., 106.")
sub("q['x'] = .62; q['psi'] = -84", "q['x'] = .60; q['psi'] = -84"); sub("(1 + .12 * bump(t, .55, .64, .80))", "(1 + .06 * bump(t, .55, .64, .80))"); sub("(h / .215) ** .5", "(h / .165) ** .5", 2)
sub("q['up'] = 17 * lk + 15 * e(t, 4.18, 4.84); q['hp'] = 26 * lk + 13 * e(t, 4.24, 4.90)", "q['up'] = 27 * lk + 19 * e(t, 4.18, 4.84); q['hp'] = 17 * lk + 8 * e(t, 4.24, 4.90)")
sub("    g = e(t, 4.1, 4.8); q['er'] += g * (", "    g = e(t, 4.1, 4.8); q['er'] += 34 * g + g * ("); sub("q['el'] += g * (3.5", "q['el'] += 40 * g + g * (3.5"); sub("q['el'] += 52 * math.exp", "q['el'] -= 60 * math.exp")
open(f, 'w').write(s)
