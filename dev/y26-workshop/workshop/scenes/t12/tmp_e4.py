f = '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/t12/t12.py'; s = open(f).read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
sub("(.006, .006, .010), (.046, .040, .070)))", "(.003, .003, .005), (.026, .023, .040)))")
sub("n.math('MULTIPLY', age, -1.15))))", "n.math('MULTIPLY', age, -1.15)))); k = n.math('MULTIPLY', k, n.map(x.outputs[2], 2.0, 2.7, 1., .12))")
sub("Specular_IOR_Level=.13,", "Specular_IOR_Level=.10, Specular_Tint=(.52, .70, 1., 1.),")
open(f, 'w').write(s)
