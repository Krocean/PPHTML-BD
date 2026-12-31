import sys; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/scenes/t10', Y + '/k']; n, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); sys.argv = [sys.argv[0], *sys.argv[4:]]
import t10, film as FL; g = vars(t10); g['SHOTS'][n] = dict(g['SHOTS'][n], t=(a, b)); FL.main(g)
