f = '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p13/sea.py'; s = open(f).read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
sub("S['me'] = people.me('stand', power=.001);", "S['me'] = people.me(page=13, power=.001);")
sub("size=18); dokdo(S); return S", "size=18); r = S['rim'] = K.light('SUN', (0, 100, 8), (0, 0, 0), e=0., col=(1., .40, .15), size=2.2, name='rim', cam=False); r.visible_glossy = False; g = bpy.data.collections.new('나만'); [g.objects.link(o) for o in S['me'].children_recursive if o.type in ('MESH', 'CURVES')]; r.light_linking.receiver_collection = r.light_linking.blocker_collection = g; dokdo(S); return S                       # rim: '나'의 가장자리에만 도는 해돋이 빛(붉은 양과 같은 빛)")
sub("K.aim(S['key'], (0, 0, 0)); S['fill']", "K.aim(S['key'], (0, 0, 0)); S['rim'].data.energy = RIM * up; S['rim'].location = d * 100; K.aim(S['rim'], (0, 0, 0)); S['fill']")
sub("MEPX = (404, 668)\n", "MEPX = (404, 668); RIM = 7.\n")
open(f, 'w').write(s)
