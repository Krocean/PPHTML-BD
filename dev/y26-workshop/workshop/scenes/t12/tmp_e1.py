f = '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/t12/t12.new.py'; s = open(f).read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
sub("WD, STEP, RIM, TURNS, DOME = 5.9, 4.1, 12.45, 3.95, .25", "WD, STEP, RIM, TURNS, DOME = 5.9, 4.25, 12.45, 3.70, .25")
sub("PHI0 = math.radians(-95.) - 2 * math.pi * TURNS", "PHI0 = math.radians(72.) - 2 * math.pi * 3.6                                             # 다 칠한 순간(TF) 촉은 위쪽에 있어, 뛰어드는 화면의 위로 빠져나간다")
sub("def turns(t): e = 3.6 / (TF - T0) * .92; return 3.6 * (max(t - T0, 0.) / (TF - T0)) ** .92 if t < TF else 3.6 + e * (t - TF)", "def turns(t): e = 3.6 / (TF - T0) * .92; return 3.6 * (max(t - T0, 0.) / (TF - T0)) ** .92 if t < TF else 3.6 + e * .012 * (1 - math.exp(-(t - TF) / .012))")
sub("math.exp(-RIM / .7)); f = PHI0", "math.exp(-RIM / .7)); f = PHI0"); sub("(1.25 + STEP * q)", "(.55 + STEP * q)")
open(f, 'w').write(s)
