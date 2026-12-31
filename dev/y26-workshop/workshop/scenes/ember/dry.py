"""dry.py <파일> : 그리지 않고 자세만 훑어 오류를 찾는다"""
import sys, runpy, time; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
import play as P
def w(name, sec, pose, **k):
    t0 = time.time(); n = 0
    for i in range(0, round(sec * 30), 4): pose(i / 30); n += 1
    pose(sec - 1 / 30); print(name, 'ok', n, 'poses', round((time.time() - t0) / n * 1000), 'ms each', flush=True)
P.write = w; f = sys.argv[1]; sys.argv = [f]; runpy.run_path(f, run_name='__main__')
