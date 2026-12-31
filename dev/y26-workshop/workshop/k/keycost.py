"""keycost: 넘김 영화의 열쇠 그림 한 장이 CPU 를 얼마나 쓰는지 잰다(기다린 시간이 아니라 일한 초).  P k/keycost.py scenes/x13/x13-dawn.py a 45 "1600:8,1600:4,1280:4,1600:1" """
import sys, os, time, runpy, importlib
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes']
f, shot, idx, sets = sys.argv[1], sys.argv[2], int(sys.argv[3]), [tuple(map(int, q.split(':'))) for q in sys.argv[4].split(',')]
import film as FL, k26 as K, bpy; K._room.done = 1
D = f'/dev/shm/kc-{os.getpid()}'; os.makedirs(D + '/keys', exist_ok=True); [open(f'{D}/keys/{shot}-{i:04d}.npz', 'w').close() for i in range(idx)]
orig = FL.shoot; t0 = [time.process_time(), time.time()]
def shoot(vector=True):
    s = K.SC(); print(f'  장면과 자리 잡기 CPU {time.process_time() - t0[0]:.1f}', flush=True)
    for w, spp in sets:
        s.render.resolution_x, s.render.resolution_y = w, w * 9 // 16; s.cycles.samples = spp; a, b = time.process_time(), time.time(); orig(vector); print(f'  {w} 표본 {spp}: CPU {time.process_time() - a:.1f}s  시계 {time.time() - b:.1f}s', flush=True)
    import shutil; shutil.rmtree(D, ignore_errors=True); os._exit(0)
FL.shoot = shoot; sys.argv = [f, '--final', '--shot', shot, '--stage', 'keys', '--dir', D, '--out', D + '/x'] + sys.argv[5:]; sys.path.insert(0, os.path.dirname(os.path.abspath(f))); runpy.run_path(f, run_name='__main__')
