"""strip: 구운 불씨 그림 몇 장을 실물 크기로 늘어놓는다. python strip.py <이름> 42,45,48 [칸] [x0,y0,x1,y1 (576x384 안)] -> look/<이름>-part.jpg"""
import cv2, sys, numpy as np
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; nm, fs = sys.argv[1], [int(x) for x in sys.argv[2].split(',')]; C = int(sys.argv[3]) if len(sys.argv) > 3 else 4; b = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else None; R = []
for f in fs:
    a = cv2.imread(f'{Y}/film/ember/{nm}/{f:04d}.png')[:, :576].copy(); a = a[b[1]:b[3], b[0]:b[2]].copy() if b else a; cv2.putText(a, f'{f} {f / 30:.2f}', (6, 16), 0, .45, (255, 255, 255), 1, cv2.LINE_AA); R.append(a)
R += [np.zeros_like(R[0])] * (-len(R) % C); cv2.imwrite(f'{Y}/look/{nm}-part.jpg', np.concatenate([np.concatenate(R[i:i + C], 1) for i in range(0, len(R), C)]), [1, 92])
