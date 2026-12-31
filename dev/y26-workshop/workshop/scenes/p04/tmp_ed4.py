import ast
f='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p04/seven.py'; s=open(f).read()
def rep(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:110]); s=s.replace(a,b)
rep("def shot(t, sub=SUB):",'''def draw():
    """--fast: 빠른 그리개(k/fast.py)로. 잘라 그리기를 모르니 렌즈를 당기고 밀어 네모 자리만 온 화면으로 그린다"""
    if '--fast' not in sys.argv: return K.shoot()
    import fast as Q; s = K.SC(); r, d = s.render, s.camera.data; w, h = (BOX[2] - BOX[0]) * 2, (BOX[3] - BOX[1]) * 2; o = r.resolution_x, r.resolution_y, d.lens, d.shift_x, d.shift_y; W2, H2 = o[0], o[1]
    r.resolution_x, r.resolution_y, d.lens = w, h, o[2] * W2 / w; d.shift_x = (BOX[0] * 2 + w / 2 - W2 / 2 + o[3] * W2) / w; d.shift_y = (H2 / 2 + o[4] * W2 - BOX[1] * 2 - h / 2) / w
    try: bpy.context.view_layer.update(); return Q.shoot()
    finally: r.resolution_x, r.resolution_y, d.lens, d.shift_x, d.shift_y = o
def shot(t, sub=SUB):''')
rep("L = K.shoot(); F = F + L['rgb'] / sub","L = draw(); F = F + L['rgb'] / sub")
if 'import bpy' not in s and ', bpy' not in s: s=s.replace("import numpy as np","import bpy, numpy as np",1)
ast.parse(s); open(f,'w').write(s); print('ok', 'bpy' in s[:1500])
