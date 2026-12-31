import os; Y='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p07/'
f=Y+'crowd.py'; s=open(f).read()
def rep(a,b,n=1): global s; assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
rep("calm = x > 700; H[calm & (H == 2)] = 0;","calm = x > 700; H[(x > 628) & (H == 2)] = 0;")
open(f+'.new','w').write(s); os.replace(f+'.new',f)
f=Y+'p07.py'; s=open(f).read()
rep("kit.cached('crowd4', ","kit.cached('crowd5', ")
rep("((.40, .69, .4, -1), (-.60, .30, 1.7, 1), (.18, -.44, 2.6, -1))","((.40, .69, .4, 1), (-.60, .30, 1.7, 1), (.18, -.44, 2.6, -1))")
open(f+'.new','w').write(s); os.replace(f+'.new',f)
