"""l01: p01 의 되풀이 영상 (6초, 끝이 처음으로 이어진다): 불말이 등 안을 한 바퀴 돈다"""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets']; import film as FL
DUR = 6.
SHOTS = {'a': dict(scene='p01', t=(0, DUR), key=15, blur=.5, loop=True)}
if __name__ == '__main__': FL.main(globals())
