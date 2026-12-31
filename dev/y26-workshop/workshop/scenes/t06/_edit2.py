import os; f='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/t06/t06.py'; s=open(f).read()
a="L = np.array([.050, .026, .019], 'f4') * (.25 + n[:, None])"; assert s.count(a)==1; s=s.replace(a,"L = np.array([.015, .034, .040], 'f4') * (.25 + n[:, None])")
open(f+'.new','w').write(s); os.replace(f+'.new',f)
