import cv2, numpy as np, sys
E='/tmp/claude-0/s/136130341520/scratchpad/eye'; N=[int(q) for q in sys.argv[2].split(',')]; c=int(sys.argv[3]) if len(sys.argv)>3 else 3; w=int(sys.argv[4]) if len(sys.argv)>4 else 853; T=[cv2.resize(cv2.imread(f'{E}{sys.argv[1]}/f_{i:04d}.png'),(w,w*9//16),interpolation=cv2.INTER_AREA) for i in N]
while len(T)%c: T.append(T[0]*0)
cv2.imwrite(f'{E}{sys.argv[1]}.jpg',np.vstack([np.hstack(T[j:j+c]) for j in range(0,len(T),c)]),[1,92])
