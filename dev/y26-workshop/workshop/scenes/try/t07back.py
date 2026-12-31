"""t07 의 0~0.75초: 도는 날개 뒤에 진짜 배경이 보이는지"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/t07')]
import t07 as M
g = dict(vars(M)); q = M.SHOTS; g['DUR'] = .75; g['SHOTS'] = {'clean': q['clean'], 'out': {**q['out'], 't': (0, .8)}}; g['mix'] = lambda t, G: G['out']['rgb']; g['LOOKT'] = (2., 2.1)
if __name__ == '__main__': import film as FL; FL.main(g)
