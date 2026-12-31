"""끝손질 시험: 저장된 빛(film/<이름>-light.npz)에 색만 다시. python tone3.py out.jpg [이름] [폭]"""
import sys, os, numpy as np, cv2; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; import p12 as M, k26 as K
out = sys.argv[1]; name = sys.argv[2] if len(sys.argv) > 2 else 'p12'; w = int(sys.argv[3]) if len(sys.argv) > 3 else 1280
D = np.load(f'/tmp/claude-0/s/062179889096/scratchpad/y26/film/{name}-light.npz'); h = w * 9 // 16; L = dict(rgb=cv2.resize(D['rgb'].astype(np.float32), (w, h), interpolation=cv2.INTER_AREA), z=cv2.resize(D['z'].astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST), a=cv2.resize(D['a'].astype(np.float32), (w, h), interpolation=cv2.INTER_AREA))
K.start(w, h, 1, threads=1, **M.START); M.pose(None, 0.); import bpy; bpy.context.view_layer.update()
rgb = M.post(None, L, 0.); img = K.finish(rgb.astype(np.float32), **M.LOOK); K.save(img, out); k = w / 1280
for n, (x, y) in dict(paper=(420, 560), paper2=(700, 660), paper3=(300, 180), top=(700, 20), clock=(1180, 48), shade=(1140, 560), shade2=(455, 640), red=(1000, 685), box=(300, 495), ink=(676, 470), pen=(1160, 290)).items():
    q = img[int((y - 3) * k):int((y + 3) * k) + 1, int((x - 3) * k):int((x + 3) * k) + 1].reshape(-1, 3).mean(0); r = L['rgb'][int(y * k), int(x * k)]; print(f'{n:7s} 화면 {np.round(q * 255).astype(int)}  밝기 {q @ [.2126, .7152, .0722]:.2f}   빛 {np.round(r, 3)}')
