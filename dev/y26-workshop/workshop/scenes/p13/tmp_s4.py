f = '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p13/sea.py'; s = open(f).read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
sub("[g.objects.link(o) for o in S['me'].children_recursive if o.type in ('MESH', 'CURVES')]", "[g.objects.link(o) for o in S['me'].children_recursive if o.type in ('MESH', 'CURVES') and not any(m and 'scarf' in m.name for m in o.data.materials)]")
sub("RIM = 9.  ", "RIM = 34. ")
open(f, 'w').write(s)
