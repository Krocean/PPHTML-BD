"""뛰어드는 순간만(.40~.80초) 진짜 영화와 똑같은 방법으로 60장/초로 그려 본다: python dive.py --w 480 --spp 6 --fps 60 --keymul 1 --threads 2 --keep"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'scenes/t12')]
import film as FL, t12 as G
DUR = .8; look = lambda t, LK: G.look(t, {**LK, 'in': LK['back']}); SHOTS = {'back': {**G.SHOTS['back'], 't': (.6, .8)}, 'out': {**G.SHOTS['out'], 't': (.4, .6)}}
if __name__ == '__main__': FL.main(globals())
