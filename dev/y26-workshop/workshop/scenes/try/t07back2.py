"""t07 의 0.5~0.95초: 진짜 배경에서 번진 원반으로 넘어가는 자리(TK .86)"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/t07')]
import t07 as M
g = dict(vars(M)); q = M.SHOTS; g['DUR'] = .96; g['SHOTS'] = {'clean': q['clean'], 'out': {**q['out'], 't': (0, .97)}}; g['mix'] = lambda t, G: G['out']['rgb']; g['LOOKT'] = (2., 2.1)
if __name__ == '__main__': import film as FL; FL.main(g)
