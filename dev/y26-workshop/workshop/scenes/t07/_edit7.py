import os; f='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/t07/t07.py'; s=open(f).read()
a="np.where(O[..., 3] > .45, np.minimum(z, d[0] + .4), z * (1 - zk) + zs * zk).astype(np.float32)"; assert s.count(a)==1
s=s.replace(a,"np.where(O[..., 3] > .45, np.minimum(z, d[0] + .4), np.exp(np.log(np.maximum(z, .01)) * (1 - zk) + np.log(np.maximum(zs, .01)) * zk)).astype(np.float32)"); open(f+'.new','w').write(s); os.replace(f+'.new',f)
