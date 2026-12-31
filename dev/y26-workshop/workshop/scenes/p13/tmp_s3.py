f = '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p13/sea.py'; s = open(f).read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)
sub("S['rim'].location = d * 100; K.aim(S['rim'], (0, 0, 0));", "S['rim'].location = (d + [.62, 0, .34]) * 100; K.aim(S['rim'], (0, 0, 0));")
sub("RIM = 7.\n", "RIM = 9.                                                  # RIM: '나'의 테두리 빛의 세기. 매끈한 옷은 털과 달리 바로 뒤의 해를 받지 못해, 해가 있는 오른쪽으로 조금 비켜 비춘다\n")
open(f, 'w').write(s)
