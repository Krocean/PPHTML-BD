import os; Y='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/'
def edit(f,R):
    s=open(f).read()
    for a,b in R: assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
    open(f+'.new','w').write(s); os.replace(f+'.new',f)
edit(Y+'p06/p06.py',[
 ("def sea(rgb, z=None, k=SEA, c=None, reach=24.):","def sea(rgb, z=None, k=SEA, c=None, reach=24., gold=None):"),
 ("g = gilt(z, c); m = m","g = gilt(z, c) if gold is None else gold; m = m"),
 ("reach=24. + 40. * float(_ease(-t, .28, .85)))","reach=24. + 40. * float(_ease(-t, .28, .85)), gold=None if S is None else S.get('gold'))"),
])
edit(Y+'t07/t07.py',[
 ("    if psi < .03: return rgb, z\n    h, w = z.shape; q = w / K.W;","    S['gold'] = None                                                                                # 금빛을 지킬 자리(돌아 번진 날개의 짙기). 없으면 6장이 깊이로 스스로 찾는다\n    if psi < .03: return rgb, z\n    h, w = z.shape; q = w / K.W;"),
 ("out = rgb * (1 - k) + new * k; return out.astype(np.float32),","out = rgb * (1 - k) + new * k; S['gold'] = np.clip(np.maximum(O[..., 3], hub) * k + P.gilt(z) * (1 - k), 0, 1).astype(np.float32); return out.astype(np.float32),"),
])
