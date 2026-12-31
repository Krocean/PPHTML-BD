"""진짜 맥 사진 모아 보기: P k/shots.py <폴더> <나갈 그림> [이름 …]"""
import sys, cv2, numpy as np, os, glob, re
D, o = sys.argv[1:3]; F = sys.argv[3:] or sorted([os.path.basename(f)[:-4] for f in glob.glob(D + '/*.jpg')], key=lambda s: [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', s)])
def c(f):
    i = cv2.imread(f'{D}/{f}.jpg'); i = cv2.resize(i[96:672], (640, 360), interpolation=cv2.INTER_AREA) if i is not None else np.zeros((360, 640, 3), np.uint8); cv2.putText(i, f, (6, 350), 0, .7, (0, 0, 255), 2); return i
P = [c(f) for f in F]; P += [np.zeros_like(P[0])] * (-len(P) % 4); cv2.imwrite(o, np.vstack([np.hstack(P[k:k + 4]) for k in range(0, len(P), 4)]), [1, 84]); print(o, len(F))
