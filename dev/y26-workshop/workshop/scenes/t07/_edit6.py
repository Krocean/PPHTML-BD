import os; Y='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/'
def edit(f,R):
    s=open(f).read()
    for a,b in R: assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
    open(f+'.new','w').write(s); os.replace(f+'.new',f)
edit(Y+'p06/p06.py',[
 ("def sea(rgb, z=None, k=SEA, c=None, reach=24., gold=None):","def sea(rgb, z=None, k=SEA, c=None, reach=24., gold=None, sky=None):"),
 ("s = (min(k * 1.05, 1.) * (z > 900) * _ease(a, 4.5, 19.))[..., None]","s = (min(k * 1.05, 1.) * ((z > 900) if sky is None else sky) * _ease(a, 4.5, 19.))[..., None]"),
 ("gold=None if S is None else S.get('gold')).astype(np.float32)","gold=None if S is None else S.get('gold'), sky=None if S is None else S.get('sky')).astype(np.float32)"),
])
edit(Y+'t07/t07.py',[
 ("    S['gold'] = None ","    S['gold'] = S['sky'] = None "),
 ("fk = float(sm(t, .16, .85)); far = ","fk = float(sm(t, .16, .85)); sk = cv2.GaussianBlur((z > 900).astype(np.float32), (0, 0), max((.6 + 15 * fk) * q, .5)); far = "),
 ("+ P.gilt(z) * (1 - k), 0, 1).astype(np.float32); return out","+ P.gilt(z) * (1 - k), 0, 1).astype(np.float32); S['sky'] = sk * (1 - S['gold']); return out"),
])
