Y='/tmp/claude-0/s/062179889096/scratchpad/y26/'
f=Y+'scenes/p07/p07.py'; s=open(f).read()
def rep(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
rep("k = (px + j * .5 > 1050) & (px + j * .5 < 1264); return np.where(k & (h > .56), np.minimum(h, np.maximum(CAMP[2] - (600 - HOR) * d / F, .56)), h)","q = np.clip((px + j * .6 - 930) / 150, 0, 1); q = q * q * (3 - 2 * q); return np.where((q > 0) & (h > .56), np.minimum(h, np.maximum(CAMP[2] - (600 - HOR) * q * d / F, .56)), h)")
rep("풀잎 끝이 오르지 않는다","풀잎 끝이 오르지 않는다: 잔디 끝이 오른쪽으로 갈수록 천천히 낮아진다")
compile(s,f,'exec'); open(f+'.new','w').write(s); import os; os.replace(f+'.new',f)
