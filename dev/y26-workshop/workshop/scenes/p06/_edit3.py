f='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p06/p06.py'; s=open(f).read()
a="near = 0. if z is None else 1 - _ease(z, 22., 32.);"; assert s.count(a)==1
s=s.replace(a,"near = 0. if z is None else (1 - _ease(z, 22.4, 24.)) * _ease(K.where(z)[..., 2], .5, 1.2);")
open(f,'w').write(s)
