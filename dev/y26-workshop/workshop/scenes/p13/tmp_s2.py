f = '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p13/sea.py'; s = open(f).read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
sub("r.light_linking.receiver_collection = r.light_linking.blocker_collection = g; dokdo(S); return S                       # rim: '나'의 가장자리에만 도는 해돋이 빛(붉은 양과 같은 빛)", "r.light_linking.receiver_collection = r.light_linking.blocker_collection = g; d = r.data.driver_add('energy').driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = 'k'; v.targets[0].id_type = 'LIGHT'; v.targets[0].id = S['key'].data; v.targets[0].data_path = 'energy'; d.expression = 'k * %.4f' % (RIM / 2.6); dokdo(S); return S                       # rim: '나'의 가장자리에만 도는 해돋이 빛(붉은 양과 같은 빛). 세기는 늘 해(key)를 따른다")
sub("S['rim'].data.energy = RIM * up; S['rim'].location", "S['rim'].location")
sub("FLAME = (433, 612)", "FLAME = (444, 604)")
open(f, 'w').write(s)
f = '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p12/p12.py'; s = open(f).read(); sub("FLAME = (576, 461)", "FLAME = (573, 528)"); open(f, 'w').write(s)
