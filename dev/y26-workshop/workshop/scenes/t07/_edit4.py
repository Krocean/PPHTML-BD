import os; f='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/t07/t07.py'; s=open(f).read()
a="S['gold'] = np.clip(np.maximum(O[..., 3], hub) * k + P.gilt(z) * (1 - k), 0, 1).astype(np.float32)"; assert s.count(a)==1
s=s.replace(a,"Y_ = np.array([.2126, .7152, .0722], np.float32); S['gold'] = np.clip(np.maximum(np.clip((O[..., :3] @ Y_) / np.maximum(out @ Y_, 1e-4), 0, 1), hub) * k + P.gilt(z) * (1 - k), 0, 1).astype(np.float32)")
a="금빛을 지킬 자리(돌아 번진 날개의 짙기)"; assert s.count(a)==1; s=s.replace(a,"금빛을 지킬 자리(그 점의 빛 가운데 돌아 번진 날개에서 온 몫)")
open(f+'.new','w').write(s); os.replace(f+'.new',f)
