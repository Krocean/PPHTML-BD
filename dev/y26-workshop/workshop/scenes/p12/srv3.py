"""한 자리를 얻어 두고 시키는 대로 그리는 시험대. /dev/shm/p12srv.cmd 에 한 줄씩: 폴더 모듈 out.jpg 폭 표본 quick(0|1) 자리[;자리...] [이름=값,...]   끝: quit
   자리가 all 이면 온 장. 부를 때마다 파일을 새로 읽는다"""
import sys, os, time, importlib, traceback; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y + d) for d in ('/k', '/assets', '/scenes/p13', '/scenes/p12')]
import numpy as np, cv2, bpy, k26 as K
Q = '/dev/shm/p12srv.cmd'; LOG = open('/dev/shm/p12srv.log', 'a', buffering=1); idle = time.time()
def purge():
    for n, m in list(sys.modules.items()):
        g = getattr(m, '__file__', None) or ''
        if g.startswith((Y + '/scenes', Y + '/k/', Y + '/assets')) and n != '__main__': del sys.modules[n]
def run(line):
    """run [이름=값 ...] 파일.py 인자...  : 다른 도구(peek, patch, plate, film 장면)를 이 자리에서 그대로 돌린다"""
    global K, np
    import runpy, shlex; a = shlex.split(line)[1:]; E = {}
    while '=' in a[0] and not a[0].endswith('.py'): k, v = a.pop(0).split('=', 1); E[k] = v
    old = dict(os.environ); path = list(sys.path); os.environ.pop('QUICK', None); os.environ.update(E); purge(); t = time.time(); sys.argv = a; LOG.write(f'돌림 {line[4:]}\n')
    try: runpy.run_path(a[0], run_name='__main__')
    except SystemExit as e: LOG.write(f'나감 {e.code}\n') if e.code else None
    finally: os.environ.clear(); os.environ.update(old); sys.path[:] = path
    LOG.write(f'다 됨 {line[4:120]} 모두 {time.time() - t:.0f}s\n')
def job(line):
    global K
    if line.startswith('run '): return run(line)
    if line.startswith('sh '):                                                       # 자리를 쥔 채 다른 프로그램을 따로 돌린다(메모리를 많이 쓰는 끝손질)
        import subprocess; t = time.time(); r = subprocess.run(line[3:], shell=True, cwd=Y); LOG.write(f'다 됨 {line[3:110]} ({r.returncode}) 모두 {time.time() - t:.0f}s\n'); return
    purge(); import k26; K = k26
    d, m, out, w, spp, quick, boxes, *kv = line.split(); w, spp = int(w), int(spp); os.environ.pop('QUICK', None)
    if quick == '1': os.environ['QUICK'] = '1'
    M = importlib.import_module(m); [setattr(M, a.split('=')[0], float(a.split('=')[1])) for a in (kv[0].split(',') if kv else [])]; t = time.time(); h = w * 9 // 16; K.start(w, h, spp, threads=2, **M.START); S = M.build(); M.pose(S, 0.); bpy.context.view_layer.update(); r = K.SC().render; r.use_persistent_data = True; tb = time.time() - t; T = []
    for b in boxes.split(';'):
        x0, y0, x1, y1 = (0, 0, 1280, 720) if b == 'all' else [float(v) for v in b.split(',')]; k = w / 1280; X0, Y0, X1, Y1 = round(x0 * k), round(y0 * k), round(x1 * k), round(y1 * k); r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = (X0 + .1) / w, (X1 + .1) / w, 1 - (Y1 - .1) / h, 1 - (Y0 - .1) / h
        L = K.shoot(); f = np.zeros((h, w, 3), np.float32); Z = np.full((h, w), 10., np.float32); A = np.ones((h, w), np.float32); f[Y0:Y1, X0:X1] = L['rgb']; Z[Y0:Y1, X0:X1] = L['z']; A[Y0:Y1, X0:X1] = L['a']; p = M.post(S, dict(rgb=f, z=Z, a=A), 0.); img = K.finish(p.astype(np.float32), **M.LOOK)[Y0:Y1, X0:X1]; T.append(img); LOG.write(f'{out} {b} {L["sec"]:.1f}s\n')
        if b == 'all': np.savez(out + '.npz', rgb=f.astype(np.float16), z=Z, a=A)
    H = max(i.shape[0] for i in T); K.save(np.concatenate([np.concatenate([i, np.zeros((H - i.shape[0], i.shape[1], 3))], 0) for i in T], 1), out); LOG.write(f'다 됨 {out} 짓기 {tb:.0f}s 모두 {time.time() - t:.0f}s\n')
LOG.write(f'시작 {os.getpid()} {time.strftime("%H:%M:%S")}\n')
while time.time() - idle < 420:                                                      # 7분 동안 일이 없으면 자리를 내준다
    if not os.path.exists(Q): time.sleep(.4); continue
    os.replace(Q, Q + '.now'); L = open(Q + '.now').read().split('\n')
    for l in L:
        if l.strip() == 'quit': LOG.write('끝\n'); sys.exit()
        if l.strip():
            try: job(l)
            except Exception: LOG.write('탈 ' + traceback.format_exc() + '\n')
    idle = time.time()
LOG.write('쉼: 자리를 내준다\n')
