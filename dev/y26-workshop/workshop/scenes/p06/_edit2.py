f='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p06/p06.py'; s=open(f).read()
a="m = k * (1 - _ease(e, -4.6, -.75)) * (1 - .85 * _ease(q, 3.7, 5.6)); T ="; assert s.count(a)==1
s=s.replace(a,"near = 0. if z is None else 1 - _ease(z, 22., 32.); m = k * (1 - _ease(e, -4.6, -.75)) * (1 - (.85 + .05 * near) * _ease(q, 3.7 - 1.15 * near, 5.6 - 1.9 * near)); T =")
open(f,'w').write(s)
