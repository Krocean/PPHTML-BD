"""see: 이미 그린 60장짜리 그림(fr/*.npz)을 지금 바로 눈으로 본다. 마지막 톤으로 바꿔 한 장에 모은다.
    P see.py <영화 파일> <shot> 번호,번호,… [--w 640] [--cols 3] [--crop x,y,w,h(0~1)] [--out look/x.jpg]"""
import sys, os, importlib, argparse; Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; [sys.path.insert(0, Y + d) for d in ('/k', '/assets', '/scenes')]
import numpy as np, cv2, glob
a = argparse.ArgumentParser(); a.add_argument('file'); a.add_argument('shot'); a.add_argument('n'); a.add_argument('--w', type=int, default=640); a.add_argument('--cols', type=int, default=3); a.add_argument('--crop', default=''); a.add_argument('--out', default=''); a.add_argument('--dir', default=''); a = a.parse_args()
f = os.path.abspath(a.file); name = os.path.splitext(os.path.basename(f))[0]; D = a.dir or sorted(glob.glob(f'{Y}/film/{name}-1600-*/fr'), key=os.path.getmtime)[-1]; C = []
import k26 as K
for i in [int(x) for x in a.n.split(',')]:
    p = f'{D}/{a.shot}-{i:05d}.npz'
    if not os.path.exists(p): continue
    z = np.load(p); rgb = z['rgb'].astype(np.float32); img = K.finish(rgb, vignette=0.) if hasattr(K, 'finish') else rgb
    if a.crop: x, y, w, h = [float(q) for q in a.crop.split(',')]; H, W = img.shape[:2]; img = img[int(y * H):int((y + h) * H), int(x * W):int((x + w) * W)]
    s = a.w / img.shape[1]; img = cv2.resize(np.clip(img, 0, 1).astype(np.float32), None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_NEAREST); b = (img * 255).round().astype(np.uint8)[..., ::-1].copy(); cv2.putText(b, f'{i} {i / 60:.2f}', (8, 20), cv2.FONT_HERSHEY_SIMPLEX, .55, (0, 0, 0), 3); cv2.putText(b, f'{i} {i / 60:.2f}', (8, 20), cv2.FONT_HERSHEY_SIMPLEX, .55, (255, 255, 255), 1); C.append(b)
C += [np.zeros_like(C[0])] * (-len(C) % a.cols); o = a.out or f'{Y}/look/see-{name}.jpg'; cv2.imwrite(o, np.concatenate([np.concatenate(C[q:q + a.cols], 1) for q in range(0, len(C), a.cols)]), [cv2.IMWRITE_JPEG_QUALITY, 90]); print(o)
