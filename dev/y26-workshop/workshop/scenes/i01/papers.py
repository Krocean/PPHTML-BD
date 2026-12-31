"""papers: 여는 영화의 마지막 열쇠 열여섯 장에서 종이 말이 도는 띠만 다시 그려 넣는다(종이 말의 걸음이 끝 장에서 튀던 것을 고친 뒤). 
   P scenes/i01/papers.py draw      띠만 그린다 -> film/i01-band/keys
   P scenes/i01/papers.py join      옛 열쇠에 끼워 넣는다 -> film/i01-1600-8-60/keys (나머지는 그대로 잇는다)"""
import sys, os, numpy as np; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0] = [Y + '/k', Y + '/assets', Y + '/scenes/p01', Y + '/scenes/i01']
OLD, BAND, NEW = Y + '/film/keep/i01-1600-8-60/keys', Y + '/film/i01-band', Y + '/film/i01-1600-8-60'; B0, B1, FIRST = 116, 384, 16
if sys.argv[1] == 'draw':
    import film as FL, k26 as K, i01 as I
    os.makedirs(BAND + '/keys', exist_ok=True); [open(f'{BAND}/keys/c-{i:04d}.npz', 'a').close() for i in range(FIRST) if not os.path.exists(f'{BAND}/keys/c-{i:04d}.npz')]          # 있는 척: 그리지 않고 넘어간다
    draw = FL.shoot
    def shoot(vector=True):
        r = K.SC().render; r.use_border = r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0., 1., 1 - B1 / 900, 1 - B0 / 900
        L = draw(vector); r.use_border = r.use_crop_to_border = False; assert L['rgb'].shape[:2] == (B1 - B0, 1600), L['rgb'].shape; out = dict(sec=L['sec'], rgb=np.zeros((900, 1600, 3), np.float32), z=np.full((900, 1600), 1e5, np.float32), m=np.zeros((900, 1600, 4), np.float32), a=np.ones((900, 1600), np.float32))
        for k in ('rgb', 'z', 'm'): out[k][B0:B1] = L[k]
        return out
    FL.shoot = shoot; sys.argv = [Y + '/scenes/i01/i01.py', '--final', '--spp', '8', '--shot', 'c', '--stage', 'keys', '--dir', BAND]; FL.main(vars(I))
else:
    os.makedirs(NEW + '/keys', exist_ok=True); w = np.zeros(900, np.float32); y = np.arange(900); w = np.clip(np.minimum(y - B0 - 4, B1 - 5 - y) / 14., 0, 1).astype(np.float32); w = (w * w * (3 - 2 * w))[:, None, None]
    for f in sorted(os.listdir(OLD)):
        o = f'{NEW}/keys/{f}'
        if os.path.exists(o): os.remove(o)
        if not f.startswith('c-') or int(f[2:6]) < FIRST: os.link(f'{OLD}/{f}', o); continue
        a, b = np.load(f'{OLD}/{f}'), np.load(f'{BAND}/keys/{f}'); rgb = a['rgb'].astype(np.float32) * (1 - w) + b['rgb'].astype(np.float32) * w; z, m = a['z'].copy(), a['m'].copy(); q = w[:, 0, 0] > .5; z[q], m[q] = b['z'][q], b['m'][q]; np.savez(o + '.tmp.npz', rgb=rgb.astype(np.float16), z=z, m=m); os.replace(o + '.tmp.npz', o)
    print(len(os.listdir(NEW + '/keys')), '장')
