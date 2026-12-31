"""x13-turn 에서 이어 그리기가 어려운 몇 구간만 최종과 같은 열쇠 간격으로 시험한다:  x13-test.py --keymul 1 --fps 30"""
import sys, os, importlib; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p13')]
import film as FL; T = importlib.import_module('x13-turn'); a, b = [float(v) for v in os.environ.get('SPAN', '.4,1.0').split(',')]; DUR = b; CUES = []; SHOTS = {n: {**s, 't': (max(s['t'][0], a), min(s['t'][1], b))} for n, s in T.SHOTS.items() if s['t'][0] < b and s['t'][1] > a}
def look(t, LK): LK.setdefault('far', LK[next(iter(LK))]); return T.look(t, LK)
if __name__ == '__main__': FL.main(globals())
