"""만드는 데 오래 걸리는 것(사람, 그물)을 한 번만 계산해 두고 읽는다. 재료(people.py 의 해당 부분)가 바뀌면 저절로 다시 만든다."""
import bpy, os, hashlib, numpy as np, people
def _src(a, b):
    s = open(people.__file__, encoding='utf8').read(); i = s.find(a) if a else 0; j = s.find(b) if b else len(s); return s[max(i, 0):j if j > 0 else len(s)]
PART = dict(me=lambda: _src('', 'def _dancer('), rider=lambda: _src('', '# ---------------------------------------------------------------- 강강술래') + _src('RIDER=', 'def m_crowd'))
PART['air'] = lambda: _src('', '# ---------------------------------------------------------------- 강강술래') + _src('RIDER=', 'def m_crowd') + open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rider.py'), encoding='utf8').read()
def cached(here, name, make, part='me'):
    """make() 가 돌려준 뿌리 물체와 자식들을 .blend 로 저장. 돌려주는 값: 뿌리"""
    d = os.path.join(here, 'cache'); os.makedirs(d, exist_ok=True); key = hashlib.md5((PART[part]() + name).encode()).hexdigest()[:10]; f = os.path.join(d, f'{name}.blend'); kf = f[:-6] + '.key'
    if os.path.exists(f) and os.path.exists(kf) and open(kf).read() == key:
        with bpy.data.libraries.load(f) as (a, b): b.objects = a.objects
        for o in b.objects: bpy.context.scene.collection.objects.link(o)
        bpy.context.view_layer.update(); return next(o for o in b.objects if o.parent is None)
    r = make(); bpy.context.view_layer.update(); bpy.data.libraries.write(f, {r, *r.children_recursive}, compress=True); open(kf, 'w').write(key); return r
def arrays(here, name, make, key=''):
    """make() -> dict(이름: 배열). 반정밀로 줄여 npz 로"""
    d = os.path.join(here, 'cache'); os.makedirs(d, exist_ok=True); f = os.path.join(d, name + '.npz')
    if os.path.exists(f):
        z = np.load(f)
        if str(z['key']) == key: return {k: z[k] for k in z.files if k != 'key'}
    A = make(); np.savez_compressed(f, key=key, **A); return A
