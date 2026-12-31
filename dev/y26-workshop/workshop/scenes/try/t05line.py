"""t05 의 0.93초에 달 위를 지나는 가는 줄 찾기: 마지막 화질과 같은 열쇠 간격(초당 24)으로 0.8~1.03초만"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/t05')]
import t05 as M
g = dict(vars(M)); s = M.SHOTS['out']; g['SHOTS'] = {'out': {**s, 't': (20 / 24, 25 / 24)}}
if __name__ == '__main__': import film as FL; FL.main(g)
