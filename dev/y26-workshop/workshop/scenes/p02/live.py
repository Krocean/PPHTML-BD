"""장면을 한 번만 세워 두고, 명령 파일이 올 때마다 고쳐서 다시 그린다(시험용).  python live.py p02 ; echo "shot('a.jpg')" > /dev/shm/p02.cmd"""
import sys, os, time, traceback, importlib, contextlib, io
name = sys.argv[1]; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes/' + name]
import k26 as K, numpy as np, bpy, cv2, math
base = '/dev/shm/' + name; TH = int(sys.argv[2]) if len(sys.argv) > 2 else 2
def load():
    global P, S
    K._x = 1; P = importlib.import_module(name) if name not in sys.modules else importlib.reload(sys.modules[name]); K.start(640, 360, 16, threads=TH, **P.START); S = P.build(); P.pose(S, 0.)
def shot(out, w=640, spp=12, box=None, look=None, t=0., raw=False, guide=False):
    """box=(cx,cy,배율): 화면 그 자리를 배율만큼 확대해서 그린다(렌즈를 당긴 것과 같다)"""
    P.pose(S, t); c = bpy.context.scene.camera.data
    if box: cx, cy, m = box; s0 = c.shift_y; sx0 = c.shift_x; c.shift_x = m * ((cx - 640) / 1280 + sx0); c.shift_y = -m * (cy - 360 - s0 * 1280) / 1280; c.lens *= m
    bpy.context.view_layer.update(); L = K.shoot(w, w * 9 // 16, spp); rgb = L['rgb'] if raw else P.post(S, L, t); img = K.finish(rgb.astype(np.float32), **{**P.LOOK, **(look or {})}); f = out if out.startswith('/') else Y + '/look/' + out; K.save(img, f); print('shot', out, round(L['sec'], 1), 's'); P.L = L; P.img = img
    return img
if __name__ == '__main__':
    t = time.time(); load(); print('ready', round(time.time() - t, 1), flush=True); open(base + '.done', 'w').write('ready')
    while True:
        if os.path.exists(base + '.cmd'):
            time.sleep(.05); src = open(base + '.cmd').read(); os.remove(base + '.cmd'); b = io.StringIO()
            if src.strip() == 'quit': break
            with contextlib.redirect_stdout(b):
                try: exec(compile(src, 'cmd', 'exec'), globals())
                except Exception: traceback.print_exc(file=b)
            open(base + '.out', 'w').write(b.getvalue()); open(base + '.done', 'w').write('done')
        time.sleep(.1)
