"""l10: p10 의 되풀이 영상 (4초, 끝이 처음으로 이어진다)"""
import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets']; import film as FL
DUR = 4.
SHOTS = {'a': dict(scene='p10', t=(0, DUR), key=15, blur=.5, loop=True)}
if __name__ == '__main__': FL.main(globals())
