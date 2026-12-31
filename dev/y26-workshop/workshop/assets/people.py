"""'나'와 사람들: 뒷모습만으로 무게와 마음이 읽히는 사람.
  import sys; sys.path.insert(0,'.../y26/assets'); import people
  o=people.me('stand')                   긴 패딩, 붉은 목도리, 비니, 오른손에 손등. 발 = 원점(z=0), 얼굴 = +y, 키 1.72 m. 부모(빈 물체)를 옮기고 돌리면 다 따라간다
     자세: stand lookup walk sit hold strike parasol shout / side='left' 는 좌우를 뒤집는다 / power = 등불의 세기(W)
  o=people.me(page=7,power=40.)          그 장의 '나'(1..13): 달마다 다른 옷과 몸짓. 목은 늘 붉다. 화면에서 70~130 px 이어도 윤곽만으로 읽히게 팔과 몸 사이를 비웠다
     1 올려다봄 | 2 이마에 손을 대고 오른쪽 먼 곳(등불은 왼손) | 3 두 팔을 활짝(오른손 자루에 등불) | 4 짧은 패딩, 한 팔은 하늘 한 손은 허리(바닥 등불) | 5 봄 점퍼, 쪼그려 손을 내밂(바닥)
     6 두 손을 입에 모아 외침(바닥) | 7 반팔 반바지에 붉은 수건, 펄쩍(바닥. 원점은 발밑의 땅) | 8 왼손으로 제 볼을 꼬집음 | 9 왼손에 양산, 하늘을 봄 | 10 카디건, 바닥에 大 자로 누움(원점 = 골반, 머리 = +y, 얼굴 = 위)
     11 왼팔로 왼쪽 위 하늘을 가리킴 | 12 두 손을 모으고 고개를 숙임(바닥) | 13 그대로 섬.  옷 색은 people.CLOTH(쪽 이름 m05 처럼 적으면 그 장만), 옷본은 people.WEAR
     o['lantern'] = 등불 가운데(만들 때의 월드 좌표). 부모를 옮긴 뒤에는 people.lantern_pos(o). strike 는 o['grip'] = 당목을 쥔 자리
     people.sway(o,t,wind=1.)            t 초의 바람: 목도리 끝이 날리고 손등이 흔들린다
  people.lantern(radius=.13,power=40.)   손등만(13장 큰 등의 작은 판: 열두 모 나무 살, 낮은 지붕). 원점 = 등의 가운데. style='ball' = 예전의 종이 공. 모두 바꾸려면 people.LAMP='ball'
  people.dancers(36,9.,phase=0.)         강강술래 고리(가운데 = 원점). phase 0..1 = 한 바퀴
  people.snowboarder('grab')             원점 = 보드 가운데. 'ride' 'fallen' 은 눈 = z 0
  people.crowd(points)                   멀리서 보는 사람들 수천 명(인스턴스), 얼굴 = +y
  o=people.santa('ride')                 썰매 끝에 옆으로 선 산타(한 손 고삐, 한 손은 앞쪽 하늘을 가리킨다). 'fly' 는 앉아서 모는 모습. 앞 = +x, 원점 = 썰매 가운데
     people.hair(t,o)                    t 초의 머리카락, 옷자락, 모자
처음 만들 때만 오래 걸리고(20~40초) 그다음부터는 옆의 cache/ 에서 1초 안팎에 꺼낸다. 이 파일을 고치면 바뀐 부분만 다시 계산한다.
모양은 numpy(뼈대 -> 부피를 녹여 붙임 -> 그물), 재질은 Cycles 노드."""
import ast
import hashlib
import math
import os
import numpy as np
import bpy
from mathutils import Vector, Matrix
from scipy import ndimage as ndi, sparse
from scipy.interpolate import CubicSpline, PchipInterpolator
from skimage.measure import marching_cubes

R=np.radians
WARM=(1.,.45,.120)                                    # 2100 K 쯤의 불빛(화면에서 곱게 보이도록 조금 눅인 값)
def _n(v): v=np.asarray(v,float); return v/max(np.linalg.norm(v),1e-12)
def _rot(ax,deg):
    a=R(deg); c,s=math.cos(a),math.sin(a)
    return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
# ---------------------------------------------------------------- 저장해 둔 그물(무거운 계산은 한 번만)
CACHE=os.path.join(os.path.dirname(os.path.abspath(__file__)),'cache')
with open(os.path.abspath(__file__),encoding='utf-8') as _f: _SRC=_f.read()                 # 읽어 들인 그 순간의 소스(나중에 파일이 바뀌어도 섞이지 않게)
_TOPS={}
def _names(n):
    o=set(); q=[n]
    while q:
        a=q.pop(); o.add(a.id) if type(a) is ast.Name else None; q+=ast.iter_child_nodes(a)
    return o
def _tops():
    """맨 바깥 이름 -> (소스, 문법 나무)"""
    if not _TOPS:
        L=_SRC.split('\n')
        for n in ast.parse(_SRC).body:
            if isinstance(n,(ast.FunctionDef,ast.ClassDef)): names=[n.name]
            elif isinstance(n,ast.Assign): names=[t.id for q in n.targets for t in ast.walk(q) if isinstance(t,ast.Name)]
            else: continue
            for k in names: _TOPS[k]=('\n'.join(L[n.lineno-1:n.end_lineno]),n)
    return _TOPS
_LOOK={'mesh','strands','_obj','_empty','_mat','NT','_M','_LIVE','_SANTA','_Store','_memo','CACHE','_SRC','_TOPS','_tops','_pool','sway','hair','lantern_pos','POSE','RIDER','WARM','PAGE','CLOTH','WEAR','_globe','_ball','_drum','_boxes','_lift','LAMP','SLAT','PANE','_stick','_parasol','_board','_sled'}   # 재질과 배치는 그물에 영향이 없다
def _hash(fn,args):
    T=_tops(); seen=set(); todo=[fn]
    while todo:
        k=todo.pop()
        if k in seen or k not in T or k in _LOOK or k.startswith('m_'): continue
        seen.add(k); todo+=_names(T[k][1])
    return hashlib.sha1(('\n'.join(T[k][0] for k in sorted(seen))+repr(args)).encode()).hexdigest()[:14]
class _Store:
    """with _Store('me',이름,인자): 안에서 부른 _memo 의 결과를 차례로 저장하거나 꺼낸다. 여러 프로그램이 함께 써도 된다(임시 이름에 쓰고 바꿔 끼운다)"""
    cur=None
    def __init__(s,fn,tag,args,keep=True): s.path=os.path.join(CACHE,'%s-%s-%s.npz'%(fn,tag,_hash(fn,args))); s.keep=keep; s.new=[]; s.old=None; s.i=0
    def __enter__(s):
        try:
            with np.load(s.path,allow_pickle=False) as z:
                n=z['n']; s.old=[tuple(z['a%d_%d'%(i,j)] for j in range(m)) for i,m in enumerate(n)]
        except Exception: s.old=None
        s.prev=_Store.cur; _Store.cur=s; return s
    def __exit__(s,et,ev,tb):
        _Store.cur=s.prev
        if et is None and s.old is None and s.keep and s.new:
            tmp='%s.%d.tmp'%(s.path,os.getpid())
            try:
                os.makedirs(CACHE,exist_ok=True)
                with open(tmp,'wb') as f: np.savez(f,n=np.array([len(q) for q in s.new]),**{'a%d_%d'%(i,j):a for i,q in enumerate(s.new) for j,a in enumerate(q)})
                os.replace(tmp,s.path)
            except OSError: pass
        return False
def _memo(f):
    """f() 는 배열의 묶음. 저장된 것이 있으면 재지 않고 꺼낸다"""
    s=_Store.cur
    if s is not None and s.old is not None and s.i<len(s.old): s.i+=1; return s.old[s.i-1]
    r=tuple(np.asarray(a).astype(np.float32) if np.asarray(a).dtype==np.float64 else np.asarray(a).astype(np.int32) if np.asarray(a).dtype==np.int64 else np.asarray(a) for a in f())
    if s is not None: s.new.append(r)
    return r
# ---------------------------------------------------------------- 잡음
_rg=np.random.default_rng(7)
_LAT=ndi.gaussian_filter(_rg.standard_normal((64,64,64)).astype('f4'),1.5,mode='wrap'); _LAT/=_LAT.std()
def noise(P,f,o=(0,0,0)):
    """부드러운 3차원 잡음(대략 -2..2). f: 1 m 안의 굴곡 수(축마다 다르게도)"""
    q=np.asarray(P,'f4')*(np.asarray(f,'f4')*5.)+np.asarray(o,'f4')*17.3
    return ndi.map_coordinates(_LAT,[q[...,0],q[...,1],q[...,2]],order=1,mode='grid-wrap')
# ---------------------------------------------------------------- 부피
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
class Chain:
    """굽은 관. nodes: (x,y,z,가로 반폭 a,깊이 반폭 b). lat: 가로 방향. disp(v,th,P,loc): 겉을 부풀리는 함수(+ 바깥)"""
    def __init__(s,nodes,lat=(1,0,0),n=12,cap=(None,None),disp=None,tag=0,pad=.05,closed=False,flat=(None,None)):
        q=np.asarray(nodes,float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:3],axis=0),axis=1))]; u=np.linspace(0,L[-1],n)
        f=CubicSpline(L,q[:,:3],bc_type='periodic' if closed else 'natural') if len(q)>2 else (lambda t: q[0,:3]+(q[1,:3]-q[0,:3])*(t/L[-1])[:,None])
        s.c=f(u); s.a=PchipInterpolator(L,q[:,3])(u) if len(q)>2 else np.interp(u,L,q[:,3]); s.b=PchipInterpolator(L,q[:,4])(u) if len(q)>2 else np.interp(u,L,q[:,4])
        T=np.gradient(s.c,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]
        lat=np.asarray(lat,float); lat=np.broadcast_to(lat,(len(q),3)) if lat.ndim==1 else lat; lt=np.stack([np.interp(u,L,lat[:,k]) for k in range(3)],1)
        s.X=lt-(lt*T).sum(1)[:,None]*T; s.X/=np.linalg.norm(s.X,axis=1)[:,None]; s.Y=np.cross(T,s.X); s.T=T
        s.s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.c,axis=0),axis=1))]; s.L=s.s[-1]
        s.cap=np.minimum(s.a,s.b).copy()
        if cap[0] is not None: s.cap[0]=cap[0]
        if cap[1] is not None: s.cap[-1]=cap[1]
        s.disp=disp; s.tag=tag; s.flat=flat; m=np.maximum(s.a,s.b).max()+pad; s.lo=s.c.min(0)-m; s.hi=s.c.max(0)+m
    def dist(s,P):
        N=len(P); D=np.full(N,9.,'f4'); V=np.zeros(N,'f4'); H=np.zeros(N,'f4'); K=len(s.c)-1
        for i in range(K):
            A=s.c[i].astype('f4'); T=(s.c[i+1]-s.c[i]).astype('f4'); L=float(np.linalg.norm(T)); t1=T/L; ta=P@t1-float(A@t1)
            g=.09+.25*max(s.a[i],s.b[i]); j=np.nonzero((ta>(-g if i else -9.))&(ta<(L+g if i<K-1 else 9.)))[0]      # 이 마디 둘레의 점만 잰다
            if len(j)==0: continue
            ta=ta[j]; X=_n(s.X[i]+s.X[i+1]); X=_n(X-(X@t1)*t1).astype('f4'); Y=np.cross(t1,X).astype('f4'); q=P[j]-A; h=np.clip(ta/L,0,1); t=ta-h*L
            a=s.a[i]+(s.a[i+1]-s.a[i])*h; b=s.b[i]+(s.b[i+1]-s.b[i])*h; c=s.cap[i]+(s.cap[i+1]-s.cap[i])*h
            if i==0 and s.flat[0] is not None: t=np.maximum(t,0)
            if i==K-1 and s.flat[1] is not None: t=np.minimum(t,0)
            u=(q@X)/a; w=(q@Y)/b; t=t/c; f=np.sqrt(u*u+w*w+t*t)+1e-5; g=np.sqrt((u/a)**2+(w/b)**2+(t/c)**2)+1e-5; d=np.maximum((f-1)*f/g,-np.minimum(a,b)).astype('f4')
            m=d<D[j]; k=j[m]; D[k]=d[m]; V[k]=(s.s[i]+h*L)[m]; H[k]=np.arctan2(w,u)[m]
        return D,V,H
    def loc(s,V,H):                                   # 관을 따라 도는 좌표(이음매가 없는 잡음용)
        r=np.interp(V,s.s,(s.a+s.b)/2); return np.stack([np.cos(H)*r,np.sin(H)*r,V],-1)
    def field(s,P):
        out=np.full(len(P),1.,'f4'); m=((P>s.lo)&(P<s.hi)).all(1)
        if m.any():
            q=P[m]; D,V,H=s.dist(q)
            if s.disp is not None:
                near=np.abs(D)<.09
                if near.any(): D[near]-=s.disp(V[near],H[near],q[near],s.loc(V[near],H[near]))
            if s.flat[0] is not None: D=smax(D,(s.c[0]-q)@s.T[0],s.flat[0])
            if s.flat[1] is not None: D=smax(D,(q-s.c[-1])@s.T[-1],s.flat[1])
            out[m]=D
        return out
def union(parts):
    """parts: [(Chain 또는 함수, 녹이는 폭)]"""
    def f(P):
        D=None
        for c,k in parts:
            d=c.field(P) if isinstance(c,Chain) else c(P); D=d if D is None else smin(D,d,k)
        return D
    return f
def bounds(chains,pad=.02):
    return np.min([c.lo for c in chains],0)-pad, np.max([c.hi for c in chains],0)+pad
def _pool(f,items):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(2) as e: return list(e.map(f,items))
def iso(field,lo,hi,h,band=.03,B=8):
    """필요한 칸만 재서 겉면을 뽑는다"""
    lo=np.asarray(lo,float); n=np.maximum(np.ceil((np.asarray(hi)-lo)/(h*B)).astype(int),1)
    bc=np.stack(np.meshgrid(*[lo[i]+(np.arange(n[i])+.5)*h*B for i in range(3)],indexing='ij'),-1).reshape(-1,3).astype('f4'); dc=field(bc); act=np.abs(dc)<h*B*.9+band
    o=np.arange(B)*h; O=np.stack(np.meshgrid(o,o,o,indexing='ij'),-1).reshape(-1,3).astype('f4')
    W=np.repeat(np.where(dc>0,1.,-1.).astype('f4')[:,None],B**3,1); Q=(bc[act]-h*B/2+0.)[:,None,:]+O[None]; Q=Q.reshape(-1,3).astype('f4')
    W[act]=np.concatenate(_pool(field,np.array_split(Q,max(1,len(Q)//90000)))).reshape(-1,B**3)
    F=W.reshape(*n,B,B,B).transpose(0,3,1,4,2,5).reshape(n*B); v,f,_,_=marching_cubes(F,0.,spacing=(h,h,h)); return v+lo,f[:,::-1].astype(np.int64)
def relax(V,F,it=2,lam=.5,mu=-.52):
    """계단 자국만 편다"""
    n=len(V); e=np.concatenate([F[:,[i,(i+1)%F.shape[1]]] for i in range(F.shape[1])]); A=sparse.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr(); A.data[:]=1; d=np.maximum(np.asarray(A.sum(1)).ravel(),1); V=V.copy()
    for _ in range(it):
        for l in (lam,mu): V+=l*(A@V/d[:,None]-V)
    return V
def _surf(field,lo,hi,h,it=2,band=.03,B=8): v,f=iso(field,lo,hi,h,band,B); return relax(v,f,it),f
def surf(field,lo,hi,h,it=2,band=.03,B=8): return _memo(lambda: _surf(field,lo,hi,h,it,band,B))
# ---------------------------------------------------------------- 그물을 Blender 로
def _obj(name,data,par=None,mat=None):
    o=bpy.data.objects.new(name,data); bpy.context.scene.collection.objects.link(o)
    if mat is not None:
        for m in (mat if isinstance(mat,(list,tuple)) else [mat]): data.materials.append(m)
    if par is not None: o.parent=par
    return o
def _empty(name,size=.2):
    o=bpy.data.objects.new(name,None); o.empty_display_size=size; bpy.context.scene.collection.objects.link(o); return o
def mesh(name,V,F,mat=None,par=None,attr=None,smooth=True,midx=None):
    V=np.asarray(V,'f4'); F=np.asarray(F,np.int32); k=F.shape[1]; me=bpy.data.meshes.new(name)
    me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32))
    if midx is not None: me.polygons.foreach_set('material_index',np.asarray(midx,np.int32))
    if not smooth: me.polygons.foreach_set('use_smooth',np.zeros(len(F),bool))      # 새 그물은 처음부터 매끈하게 본다
    for n,v in (attr or {}).items():
        v=np.asarray(v,'f4'); a=me.attributes.new(n,'FLOAT_VECTOR' if v.ndim==2 else 'FLOAT','POINT'); a.data.foreach_set('vector' if v.ndim==2 else 'value',v.ravel())
    me.update(calc_edges=True); return _obj(name,me,par,mat)
def strands(name,P,r0,r1,mat=None,par=None,attr=None):
    """P (가닥,점,3): 머리카락, 술, 보풀. 굵기 r0(뿌리) -> r1(끝)"""
    N,K=P.shape[:2]; c=bpy.data.hair_curves.new(name); c.add_curves([K]*N); c.points.foreach_set('position',np.asarray(P,'f4').ravel())
    c.points.foreach_set('radius',np.tile(np.linspace(r0,r1,K),N).astype('f4'))
    for k,v in (attr or {}).items(): c.attributes.new(k,'FLOAT','CURVE').data.foreach_set('value',np.asarray(v,'f4'))
    return _obj(name,c,par,mat)
def grid_faces(nu,nv,wrap=True):
    """nu: 둘레, nv: 길이. 꼭짓점 번호 = v*nu+u"""
    u=np.arange(nu if wrap else nu-1); v=np.arange(nv-1); U,Vv=np.meshgrid(u,v); a=Vv*nu+U; b=Vv*nu+(U+1)%nu; return np.stack([a,b,b+nu,a+nu],-1).reshape(-1,4)
def tube(path,rad,nu=12,nv=None,lat=None):
    """가는 관(살, 줄, 자루)"""
    p=np.asarray(path,float); rad=np.broadcast_to(np.asarray(rad,float),(len(p),)); T=np.gradient(p,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-12
    x=np.asarray(lat if lat is not None else ((0,0,1) if abs(T[0][2])<.9 else (1,0,0)),float); X=[]
    for t in T: x=_n(x-(x@t)*t); X.append(x)
    X=np.array(X); Y=np.cross(T,X); a=np.linspace(0,2*np.pi,nu,endpoint=False); V=p[:,None]+rad[:,None,None]*(np.cos(a)[None,:,None]*X[:,None]+np.sin(a)[None,:,None]*Y[:,None]); return V.reshape(-1,3),grid_faces(nu,len(p))
def join(items):
    V=[];F=[];M=[];n=0
    for i,(v,f) in enumerate(items): V.append(v); F.append(np.asarray(f)+n); M.append(np.full(len(f),i)); n+=len(v)
    return np.concatenate(V),np.concatenate(F),np.concatenate(M)
# ---------------------------------------------------------------- 재질
class NT:
    """노드를 짧게 쓰는 도구"""
    def __init__(s,name):
        s.m=bpy.data.materials.new(name)
        if not s.m.node_tree: s.m.use_nodes=True
        s.t=s.m.node_tree; s.t.nodes.clear(); s.out=s.t.nodes.new('ShaderNodeOutputMaterial')
    def __call__(s,kind,_o=None,_p=None,**k):
        n=s.t.nodes.new('ShaderNode'+kind)
        for a,v in (_p or {}).items(): setattr(n,a,v)
        for a,v in k.items():
            a=a.replace('_',' '); i=n.inputs[int(a[1:])] if a[:1]=='i' and a[1:].isdigit() else n.inputs[a]
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
            else: i.default_value=v
        return n if _o is None else n.outputs[_o]
    def math(s,op,a,b=0.,c=0.,clamp=False): return s('Math',0,dict(operation=op,use_clamp=clamp),i0=a,i1=b,i2=c)
    def ramp(s,f,stops):
        n=s.t.nodes.new('ShaderNodeValToRGB'); e=n.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p,c) in zip(e,stops): q.position=p; q.color=(*c,1) if len(c)==3 else c
        s.t.links.new(f,n.inputs[0]); return n.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        n=s.t.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=mode
        for i,v in ((n.inputs[0],f),(n.inputs[6],a),(n.inputs[7],b)):
            if isinstance(v,bpy.types.NodeSocket): s.t.links.new(v,i)
            else: i.default_value=v if not isinstance(v,tuple) or len(v)==4 else (*v,1)
        return n.outputs[2]
    def end(s,sh): s.t.links.new(sh.outputs[0] if hasattr(sh,'outputs') else sh,s.out.inputs[0]); return s.m
_M={}
def _mat(key,make):
    m=_M.get(key)
    try:
        if m is not None and m.name: return m
    except ReferenceError: pass
    _M[key]=make(); return _M[key]
def m_coat(col=(.0135,.0142,.0170)):
    """나일론 겉감: 누빔 실선과 박음질 땀, 실선에 모이는 잔주름, 날 선 구김"""
    def f():
        t=NT('coat'); q=t('Attribute','Vector',dict(attribute_name='quilt')); v=t('Attribute','Fac',dict(attribute_name='seam')); inv=t.math('SUBTRACT',1.,v,clamp=True); near=t.math("POWER",inv,2.8); line=t.math('POWER',inv,16.)
        wr=t('TexNoise','Color',None,Vector=q,Scale=9.,Detail=2.); qd=t('VectorMath',0,dict(operation='ADD'),i0=q,i1=t('VectorMath',0,dict(operation='SCALE'),i0=wr,Scale=.050))
        pv=t('VectorMath',0,dict(operation='MULTIPLY'),i0=qd,i1=(1.,1.,.20)); pk=t('TexNoise','Fac',None,Vector=pv,Scale=58.,Detail=3.,Roughness=.6); pk=t.math('ABSOLUTE',t.math('SUBTRACT',pk,.5)); pk=t.math('MULTIPLY',t.math('SUBTRACT',.5,pk),2.)     # 세로 잔주름: 둥근 등, 날 선 골
        r1=t('TexNoise','Fac',None,Vector=t('VectorMath',0,dict(operation='MULTIPLY'),i0=qd,i1=(1.,1.,.62)),Scale=17.,Detail=4.,Roughness=.55,Distortion=.5); r1=t.math('POWER',t.math('SUBTRACT',1.,t.math('MULTIPLY',t.math('ABSOLUTE',t.math('SUBTRACT',r1,.5)),3.4),clamp=True),1.6)                              # 구김의 등성이
        vo=t('TexVoronoi','Distance',dict(feature='SMOOTH_F1'),Vector=qd,Scale=24.,Smoothness=.35); big=t('TexNoise','Fac',None,Vector=q,Scale=6.5,Detail=3.); fi=t('TexNoise','Fac',None,Vector=q,Scale=520.,Detail=1.)
        h=t.math('ADD',t.math('MULTIPLY',r1,.0040),t.math('MULTIPLY',vo,.0055)); h=t.math('ADD',h,t.math('MULTIPLY',big,.010)); h=t.math('ADD',h,t.math("MULTIPLY",t.math("MULTIPLY",pk,near),.0042)); h=t.math('SUBTRACT',h,t.math('MULTIPLY',line,.0030))
        b1=t('Bump','Normal',None,Strength=.80,Distance=1.,Height=h); b3=t('Bump','Normal',None,Strength=.10,Distance=.0006,Height=fi,Normal=b1)
        c=t.mix(t.math('MULTIPLY',near,.45),t.mix(big,(*[x*.72 for x in col],1),(*[x*1.35 for x in col],1)),(.0045,.0046,.0055,1)); ro=t.math('ADD',.30,t.math('MULTIPLY',big,.24))
        return t.end(t('BsdfPrincipled',None,None,Base_Color=c,Roughness=ro,Normal=b3,Specular_IOR_Level=.50,Sheen_Weight=.10,Sheen_Roughness=.35))
    return _mat(('coat',col),f)
def m_wool(name,col,scale=1.,rib=False):
    def f():
        t=NT(name); q=t('TexCoord','Object'); n=t('TexNoise','Fac',None,Vector=q,Scale=260.*scale,Detail=3.); g=t('TexNoise','Fac',None,Vector=q,Scale=30.*scale,Detail=3.); w=t('TexVoronoi','Distance',None,Vector=q,Scale=210.*scale)
        b=t('Bump','Normal',None,Strength=.55,Distance=.003,Height=t.math('ADD',n,w)); c=t.mix(g,(*[x*.55 for x in col],1),(*[x*1.35 for x in col],1))
        return t.end(t('BsdfPrincipled',None,None,Base_Color=c,Roughness=.92,Normal=b,Specular_IOR_Level=.18,Sheen_Weight=.55,Sheen_Roughness=.45,Sheen_Tint=(*[min(1,x*3+.12) for x in col],1)))
    return _mat((name,col),f)
def m_plain(name,col,rough=.6,spec=.4,bump=(60.,.3,.004),sheen=0.,metal=0.,coat=0.):
    def f():
        t=NT(name); q=t('TexCoord','Object'); n=t('TexNoise','Fac',None,Vector=q,Scale=bump[0],Detail=5.,Roughness=.6); b=t('Bump','Normal',None,Strength=bump[1],Distance=bump[2],Height=n)
        c=t.mix(n,(*[x*.7 for x in col],1),(*[x*1.25 for x in col],1))
        return t.end(t('BsdfPrincipled',None,None,Base_Color=c,Roughness=t.math('ADD',rough-.08,t.math('MULTIPLY',n,.16)),Normal=b,Specular_IOR_Level=spec,Sheen_Weight=sheen,Metallic=metal,Coat_Weight=coat,Coat_Roughness=.15))
    return _mat((name,col),f)
def m_fiber(name,col,mel=None):
    def f():
        t=NT(name)
        if mel is not None:
            h=t('BsdfHairPrincipled'); h.parametrization='MELANIN'; h.inputs['Melanin'].default_value=mel; h.inputs['Melanin Redness'].default_value=.55; h.inputs['Roughness'].default_value=.32; h.inputs['Radial Roughness'].default_value=.45; h.inputs['Random Color'].default_value=.25; return t.end(h)
        d=t('BsdfDiffuse',None,None,Color=(*col,1)); r=t('BsdfTranslucent',None,None,Color=(*[min(1,x*1.4) for x in col],1)); return t.end(t('MixShader',None,None,Fac=.4,i1=d.outputs[0],i2=r.outputs[0]))
    return _mat((name,col),f)
def m_skin(): return _mat('skin',lambda: _skin())
def _skin():
    t=NT('skin'); q=t('TexCoord','Object'); n=t('TexNoise','Fac',None,Vector=q,Scale=90.,Detail=4.); b=t('Bump','Normal',None,Strength=.12,Distance=.002,Height=n)
    return t.end(t('BsdfPrincipled',None,None,Base_Color=(.42,.235,.155,1),Roughness=.5,Normal=b,Subsurface_Weight=.25,Subsurface_Radius=(.012,.005,.003),Subsurface_Scale=1.))
def m_paper(R0,gain):
    """한지: 섬유가 비치고, 불꽃 쪽이 밝고, 가장자리로 갈수록 붉게 저문다"""
    def f():
        t=NT('hanji'); q=t('TexCoord','Object'); fl=(0.,0.,-.12*R0); d=t('VectorMath',0,dict(operation='NORMALIZE'),i0=t('VectorMath',0,dict(operation='SUBTRACT'),i0=q,i1=fl)); I=t('VectorTransform',0,dict(vector_type='VECTOR',convert_from='WORLD',convert_to='OBJECT'),Vector=t('NewGeometry','Incoming')); I=t('VectorMath',0,dict(operation='NORMALIZE'),i0=I)
        m=t.math('ABSOLUTE',t('VectorMath','Value',dict(operation='DOT_PRODUCT'),i0=d,i1=I)); core=t.math('POWER',m,7.); wide=t.math('POWER',m,1.3)
        k=1/R0; f1=t('TexNoise','Fac',None,Vector=t('VectorMath',0,dict(operation='MULTIPLY'),i0=q,i1=(5*k,5*k,1.2*k)),Scale=2.6,Detail=6.,Roughness=.7,Distortion=2.2); f2=t('TexNoise','Fac',None,Vector=q,Scale=1.7*k,Detail=3.); f3=t('TexVoronoi','Distance',dict(feature='DISTANCE_TO_EDGE'),Vector=t('VectorMath',0,dict(operation='MULTIPLY'),i0=q,i1=(3.2*k,3.2*k,1.3*k)),Scale=2.2)
        fib=t.math('MULTIPLY',t.math('ADD',.66,t.math('MULTIPLY',f1,.62)),t.math('ADD',.8,t.math('MULTIPLY',f2,.4))); fib=t.math('MULTIPLY',fib,t.math('ADD',.86,t.math('MULTIPLY',t.math('SMOOTH_MIN',f3,.12,.05),1.2)))
        for sc,rt,wd,am in ((3.1,.4,30.,.26),(4.4,1.9,38.,.20)):
            qv=t('VectorRotate',0,dict(rotation_type='EULER_XYZ'),Vector=q,Rotation=(rt,rt*.7,rt*1.6)); n1=t('TexNoise','Fac',None,Vector=t('VectorMath',0,dict(operation='MULTIPLY'),i0=qv,i1=(k*1.6,k*1.6,k*.55)),Scale=sc,Detail=1.5,Distortion=1.6); ln=t.math('SUBTRACT',1.,t.math('MULTIPLY',t.math('ABSOLUTE',t.math('SUBTRACT',n1,.5)),wd),clamp=True); gate=t.math('GREATER_THAN',t('TexNoise','Fac',None,Vector=qv,Scale=5.*k),.50); fib=t.math('MULTIPLY',fib,t.math('SUBTRACT',1.,t.math('MULTIPLY',t.math('MULTIPLY',ln,gate),am)))
        L=t.math('ADD',t.math('ADD',.34,t.math('MULTIPLY',wide,1.25)),t.math('MULTIPLY',core,2.4)); L=t.math('MULTIPLY',t.math('MULTIPLY',L,fib),gain)
        c=t.ramp(t.math('ADD',t.math('MULTIPLY',wide,.6),t.math('MULTIPLY',core,.4)),[(0.,(1.,.235,.010)),(.45,(1.,.36,.030)),(.8,(1.,.50,.072)),(1.,(1.,.66,.19))])
        e=t('Emission',None,None,Color=c,Strength=L); df=t('BsdfDiffuse',None,None,Color=(.34,.24,.11,1)); a=t('AddShader',None,None,i0=e.outputs[0],i1=df.outputs[0]); m=t.end(a); m.cycles.emission_sampling='NONE'; return m
    return _mat(('hanji',round(R0,4),round(gain,4)),f)
def m_pane(R0,gain):
    """살 뒤의 한지: 살이 묻히지 않게 고르고 차분한 빛에, 불꽃 자리만 작게 뜨겁다(어두운 살은 밝은 종이 앞에서 쉽게 사라진다)"""
    def f():
        t=NT('hanji.pane'); q=t('TexCoord','Object'); d=t('VectorMath',0,dict(operation='NORMALIZE'),i0=t('VectorMath',0,dict(operation='SUBTRACT'),i0=q,i1=(0.,0.,-.12*R0))); I=t('VectorTransform',0,dict(vector_type='VECTOR',convert_from='WORLD',convert_to='OBJECT'),Vector=t('NewGeometry','Incoming')); I=t('VectorMath',0,dict(operation='NORMALIZE'),i0=I)
        m=t.math('ABSOLUTE',t('VectorMath','Value',dict(operation='DOT_PRODUCT'),i0=d,i1=I)); wide=t.math('POWER',m,1.4); fib=t.math('ADD',.80,t.math('MULTIPLY',t('TexNoise','Fac',None,Vector=t('VectorMath',0,dict(operation='MULTIPLY'),i0=q,i1=(9/R0,9/R0,2/R0)),Scale=1.,Detail=5.,Roughness=.7,Distortion=1.5),.40))
        L=t.math('MULTIPLY',t.math('MULTIPLY',t.math('ADD',.50,t.math('ADD',t.math('MULTIPLY',wide,.62),t.math('MULTIPLY',t.math('POWER',m,16.),2.0))),fib),gain); c=t.ramp(wide,[(0.,(1.,.200,.010)),(.40,(1.,.290,.028)),(.78,(1.,.375,.054)),(1.,(1.,.470,.105))])
        m=t.end(t('AddShader',None,None,i0=t('Emission',None,None,Color=c,Strength=L).outputs[0],i1=t('BsdfDiffuse',None,None,Color=(.34,.24,.11,1)).outputs[0])); m.cycles.emission_sampling='NONE'; return m
    return _mat(('pane',round(R0,4),round(gain,4)),f)
def m_glow(name,col,s):
    def f():
        t=NT(name); m=t.end(t('Emission',None,None,Color=(*col,1),Strength=s)); m.cycles.emission_sampling='NONE'; return m
    return _mat((name,col,s),f)
# ---------------------------------------------------------------- 손등
LAMP='lattice'                                        # 'lattice' 13장 큰 등의 작은 판(나무 살 등), 'ball' 예전의 종이 공
def _lift(l,obs):
    """이 등불(l)은 obs 에 가려지지도, obs 를 비추지도 않는다: 둘레를 비추는 빛은 종이 공 때와 같고, 살은 빛나는 종이 앞에 검게 선다. 해와 달에는 obs 도 그림자를 드리운다"""
    try:
        c=bpy.data.collections.new('lantern.clear'); [c.objects.link(o) for o in obs]; l.light_linking.blocker_collection=l.light_linking.receiver_collection=c
        for q in c.collection_objects: q.light_linking.link_state='EXCLUDE'
    except Exception:
        for o in obs: o.visible_shadow=False
def _boxes(B):
    """각재 묶음: (가운데 p, 가로 방향 x, 바깥 방향 y, 가로, 두께, 높이)"""
    V=[];F=[]; q=np.array([[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])
    for i,(p,x,y,w,d,h) in enumerate(B):
        for a in (-.5,.5):
            for b in (-.5,.5):
                for c in (-.5,.5): V.append(np.asarray(p,float)+np.asarray(x,float)*a*w+np.asarray(y,float)*b*d+np.array([0,0,c*h]))
        F.append(q+8*i)
    return np.array(V),np.concatenate(F)
def _drum(par,C,rad,power,hang=True,top=None,k=1.,vent=False):
    """작은 나무 살 등: 열두 모 통(기둥, 가는 살, 띠 둘) 안에서 한지가 빛나고, 처마가 조금 나온 낮은 지붕과 받침 테가 있다. vent = 지붕 가운데가 뚫려 위에서도 불빛이 보인다(10장).
    화면에서 12~30 px 이라 살은 적고 조금 굵다. 높이, 불빛, 매단 점은 종이 공과 같다. C = 가운데, top = 매단 점"""
    C=np.asarray(C,float); tp=np.asarray(top,float)-C if top is not None else np.array([0,0,rad*1.9]); root=_empty('lantern.globe',.05); root.parent=par; root.location=C; root['pivot']=tuple(map(float,tp)); root['home']=tuple(map(float,C)); root['hang']=bool(hang)
    n=12; R0=.865*rad; z0,z1,z2=-.985*rad,-.835*rad,.640*rad; A=2*np.pi*(np.arange(n)+.5)/n; at=lambda a,r: np.stack([r*np.cos(a),r*np.sin(a)],-1); ca=math.cos(np.pi/n)
    def poly(pr): V=np.array([[*at(a,r),z] for r,z in pr for a in A]); return V,grid_faces(n,len(pr))
    P=poly([(R0*.955,z1-.02*rad),(R0*.955,z2+.02*rad)]+([(1e-3,z2+.05*rad)] if vent else [])); p=mesh('lantern.paper',*P,m_pane(rad,PANE*(max(power,.01)/40.)**(.5 if power<40 else .2)*(max(1.,min(2.4,(40./max(power,.01))**.5)) if vent else 1.)),root,smooth=False); p.visible_shadow=False; p.visible_diffuse=False
    B=[]; H=z2-z1; m=(z1+z2)/2
    for a in A: o=np.array([np.cos(a),np.sin(a),0]); B.append(([*at(a,R0),m],[-o[1],o[0],0],o,.095*rad,.085*rad,H))                                       # 기둥
    for i in range(n):
        a=2*np.pi*i/n; o=np.array([np.cos(a),np.sin(a),0]); x=np.array([-o[1],o[0],0]); w=2*R0*math.sin(np.pi/n)
        for u in SLAT: B.append((o*R0*ca+x*u*w+[0,0,m],x,o,.030*rad,.045*rad,H))                                                                           # 가는 살
        for f in (.335,.665): B.append((o*R0*ca*1.004+[0,0,z1+H*f],x,o,w,.050*rad,.072*rad))                                                               # 띠 둘
    v,f=_boxes(B); wood=m_plain('lantern.wood',(.050,.021,.0095),.5,.4,(90.,.2,.001)); lat=mesh('lantern.ribs',v,f,wood,root,smooth=False)
    re=1.035*rad; pr=[(R0*.90,z0),(R0*1.10,z0),(R0*1.10,z1),(R0*.90,z1),(R0*.90,z0)]; base=poly(pr); ro=[(R0*.90,z2-.02*rad),(re,z2-.02*rad),(re,z2+.125*rad),(re*.93,z2+.160*rad),(.10*rad,z2+.335*rad),(.10*rad,z2+.40*rad),(1e-3,z2+.40*rad)] if not vent else [(.50*rad,z2+.06*rad),(re,z2-.02*rad),(re,z2+.125*rad),(re*.93,z2+.160*rad),(.54*rad,z2+.250*rad),(.50*rad,z2+.235*rad),(.50*rad,z2+.06*rad)]; roof=poly(ro); v,f,_=join([base,roof]); rim=mesh('lantern.rims',v,f,wood,root,smooth=False)
    cd=mesh('lantern.cord',*tube(np.linspace([0,0,z2+.38*rad],tp+[0,0,rad*.03],8),rad*.030,6),m_plain('cord',(.10,.06,.035),.8),root)
    d=bpy.data.lights.new('lantern.light','POINT'); d.energy=power*k*k; d.color=WARM; d.shadow_soft_size=rad*.42*k; l=_obj('lantern.light',d,root); l.location=(0,0,-.10*rad); l.visible_camera=False; _lift(l,[lat,rim,cd]); return root
SLAT=(0.,)                                            # 기둥 사이의 가는 살 자리(칸 너비의 비율)
PANE=1.50                                             # 한지의 밝기. power 가 커지면 둘레의 빛은 그만큼 세지고 종이는 조금만 밝아진다(살이 묻히지 않게)
def _globe(par,C,rad,power,tassel=True,top=None,seed=3,k=1.,style=None,vent=False):
    """손등 하나. style(없으면 LAMP): 'lattice' 나무 살 등 | 'ball' 종이 공"""
    return _ball(par,C,rad,power,tassel,top,seed,k) if (style or LAMP)=='ball' else _drum(par,C,rad,power,tassel,top,k,vent)
def _ball(par,C,rad,power,tassel=True,top=None,seed=3,k=1.):
    """종이 공 하나: 살 10줄, 위아래 테, 줄, 술, 안의 불빛. C = 가운데, top = 매단 점"""
    rg=np.random.default_rng(seed); root=_empty('lantern.globe',.05); root.parent=par; root.location=C; root['pivot']=tuple(float(x) for x in (np.asarray(top,float)-np.asarray(C,float) if top is not None else (0,0,rad*1.9))); root['home']=tuple(float(x) for x in C); root['hang']=bool(tassel); nr=10; nu,nv=nr*18,64; th=np.linspace(0,2*np.pi,nu,endpoint=False); z=np.sin(np.linspace(-1.17,1.17,nv)); prof=np.sqrt(np.maximum(1-z**2,0))**.92; loc=(th+np.pi/nr)%(2*np.pi/nr)-np.pi/nr; fac=1-.62*(1-np.cos(np.pi/nr)/np.cos(np.pi/nr-np.abs(loc)))*1.; fac=np.cos(np.pi/nr)/np.cos(np.pi/nr-np.abs(np.pi/nr-np.abs(loc))) if False else 1-.045*np.sin(np.abs(loc)*nr)**1.0*1.
    r=rad*prof[:,None]*fac[None]; r*=1+.006*np.sin(3*th+1.)[None]*np.cos(4*z)[:,None]; V=np.stack([r*np.cos(th),r*np.sin(th),np.repeat(z[:,None]*rad*.96,nu,1)],-1).reshape(-1,3)
    p=mesh('lantern.paper',V,grid_faces(nu,nv),m_paper(rad,1.30*math.sqrt(max(power,.01)/40.)/max(k,1e-6)**0),root); p.visible_shadow=False; p.visible_diffuse=False
    rib=[]
    for i in range(nr):
        a=2*np.pi*i/nr; rr=rad*prof*1.004; rib.append(tube(np.stack([rr*np.cos(a),rr*np.sin(a),z*rad*.96],1),rad*.0105,6))
    v,f,_=join(rib); mesh('lantern.ribs',v,f,m_plain('bamboo.rib',(.12,.055,.02),.55),root)
    zt=z[-1]*rad*.96; rt=rad*prof[-1]; prs=[(rt*.80,-.02),(rt*1.03,-.035),(rt*1.12,0.),(rt*1.12,.055),(rt*1.05,.085),(rt*.80,.085),(rt*.78,.0),(rt*.80,-.02)]; t2=np.linspace(0,2*np.pi,72,endpoint=False); rim=[]
    for sg in (1,-1):
        V=np.array([[a*np.cos(q),a*np.sin(q),sg*(zt+b*rad)] for a,b in prs for q in t2]); f=grid_faces(72,len(prs)); rim.append((V,f if sg<0 else f[:,::-1]))
    v,f,_=join(rim); mesh('lantern.rims',v,f,m_plain('lacquer',(.022,.010,.007),.32,.5,(30.,.15,.002),coat=.5),root)
    zt+=.085*rad; tp=np.array(top)-np.array(C) if top is not None else np.array([0,0,rad*1.9]); wire=[]
    for s in (1,-1): q=np.linspace(0,1,14)[:,None]; wire.append(tube(np.concatenate([np.array([[s*rt*1.05,0,zt-.05*rad]])*(1-q)+(tp-[0,0,rad*.18])*q],0)+np.stack([s*rt*.55*np.sin(np.pi*q[:,0]),0*q[:,0],rad*.08*np.sin(np.pi*q[:,0])],1),rad*.010,6))
    wire.append(tube(np.linspace(tp-[0,0,rad*.2],tp+[0,0,rad*.03],6),rad*.017,6)); v,f,_=join(wire); mesh('lantern.cord',v,f,m_plain('cord',(.10,.06,.035),.8),root)
    if tassel:
        z0=-zt; K=11; N=300; a=rg.uniform(0,2*np.pi,N); rr=np.sqrt(rg.uniform(0,1,N))*rad*.055; q=np.linspace(0,1,K); L=rad*(.62+.10*rg.uniform(-1,1,N)); sw=.10*rad
        jit=rg.normal(0,1,(N,2)); P=np.stack([rr[:,None]*np.cos(a)[:,None]*(1+.9*q**1.4)+sw*q**2+rad*.022*jit[:,:1]*q**2,rr[:,None]*np.sin(a)[:,None]*(1+.9*q**1.4)+rad*.022*jit[:,1:]*q**2,z0-rad*.17-L[:,None]*q],-1); strands('lantern.tassel',P,rad*.0036,rad*.0024,m_fiber('tassel',(.42,.20,.06)),root)
        u=np.linspace(0,np.pi,9); bead=[(rad*.062*np.sin(x)+1e-4,z0-rad*.12+rad*.07*np.cos(x)) for x in u]; t3=np.linspace(0,2*np.pi,20,endpoint=False); V=np.array([[a*np.cos(q),a*np.sin(q),b] for a,b in bead for q in t3]); mesh('lantern.bead',V,grid_faces(20,9)[:,::-1],m_plain('lacquer.bead',(.18,.05,.02),.35,coat=.4),root); v,f=tube(np.array([[0,0,z0+rad*.03],[0,0,z0-rad*.1]]),rad*.012,6); mesh('lantern.cord2',v,f,m_plain('cord',(.10,.06,.035),.8),root)
    d=bpy.data.lights.new('lantern.light','POINT'); d.energy=power*k*k; d.color=WARM; d.shadow_soft_size=rad*.42*k; l=_obj('lantern.light',d,root); l.location=(0,0,-.10*rad); l.visible_camera=False
    return root
def _stick(par,A,B,rad=.0105):
    """대나무 자루: A(손잡이 끝) -> B(매단 끝), 마디 다섯"""
    A,B=np.asarray(A,float),np.asarray(B,float); n=90; u=np.linspace(0,1,n); L=np.linalg.norm(B-A); p=A+(B-A)*u[:,None]; p[:,2]-=.018*np.sin(np.pi*u)*L*.6; r=rad*(1.08-.34*u)
    for i,c in enumerate((.10,.31,.52,.72,.90)): r=r*(1+.20*np.exp(-((u-c)*L/.0035)**2)-.07*np.exp(-((u-c-.012)*L/.004)**2))
    r[0]*=.6; r[-1]*=.6; v,f=tube(p,r,14); c0=np.concatenate([v,[p[0]],[p[-1]]]); k=len(v); cap=[[i,(i+1)%14,k,k] for i in range(14)]; m=mesh('lantern.stick',v,f,m_plain('bamboo',(.30,.17,.065),.38,.5,(45.,.2,.002),coat=.25),par); return m
def lantern(style='round',radius=.13,power=40.):
    """손등. 원점 = 등의 가운데. 자루는 뒤(-y)와 아래로 뻗는다. style: 'round' 나무 살 등 | 'globe' 자루 없이 | 'ball' 예전의 종이 공"""
    o=_empty('lantern'); top=np.array([0,0,radius*1.95]); _globe(o,(0,0,0),radius,power,top=top,style='ball' if style=='ball' else None)
    if style!='globe': _stick(o,top+np.array([-.22,-.40,-.20]),top+np.array([.006,.010,.004]))
    o['lantern']=(0.,0.,0.); return o
def lantern_pos(o):
    bpy.context.view_layer.update()
    for c in o.children_recursive:
        if c.name.startswith('lantern.globe'): return tuple(c.matrix_world.translation)
    return tuple(o.matrix_world@Vector(o.get('spot',(0,0,0))))
# ---------------------------------------------------------------- 뼈대와 자세
def ik(a,c,l1,l2,pole):
    a,c=np.asarray(a,float),np.asarray(c,float); d=c-a; L=np.linalg.norm(d); n=d/L; L=min(L,(l1+l2)*.9985); x=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(l1*l1-x*x,0)); p=np.asarray(pole,float); p=_n(p-(p@n)*n); return a+n*x+p*h,a+n*L
UA,FA,TH,SH=.285,.255,.425,.415                        # 위팔, 아래팔, 허벅지, 정강이
# pel 골반, che 가슴, nek 목 아래, roll 골반 기울기(+ 오른쪽이 내려감), sr 어깨 기울기, yaw 어깨 돌림, head (숙임+, 돌림, 기울임)
# fl/fr 발(복사뼈 x,y,뒤꿈치 들림,발끝 벌림[,바닥에서 뜬 높이]), hl/hr 손목(hhl/hhr = 머리 기준), pl/pr 팔꿈치 방향, kl/kr 무릎 방향, pitch 어깨 앞숙임, up/upl/upr 어깨 올림, hem 자락 가운데
POSE=dict(
 stand=dict(pel=(-.046,.0,.943),che=(-.026,-.014,1.243),nek=(-.002,.024,1.448),roll=6.5,sr=-4.5,yaw=-3.,head=(9,-4,5.5),fl=(-.088,-.02,0,8),fr=(.142,.095,0,30),hl=(-.258,.075,.905),pl=(-.42,-1.,.1),hr=(.335,.180,1.015),pr=(.55,-1.,-.35),tip=(.585,.300,1.215),hem=(-.012,.0),sh=.0),
 lookup=dict(pel=(-.022,.046,.946),che=(-.014,-.026,1.246),nek=(-.006,-.058,1.440),roll=2.5,sr=-2.,yaw=-2.,head=(-50,3,-5),fl=(-.098,.0,0,10),fr=(.115,.035,0,20),hl=(-.262,.055,.900),pl=(-.40,-1.,.1),hr=(.345,.095,.830),pr=(.6,-1.,.0),tip=(.585,.250,.985),hem=(-.008,.012),sh=-.018),
 walk=dict(pel=(.008,.020,.918),che=(.004,.040,1.218),nek=(.004,.082,1.422),roll=-3.,sr=2.,yaw=6.,head=(3,5,-2),fl=(-.088,-.265,36,4),fr=(.092,.255,0,7),hl=(-.275,.245,.905),pl=(-.45,-1.,-.1),hr=(.330,.150,.985),pr=(.5,-1.,-.3),tip=(.585,.330,1.175),hem=(.0,-.02),hz=.385,sh=.0,free=1),
 sit=dict(pel=(.0,.0,.150),che=(.004,.028,.455),nek=(.006,.150,.655),roll=0.,sr=-2.,yaw=2.,head=(-6,4,3),fl=(-.095,.455,0,8),fr=(.100,.490,0,12),hl=(.030,.455,.355),pl=(-1.,-.10,-.10),hr=(-.035,.475,.330),pr=(1.,-.10,-.10),ground=(.600,.080),sh=.02,sit=1),
 hold=dict(pel=(-.022,.004,.945),che=(-.012,-.018,1.245),nek=(-.002,.030,1.448),roll=3.,sr=-1.,yaw=0.,head=(27,1,3),fl=(-.092,-.01,0,8),fr=(.112,.045,0,16),hl=(-.070,.292,1.085),pl=(-.62,-.70,-.8),hr=(.070,.292,1.085),pr=(.62,-.70,-.8),palm=(.0,.345,1.175),hem=(.0,.004),sh=.030),
 strike=dict(pel=(.0,.045,.850),che=(.012,.245,1.105),nek=(.014,.385,1.262),roll=-2.,sr=3.,yaw=-5.,head=(-20,2,0),fl=(-.115,-.330,34,12),fr=(.105,.300,0,8),hl=(-.075,.800,1.120),pl=(-.7,-.2,-1.),hr=(.085,.850,1.235),pr=(.8,-.2,-.9),grip=(0.,.25,1.),ground=(.640,-.120),hem=(.0,.0),hz=.445,sh=.03),
 parasol=dict(pel=(-.030,.0,.945),che=(-.016,-.010,1.245),nek=(-.002,.018,1.452),roll=4.,sr=2.,yaw=2.,head=(1,-2,-3),fl=(-.092,-.02,0,9),fr=(.128,.075,0,24),hl=(-.225,.270,1.260),pl=(-.55,-.45,-1.),hr=(.335,.180,.985),pr=(.55,-1.,-.35),tip=(.585,.290,1.185),shade=(-.120,.160,2.135),hem=(-.010,.0),sh=.0),
 # 달마다: 옷(wear None = 긴 패딩)과 몸짓. 화면에서 70~130 px 이라 팔과 몸 사이의 빈틈으로 읽힌다
 m02=dict(wear=None,pel=(.030,.0,.940),che=(.052,.012,1.240),nek=(.090,.045,1.440),roll=-5.,sr=-4.,yaw=-24.,head=(-6,-58,5),fl=(-.150,-.070,16,8),fr=(.125,.060,0,34),hl=(-.350,-.030,.915),pl=(-.6,-1.,.1),tipl=(-.620,.110,1.110),hhr=(.235,.075,.082),pr=(1.,-.45,.0),palmr=((-.93,.36,-.03),(0,-.12,-1.),.12),upr=.025,hem=(-.010,.0)),
 m03=dict(wear=None,pel=(.0,.030,.925),che=(.0,-.012,1.226),nek=(.0,-.048,1.430),roll=-2.,sr=-1.,yaw=0.,head=(-30,-5,-4),fl=(-.215,-.030,0,14),fr=(.205,.050,0,22),hl=(-.500,.030,1.790),pl=(-.3,-.5,-1.),palml=((-.55,.05,.84),(.2,1.,.0),.12),hr=(.460,.020,1.840),pr=(.3,-.5,-1.),tipr=(.830,.090,2.110),up=.055,hem=(.0,.0)),
 m04=dict(wear=None,fit=.86,hz=.620,pel=(-.105,.0,.925),che=(-.045,-.010,1.225),nek=(.020,.010,1.425),roll=12.,sr=-13.,yaw=-6.,head=(-14,-12,9),fl=(-.080,-.010,0,6),fr=(.285,.100,20,38),kr=(.8,1.,0.),hr=(.530,.050,1.860),pr=(.6,-.3,-.6),pointr=((.60,.08,.79),(0,1.,.1)),upr=.050,hl=(-.350,.060,1.035),pl=(-1.,-.30,.30),fistl=((.45,.45,-.75),(.2,.8,.4)),ground=(.700,.160),hem=(-.02,.0)),
 m05=dict(wear='spring',pel=(.0,-.150,.300),che=(.010,.035,.548),nek=(.030,.170,.718),pitch=36.,roll=0.,sr=3.,yaw=-12.,head=(-4,-26,3),fl=(-.150,.100,0,20),fr=(.150,.165,0,24),kl=(-.55,1.,.9),kr=(.50,1.,.9),hr=(.400,.470,.365),pr=(.4,-.3,-1.),palmr=((.62,.78,.0),(0,-.05,1.),.20),hl=(-.010,.385,.500),pl=(-1.,-.2,.0),palml=((.95,.15,-.12),(0,-1.,-.2),.45),ground=(-.460,-.620)),
 m06=dict(wear='spring',pel=(.0,.115,.922),che=(.0,-.018,1.228),nek=(.0,-.092,1.430),roll=1.,sr=0.,yaw=0.,head=(-22,0,0),fl=(-.235,-.120,16,18),fr=(.230,.150,0,20),hl=(-.112,.212,1.462),pl=(-1.,-.25,-.18),hr=(.112,.212,1.462),pr=(1.,-.25,-.18),cup=(.048,.185,-.055),ground=(.600,.480),up=.030),
 m07=dict(wear='summer',pel=(.0,.0,1.340),che=(.010,-.040,1.636),nek=(.015,-.088,1.836),roll=4.,sr=-3.,yaw=4.,head=(-32,4,-6),fl=(-.400,-.290,50,20,.640),fr=(.270,-.330,46,14,.470),kl=(-.7,1.,.1),kr=(.6,1.,.1),hl=(-.520,.020,2.270),pl=(-.3,-.5,-1.),palml=((-.55,.05,.84),(.2,1.,.0),.10),hr=(.540,.0,2.260),pr=(.3,-.5,-1.),palmr=((.60,.05,.80),(-.2,1.,.0),.10),up=.055,ground=(.640,.140),tail=[(-.092,-.066,.034),(-.118,-.126,-.030),(-.150,-.196,-.105),(-.196,-.280,-.150),(-.250,-.368,-.150)]),
 m08=dict(wear='summer',pel=(-.030,.0,.943),che=(-.022,-.012,1.243),nek=(-.006,.018,1.448),roll=5.,sr=-7.,yaw=6.,head=(2,34,-9),fl=(-.095,-.02,0,9),fr=(.140,.085,0,26),hhl=(-.205,.048,-.088),pl=(-1.,-.45,-.05),pinchl=((.94,.0,.34),(.10,-.30,1.)),tx=-1,upl=-.010,hr=(.335,.180,1.000),pr=(.55,-1.,-.35),tipr=(.585,.300,1.200)),
 m09=dict(wear='summer',pel=(-.025,.030,.945),che=(-.012,-.018,1.245),nek=(-.002,-.040,1.444),roll=4.,sr=2.,yaw=2.,head=(-36,-4,0),fl=(-.095,-.01,0,9),fr=(.130,.070,0,24),hl=(-.290,.190,1.200),pl=(-.8,-.5,-1.),shade=(-.480,.020,2.085),hr=(.335,.170,.985),pr=(.55,-1.,-.35),tipr=(.585,.280,1.185)),
 m10=dict(wear='knit',pel=(.0,.0,.895),che=(.0,.0,1.195),nek=(.0,.0,1.398),roll=0.,sr=0.,yaw=0.,head=(4,8,5),fl=(-.430,-.070,0,42),fr=(.400,-.070,0,40),hl=(-.700,-.070,1.420),pl=(0,-.2,-1.),palml=((-1.,.0,.12),(0,1.,.1),.45),hr=(.705,-.070,1.395),pr=(0,-.2,-1.),palmr=((1.,.0,.10),(0,1.,.1),.40),lie=(.895,-.128),up=.020,ground=(-.430,.850),rod=((-.09,.115),(-.47,.330)),tail=[(-.080,-.070,.050),(-.140,-.100,.075),(-.205,-.112,.060),(-.275,-.115,.080),(-.340,-.116,.120)],tlat=(0,0,1)),
 m11=dict(wear='knit',pel=(.010,.020,.950),che=(-.045,.0,1.248),nek=(-.112,-.020,1.444),roll=-9.,sr=13.,yaw=8.,head=(-38,16,-10),fl=(-.070,.150,0,8),fr=(.300,-.130,36,20),hl=(-.560,.150,1.930),pl=(-.5,-.5,-.6),pointl=((-.50,.30,.81),(0,1.,-.3)),upl=.050,hr=(.360,-.030,.915),pr=(.6,-1.,.0),tipr=(.620,.090,1.080)),
 m12=dict(wear=None,pel=(.0,-.010,.945),che=(.0,-.012,1.245),nek=(.0,.052,1.438),roll=1.,sr=0.,yaw=0.,head=(38,0,0),fl=(-.090,.0,0,8),fr=(.100,.020,0,12),hl=(-.036,.365,1.205),pl=(-1.,-.05,-.18),hr=(.036,.365,1.205),pr=(1.,-.05,-.18),palml=((.02,.22,1.),(1.,0,0),.04),palmr=((-.02,.22,1.),(-1.,0,0),.04),ground=(.480,.560),hem=(.0,.0)),
 shout=dict(pel=(.0,.050,.940),che=(.0,-.010,1.245),nek=(.0,-.015,1.456),roll=1.,sr=0.,yaw=0.,head=(-20,0,0),fl=(-.165,-.01,0,16),fr=(.170,.055,0,18),hl=(-.148,.185,1.530),pl=(-1.,-.28,-.42),hr=(.148,.185,1.530),pr=(1.,-.28,-.42),cup=1,ground=(.600,.160),hem=(.0,.02),sh=.0,up=.030),
)
def _pose(name):
    p={k:v for k,v in POSE['stand'].items() if k!='tip'}; p.update(POSE[name]); J=dict(p=p); v=lambda k: np.array(p[k],float)
    pel,che,nek=v('pel'),v('che'),v('nek'); Rp=_rot('y',p['roll'])@_rot('z',p['yaw']*-.5); Rs=_rot('x',-p.get('pitch',0.))@_rot('y',p['sr'])@_rot('z',p['yaw']); J.update(pel=pel,che=che,nek=nek,Rp=Rp,Rs=Rs)
    H=_rot('z',p['head'][1])@_rot('x',-p['head'][0])@_rot('y',p['head'][2]); J['RH']=H; J['head']=nek+np.array([0,.012,.045])+H@np.array([0,.018,.125])
    for s,k in ((-1,'l'),(1,'r')):
        S=nek+Rs@np.array([s*.166,.006,-.088])+[0,p['sh'],p.get('up'+k,p.get('up',0.))]; E,W=ik(S,J['head']+H@v('hh'+k) if 'hh'+k in p else v('h'+k),UA,FA,v('p'+k)); J['S'+k],J['E'+k],J['W'+k]=S,E,W
        f=p['f'+k]; lift=f[2]; A=np.array([f[0],f[1],(f[4] if len(f)>4 else 0.)+.092*math.cos(R(lift))+.118*math.sin(R(lift))]); hip=pel+Rp@np.array([s*.09,0,-.035]); K,_=ik(hip,A,TH,SH,p['k'+k] if 'k'+k in p else (s*.16,.2,1.) if p.get('sit') else (s*.10+.35*math.sin(R(f[3]))*s,1.,0)); J['H'+k],J['K'+k],J['A'+k]=hip,K,A; J['F'+k]=(lift,s*f[3])
    return J
# ---------------------------------------------------------------- '나'
def _quilt(sp,amp,off=0.,fold=.006,end=None,sag=.10):
    """가로 누빔: 칸마다 솜이 부풀고 아래로 조금 처진다"""
    def f(v,th,P,q):
        w=v+.0045*noise(P,3.2,(1,2,3))+off; k=w/sp; x=k-np.floor(k); x=np.clip(x-sag*np.sin(2*np.pi*x)*.5,0,1); lobe=np.sin(np.pi*x)**.62
        A=amp*(.86+.20*noise(P,4.,(4,1,0))); d=A*(lobe-.62)+fold*noise(q,(3.4,3.4,2.2),(2,0,1))+.0028*noise(q,(9.,9.,5.),(0,3,1))
        if end is not None: d*=np.clip((end-v)/.05,0,1)
        return d
    f.sp,f.off=sp,off; return f
def _leg_at(J,z):
    """높이 z 에서 두 다리의 자리"""
    o=[]
    for k in 'lr':
        q=np.array([J['H'+k],J['K'+k],J['A'+k]]); o.append([np.interp(z,q[::-1,2],q[::-1,0]),np.interp(z,q[::-1,2],q[::-1,1])])
    return np.array(o)
def _coat(J):
    """긴 패딩: 몸통과 자락 하나, 소매 둘, 목깃"""
    pel,che,nek,Rp,Rs=J['pel'],J['che'],J['nek'],J['Rp'],J['Rs']; p=J['p']; X0,X1,X2=np.array([1.,0,0]),Rp@[1.,0,0],Rs@[1.,0,0]; sit=p.get('sit'); zh=p.get('hz',.365)
    up=[(*((pel+che)/2+[0,-.002,.0]),.213,.166),(*(che+[0,-.010,.0]),.217,.167),(*(che*.42+nek*.58+[0,-.016,-.012]),.200,.147),(*(nek+[0,-.004,-.028]),.124,.110),(*(nek+[0,.004,.035]),.087,.093)]
    if sit:
        up[0]=(*((pel+che)/2+[0,-.030,.0]),.224,.182); up[1]=(*(che+[0,-.022,.0]),.219,.172); nd=[(0,-.030,.020,.305,.275),(0,-.020,.085,.292,.262),(0,-.018,.170,.258,.222)]+up; lat=np.array([X0,X0,X1,X2,X2,X2,X2,X2])
    else:
        def ring(z,a,b,w):
            q=_leg_at(J,z); m=q.mean(0); hx,hy=np.abs(q[1]-q[0])/2; c=np.array([m[0]*w+p['hem'][0],m[1]*w+p['hem'][1],z]); return c,max(a,hx+.150),max(b,hy+.115)
        c0,a0,b0=ring(zh,.246,.196,.62); c1,a1,b1=ring((zh+.80)/2+.02,.243,.194,.60); c1=c1*.62+(c0*.45+pel*.55)*.38; c1[2]=(zh+.80)/2+.02
        nd=[(*c0,a0,b0),(*c1,a1,b1),(*(pel+[0,.006,-.12]),.235,max(.190,b1*.80)),(*(pel+[0,-.004,.02]),.224,.180)]+up; lat=np.array([X0,X0,X1,X1,(X1+X2)/2,X2,X2,X2,X2])
    fit=p.get('fit',1.); nd=[(*a[:3],a[3]*fit,a[4]*fit) for a in nd]
    def hemw(v,th,P,q):                                # 자락: 뻣뻣한 솜옷의 넓은 굴곡
        t=np.clip((.55-v)/.55,0,1)**1.4; return t*(.020*np.sin(3*th+.7)+.012*np.sin(5*th+2.1)+.010*noise(q,(4.,4.,1.),(5,5,5)))
    qt=_quilt(.098,.0112,.030); parts=[]; arms=[]
    if sit:
        fold=lambda v,th,P,q: qt(v,th,P,q)+np.clip((.20-v)/.20,0,1)*(.022*np.sin(4*th+.5)+.020*noise(P,(5.,5.,3.),(5,5,5)))
        body=Chain(nd,lat,20,cap=(None,.03),disp=fold,tag=0,flat=(.03,None)); km=(J['Kl']+J['Kr'])/2; am=(J['Al']+J['Ar'])/2; sp=np.abs(J['Kl'][0]-J['Kr'][0])/2
        sk=Chain([(*(pel+[0,.06,.02]),.235,.150),(*(pel*.45+km*.55+[0,0,.0]),.215+sp*.1,.118),(*(km+[0,.0,-.012]),.135+sp,.094),(*(km*.55+am*.45+[0,.018,0]),.140+sp,.092),(*(km*.24+am*.76+[0,.022,.02]),.150+sp,.092)],X0,16,cap=(None,.03),disp=lambda v,th,P,q: _quilt(.098,.0105,.05)(v,th,P,q)+.012*noise(P,(6.,3.,3.),(3,3,3)),tag=0,flat=(None,.03)); parts=[(body,.03),(sk,.05)]; chains=[body,sk]
        def crumple(v,th,P,q): r=noise(P,(6.,8.,2.),(9,3,3)); return .020*(1.5*np.abs(r)**.65-.75)+.010*noise(P,(15.,15.,4.),(2,3,3))+.007*np.cos(2*np.pi*(P[:,0]*np.sign(P[:,0])*.8+P[:,1]*.5)/.085)
        for s_,yy in ((-1,-.05),(1,-.01)): parts.append((Chain([(s_*.10,yy-.10,.022,.125,.046),(s_*.235,yy+.00,.022,.118,.042),(s_*.290,yy+.17,.016,.082,.034)],(0,1.,0),10,disp=crumple),.045))
    else:
        body=Chain(nd,lat,22,cap=(None,.03),disp=lambda v,th,P,q: qt(v,th,P,q)+hemw(v,th,P,q),tag=0,flat=(.030,None)); chains=[body]; parts=[(body,.03)]
        inn=[list(a) for a in nd[:4]]
        for a in inn: a[3]-=.040; a[4]-=.040
        inn[0][2]-=.03; cav=Chain(inn,lat[:4],8,cap=(None,.12),disp=hemw,flat=(.02,None))
    for k,s in (('l',-1),('r',1)):
        S,E,W=J['S'+k],J['E'+k],J['W'+k]; d=_n(W-E); S0=S+Rs@np.array([-s*.05,0,.0]); out=_n(np.cross(E-S,W-S)+1e-6)
        aq=_quilt(.086,.0100,.02,.0055,end=None)
        def el(v,th,P,q,E=E,aq=aq):                    # 팔꿈치 안쪽의 겹주름
            r=np.linalg.norm(P-E,axis=1); return aq(v,th,P,q)+.0065*np.exp(-(r/.10)**2)*noise(q,(3.,3.,16.),(1,7,2))
        a=Chain([(*S0,.074,.078),(*S,.0790*fit,.0815*fit),(*(S*.5+E*.5),.0785*fit,.0790*fit),(*E,.0750*fit,.0755*fit),(*(E*.45+W*.55),.0700*fit,.0700*fit),(*(W-d*.045),.0610,.0610),(*(W-d*.012),.0465,.0465),(*(W+d*.012),.0445,.0445)],out,18,cap=(None,.012),disp=el,tag=1+(s>0)); arms.append(a); parts.append((a,.026))
    u=union(parts)
    if sit: f=lambda P: smax(u(P),.002-P[:,2],.012)
    else: f=lambda P: smax(u(P),-cav.field(P),.018)
    lo,hi=bounds([c for c,_ in parts]); return f,lo,hi,chains+arms
def _attrs(V,chains):
    """꼭짓점마다 누빔 좌표: quilt(관을 따라 도는 좌표), seam(0 = 실선 위, 1 = 칸 가운데)"""
    V=V.astype('f4'); D=np.stack([c.dist(V)[0]+(0 if c.tag==0 else 0) for c in chains]); w=D.argmin(0); Q=np.zeros((len(V),3),'f4'); S=np.ones(len(V),'f4')
    for i,c in enumerate(chains):
        m=w==i
        if not m.any(): continue
        _,v,h=c.dist(V[m]); Q[m]=c.loc(v,h)+[c.tag*3.1,c.tag*1.7,0]; sp,off=(.098,.030) if c.tag==0 else (.086,.02); k=(v+.0045*noise(V[m],3.2,(1,2,3))+off)/sp; x=k-np.floor(k); S[m]=np.clip(np.minimum(x,1-x)*sp/.030,0,1)
    return Q,S
def _legs(J):
    """바지와 신발"""
    parts=[]; ch=[]
    for k in 'lr':
        H,K,A=J['H'+k],J['K'+k],J['A'+k]; lift,toe=J['F'+k]; up=_n(K-A)
        def dp(v,th,P,q,A=A,K=K): z=np.linalg.norm(P-A,axis=1); return .0045*noise(q,(3.,3.,9.),(3,1,2))+.006*np.exp(-((z-.05)/.06)**2)*noise(q,(2.5,2.5,24.),(1,1,1))
        c=Chain([(*H,.085,.09),(*K,.064,.068),(*(K*.5+A*.5+[0,-.010,0]),.060,.064),(*(A+up*.035),.056,.060)],(1,0,0),10,disp=dp); ch.append(c); parts.append((c,.004))
    f=union(parts); lo,hi=bounds(ch); lo[2]=max(lo[2],.02); hi[2]=min(hi[2],max(.66,J['p'].get('hz',0.)+.14)); return f,lo,hi
def _shoe(J,k,low=False):
    lift,toe=J['F'+k]; A=J['A'+k]; Z=_rot('z',-toe); M=Z@_rot('x',-lift); O=A-M@np.array([0,0,.092]); yb=.118; B=O+M@np.array([0,yb,0]); X=M@[1.,0,0]
    def q(x,y,z):                                      # 앞꿈치에서 꺾인다
        if y<=yb: return tuple(O+M@np.array([x,y,z]))
        return tuple(B+Z@_rot('x',-lift*.12)@np.array([x,y-yb,z]))
    c1=Chain([(*q(0,-.052,.048),.036,.040),(*q(0,.0,.050),.040,.046),(*q(.004,.085,.040),.046,.034),(*q(.006,.155,.032),.043,.026),(*q(.004,.190,.028),.034,.021)],X,12,disp=lambda v,th,P,l:.0022*noise(P,16.)+.002*np.sin(np.clip(v-.13,0,.05)/.05*3*np.pi*2)); c2=Chain([(*q(0,-.012,.05),.046,.052),(*q(0,-.010,.070),.045,.050),(*q(0,-.008,.088),.043,.047)] if low else [(*q(0,-.012,.05),.046,.052),(*q(0,-.006,.115),.050,.054),(*q(0,-.004,.150),.053,.057)],X,6,disp=lambda v,th,P,l:.003*noise(l,(3.,3.,14.),(6,1,2))); c3=Chain([(*q(0,-.060,.012),.041,.03),(*q(.002,.03,.012),.046,.03),(*q(.006,.110,.012),.050,.03),(*q(.006,.14,.012),.050,.03),(*q(.005,.190,.014),.038,.03)],X,12)
    iv=np.linalg.inv(M); iz=np.linalg.inv(Z@_rot('x',-lift*.12))
    def height(P): a=(P-O)@iv.T; b=(P-B)@iz.T; return np.where(a[:,1]<yb,a[:,2],b[:,2]).astype('f4')
    def f(P):
        z=height(P); up=smin(c1.field(P),c2.field(P),.03); so=np.maximum(np.maximum(c3.field(P),z-.026),-z); return smin(np.maximum(up,-z),so,.004)
    lo,hi=bounds([c1,c2,c3]); return f,lo,hi,height
def _fist(W,d,g,ax,rs=.012,open_=0.):
    """자루를 쥔 장갑 손. W 손목, d 손 방향, g 쥔 자리, ax 자루 방향"""
    d,ax=_n(d),_n(ax); n=_n(np.cross(ax,d)); pd=_n(np.cross(n,ax)); parts=[(Chain([(*(W-d*.025),.036,.030),(*(W+d*.01),.036,.029),(*(W*.4+g*.6-pd*.012+n*.012),.044,.030),(*(g-pd*.010+n*.020),.043,.024)],ax,8),.012)]
    for i in range(4):
        o=g+ax*(.030-.0205*i); r=rs+.0125; a=np.linspace(-.15,3.75,7); parts.append((Chain([(*(o+r*(np.cos(t)*n+np.sin(t)*pd)),.0122-.0004*j,.0122-.0004*j) for j,t in enumerate(a)],ax,8),.005))
    r=rs+.013; parts.append((Chain([(*(g+ax*.035-pd*.03+n*.005),.015,.015),(*(g+ax*.052-pd*.004-n*.004),.0145,.0145),(*(g+ax*.044+pd*.014-n*.016),.0125,.0125)],ax,6),.010)); return parts
def _palm(W,d,up,side,curl=.5):
    """편 장갑 손: 손목 W 에서 d 로 뻗고 손바닥이 up 을 본다. curl 만큼 오므린다"""
    d,up=_n(d),_n(np.asarray(up,float)); up=_n(up-(up@d)*d); sd=np.cross(d,up)*side; parts=[(Chain([(*(W-d*.03),.034,.030),(*(W+d*.015),.036,.027),(*(W+d*.065-up*.004),.043,.020),(*(W+d*.092-up*.002),.041,.017)],sd,8),.012)]
    for i in range(4):
        b=W+d*.088+sd*(.031-.0205*i); L=(.030,.034,.032,.025)[i]; q=[b]; a=0.
        for m in range(3): a+=curl*(.32+.25*m); q.append(q[-1]+L*(1-.18*m)*(d*math.cos(a)+up*math.sin(a)))
        parts.append((Chain([(*c,.0118-.0010*m,.0112-.0010*m) for m,c in enumerate(q)],sd,7),.006))
    t=W+d*.028+sd*.030; parts.append((Chain([(*t,.0150,.0140),(*(t+sd*.022+d*.026+up*.010),.0138,.0130),(*(t+sd*.026+d*.055+up*.022),.0118,.0112)],up,6),.012)); return parts
def _point(W,d,up):
    """가리키는 장갑 손: 검지만 곧게 편다"""
    d=_n(d); up=np.asarray(up,float); up=_n(up-(up@d)*d); sd=np.cross(d,up); parts=[(Chain([(*(W-d*.03),.036,.034),(*(W+d*.015),.037,.032),(*(W+d*.060),.041,.027),(*(W+d*.090),.038,.024)],sd,8),.012),(Chain([(*(W+d*.080+up*.014),.0135,.0135),(*(W+d*.120+up*.017),.0128,.0128),(*(W+d*.160+up*.019),.0115,.0115)],sd,7),.008)]
    for i in range(3):
        o=W+d*.088-up*(.004+.0165*i)*.9+sd*.004; q=[o,o+d*.026-up*.004,o+d*.020-up*.004+sd*-.026,o-d*.008+sd*-.030]; parts.append((Chain([(*c,.0125,.0125) for c in q],up,7),.006))
    t=W+d*.030+up*.020; parts.append((Chain([(*t,.0150,.0140),(*(t+d*.030+up*.016-sd*.006),.0135,.0130),(*(t+d*.062+up*.014-sd*.014),.0115,.0112)],sd,6),.012)); return parts
def _pinch(W,d,up):
    """꼬집는 손: 주먹에서 검지와 엄지만 나와 끝이 만난다"""
    d=_n(d); up=np.asarray(up,float); up=_n(up-(up@d)*d); sd=np.cross(d,up); parts=[(Chain([(*(W-d*.03),.034,.030),(*(W+d*.015),.036,.030),(*(W+d*.060),.040,.026),(*(W+d*.084),.036,.023)],sd,8),.012),(Chain([(*(W+d*.074+up*.016),.0128,.0128),(*(W+d*.106+up*.024),.0120,.0120),(*(W+d*.132+up*.010),.0105,.0105)],sd,7),.008),(Chain([(*(W+d*.030-up*.004+sd*.024),.0145,.0135),(*(W+d*.072-up*.006+sd*.024),.0130,.0125),(*(W+d*.128-up*.002+sd*.004),.0110,.0105)],up,7),.010)]
    for i in range(3):
        o=W+d*.080-up*(.006+.0165*i); q=[o,o+d*.024+sd*.004,o+d*.018+sd*.026,o-d*.010+sd*.028]; parts.append((Chain([(*c,.0120,.0120) for c in q],up,7),.006))
    return parts
def _parasol(par,G,T,rad=.50,seed=4):
    """양산: G 손잡이 -> T 꼭대기. 천은 살 사이에서 팽팽하게 꺼지고 빛이 비친다"""
    G,T=np.array(G,float),np.array(T,float); ax=_n(T-G); X=_n(np.cross([0,1.,0],ax)); Y=np.cross(ax,X); n=8; nu,nv=n*16,28; th=np.linspace(0,2*np.pi,nu,endpoint=False); lo=np.abs((th*n/(2*np.pi)+.5)%1-.5)*2; t=np.linspace(.015,1,nv)[:,None]
    r=rad*np.sin(t*1.12)/math.sin(1.12)*(1-.060*np.sin(lo*np.pi/2)[None]*t**1.2); z=-.62*rad*(1-np.cos(t*1.12))/(1-math.cos(1.12))*.62+.020*np.sin(lo*np.pi/2)[None]**2*t**1.5*-1.; V=T+(r*np.cos(th))[...,None]*X+(r*np.sin(th))[...,None]*Y+(z*np.ones_like(r))[...,None]*ax
    def cloth():
        q=NT('parasol'); c=q('TexCoord','Object'); w=q('TexNoise','Fac',None,Vector=c,Scale=9.,Detail=4.); f=q('TexNoise','Fac',None,Vector=c,Scale=700.); b=q('Bump','Normal',None,Strength=.25,Distance=.002,Height=f); col=q.mix(w,(.62,.55,.44,1),(.74,.68,.56,1)); d=q('BsdfDiffuse',None,None,Color=col,Normal=b); tr=q('BsdfTranslucent',None,None,Color=q.mix(w,(.66,.52,.36,1),(.78,.64,.46,1)),Normal=b); return q.end(q('MixShader',None,None,Fac=.52,i1=d.outputs[0],i2=tr.outputs[0]))
    mesh('parasol.cloth',V.reshape(-1,3),grid_faces(nu,nv),_mat('parasol',cloth),par); it=[tube(np.linspace(G-ax*.13,T+ax*.045,30),np.interp(np.linspace(0,1,30),[0,.08,.12,.96,1],[.0125,.0125,.0062,.0058,.0022]),12)]
    hub=T-ax*.30
    for i in range(n):
        a=2*np.pi*i/n; u=np.linspace(.03,1.02,16); rr=rad*np.sin(np.minimum(u,1)*1.12)/math.sin(1.12)*np.maximum(u,1); zz=-.62*rad*(1-np.cos(u*1.12))/(1-math.cos(1.12))*.62-.004; p=T+(rr*math.cos(a))[:,None]*X+(rr*math.sin(a))[:,None]*Y+zz[:,None]*ax; it.append(tube(p,.0020,6)); it.append(tube(np.linspace(hub,p[8],5),.0017,6))
    v,f,m=join(it); mesh('parasol.frame',v,f,[m_plain('bamboo',(.30,.17,.065),.38,.5,(45.,.2,.002),coat=.25),m_plain('rib',(.05,.045,.04),.35,.5,metal=.6)],par,midx=(m>0).astype(int))
def _scarf(J,coat):
    """목을 한 바퀴 감고 한쪽 끝을 등 뒤로 넘긴 목도리"""
    nek,Rs=J['nek'],J['Rs']; ax=_n(J['head']-(nek-[0,0,.05])); ax=_n(ax*.5+np.array([0,0,1.])*.5+Rs@np.array([0,0,.2])); C=nek+ax*.036+np.array([0,.004,0]); X=_n(np.cross([0,1.,0],ax)); Y=np.cross(ax,X)
    def ring(ph,r,z): return C+r*1.0*np.cos(ph)*X+r*1.06*np.sin(ph)*Y+ax*z
    def rid(v,th,P,q): return .0085*(np.abs(np.sin(1.5*th+1.1*noise(q,(2.,2.,3.),(3,3,3))+v*3.2))**.7-.55)+.0055*noise(q,(5.,5.,7.),(8,2,2))
    a=np.linspace(R(200),R(200)+2*np.pi*1.12,16); nd=[(*ring(t,.099+.016*i/15,.006*math.sin(t)+.022-.040*i/15),.047+.004*math.sin(2*t),.0325) for i,t in enumerate(a)]; loop=Chain(nd,ax,30,disp=rid,cap=(.02,.03))
    # 등 뒤로 넘긴 끝: 옷 위에 얹힌다
    xs=np.array([-.108,-.126,-.128,-.112,-.104,-.112,-.122]); zs=np.array([.052,.012,-.075,-.185,-.300,-.405,-.480]); tl=[]
    ys=np.linspace(-.42,.05,160,dtype='f4')
    def lay():
        P=np.stack([np.repeat(nek[0]+xs,160),np.tile(ys+nek[1],7),np.repeat(nek[2]+zs,160)],1).astype('f4'); d=np.minimum(coat(P),loop.field(P)).reshape(7,160)<.017; return (np.stack([nek[0]+xs,np.where(d.any(1),ys[d.argmax(1)],-.02)+nek[1],nek[2]+zs],1),)
    tl=_memo(lay)[0].astype(float); tl[0,1]=nek[1]-.030; tl[1:,1]=np.minimum(tl[1:,1],ndi.gaussian_filter1d(tl[1:,1],.8)); w=[.040,.054,.062,.066,.067,.069,.072]
    def rt(v,th,P,q): return .0060*np.cos(3.0*np.cos(th)*2.2+noise(P,(2,2,3.),(1,1,6))*1.2+.6)+.004*noise(P,(6.,6.,4.),(8,2,5))
    tail=Chain([(*p,a,.0135) for p,a in zip(tl,w)],Rs@[1.,0,0],20,disp=rt,cap=(.02,.006)); f=union([(loop,.01),(tail,.008)]); lo,hi=bounds([loop,tail]); return f,lo,hi,tail,loop
def _head(par,J,put=lambda V: V):
    """두상, 턱, 볼, 코, 목"""
    H,c=J['RH'],J['head']; q=lambda *a: tuple(c+H@np.array(a)); hx=H@[1.,0,0]; ps=[(Chain([(*q(0,-.022,.030),.072,.076),(*q(0,.016,.030),.072,.076)],hx,3),.02),(Chain([(*q(0,.028,-.03),.058,.058),(*q(0,.048,-.075),.042,.040)],hx,4),.035),(Chain([(*q(0,.090,.0),.011,.011),(*q(0,.106,-.030),.013,.012)],hx,3),.014),(Chain([(*q(0,-.028,-.03),.056,.060),(*(J['nek']+[0,.006,.02]),.056,.058)],hx,5),.03)]
    for s in (1,-1): ps.append((Chain([(*q(s*.076,-.012,.012),.008,.017),(*q(s*.074,-.004,-.034),.007,.010)],H@[0,1.,0]*0+hx,4),.006))
    lo,hi=bounds([a for a,_ in ps]); v,f=surf(union(ps),lo,hi,.005,3); mesh('me.head',put(v),f,m_skin(),par)
def _beanie(par,J,seed=2):
    """골지 비니(단을 한 번 접음)와 아래로 삐져나온 머리카락, 머리"""
    H,c=J['RH'],J['head']; rg=np.random.default_rng(seed); nu=54*8; th=np.linspace(0,2*np.pi,nu,endpoint=False)
    pr=np.array([(.930,-.004),(.985,-.006),(1.022,.004),(1.040,.022),(1.040,.044),(1.022,.062),(.988,.0665),(.962,.064),(.958,.070),(.972,.082),(.968,.098),(.935,.118),(.87,.138),(.765,.155),(.62,.168),(.43,.177),(.22,.1815),(.02,.1825)]); u=np.linspace(0,1,len(pr)); uu=np.linspace(0,1,120); r=PchipInterpolator(u,pr[:,0])(uu); z=PchipInterpolator(u,pr[:,1])(uu)
    rib=np.abs(np.cos(27*th))**.8-.5; am=np.interp(uu,[0,.05,.35,.45,.8,1],[0,.0030,.0030,.0024,.0022,.0]); ga=np.interp(uu,[0,.55,.85,1],[0,0,.0055,.0]); nz=noise(np.stack([np.cos(th)[None]*r[:,None],np.sin(th)[None]*r[:,None],np.repeat(z[:,None]*8,nu,1)],-1),(1.2,1.2,.6),(2,2,2))
    ax,ay=.0965,.1130; rr=lambda a: a*r[:,None]+am[:,None]*rib[None]+ga[:,None]*np.cos(9*th)[None]+.0032*nz*np.clip(r[:,None]*2,0,1); X=rr(ax)*np.cos(th); Y=rr(ay)*np.sin(th); Z=np.repeat(z[:,None],nu,1)-.046+.003*nz
    Z+=Y*.20*(1-.35*np.clip(z[:,None]/.2,0,1)); Y=Y-.020*np.clip(z[:,None]/.2,0,1)**2; V=np.stack([X,Y,Z],-1).reshape(-1,3)@H.T+c; b=mesh('me.beanie',V,grid_faces(nu,120),m_wool('knit',(.050,.046,.044),1.2),par)
    _head(par,J)
    # 머리카락: 접은 단 아래에서 나와 목덜미로
    N=5200; a=rg.uniform(R(168),R(372),N); K=9; t=np.linspace(0,1,K); sd=np.sin(a); L=(.060+.030*np.clip(-sd,0,1))*rg.uniform(.60,1.20,N); cl=np.round(a*16)/16+rg.normal(0,.02,N); lay=rg.uniform(.90,.985,N); cl2=.35+.9*(np.sin(cl*7.3+1.)*.5+.5)
    x0=ax*lay*np.cos(a); y0=ay*lay*np.sin(a); z0=-.046+y0*.20+.010; tw=(cl-a)[:,None]*t**1.2*.7; bx=np.cos(a[:,None]+tw); by=np.sin(a[:,None]+tw); inn=1-.16*np.sin(np.clip(t,0,1)*np.pi*.62)[None]*np.clip(-sd,0,1)[:,None]+.30*t[None]**2.0*rg.uniform(-.05,1.15,N)[:,None]*(cl2[:,None])
    P=np.stack([ax*lay[:,None]*bx*inn,ay*lay[:,None]*by*inn,z0[:,None]-L[:,None]*t],-1); P[...,0]+=.006*t**2*rg.normal(0,1,N)[:,None]; P=P@H.T+c; strands('me.hair',P,.00016,.00006,m_fiber('hair',(.02,.012,.008),.93),par); return b
def _fuzz(par,V,F,mat,N,L,rad,seed=0):
    """겉에 이는 보풀: 역광에서 가장자리가 부드럽게 빛난다"""
    def f():
        rg=np.random.default_rng(seed); t=V[F[:,:3]]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); A=np.linalg.norm(n,axis=1); n/=A[:,None]+1e-12; i=rg.choice(len(F),N,p=A/A.sum()); b=rg.dirichlet((1,1,1),N); p=(t[i]*b[:,:,None]).sum(1); d=n[i]+rg.normal(0,.75,(N,3)); d/=np.linalg.norm(d,axis=1)[:,None]; l=L*rg.uniform(.35,1.,N)[:,None]; cu=rg.normal(0,.5,(N,3)); q=np.linspace(0,1,5); return (p[:,None]+l[:,None]*(d[:,None]*q[None,:,None]+cu[:,None]*(q**2)[None,:,None]),)
    P=_memo(f)[0]; return strands('fuzz',P,rad,rad*.4,mat,par),P
_LIVE={}
def _wind(w,P,t,k):
    """목도리 끝이 받는 바람: 등에서 떠서 옆으로 흐른다. w 0(어깨)..1(끝)"""
    a=2*np.pi*t; g=.62+.38*np.sin(.47*a+.6)*np.sin(.31*a+2.); b=(w[...,0])**1.45*k; w=w[...,0]; o=np.zeros_like(P); o[...,1]=-b*(.105*g+.040*np.sin(.95*a-4.6*w)); o[...,0]=-b*(.070*g+.034*np.sin(.80*a-3.9*w+1.1)); o[...,2]=b*(.050*g*w+.012*np.sin(1.3*a-6.*w)); return o
def sway(o,t,wind=1.):
    """'나'의 목도리 끝과 손등을 t(초)만큼 바람에 흔든다. 그림마다 부르면 짧은 영화가 산다. wind 0 = 멈춤"""
    for ob,P,w in _LIVE.get(o.name,[]):
        try: q=(P+_wind(w,P,t,wind)).astype('f4').ravel()
        except ReferenceError: continue
        if ob.type=='CURVES': ob.data.points.foreach_set('position',q)
        else: ob.data.vertices.foreach_set('co',q); ob.data.update()
        ob.data.update_tag()
    for c in o.children_recursive:
        if c.name.startswith('lantern.globe') and c.get('hang'):
            a=2*math.pi*t; M=_rot('x',wind*(3.4*math.sin(.46*a)+1.3*math.sin(1.07*a+.8)))@_rot('y',wind*(4.2*math.sin(.39*a+1.2)+1.5*math.sin(.91*a+2.))); pv=np.array(c['pivot']); C=np.array(c['home']); c.matrix_local=Matrix([[*map(float,M[i]),float((C+pv-M@pv)[i])] for i in range(3)]+[[0,0,0,1]])
def me(pose='stand',lantern=True,side='right',scale=1.0,power=40.,page=None):
    """'나'. 빈 물체(부모) 하나를 돌려준다. page=1..13 이면 그 장의 옷과 몸짓"""
    if page is not None: pose=PAGE[page]
    f=_walker if 'wear' in POSE[pose] else _me
    with _Store(f.__name__,pose,(pose,repr(POSE[pose]),repr(POSE['stand']))+((repr(WEAR.get(POSE[pose]['wear'])),) if f is _walker else ())): return f(pose,lantern,side,scale,power)
def _me(pose,lantern,side,scale,power):
    root=_empty('me'); J=_pose(pose); p=J['p']; coat,lo,hi,ch=_coat(J); parts=[]
    lo[2]=max(lo[2],-.02 if p.get('sit') else .30); v,f,Q,S=_memo(lambda: (lambda v,f: (v,f,*_attrs(v,ch)))(*_surf(coat,lo,hi,.0062))); mesh('me.coat',v,f,m_coat(),root,dict(quilt=Q,seam=S))
    lf,lo,hi=_legs(J); v,f=surf(lf,lo,hi,.0062); mesh('me.trousers',v,f,m_plain('denim',(.017,.019,.026),.78,.25,(240.,.35,.002),sheen=.2),root)
    for k in 'lr':
        sf,lo,hi,zz=_shoe(J,k); v,f=surf(sf,lo,hi,.0045); so=zz(v[f].mean(1))<.022; mesh('me.shoe',v,f,[m_plain('boot',(.022,.015,.011),.48,.45,(90.,.35,.003)),m_plain('sole',(.10,.085,.07),.8,.3,(120.,.4,.002))],root,midx=so)
    live=[]; sc,lo,hi,tail,loop=_scarf(J,coat); v,f=surf(sc,lo,hi,.0046); red=(.150,.0125,.0105); ob=mesh('me.scarf',v,f,m_wool('scarf',red),root)
    def wt(P): return _memo(lambda: (lambda P,d: (np.where(d[0]<loop.dist(P)[0]+.004,np.clip(d[1]/tail.L-.10,0,1)/.90,0.),))(P.astype('f4'),tail.dist(P.astype('f4'))))[0]
    live.append((ob,v,wt(v)[:,None])); fz,q=_fuzz(root,v,f,m_fiber('scarf.fiber',(.34,.032,.024)),15000,.0125,.00015,1); live.append((fz,q,np.repeat(wt(q[:,0])[:,None],q.shape[1],1)[...,None]))
    e=tail.c[-1]; X,T=tail.X[-1],tail.T[-1]; rg=np.random.default_rng(5); N=11*16; b=np.repeat(np.linspace(-.92,.92,11),16); q=np.linspace(0,1,8); L=.062*rg.uniform(.8,1.08,N); P=e+X*(b*tail.a[-1]+rg.normal(0,.0016,N))[:,None]+np.array([0,1,0])*rg.normal(0,.0022,N)[:,None]; P=P[:,None]+((T*.6+np.array([0,.02,-.4]))[None]*L[:,None])[:,None]*q[None,:,None]+rg.normal(0,.0042,(N,1,3))*(q**2)[None,:,None]; live.append((strands('me.fringe',P,.0010,.0007,m_fiber('scarf.fiber',(.34,.032,.024)),root),P,np.broadcast_to((1.+.22*q)[None,:,None],(N,8,1))))
    b=_beanie(root,J); nv=np.empty(len(b.data.vertices)*3,'f4'); b.data.vertices.foreach_get('co',nv); _fuzz(root,nv.reshape(-1,3).astype(float),grid_faces(432,120),m_fiber('knit.fiber',(.17,.16,.15)),11000,.0085,.00013,2)
    lan=None; glove=m_plain('glove',(.030,.024,.021),.7,.3,(160.,.4,.002),sheen=.3); hands=[]; grip=None
    if 'tip' in p:                                     # 오른손에 자루
        tip=np.array(p['tip'],float); W=J['Wr']; d=_n(W-J['Er']); g=W+d*.075; ax=_n(tip-g); hands.append(_fist(W,d,g,ax))
        if lantern: _stick(root,g-ax*.13,tip+ax*.012); rad=.13; lan=tip-[0,0,rad*1.92]; _globe(root,lan,rad,power,top=tip,k=scale)
    if p.get('free'): W=J['Wl']; d=_n(W-J['El']); hands.append(_palm(W-d*.01,d,[.8,-.1,.1],1,1.15))
    if 'shade' in p: T=np.array(p['shade'],float); W=J['Wl']; d=_n(W-J['El']); g=W+d*.072; ax=_n(T-g); hands.append(_fist(W,d,g,ax)); _parasol(root,g,T)
    if 'palm' in p:                                    # 두 손으로 받친 작은 등
        c=np.array(p['palm'],float)
        for k,s_ in (('l',-1),('r',1)): W=J['W'+k]; hands.append(_palm(W,_n(c+[s_*.018,.02,-.075]-W),[-s_*.35,-.1,1.],-s_,.62))
        if lantern: rad=.074; lan=c+[0,0,.012]; _globe(root,lan,rad,power*3.2,tassel=False,top=lan+[0,0,rad*1.5],k=scale)
    if 'grip' in p:
        ax=np.array(p['grip']); grip=(J['Wl']+J['Wr'])/2+[0,.075,0]
        for k in 'lr': W=J['W'+k]; d=_n(_n(W-J['E'+k])+[0,.5,0]); hands.append(_fist(W,d,np.array([grip[0],0,0])*.7+(W+d*.075)*[.3,1,1],ax,.014))
    if p.get('cup'):
        for k,s_ in (('l',-1),('r',1)): W=J['W'+k]; m=J['head']+J['RH']@np.array([s_*.052,.135,-.050]); hands.append(_palm(W,_n(m-W),[-s_*1.,.15,.1],s_,.38))
    if 'hl' in p and p.get('sit'):
        for k,s_ in (('l',-1),('r',1)): W=J['W'+k]; hands.append(_palm(W,_n(W-J['E'+k])*.4+np.array([-s_*.9,.15,-.12]),[0,-1.,.1],s_,.55))
    for fs in hands: lo,hi=bounds([c for c,_ in fs],-.03); v,f=surf(union(fs),lo,hi,.0036,2,.015); mesh('me.glove',v,f,glove,root)
    if 'ground' in p and lantern:                      # 바닥에 내려놓은 등
        rad=.13; gx,gy=p['ground']; lan=np.array([gx,gy,rad*.985]); top=lan+[-.012,-.01,rad*1.42]; _globe(root,lan,rad,power,tassel=False,top=top,k=scale); _stick(root,np.array([gx+.20,gy-.40,.012]),top+[-.006,.012,.004])
    if grip is not None: root['grip']=tuple(float(x*scale) for x in grip)
    if side!='right': root.scale=(-scale,scale,scale)
    else: root.scale=(scale,)*3
    root['spot']=tuple(float(x) for x in (lan if lan is not None else J['Wr'])); root['height']=1.72*scale; _LIVE[root.name]=live; sway(root,.35,.55); root['lantern']=tuple(float(x) for x in lantern_pos(root)); return root
# ---------------------------------------------------------------- 달마다의 '나': 철마다 다른 옷, 장마다 다른 몸짓
PAGE={1:'lookup',2:'m02',3:'m03',4:'m04',5:'m05',6:'m06',7:'m07',8:'m08',9:'m09',10:'m10',11:'m11',12:'m12',13:'stand'}
# 옷본: 척추를 따라 (골반에서의 높이, 반폭, 반깊이) / 가슴, 어깨, 목밑, 깃 / 소매 굵기
WEAR=dict(
 spring=dict(low=[(-.128,.178,.140),(-.098,.206,.164),(-.010,.206,.163)],mid=(.194,.150),che=(.202,.150),up=(.184,.126),nb=(.116,.100),nk=(.045,.083,.086),slv=(.068,.0700,.0690,.0655,.0600,.0520,.0420,.0400),fold=.0085,h=.0075),
 knit=dict(low=[(-.190,.198,.158),(-.080,.202,.160),(.020,.196,.153)],mid=(.186,.142),che=(.195,.143),up=(.180,.122),nb=(.106,.092),nk=(.028,.075,.078),slv=(.066,.0670,.0655,.0610,.0560,.0520,.0440,.0420),fold=.0060,h=.0075),
 summer=dict(low=[(-.105,.208,.162),(-.020,.198,.153)],mid=(.176,.131),che=(.184,.132),up=(.170,.112),nb=(.090,.080),nk=(.012,.065,.068),slv=None,fold=.0055,h=.0075))
CLOTH=dict(m05=dict(top=(.36,.255,.140),pants=(.030,.040,.066),shoe=(.46,.44,.40),sole=(.62,.60,.56)),spring=dict(top=(.080,.138,.215),pants=(.016,.018,.026),shoe=(.300,.290,.270),sole=(.42,.40,.37)),knit=dict(top=(.050,.082,.052),pants=(.028,.031,.044),shoe=(.115,.060,.028),sole=(.30,.24,.17)),summer=dict(top=(.62,.60,.54),pants=(.050,.070,.115),shoe=(.42,.40,.37),sole=(.55,.53,.50)))
def _spine(J):
    """몸의 두 축: 골반에서 가슴(u1), 가슴에서 목(u2)과 그 자리의 가로 방향"""
    u1=_n(J['che']-J['pel']); u2=_n(J['nek']-J['che']); X=lambda M,u: _n(M@[1.,0,0]-((M@[1.,0,0])@u)*u); return u1,u2,X(J['Rp'],u1),X(J['Rs'],u2)
def _back(J,s):
    """뒷덜미에서 척추를 따라 s 만큼 내려간 자리의 (가운데, 가로, 앞)"""
    u1,u2,X1,X2=_spine(J); nek,che,pel=J['nek'],J['che'],J['pel']; Q=np.array([nek+u2*.12,nek,che,pel,pel-u1*.3]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]-.12; B=np.stack([np.interp(s,L,Q[:,k]) for k in range(3)],-1); k=np.clip(s/L[-2],0,1)[...,None]; U=u2*(1-k)+u1*k; U/=np.linalg.norm(U,axis=-1)[...,None]; X=X2*(1-k)+X1*k; X=X-(X*U).sum(-1)[...,None]*U; X/=np.linalg.norm(X,axis=-1)[...,None]; return B,X,np.cross(U,X)
def _top(J,w):
    """윗옷 한 벌(점퍼, 카디건, 티셔츠): 몸통과 두 소매"""
    pel,che,nek,Rs=J['pel'],J['che'],J['nek'],J['Rs']; g=WEAR[w]; u1,u2,X1,X2=_spine(J); Lm=np.linalg.norm(che-pel); fo=g['fold']; bend=float(np.clip(1-u1[2],0,1))
    nd=[(*(pel+u1*t),a,b) for t,a,b in g['low']]+[(*((pel+che)/2),*g['mid']),(*(che-u2*.01),*g['che']),(*(che*.42+nek*.58-u2*.012),*g['up']),(*(nek-u2*.030),*g['nb']),(*(nek+u2*g['nk'][0]),*g['nk'][1:])]; n=len(g['low']); lat=np.array([X1]*n+[_n(X1+X2)]+[X2]*4)
    def disp(v,th,P,q):                                # 주름: 자락으로 내려올수록 세로로 늘어지고, 등과 옆구리에는 비스듬히 당긴 골이 진다
        t=np.clip((.40-v)/.40,0,1); a=noise(q,(6.5,6.5,1.1),(4,2,1)); b=noise(np.stack([P[:,0]+P[:,2]*.7,P[:,1],P[:,2]-P[:,0]*.5],-1),(2.2,3.0,7.),(2,5,1)); d=fo*((1.5*np.abs(a)**.8-.8)*(.25+1.1*t)+(1.1*np.abs(b)**.8-.6)*.8); rim=np.clip((.10-v)/.10,0,1)
        return d*(1-.75*rim if w=='spring' else 1.)+rim*.010*np.sin(3*th+.6)*(w!='spring')-(.0022*(np.cos(th*46)>.2)*rim if w=='spring' else 0.)
    body=Chain(nd,lat,20,cap=(None,.03),disp=disp,flat=(.014,None)); parts=[(body,.03)]; ch=[body]; r=g['slv']
    for k,s in (('l',-1),('r',1)):
        S,E,W=J['S'+k],J['E'+k],J['W'+k]; d=_n(W-E); S0=S+Rs@np.array([-s*.05,0,.0]); out=_n(np.cross(E-S,W-S)+1e-6)
        def el(v,th,P,q,E=E): e=np.linalg.norm(P-E,axis=1); return fo*.7*noise(q,(4.,4.,9.),(1,7,2))+.0075*np.exp(-(e/.10)**2)*noise(q,(3.,3.,18.),(1,7,2))
        a=Chain([(*S0,r[0],r[0]),(*S,r[1],r[1]),(*(S*.5+E*.5),r[2],r[2]),(*E,r[3],r[3]),(*(E*.45+W*.55),r[4],r[4]),(*(W-d*.045),r[5],r[5]),(*(W-d*.018),r[6],r[6]),(*(W+d*.010),r[7],r[7])],out,16,cap=(None,.010),disp=el) if r else Chain([(*S0,.061,.062),(*S,.0665,.0675),(*(S*.62+E*.38),.0680,.0690),(*(S*.36+E*.64),.0705,.0715)],out,10,disp=el,flat=(None,.006)); parts.append((a,.024)); ch.append(a)
    f=union(parts); lo,hi=bounds([c for c,_ in parts]); return f,lo,hi,ch
def _over(top,pants,J,w):
    """윗옷 자락이 바지 위를 덮는다(골반과 허벅지가 천을 뚫고 나오지 않게)"""
    u=_spine(J)[0]; c=J['pel']+u*WEAR[w]['low'][0][0]
    def f(P):
        q=P-J['pel']; h=q@u; return smin(top(P),smax(smax(pants(P)-.015,(c-P)@u,.005),np.linalg.norm(q-h[:,None]*u,axis=1)-.262,.014),.020).astype('f4')
    return f
def _pants(J,short=False):
    """허리까지 올라오는 바지. short = 무릎 반바지"""
    pel=J['pel']; u1,_,X,_=_spine(J); parts=[(Chain([(*(pel+u1*.10),.148,.110),(*(pel+u1*.02),.163,.124),(*(pel-u1*.055),.172,.134),(*(pel-u1*.105),.150,.118)],X,10),.03)]
    for k in 'lr':
        H,K,A=J['H'+k],J['K'+k],J['A'+k]; up=_n(K-A); d=_n(K-H); out=_n(np.cross(H-K,A-K)*(1 if k=='r' else -1)+np.array([.25,0,0]))
        def dp(v,th,P,q,A=A,K=K): z=np.linalg.norm(P-A,axis=1); e=np.linalg.norm(P-K,axis=1); return .0055*noise(q,(3.,3.,8.),(3,1,2))+.0075*np.exp(-((z-.05)/.07)**2)*noise(q,(2.5,2.5,24.),(1,1,1))+.006*np.exp(-(e/.10)**2)*noise(q,(3.,3.,18.),(2,1,5))
        c=Chain([(*H,.094,.100),(*(H*.5+K*.5),.099,.104),(*(K-d*.045),.103,.107)],out,9,disp=lambda v,th,P,q: .007*noise(q,(3.,3.,3.),(3,1,2))+np.clip(v/.35,0,1)*.010*np.sin(3*th+1.),flat=(None,.006)) if short else Chain([(*H,.090,.096),(*(H*.5+K*.5),.080,.085),(*(K*.86+H*.14),.068,.071),(*(K*.86+A*.14),.064,.067),(*(K*.5+A*.5),.060,.063),(*(A+up*.030),.058,.061)],out,18,disp=dp); parts.append((c,.030))
    f=union(parts); lo,hi=bounds([c for c,_ in parts]); return f,lo,hi
def _skins(J,arms=True,shins=True):
    """맨팔과 정강이"""
    parts=[]
    for k in 'lr':
        if arms: S,E,W=J['S'+k],J['E'+k],J['W'+k]; d=_n(W-E); parts.append((Chain([(*S,.049,.049),(*(S*.5+E*.5),.0455,.0470),(*(S*.12+E*.88),.0400,.0405),(*(E*.80+W*.20),.0415,.0400),(*(E*.42+W*.58),.0345,.0325),(*(W-d*.02),.0275,.0245),(*(W+d*.02),.0275,.0250)],_n(np.cross(E-S,W-S)+1e-6),16),.004))
        if shins: H,K,A=J['H'+k],J['K'+k],J['A'+k]; u=_n(K-A); b=_n(np.cross(np.cross(H-K,u),u)); b=b*(1 if b@_n(H-K+A-K)>0 else -1); parts.append((Chain([(*(K*.72+H*.28),.064,.066),(*K,.054,.056),(*(K*.76+A*.24+b*.012),.053,.057),(*(K*.62+A*.38+b*.014),.0525,.058),(*(K*.30+A*.70+b*.004),.0400,.0440),(*(A+u*.03),.0345,.0380),(*(A-u*.02),.0350,.0400)],_n(np.cross(u,b)),18),.004))
    f=union(parts); lo,hi=bounds([c for c,_ in parts]); return f,lo,hi
def _bare(root,J,put,seed=2):
    """맨머리: 짧은 머리 한 덩이와 겉에 이는 잔머리"""
    H,c=J['RH'],J['head']; _head(root,J,put)
    def f(P):
        q=((P-c)@H).astype('f4'); x,y,z=q.T; a=np.arctan2(x,-(y+.012)); r=np.sqrt((x/.0895)**2+((y+.014)/.1125)**2+((z-.026)/.1080)**2); d=(r-1)*.098-.0085*noise(np.stack([a*.10,z*.9,r*.05],-1),(7.,2.2,1.),(3,1,4))*np.clip(1.6-r*.6,0,1)-.005*noise(q,(7.,7.,5.),(1,2,9))
        return smax(smax(d,y*.86-z*.52-.024+.006*noise(q,(9.,3.,9.),(5,5,1)),.014),-.092-z,.018).astype('f4')
    v,F=surf(f,c-.16,c+.17,.0050,2); mt=m_fiber('hair',(.02,.012,.008),.93); mesh('me.hair',put(v),F,m_plain('hair.cap',(.016,.0105,.0075),.55,.35,(120.,.6,.004),sheen=.2),root)
    def g():
        rg=np.random.default_rng(seed); N=3600; t=v[F]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); A=np.linalg.norm(n,axis=1); n/=A[:,None]+1e-12; i=rg.choice(len(F),N,p=A/A.sum()); b=rg.dirichlet((1,1,1),N); p=(t[i]*b[:,:,None]).sum(1)-n[i]*.004; dn=-H[:,2]; fl=dn-(dn*n[i]).sum(1)[:,None]*n[i]; fl/=np.linalg.norm(fl,axis=1)[:,None]+1e-9; l=rg.uniform(.018,.040,N)[:,None]; d=fl*.9+n[i]*rg.uniform(.15,.65,N)[:,None]+rg.normal(0,.16,(N,3)); q=np.linspace(0,1,5); return (p[:,None]+(l*d)[:,None]*q[None,:,None]+(dn*l*.35)[:,None]*(q**2)[None,:,None],)
    strands('me.hair',put(_memo(g)[0]),.00032,.00012,mt,root)
BAND=dict(scarf=dict(r=.088,dr=.016,a=.040,b=.027,z=(.020,-.036),turn=1.12,L=.420,tw=(.036,.046,.052,.054,.056,.058),th=.0115),towel=dict(r=.094,dr=.010,a=.036,b=.0150,z=(-.006,-.020),turn=1.06,L=.330,tw=(.040,.056,.064,.066,.066,.066),th=.0100))
def _band(J,top,kind):
    """얇은 목도리나 빨간 수건: 목을 한 바퀴 두르고 한쪽 끝을 등 뒤로. p['tail'] 이 있으면 그 길(목에서 잰 점들)로 날린다. tx=-1 이면 끝이 오른쪽 등에"""
    g=BAND[kind]; p=J['p']; nek=J['nek']; u1,u2,X1,X2=_spine(J); ax=_n(_n(J['head']-nek)*.45+u2*.55); C=nek+ax*.030; X=_n(X2-(X2@ax)*ax); Y=np.cross(ax,X); X=X*p.get('tx',1); a=np.linspace(R(205),R(205)+2*np.pi*g['turn'],16)
    rid=lambda v,th,P,q: g['b']*.24*(np.abs(np.sin(1.5*th+1.1*noise(q,(2.,2.,3.),(3,3,3))+v*3.2))**.7-.55)+.004*noise(q,(5.,5.,7.),(8,2,2))
    loop=Chain([(*(C+(g['r']+g['dr']*i/15)*(np.cos(t)*X+1.05*np.sin(t)*Y)+ax*(g['z'][0]+(g['z'][1]-g['z'][0])*i/15+.010*math.cos(t-R(90))*-1.)),g['a'],g['b']) for i,t in enumerate(a)],ax,28,disp=rid,cap=(.02,.02)); K=len(g['tw']); s=np.linspace(-.035,g['L'],K); xo=np.interp(s,[-.04,.03,.12,.4],[-.085,-.108,-.104,-.092])*p.get('tx',1)
    if 'tail' in p: T=nek+np.array(p['tail'],float); lat=np.array(p.get('tlat',(1,0,0)),float)
    else:
        def lay():
            B,Xs,Ys=_back(J,s); t=np.linspace(.36,-.05,170,dtype='f4'); P=(B+Xs*xo[:,None])[:,None]-Ys[:,None]*t[None,:,None]; P=P.reshape(-1,3).astype('f4'); d=np.minimum(top(P),loop.field(P)).reshape(K,170)<g['th']+.004; q=np.where(d.any(1),t[d.argmax(1)],.10); q[1:]=np.maximum(q[1:],ndi.gaussian_filter1d(q[1:],.7)); return (B+Xs*xo[:,None]-Ys*q[:,None],Xs)
        T,lat=[z.astype(float) for z in _memo(lay)]
    tail=Chain([(*q,w_,g['th']) for q,w_ in zip(T,np.interp(np.linspace(0,1,len(T)),np.linspace(0,1,K),g['tw']))],lat,18,disp=lambda v,th,P,q: .0045*np.cos(3.0*np.cos(th)*2.2+noise(P,(2,2,3.),(1,1,6))*1.2+.6)+.003*noise(P,(6.,6.,4.),(8,2,5)),cap=(.02,.006)); f=union([(loop,.01),(tail,.008)]); lo,hi=bounds([loop,tail]); return f,lo,hi,tail,loop
def _walker(pose,lantern,side,scale,power):
    """2~12장의 '나'. 옷은 p['wear'](없으면 긴 패딩), 손은 양쪽 따로: tipl/tipr 등불 자루, palml/palmr 편 손, fistl/fistr 주먹, pointl/pointr 가리킴, pinchl/pinchr 꼬집기, shade 양산, cup, pray"""
    root=_empty('me'); J=_pose(pose); p=J['p']; w=p.get('wear'); lie=p.get('lie'); red=(.150,.0125,.0105)
    put=(lambda V: np.stack([-V[...,0],V[...,2]-lie[0],V[...,1]-lie[1]],-1)) if lie else (lambda V: V)      # 눕기: 서서 만든 몸을 등이 바닥에 닿게 눕힌다(머리 = +y)
    cut=(lambda f: (lambda P: smax(f(P),lie[1]+.001-P[:,1],.014))) if lie else (lambda f: f); c=CLOTH.get(pose) or CLOTH.get(w)
    if w is None:
        top,lo,hi,ch=_coat(J); lo[2]=max(lo[2],.30 if p.get('hz',.365)<.5 else p['hz']-.06); v,f,Q,S=_memo(lambda: (lambda v,f: (v,f,*_attrs(v,ch)))(*_surf(top,lo,hi,.0062))); mesh('me.coat',v,f,m_coat(),root,dict(quilt=Q,seam=S)); lf,lo,hi=_legs(J); v,f=surf(lf,lo,hi,.0062); mesh('me.trousers',v,f,m_plain('denim',(.017,.019,.026),.78,.25,(240.,.35,.002),sheen=.2),root)
    else:
        top,lo,hi,_=_top(J,w); lf,lo2,hi2=_pants(J,w=='summer'); top=_over(top,lf,J,w) if not p.get('kl') or w=='summer' else top; top=cut(top); v,f=surf(top,lo-[.04,.04,0],hi+[.04,.04,0],WEAR[w]['h'],8); m=m_wool('knit.top',c['top'],.55) if w=='knit' else m_plain('jersey',c['top'],.86,.18,(300.,.25,.0015),sheen=.25) if w=='summer' else m_plain('shell.spring',c['top'],.66,.30,(34.,.45,.010),sheen=.15); mesh('me.coat',put(v),f,m,root)
        v,f=surf(cut(lf),lo2,hi2,.0075,5); mesh('me.trousers',put(v),f,m_plain('cloth.'+w,c['pants'],.80,.25,(240.,.35,.002),sheen=.2),root)
        if w=='summer': sf,lo,hi=_skins(J); v,f=surf(sf,lo,hi,.0070); mesh('me.skin',put(v),f,m_skin(),root)
    for k in 'lr':
        sf,lo,hi,zz=_shoe(J,k,w is not None); v,f=surf(sf,lo,hi,.0050); so=zz(v[f].mean(1))<.024; mesh('me.shoe',put(v),f,[m_plain('boot',(.022,.015,.011),.48,.45,(90.,.35,.003)),m_plain('sole',(.10,.085,.07),.8,.3,(120.,.4,.002))] if w is None else [m_plain('shoe.'+w,c['shoe'],.62,.35,(90.,.35,.003)),m_plain('sole.'+w,c['sole'],.7,.3,(120.,.4,.002))],root,midx=so)
    kind='towel' if w=='summer' else 'scarf'; live=[]; sc,lo,hi,tail,loop=_scarf(J,top) if w is None and 'tail' not in p else _band(J,top,kind); v,f=surf(cut(sc),lo,hi,.0048); ob=mesh('me.scarf',put(v),f,m_wool('towel' if kind=='towel' else 'scarf',red,.7 if kind=='towel' else 1.),root)
    def wt(P): return _memo(lambda: (lambda P,d: (np.where(d[0]<loop.dist(P)[0]+.004,np.clip(d[1]/tail.L-.10,0,1)/.90,0.),))(P.astype('f4'),tail.dist(P.astype('f4'))))[0]
    a=wt(v); fz,q=_fuzz(root,put(v),f,m_fiber('scarf.fiber',(.34,.032,.024)),9000,.0110,.00016,1)
    if not lie: live+=[(ob,v,a[:,None]),(fz,q,np.repeat(wt(q[:,0])[:,None],q.shape[1],1)[...,None])]
    if kind=='scarf':
        e=tail.c[-1]; X,T=tail.X[-1],tail.T[-1]; rg=np.random.default_rng(5); N=9*14; b=np.repeat(np.linspace(-.90,.90,9),14); q=np.linspace(0,1,8); L=.052*rg.uniform(.8,1.08,N); dn=T*.7+np.array([0,.01,-.3]); P=e+X*(b*tail.a[-1]+rg.normal(0,.0016,N))[:,None]+tail.Y[-1]*rg.normal(0,.0020,N)[:,None]; P=P[:,None]+(dn[None]*L[:,None])[:,None]*q[None,:,None]+rg.normal(0,.0040,(N,1,3))*(q**2)[None,:,None]; o=strands('me.fringe',put(P),.0011,.0007,m_fiber('scarf.fiber',(.34,.032,.024)),root)
        if not lie: live.append((o,P,np.broadcast_to((1.+.22*q)[None,:,None],(N,8,1))))
    if w is None: b=_beanie(root,J); nv=np.empty(len(b.data.vertices)*3,'f4'); b.data.vertices.foreach_get('co',nv); _fuzz(root,nv.reshape(-1,3).astype(float),grid_faces(432,120),m_fiber('knit.fiber',(.17,.16,.15)),9000,.0085,.00014,2)
    else: _bare(root,J,put)
    lan=None; hands=[]; head=lambda a: J['RH']@np.array(a,float)
    for k,s_ in (('l',-1),('r',1)):
        W,E=J['W'+k],J['E'+k]; d=_n(W-E); fr=head if 'hh'+k in p else (lambda a: np.array(a,float))
        if 'tip'+k in p:
            tip=np.array(p['tip'+k],float); g=W+d*.075; ax=_n(tip-g); hands.append(_fist(W,d,g,ax))
            if lantern: _stick(root,g-ax*.13,tip+ax*.012); rad=.13; lan=tip-[0,0,rad*1.92]; _globe(root,lan,rad,power,top=tip,k=scale)
        if 'palm'+k in p: a,u,cu=p['palm'+k]; hands.append(_palm(W,_n(fr(a)),fr(u),s_,cu))
        if 'pinch'+k in p: a,u=p['pinch'+k]; hands.append(_pinch(W,_n(fr(a)),fr(u)))
        if 'point'+k in p: a,u=p['point'+k]; hands.append(_point(W,_n(fr(a)),fr(u)))
        if 'fist'+k in p: a,u=p['fist'+k]; a=_n(fr(a)); hands.append(_fist(W,a,W+a*.075,_n(fr(u)),.004))
        if p.get('cup'): c_=p['cup']; m=J['head']+J['RH']@np.array([s_*c_[0],*c_[1:]]); hands.append(_palm(W,_n(m-W),[-s_*1.,.15,.1],s_,.38))
        if 'shade' in p and k=='l': T=np.array(p['shade'],float); g=W+d*.072; ax=_n(T-g); hands.append(_fist(W,d,g,ax)); _parasol(root,g,T)
    for fs in hands: lo,hi=bounds([c for c,_ in fs],-.03); v,f=surf(cut(union(fs)),lo,hi,.0040,2,.015); mesh('me.glove',put(v),f,m_plain('glove',(.030,.024,.021),.7,.3,(160.,.4,.002),sheen=.3) if w is None else m_skin(),root)
    if 'ground' in p and lantern: rad=.13; gx,gy=p['ground']; q=p.get('rod',(.20,-.40)); lan=np.array([gx,gy,rad*.985]); top=lan+([0,0,rad*1.02] if lie else [-.012,-.01,rad*1.42]); _globe(root,lan,rad,power,tassel=False,top=top,k=scale,vent=bool(lie)); _stick(root,*(np.array([[gx+a,gy+b,.012] for a,b in q]) if lie else (np.array([gx+q[0],gy+q[1],.012]),top+[-.006,.012,.004])))
    root.scale=(-scale if side!='right' else scale,scale,scale); root['spot']=tuple(float(x) for x in (lan if lan is not None else J['Wr'])); root['height']=1.72*scale; root['page']=int(pose[1:]) if pose[1:].isdigit() else 0; _LIVE[root.name]=live; sway(root,.35,.55); root['lantern']=tuple(float(x) for x in lantern_pos(root)); return root
# ---------------------------------------------------------------- 강강술래
SILK=dict(white=(.70,.66,.58),indigo=(.030,.052,.118),rose=(.37,.095,.130),gardenia=(.50,.31,.085),jade=(.21,.31,.24),ink=(.035,.036,.05),red=(.30,.022,.026))
def m_silk():
    """치마저고리: 색은 꼭짓점에, 결과 잔주름은 재질에"""
    def f():
        t=NT('silk'); c=t('Attribute','Color',dict(attribute_name='col')); q=t('Attribute','Vector',dict(attribute_name='weave')); n=t('TexNoise','Fac',None,Vector=t('VectorMath',0,dict(operation='MULTIPLY'),i0=q,i1=(1.,1.,.22)),Scale=30.,Detail=4.,Roughness=.6); w=t('TexNoise','Fac',None,Vector=q,Scale=480.,Detail=1.)
        b=t('Bump','Normal',None,Strength=.10,Distance=.001,Height=w,Normal=t('Bump','Normal',None,Strength=.45,Distance=.007,Height=n)); c=t.mix(.55,c,t.mix(n,(.72,.72,.72,1),(1.2,1.2,1.2,1)),'MULTIPLY')
        a=t('BsdfPrincipled',None,None,Base_Color=c,Roughness=.52,Normal=b,Specular_IOR_Level=.38,Sheen_Weight=.35,Sheen_Roughness=.35); r=t('BsdfTranslucent',None,None,Color=c,Normal=b); return t.end(t('MixShader',None,None,Fac=.16,i1=a.outputs[0],i2=r.outputs[0]))
    return _mat('silk',f)
def _loft(c,a,b,X,Y,nu,mod=None):
    """c (n,3) 가운데, a,b (n,) 반지름, X,Y (n,3) 축. mod(th,i): 반지름 배율 (n,nu)"""
    th=np.linspace(0,2*np.pi,nu,endpoint=False); m=1. if mod is None else mod; return (c[:,None]+(a[:,None]*np.cos(th)*m)[...,None]*X[:,None]+(b[:,None]*np.sin(th)*m)[...,None]*Y[:,None]).reshape(-1,3),grid_faces(nu,len(c))
def _dancer(rg,k,step,HL,HR,skirt,top,cuff,rib,hq=1.):
    """한 사람. 제자리 좌표: 얼굴 +y, 가는 쪽 +x(오른손 쪽). HL, HR: 맞잡은 손의 자리. k: 키 배율. 돌려주는 것: [(V,F,색,재질)]"""
    out=[]; add=lambda v,f,c,m: out.append((np.asarray(v),np.asarray(f),c,m)); s1,c1=math.sin(step),math.cos(step); lean=rg.uniform(3.,8.); bob=.022*abs(c1)*k; LN=_rot('x',lean)@_rot('y',2.5*s1+rg.uniform(-2,2)); base=np.array([0,0,bob]); B=lambda *a: base+LN@(np.array(a,float)*k)
    # 치마: 가슴 띠에서 바닥까지 둥글게 부푼 A 자, 잔주름, 발걸음에 밀리는 자락
    nu,nv=int(208*hq),int(40*hq); th=np.linspace(0,2*np.pi,nu,endpoint=False); t=np.linspace(0,1,nv); z=1.225-(1.225-.035)*t; r=.128+.415*t**.70+.055*np.sin(np.pi*t)**1.5; r=r*(1+rg.uniform(-.05,.06)); ph=rg.uniform(0,6.28,8); T=t[:,None]
    w=th+.10*np.sin(2*th+ph[0])+.07*np.sin(5*th+ph[1])+.05*T*np.sin(3*th+ph[2]); n1=rg.integers(23,29); pl=.55*np.cos(n1*w+ph[3])+.45*np.cos((n1*2-7)*w+ph[4]); big=np.cos(5*w+ph[5]+.8*T)*.6+np.cos(8*w+ph[6]-1.1*T)*.4
    rr=r[:,None]*(1+(.030*np.minimum(T*9,1)*(1-.35*T))*pl+.075*T**1.5*big); leg=np.exp(-((np.angle(np.exp(1j*(th-R(90+24*s1)))))/.42)**2)[None]*np.exp(-((T-.60)/.24)**2)*.070*(.35+.65*abs(s1)); X=rr*np.cos(th)+leg*np.cos(th); Y=rr*np.sin(th)*.96+leg*np.sin(th)
    X-=(.165*T**1.7)+.060*T**2*np.sin(step*1.+2.2*T); Y-=.045*T**1.6*(1+.6*c1); lf=.034+.030*np.cos(th-ph[7])+.030*np.clip(np.cos(th-R(90+30*s1)),0,1)**2*abs(s1); Z=np.repeat(z[:,None],nu,1)+.030*T**3*big+lf*T**3
    V=np.stack([X,Y,Z],-1); L0=np.stack([X*(1-T)+X*T,Y,Z],-1); V=(L0*(1-T[...,None])@LN.T+L0*T[...,None])*k+base*(1-T[...,None]); V[...,2]=np.maximum(V[...,2],.012); sh=.80+.20*(pl*.5+.5)[...,None]; col=np.clip(np.array(skirt)[None,None]*sh*(1+.10*(rg.uniform()-.5)),0,1); add(V.reshape(-1,3),grid_faces(nu,nv)[:,::-1],col.reshape(-1,3),0)
    k0=int(nv*.55); U=V[k0:].copy(); cc=U.mean(1,keepdims=True); U[...,:2]=cc[...,:2]+(U[...,:2]-cc[...,:2])*.955; U[...,2]=np.minimum(U[...,2],np.repeat(np.linspace(U[0,:,2].mean(),.018*k,nv-k0)[:,None],nu,1)); add(U.reshape(-1,3),grid_faces(nu,nv-k0)[:,::-1],np.tile(np.array([.62,.60,.55]),(nu*(nv-k0),1)),0)
    # 치마 말기(흰 띠), 저고리 몸판
    zz=np.array([1.150,1.165,1.200,1.250,1.300,1.338,1.362,1.385,1.400]); aa=np.array([.150,.154,.158,.166,.168,.152,.108,.062,.050]); bb=np.array([.122,.124,.124,.122,.112,.098,.078,.057,.048]); yy=np.array([0,0,.002,.002,-.002,-.008,-.012,-.010,-.006]); c=np.stack([np.zeros(9),yy,zz],1); u=np.linspace(0,1,22); q=np.linspace(0,1,9); c=np.stack([np.interp(u,q,c[:,i]) for i in range(3)],1); a_=PchipInterpolator(q,aa)(u); b_=PchipInterpolator(q,bb)(u); n=48; v,f=_loft(c,a_,b_,np.tile([1.,0,0],(22,1)),np.tile([0,1.,0],(22,1)),n,1+.014*np.cos(5*np.linspace(0,2*np.pi,n,endpoint=False)+ph[0])); co=np.tile(np.array(top),(len(v),1)); co[np.repeat(u,n)>.90]=(.78,.76,.70); add((v*k)@LN.T+base,f,co,0)
    # 소매: 아래가 둥글게 처진 배래, 끝동
    hands=[]
    for sd,H in ((-1,HL),(1,HR)):
        S=B(sd*.150,-.004,1.318); D=np.linalg.norm(H-S); ua=max(.285*k,D*.5+.002); E,W=ik(S,H,ua,ua,(sd*.1,-.5,-1.)); W=S+(H-S)*(1-.055/max(D,.1)); q=np.array([S-(E-S)*.30,S*.6+E*.4,E,E*.5+W*.5,W]); u=np.linspace(0,1,24); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; L/=L[-1]; c=CubicSpline(L,q)(u); T_=np.gradient(c,axis=0); T_/=np.linalg.norm(T_,axis=1)[:,None]
        Zx=np.array([0,0,1.])-T_[:,2:3]*T_; Zx/=np.linalg.norm(Zx,axis=1)[:,None]; Yx=np.cross(T_,Zx); hgt=PchipInterpolator([0,.05,.16,.45,.68,.88,1.],[.012,.052,.074,.090,.100,.078,.052])(u)*k; dep=PchipInterpolator([0,.05,.2,.6,1.],[.012,.052,.062,.050,.036])(u)*k; c=c-Zx*(hgt-.050*k)[:,None]*.72; a2=np.linspace(0,2*np.pi,28,endpoint=False); v,f=_loft(c,hgt,dep,Zx,Yx,28,1+.05*np.cos(3*a2+5*u[:,None]+ph[1])*np.sin(np.pi*u)[:,None]); co=np.tile(np.array(top),(len(v),1)); co[np.repeat(u,28)>.90]=cuff; add(v,f,co,0)
        hd=np.array([W-_n(H-S)*.02,W+(H-W)*.5,H+_n(H-S)*.028]); hh=np.interp(np.linspace(0,1,8),[0,.5,1],[0,1,2]); c=np.stack([np.interp(hh,[0,1,2],hd[:,i]) for i in range(3)],1); T_=np.tile(_n(H-S),(8,1)); Zx=np.tile(_n(np.array([0,0,1.])-T_[0][2]*T_[0]),(8,1)); v,f=_loft(c,np.array([.024,.027,.034,.038,.038,.034,.026,.006])*k,np.array([.020,.021,.020,.019,.018,.016,.013,.004])*k,Zx,np.cross(T_,Zx),12); add(v,f,None,1)
    # 머리: 얼굴, 가르마 탄 머리, 땋은 머리와 댕기
    up=rg.choice([0.,0.,8.,20.,-6.]); HD=LN@_rot('z',-rg.uniform(5,38))@_rot('x',up); hc=B(0,.004,1.400)+HD@(np.array([0,.008,.108])*k); a=np.linspace(-np.pi/2,np.pi/2,22); t2=np.linspace(0,2*np.pi,48,endpoint=False); ell=lambda rx,ry,rz: np.stack([rx*np.cos(a)[:,None]*np.cos(t2),ry*np.cos(a)[:,None]*np.sin(t2),np.repeat(rz*np.sin(a)[:,None],48,1)],-1); fc=grid_faces(48,22)
    v=ell(.070,.082,.104); v[...,0]*=1-.24*np.clip(-v[...,2:3][...,0]/.104,0,1)**1.4; v[...,1]+=.010; add((v.reshape(-1,3)*k)@HD.T+hc,fc,None,1); u=np.linspace(0,1,6); v,f=_loft(np.stack([0*u,-.006*u,-.150+.090*u],1),.040+0*u,.042+0*u,np.tile([1.,0,0],(6,1)),np.tile([0,1.,0],(6,1)),16); add((v*k)@HD.T+hc,f,None,1)
    v=ell(.0775,.0925,.1105); v[...,2]+=.010; v[...,1]-=.008; part=np.exp(-(v[...,0]/.0055)**2)*np.clip(v[...,2]/.1,0,1)*np.clip((v[...,1]+.06)/.05,0,1); fa=np.arctan2(v[...,2],v[...,0]); v*=(1-.060*part+.0065*np.cos(37*fa+1.3*np.sin(5*fa+ph[4]))+.006*np.cos(17*fa+ph[5])-.030*np.clip(-v[...,1]/.09,0,1)*np.clip(v[...,2]/.1,0,1))[...,None]; face=(v[...,1]>.030+.030*np.clip(v[...,2]/.1,-1,1)*-1.)&(v[...,2]<.066-abs(v[...,0])*.45); v[face]*=.80; add((v.reshape(-1,3)*k)@HD.T+hc,fc,None,2)
    L=rg.uniform(.50,.68)*k; m=64; u=np.linspace(0,1,m); r0=hc+HD@(np.array([0,-.088,-.050])*k); sw=np.array([-(.16+.10*s1),-.115-.035*c1,0]); p=r0+np.stack([sw[0]*u**1.6*L/.6,-.030*np.sin(np.pi*np.minimum(u*2.2,1))+sw[1]*u**1.5,-L*(u-.10*u**2)],1); tw=u*L/.020; nb=18; an=np.linspace(0,2*np.pi,nb,endpoint=False); X=np.tile([1.,0,0],(m,1)); T_=np.gradient(p,axis=0); T_/=np.linalg.norm(T_,axis=1)[:,None]; X=X-(X*T_).sum(1)[:,None]*T_; X/=np.linalg.norm(X,axis=1)[:,None]; Y_=np.cross(T_,X); md=1+.20*np.abs(np.sin(tw[:,None]*1.05+np.where(np.cos(an)>0,0,np.pi/2)))-.10; ra=(.0255-.0105*u)*k; v,f=_loft(p,ra*1.12,ra*.82,X,Y_,nb,md); add(v,f,None,2)
    for q,wd,ll in ((-1,.026,.21),(1,.024,.17)):       # 댕기
        e=p[-1]; u=np.linspace(0,1,12); g=_n(sw*1.2+[0,0,-.42]); c=e+g*(ll*k*u)[:,None]+np.array([q*.016,.01*q,0])*np.sin(u*3)[:,None]+np.stack([0*u,.018*np.sin(u*5+ph[2]),0*u],1); xw=np.array([1.,.15*q,0]); v=np.concatenate([c-xw*wd*k*(1-.1*u[:,None]),c+xw*wd*k*(1-.1*u[:,None])]); f=np.array([[i,i+1,i+13,i+12] for i in range(11)]); add(v,f,np.tile(rib,(24,1)),0)
    for q,ll in ((-1,.50),(1,.42)):                    # 옷고름
        u=np.linspace(0,1,14); s0=B(.028+.012*q,.126,1.222); c=s0+np.stack([.05*q*u*.4-.10*u**1.6,.050*u+.235*u**.8*.62+.012*np.sin(6*u+ph[3]),-ll*k*u],1); xw=np.array([1.,0,0]); v=np.concatenate([c-xw*.021*k,c+xw*.021*k]); f=np.array([[i,i+1,i+15,i+14] for i in range(13)]); add(v,f,np.tile(rib,(28,1)),0)
    for sd in (-1,1):                                  # 버선발
        y=.10*sd*s1; lf=max(0,-sd*c1)*.05; v=ell(.040,.105,.040)+[sd*.075-.03,y+.11,.040+lf]; add(v.reshape(-1,3)*k,fc,np.tile((.70,.67,.6),(1056,1)),0)
    return out
def dancers(n=36,radius=9.,phase=0.,seed=1):
    """강강술래 고리. 위에서 볼 때 반시계로 돈다(오른손 쪽으로). phase 0..1 = 한 바퀴, 발걸음은 걸은 거리에 맞는다"""
    tag='n%d-p%.4f'%(n,phase); full=os.path.isdir(CACHE) and sum(q.startswith('dancers-') for q in os.listdir(CACHE))>=24
    with _Store('dancers',tag,(n,radius,phase,seed),keep=not full): R_=_memo(lambda: _ring(n,radius,phase,seed))
    root=_empty('dancers',radius); per=[len(R_[3*m])//n for m in range(3)]; V,F=R_[0],R_[1]; tile=lambda F,k: (F[None]+(np.arange(n)*k)[:,None,None]).reshape(-1,F.shape[1])
    w=((V.reshape(n,-1,3)-R_[9][:,None])@R_[10]+(np.arange(n)*3.7)[:,None,None]).reshape(-1,3); mesh('dancers.cloth',V,tile(F,per[0]),m_silk(),root,dict(col=R_[2].astype('f4'),weave=w))
    mesh('dancers.skin',R_[3],tile(R_[4],per[1]),m_skin(),root); mesh('dancers.hair',R_[6],tile(R_[7],per[2]),m_plain('black hair',(.011,.0085,.0075),.44,.5,(260.,.35,.0015)),root); root['radius']=radius; return root
def _ring(n,radius,phase,seed):
    """모든 사람의 그물: 재질마다 (꼭짓점, 한 사람의 면, 색), 끝에 선 자리와 방향"""
    rg=np.random.default_rng(seed); steps=max(1,round(2*math.pi*radius/1.25)); da=2*math.pi/n; al=np.arange(n)*da+2*math.pi*phase; hq=1. if n<=48 else .7 if n<=90 else .5
    st=2*math.pi*steps*phase+rg.normal(0,.55,n)+np.arange(n)*2.1; ks=rg.uniform(.945,1.045,n); dr=rg.normal(0,.10,n); jh=rg.uniform(0,6.28,n); hw=radius*math.sin(da/2); zh=np.clip(1.22-max(0.,.74-hw)*.95,.80,1.22)
    names=['white','indigo','rose','gardenia']; order=[]; 
    while len(order)<n: q=list(rg.permutation(names)); order+=q if not order or q[0]!=order[-1] else q[::-1]
    P=[]
    for i in range(n):                                 # 맞잡은 손 i: i 와 i+1 사이
        a=al[i]+da/2; r=radius*math.cos(da/2)-.12+(dr[i]+dr[(i+1)%n])/2; P.append(np.array([r*math.cos(a),r*math.sin(a),zh+.035*math.sin(2*math.pi*steps*phase+jh[i])]))
    ac=[[],[],[]]; fc=[[],[],[]]; cnt=[0,0,0]; col=[]; OO=[]; MM=[]
    for i in range(n):
        q=np.random.default_rng(seed*1000+i); a=al[i]; r=radius+dr[i]; tw=q.uniform(18,34); f=_rot('z',-tw)@np.array([-math.cos(a),-math.sin(a),0]); M=np.array([[f[1],f[0],0],[-f[0],f[1],0],[0,0,1.]]); O=np.array([r*math.cos(a),r*math.sin(a),0.]); loc=lambda p: (p-O)@M; OO.append(O); MM.append(M)
        sk=order[i]; tp={'white':['jade','rose','gardenia'],'indigo':['white','white','gardenia'],'rose':['white','jade','gardenia'],'gardenia':['white','jade','white']}[sk][q.integers(3)]; tc=np.array(SILK[tp])*.55+np.array(SILK['white'])*.45 if tp!='white' else np.array(SILK['white'])
        for v,F,c,m in _dancer(q,ks[i],st[i],loc(P[i-1]),loc(P[i]),np.array(SILK[sk])*q.uniform(.82,1.12),tc,SILK['red'] if sk!='rose' else SILK['indigo'],SILK['red'] if sk!='rose' else SILK['ink'],hq):
            ac[m].append(v@M.T+O)
            if i==0: fc[m].append(F+cnt[m]); cnt[m]+=len(v)
            if m==0: col.append(c)
    o=[]
    for m in range(3): o+=[np.concatenate(ac[m]),np.concatenate(fc[m]),np.concatenate(col).astype(np.float16) if m==0 else np.zeros(1,'f4')]
    return (*o,np.array(OO),np.array(MM))
# ---------------------------------------------------------------- 스노보더
def _folds(amp,fv=7.,fh=3.,o=(0,0,0)):
    """헐렁한 옷의 주름: 둥근 등과 날 선 골"""
    def f(v,th,P,q): n=noise(q,(fh,fh,fv),o); m=noise(q,(fh*2.3,fh*2.3,fv*1.8),(o[1],3,o[0])); return amp*(1.55*np.abs(n)**.62-1.05)+amp*.34*m
    return f
def m_shell(name,col,rough=.62):
    def f():
        t=NT(name); q=t('TexCoord','Object'); n=t('TexNoise','Fac',None,Vector=q,Scale=26.,Detail=6.,Roughness=.62,Distortion=.7); w=t('TexNoise','Fac',None,Vector=q,Scale=700.); b=t('Bump','Normal',None,Strength=.38,Distance=.010,Height=n); b=t('Bump','Normal',None,Strength=.12,Distance=.001,Height=w,Normal=b)
        return t.end(t('BsdfPrincipled',None,None,Base_Color=t.mix(n,(*[x*.72 for x in col],1),(*[min(1,x*1.16) for x in col],1)),Roughness=rough,Normal=b,Specular_IOR_Level=.35,Sheen_Weight=.25,Sheen_Roughness=.4))
    return _mat((name,col),f)
def _board(par,M,O):
    """보드: 옆날 곡선, 앞뒤가 들린 판, 쇠 날. 바닥은 짙은 붉은색에 큰 동그라미 하나"""
    L=.775; nx,ny=180,28; x=np.sin(np.linspace(-np.pi/2,np.pi/2,nx))*L; e=np.clip((np.abs(x)-.585)/(L-.585),0,1); hw=(.124+.021*np.minimum(np.abs(x)/.585,1)**2)*np.sqrt(np.maximum(1-e**2.3,0)); z=1.45*np.maximum(np.abs(x)-.55,0)**2+.004*np.cos(x*3); s_=np.linspace(-1,1,ny); th=.0052
    top=np.stack([np.repeat(x[:,None],ny,1),hw[:,None]*s_,np.repeat(z[:,None],ny,1)+th-.0012*np.abs(s_)**6],-1); bot=top.copy(); bot[...,2]=z[:,None]-th+.0012*np.abs(s_)**6; V=np.concatenate([top.reshape(-1,3),bot.reshape(-1,3)]); f=grid_faces(ny,nx,False); n=nx*ny; F=[f[:,::-1],f+n]; i=np.arange(nx-1)*ny; F+= [np.stack([i,i+ny,i+ny+n,i+n],1),np.stack([i+ny-1,i+ny-1+n,i+2*ny-1+n,i+2*ny-1],1)]; F=np.concatenate(F); mid=np.r_[np.zeros(len(f)),np.ones(len(f)),np.full(2*(nx-1),2)]
    fe=(np.abs(s_)[:-1]+np.abs(s_)[1:])/2; edge=np.tile(fe>.955,nx-1); mid[len(f):2*len(f)][edge]=2
    def base():
        t=NT('board.base'); q=t('TexCoord','Object'); sp=t('SeparateXYZ',None,None,Vector=q); d=t('VectorMath','Value',dict(operation='LENGTH'),i0=t('CombineXYZ',None,None,X=sp.outputs[0],Y=sp.outputs[1]).outputs[0]); ed=t('TexNoise','Fac',None,Vector=q,Scale=60.,Detail=4.); k=t.math('LESS_THAN',t.math('ADD',d,t.math('MULTIPLY',ed,.004)),.112); sc=t('TexNoise','Fac',None,Vector=t('VectorMath',0,dict(operation='MULTIPLY'),i0=q,i1=(3.,160.,1.)),Scale=5.,Detail=6.,Roughness=.7); c=t.mix(k,(.26,.016,.018,1),(.78,.70,.55,1)); c=t.mix(t.math('MULTIPLY',t.math('GREATER_THAN',sc,.62),.35),c,(.5,.5,.52,1)); b=t('Bump','Normal',None,Strength=.25,Distance=.0008,Height=sc)
        return t.end(t('BsdfPrincipled',None,None,Base_Color=c,Roughness=t.math('ADD',.20,t.math('MULTIPLY',sc,.28)),Normal=b,Coat_Weight=.3,Coat_Roughness=.12))
    o=mesh('board',V,F,[m_plain('board.top',(.045,.047,.055),.35,.5,(70.,.1,.001),coat=.5),_mat('board.base',base),m_plain('board.edge',(.62,.62,.64),.28,.5,(200.,.2,.0006),metal=1.)],par,midx=mid)
    o.matrix_local=Matrix([[*map(float,M[i]),float(O[i])] for i in range(3)]+[[0,0,0,1]]); return o
RIDER=dict(
 grab=dict(pel=(.030,-.175,.375),che=(-.015,.015,.625),nek=(-.055,.120,.800),roll=8.,sr=27.,yaw=10.,head=(12,52,-10),hl=(-.590,-.105,.960),pl=(-.2,-1.,-.4),hr=(.045,.172,.098),pr=(1.,-.35,.4),board=(0,0,0),bp=(0,0,0),kp=(.55,1.,.25)),
 ride=dict(pel=(.040,-.200,.560),che=(-.040,.010,.830),nek=(-.085,.125,1.000),roll=4.,sr=5.,yaw=14.,head=(6,58,-3),hl=(-.560,.200,.690),pl=(-.3,-1.,-.3),hr=(.560,-.040,.800),pr=(.4,-1.,-.2),board=(13,0,0),bp=(0,0,.030),kp=(.30,1.,.1)),
 fallen=dict(pel=(.0,-.10,.140),che=(.010,-.045,.445),nek=(.015,.090,.630),roll=0.,sr=-6.,yaw=-4.,head=(33,-6,5),hl=(-.400,-.235,.090),pl=(-.5,-1.,.4),hr=(.235,.330,.420),pr=(1.,-.5,.0),board=(34,0,3),bp=(0,.560,.100),kp=(.35,.1,1.)))
def snowboarder(pose='grab'):
    """얼굴 +y, 왼발(보드 앞코)이 -x. 'grab' 의 원점은 보드 가운데, 'ride' 'fallen' 은 눈이 z=0"""
    with _Store('snowboarder',pose,(pose,repr(RIDER[pose]))): return _rider(pose)
def _rider(pose):
    root=_empty('snowboarder'); p=RIDER[pose]; v=lambda k: np.array(p[k],float); M=_rot('z',p['board'][2])@_rot('y',p['board'][1])@_rot('x',p['board'][0]); O=v('bp'); _board(root,M,O); q=lambda *a: O+M@np.array(a,float)
    pel,che,nek=v('pel'),v('che'),v('nek'); Rp=_rot('y',p['roll'])@_rot('z',p['yaw']*-.5); Rs=_rot('y',p['sr'])@_rot('z',p['yaw']); H=_rot('z',p['head'][1])@_rot('x',-p['head'][0])@_rot('y',p['head'][2]); hc=nek+_n(nek-che)*.050+H@np.array([0,.022,.118]); X=lambda A:A@np.array([1.,0,0])
    pants=[]; boots=[]; bind=[]
    for s in (-1,1):
        Z=M@_rot('z',s*-14.); f=lambda x,y,z,s=s,Z=Z: tuple(q(s*.262,-.012,.0)+Z@np.array([x,y,z])); A=np.array(f(0,-.02,.135)); hip=pel+Rp@np.array([s*.095,.01,-.02]); K,A2=ik(hip,A,.43,.42,(s*p['kp'][0],p['kp'][1],p['kp'][2])); sh=A+_n(_n(K-A)*.8+_n(M@np.array([0,.10,1.]))*.5)*.19
        fo=_folds(.0130,7.,3.2,(s*2,1,1)); kn=lambda v_,th,P,l,K=K,fo=fo: fo(v_,th,P,l)+.012*np.exp(-(np.linalg.norm(P-K,axis=1)/.09)**2)*noise(l,(3.,3.,15.),(4,4,1))
        pants.append(Chain([(*(hip+[0,0,.02]),.118,.122),(*(hip*.5+K*.5),.108,.108),(*K,.092,.092),(*(K*.5+A*.5),.092,.094),(*(A*.80+K*.2),.093,.097),(*(A*.93+K*.07),.088,.094)],X(Z),14,disp=kn,cap=(None,.02)))
        boots+=[Chain([(*f(0,-.085,.045),.046,.040),(*f(0,.0,.052),.052,.050),(*f(0,.10,.045),.054,.038),(*f(0,.165,.038),.046,.030)],X(Z),10,disp=lambda v_,th,P,l:.0025*noise(P,14.)),Chain([(*f(0,-.030,.05),.056,.064),(*A,.060,.066),(*sh,.064,.070)],X(Z),8,disp=lambda v_,th,P,l:.004*noise(l,(3.,3.,11.),(1,6,1)))]
        bind+=[Chain([(*f(-.02,-.120,.012),.052,.010),(*f(.0,.10,.012),.056,.010)],X(Z),4),Chain([(*f(0,-.100,.02),.052,.010),(*f(0,-.108,.13),.050,.010),(*(np.array(f(0,-.106,.13))+_n(sh-A)*.13),.046,.009)],X(Z),6)]
        for y,z,w in ((.105,.075,.060),(.015,.118,.066)): bind.append(Chain([(*f(w*math.cos(a),y-.012*math.sin(a),.022+(z-.004)*math.sin(a)*1.02),.0155,.0042) for a in np.linspace(-.02,np.pi+.02,9)],Z@np.array([0,1.,.25]),12))
    def put(name,chs,ks,h,mat,cut=None,it=2):
        f=union([(c,k) for c,k in zip(chs,ks)]); g=f if cut is None else (lambda P: cut(P,f(P))); lo,hi=bounds(chs); V,F=surf(g,lo,hi,h,it,.02); return mesh(name,V,F,mat,root)
    seat=Chain([(*(pel+Rp@[-.075,-.005,0]),.120,.128),(*(pel+Rp@[.075,-.005,0]),.120,.128)],[0,0,1.],3,disp=_folds(.008,4.,4.,(5,5,5))); snow=(lambda P,d: smax(d,.004-P[:,2],.02)) if pose=='fallen' else None
    put('rider.pants',pants+[seat],[.05,.05,.06],.0062,m_shell('pants',(.020,.022,.028),.66),snow); put('rider.boots',boots,[.02,.03,.004,.03],.0052,m_plain('snowboot',(.036,.034,.033),.55,.4,(120.,.3,.002))); put('rider.binding',bind,[.004]*len(bind),.0042,m_plain('binding',(.012,.012,.014),.38,.5,(90.,.15,.001),coat=.3),None,1)
    # 재킷
    up=_n(nek-che); fo=_folds(.0120,6.,2.8,(1,2,5)); pc=(pel+che)/2; X1,X2=X(Rp),X(Rs); jac=[Chain([(*(pel-_n(pc-pel)*(.085 if pose!='fallen' else .030)),.216,.186),(*(pel+_n(pc-pel)*.04),.207,.176),(*pc,.192,.156),(*che,.204,.158),(*(che*.42+nek*.58),.186,.138),(*(nek-up*.034),.112,.100),(*(nek+up*.022),.080,.080)],np.array([X1,X1,(X1+X2)/2,X2,X2,X2,X2]),18,disp=fo,flat=(.018,None),cap=(None,.02))]; ks=[.03]; hands=[]
    for k,s in (('l',-1),('r',1)):
        S=nek+Rs@np.array([s*.165,.0,-.085]); E,W=ik(S,v('h'+k),.285,.262,v('p'+k)); d=_n(W-E); out=_n(np.cross(E-S,W-S)+1e-6); fo2=_folds(.0105,8.,3.4,(s*3,2,7)); el=lambda v_,th,P,l,E=E,fo2=fo2: fo2(v_,th,P,l)+.010*np.exp(-(np.linalg.norm(P-E,axis=1)/.08)**2)*noise(l,(3.,3.,16.),(1,7,2))
        jac.append(Chain([(*(S-Rs@np.array([s*.05,0,0])),.078,.082),(*S,.080,.084),(*(S*.5+E*.5),.076,.078),(*E,.072,.074),(*(E*.4+W*.6),.066,.067),(*(W-d*.02),.055,.055),(*(W+d*.01),.048,.048)],out,16,cap=(None,.014),disp=el)); ks.append(.03)
        if k=='r' and pose=='grab': g=q(.045,.148,.002); hands.append(_fist(W,_n(g-W),g,X(M),.012))
        elif pose=='fallen' and k=='l': hands.append(_palm(W,[-.25,-.75,-.32],[0,.1,1.],1,.25))
        elif pose=='fallen': hands.append(_palm(W,_n(d*.5+np.array([0,.4,-.6])),[-.2,-.9,-.3],-1,.8))
        else: hands.append(_palm(W,_n(d+[0,.15,-.05]),[0,.3,-1.] if k=='l' else [0,.4,-1.],-s,.45))
    put('rider.jacket',jac,ks,.0062,m_shell('jacket',(.62,.60,.56),.58),snow); red=m_shell('mitt',(.30,.020,.022),.6)
    for fs in hands: lo,hi=bounds([c for c,_ in fs],-.03); V,F=surf(union([(Chain(np.c_[c.c,c.a+.0032,c.b+.0032],c.X,len(c.c)),k) for c,k in fs]),lo-.01,hi+.01,.0040,2,.015); mesh('rider.glove',V,F,red,root)
    # 헬멧, 고글, 넥워머
    h=lambda *a: tuple(hc+H@np.array(a,float)); hx=X(H); sh1=Chain([(*h(0,-.034,.030),.108,.108),(*h(0,.024,.034),.108,.106)],hx,3); ear=[Chain([(*h(s*.070,-.030,.0),.030,.052),(*h(s*.066,-.022,-.062),.024,.042)],hx,4) for s in (-1,1)]; op=Chain([(*h(0,.075,-.040),.084,.060),(*h(0,.200,-.040),.110,.075)],hx,3); slot=[Chain([(*h(x,-.070,.135),.0060,.014),(*h(x,.045,.142),.0060,.014)],hx,3) for x in (-.055,-.020,.020,.055)]; brim=Chain([(*h(s*.080,.098-.016*abs(s),.062),.007,.012) for s in (-1,-.5,0,.5,1)],H@np.array([0,0,1.]),8)
    def helm(P,d):
        d=smax(d,-op.field(P),.010)
        for s_ in slot: d=smax(d,-s_.field(P),.006)
        return d
    put('rider.helmet',[sh1]+ear+[brim],[.02,.030,.030,.010],.0044,m_plain('helmet',(.030,.031,.035),.42,.5,(200.,.10,.0008),coat=.35),helm); fr=Chain([(*h(x*.062,.106-.026*x*x,.006),.044-.006*x*x,.020) for x in (-1,-.5,0,.5,1)],H@np.array([0,0,1.]),10); put('rider.goggle',[fr],[.01],.0036,m_plain('goggle',(.015,.015,.017),.5,.4))
    le=Chain([(*h(x*.060,.114-.028*x*x,.006),.036-.006*x*x,.0215) for x in (-1,-.5,0,.5,1)],H@np.array([0,0,1.]),10)
    def lens():
        t=NT('lens'); lw=t('LayerWeight','Facing',None,Blend=.35); c=t.ramp(lw,[(0.,(.95,.30,.05)),(.5,(1.,.55,.12)),(1.,(.35,.75,.55))]); return t.end(t('BsdfPrincipled',None,None,Base_Color=c,Metallic=1.,Roughness=.06,Coat_Weight=1.,Coat_Roughness=.03))
    put('rider.lens',[le],[.01],.0034,_mat('lens',lens),None,6); a=np.linspace(R(22),R(-202),20); put('rider.strap',[Chain([(*h(.1135*math.cos(t),-.004+.1370*math.sin(t),.012+.012*math.sin(t)),.0150,.0035) for t in a],H@np.array([0,0,1.]),30)],[.01],.0034,red)
    put('rider.gaiter',[Chain([(*h(0,.070,-.030),.050,.044),(*h(0,.052,-.072),.058,.052),(*(nek+up*.03+H@np.array([0,.012,0])),.068,.066)],hx,8,disp=_folds(.0045,14.,3.,(2,2,2)))],[.01],.0050,m_wool('gaiter',(.045,.043,.043))); root['head']=tuple(map(float,hc)); return root
# ---------------------------------------------------------------- 멀리서 보는 사람들
def m_crowd():
    """외투 색은 사람마다 다르게(대부분 검정, 군청, 먹색. 드물게 흰색과 베이지)"""
    def f():
        t=NT('crowd'); a=t('Attribute','Color',dict(attribute_name='col')); k=t('Attribute','Fac',dict(attribute_name='coat')); r=t('ObjectInfo','Random'); n=t.t.nodes.new('ShaderNodeValToRGB'); n.color_ramp.interpolation='CONSTANT'; e=n.color_ramp.elements; pal=[(.010,.011,.013),(.016,.018,.026),(.055,.052,.048),(.012,.012,.014),(.42,.39,.34),(.022,.032,.060),(.15,.105,.065),(.013,.014,.016),(.030,.038,.030),(.20,.19,.18),(.115,.018,.018),(.011,.012,.014)]
        while len(e)<len(pal): e.new(.5)
        for i,c in enumerate(pal): e[i].position=i/len(pal); e[i].color=(*c,1)
        t.t.links.new(r,n.inputs[0]); q=t('TexCoord','Object'); w=t('TexNoise','Fac',None,Vector=q,Scale=16.,Detail=4.); b=t('Bump','Normal',None,Strength=.5,Distance=.02,Height=w); c=t.mix(k,a,n.outputs[0]); return t.end(t('BsdfPrincipled',None,None,Base_Color=c,Roughness=.7,Normal=b,Specular_IOR_Level=.3,Sheen_Weight=.3))
    return _mat('crowd',f)
def m_stick():
    def f():
        t=NT('lightstick'); r=t('ObjectInfo','Random'); n=t.t.nodes.new('ShaderNodeValToRGB'); n.color_ramp.interpolation='CONSTANT'; e=n.color_ramp.elements; pal=[(1.,.62,.28),(1.,.80,.55),(1.,.30,.36),(.45,.70,1.),(1.,.70,.35),(1.,.45,.60)]
        while len(e)<len(pal): e.new(.5)
        for i,c in enumerate(pal): e[i].position=i/len(pal); e[i].color=(*c,1)
        t.t.links.new(t.math('FRACT',t.math('MULTIPLY',r,7.3)),n.inputs[0]); m=t.end(t('Emission',None,None,Color=n.outputs[0],Strength=9.)); m.cycles.emission_sampling='NONE'; return m
    return _mat('lightstick',f)
def _fan(rg,kind):
    """멀리서 볼 한 사람. kind: 0 주머니 1 두 손 모음 2 한 손 들기 3 두 손 들기 4 전화기 들기"""
    hz=rg.uniform(.42,.98); w=rg.uniform(.205,.245); lean=rg.uniform(-.03,.03); nek=np.array([lean,.02,1.45]); hd=nek+[rg.uniform(-.02,.02),.02,.175]; X1=(1,0,0); st=None
    ch=[(Chain([(0,0,hz,w*1.06,.175),(0,0,.99,w,.165),(lean*.5,-.01,1.22,w*.98,.165),(lean*.8,-.012,1.35,w*.90,.145),(*(nek-[0,0,.03]),.115,.105),(*(nek+[0,0,.05]),.080,.085)],X1,9,flat=(.03,None),disp=lambda v,th,P,q:.012*np.sin(v*62)+.012*noise(P,4.)),0)]
    for s in (-1,1):
        S=nek+[s*.175,0,-.09]
        if kind in(2,3,4) and (s>0 or kind==3): W=S+np.array([s*rg.uniform(-.02,.16),rg.uniform(.10,.26),rg.uniform(.36,.50) if kind!=4 else .16]); pole=(s*1.,.3,-.2)
        elif kind==1: W=nek+[-s*.06,.215,-.27]; pole=(s*1.,-.3,-.6)
        else: W=np.array([s*(w+.02),.08,.93]); pole=(s*.4,-1,0)
        E,W=ik(S,W,.285,.265,pole); o=_n(np.cross(E-S,W-S)+1e-6); d=_n(W-E); ch.append((Chain([(*S,.080,.082),(*E,.074,.074),(*W,.056,.056)],o,6),0)); ch.append((Chain([(*W,.040,.036),(*(W+d*.040),.039,.034),(*(W+d*.075),.038,.030)],o,3),3))
        if s>0 and kind in(2,3): st=(W+d*.06,_n(d+np.array([rg.uniform(-.3,.3),0,.9])))
        ch.append((Chain([(s*.095,0,.90,.085,.09),(s*.10,rg.uniform(-.02,.05),.48,.066,.07),(s*.105,rg.uniform(-.03,.02),.09,.058,.062)],X1,5),1)); ch.append((Chain([(s*.105,-.03,.045,.045,.045),(s*.11,.06,.042,.046,.040),(s*.12,.15,.035,.045,.032)],X1,3),1))
    hat=rg.integers(0,4); c3=lambda *q: Chain([(*(hd+[0,y,z]),a,b) for y,z,a,b in q],X1,max(3,2*len(q)-1)); ch.append((c3((-.012,.03,.077,.082),(.024,.03,.077,.082)),3)); ch.append((Chain([(*(hd+[0,.03,-.04]),.055,.055),(*(nek+[0,.01,.02]),.055,.055)],X1,3),3))
    if hat==0: ch+=[(c3((-.014,.055,.092,.075),(.016,.060,.090,.072)),2),(c3((-.02,.14,.030,.030),(-.02,.165,.032,.032)),2)]
    elif hat==1: ch.append((c3((-.030,.035,.090,.095),(-.045,-.06,.085,.080),(-.040,-.17,.095,.060)),2))
    elif hat==2: ch.append((c3((-.026,.045,.088,.088),(-.026,-.02,.080,.075)),2))
    else: ch.append((c3((-.020,.06,.112,.095),(-.040,-.05,.115,.095),(-.075,-.175,.120,.090)),0))
    lo,hi=bounds([c for c,_ in ch]); V,F=iso(union([(c,.012) for c,_ in ch]),lo,hi,.030,.04,4); V=relax(V,F,1); D=np.stack([c.field(V.astype('f4')) for c,_ in ch]); part=np.array([k for _,k in ch])[D.argmin(0)]; hc=[(.012,.009,.008),(.05,.045,.04),(.16,.03,.03),(.09,.05,.03),(.25,.24,.22)][rg.integers(5)]
    pal=np.array([(0,0,0),(.016,.018,.026),hc,(.42,.24,.16)]); return V,F,pal[part],(part==0).astype('f4'),st
def crowd(points,seed=1,light=True):
    """points (N,2): 서 있는 자리. 원형 16가지를 점마다 하나씩 얹는다(모두 +y 를 본다, 조금씩 다르게). light: 셋에 하나는 응원봉"""
    P=np.asarray(points,float)[:,:2]; n=len(P); rg=np.random.default_rng(seed); col=bpy.data.collections.new('crowd.kinds'); K=16; nl=6 if light else 0; ms=[m_crowd(),m_stick(),m_plain('stick',(.6,.6,.62),.4)]
    def kinds():
        o=[]
        for i in range(K): V,F,c,k,st=_fan(rg,[2,2,3,2,3,2][i] if i<nl else [0,1,0,4,0,1,0,0,4,1][(i-nl)%10]); o+=[V,F,c,k,np.array(st) if st is not None else np.zeros((0,3))]
        return o
    with _Store('crowd','lit' if light else 'dim',(seed,bool(light))): KD=_memo(kinds)
    rg=np.random.default_rng(seed+977)
    for i in range(K):
        V,F,c,k,st=KD[5*i:5*i+5]; mi=np.zeros(len(F)); st=st if len(st) else None
        if i<nl and st is not None:                    # 응원봉: 자루와 둥근 빛
            g,d=st; v1,f1=tube(np.array([g-d*.05,g+d*.02,g+d*.09]),.012,6); u=np.linspace(0,np.pi,9); X=_n(np.cross(d,[0,1.,.1])); Y=np.cross(d,X); t=np.linspace(0,2*np.pi,12,endpoint=False); v2=np.array([g+d*.145+.052*(np.sin(a)*(math.cos(b)*X+math.sin(b)*Y)-np.cos(a)*d) for a in u for b in t]); f2=grid_faces(12,9); q=np.concatenate([f1+len(V),f2+len(V)+len(v1)]); mq=np.r_[np.full(len(f1),2),np.ones(len(f2))]; z=len(v1)+len(v2); F=np.concatenate([F,q[:,[0,1,2]],q[:,[0,2,3]]]); V=np.concatenate([V,v1,v2]); mi=np.r_[mi,mq,mq]; c=np.concatenate([c,np.zeros((z,3))]); k=np.r_[k,np.zeros(z)]
        o=mesh('crowd.%02d'%i,V,F,ms,None,dict(col=c,coat=k),midx=mi); bpy.context.scene.collection.objects.unlink(o); col.objects.link(o)
    idx=np.where(rg.uniform(size=n)<(.34 if light else 0),rg.integers(0,max(nl,1),n),rg.integers(nl,K,n)); me_=bpy.data.meshes.new('crowd'); me_.vertices.add(n); me_.vertices.foreach_set('co',np.c_[P,np.zeros(n)].astype('f4').ravel())
    me_.attributes.new('idx','INT','POINT').data.foreach_set('value',idx.astype(np.int32)); me_.attributes.new('rot','FLOAT_VECTOR','POINT').data.foreach_set('vector',np.c_[rg.normal(0,.03,n),rg.normal(0,.03,n),rg.normal(0,.28,n)].astype('f4').ravel()); me_.attributes.new('scl','FLOAT','POINT').data.foreach_set('value',rg.normal(.985,.055,n).clip(.84,1.12).astype('f4')); root=_obj('crowd',me_)
    g=bpy.data.node_groups.new('crowd','GeometryNodeTree'); g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N=g.nodes.new; L=g.links.new; gi,go=N('NodeGroupInput'),N('NodeGroupOutput'); ip=N('GeometryNodeInstanceOnPoints'); ci=N('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value=col; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True
    def at(nm,ty): q=N('GeometryNodeInputNamedAttribute'); q.data_type=ty; q.inputs[0].default_value=nm; return [o for o in q.outputs if o.enabled][0]
    L(gi.outputs[0],ip.inputs['Points']); L(ci.outputs[0],ip.inputs['Instance']); ip.inputs['Pick Instance'].default_value=True; L(at('idx','INT'),ip.inputs['Instance Index']); L(at('rot','FLOAT_VECTOR'),ip.inputs['Rotation']); L(at('scl','FLOAT'),ip.inputs['Scale']); L(ip.outputs[0],go.inputs[0]); m=root.modifiers.new('crowd','NODES'); m.node_group=g; return root
# ---------------------------------------------------------------- 산타(이스터에그)
def _fuzz_pts(V,F,N,L,seed=0,flow=(0,0,0),flat=.6):
    """털 가닥의 점(N,5,3). 같은 seed 면 그물이 움직여도 같은 자리에서 난다"""
    rg=np.random.default_rng(seed); q=np.concatenate([F[:,:3],F[:,[0,2,3]]]) if F.shape[1]==4 else F; t=V[q]; n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; i=rg.integers(0,len(q),N); b=rg.dirichlet((1,1,1),N); p=(t[i]*b[:,:,None]).sum(1); d=n[i]+rg.normal(0,flat,(N,3)); d/=np.linalg.norm(d,axis=1)[:,None]; l=(L*rg.uniform(.45,1.,N))[:,None]; cu=rg.normal(0,.42,(N,3))+np.asarray(flow,float); s=np.linspace(0,1,5)
    return p[:,None]+l[:,None]*(d[:,None]*s[None,:,None]+cu[:,None]*(s**2)[None,:,None])
_SW=np.array([[0,1.,0],[-1.,0,0],[0,0,1.]])            # 얼굴 +y 로 만든 것을 +x 로 돌린다
SAN=dict(fly=dict(pel=(0,-.185,.215),che=(0,.005,.520),nek=(0,.118,.712),yaw=15.,pitch=-4.),
 ride=dict(pel=(0,-.190,.925),che=(0,-.108,1.215),nek=(.004,-.012,1.405),yaw=40.,pitch=4.,up=.026))
def _santa_frame(pose):
    q=SAN[pose]; pel,che,nek=[np.array(q[k],float) for k in('pel','che','nek')]; H=_rot('z',q['yaw'])@_rot('x',-q['pitch']-0.); hc=nek+np.array([0,.055,.050+q.get('up',0.)])+H@np.array([0,.018,.122]); return pel,che,nek,H,hc
def _wave(s,t,ph,A=1.,k=1.15,f=2.7):
    """뿌리에서 끝으로 달려가는 물결"""
    return A*(np.sin(2*np.pi*(k*s-f*t)+ph)+.42*np.sin(2*np.pi*(2.1*k*s-1.63*f*t)+1.7*ph+1.))
def _skirt(t,pel,che):
    """긴 코트의 자락: 앞은 다리에 붙고 뒤는 깃발처럼 흐른다. 바람은 뒤(-y)로 분다"""
    nu,nv=168,44; ph=np.linspace(0,2*np.pi,nu,endpoint=False)[None,:,None]; v=np.linspace(0,1,nv)[:,None,None]; sm=lambda x: np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); T=_n(che-pel); X=np.array([math.cos(R(56)),math.sin(R(56)),0.]); Y=_n(np.cross(T,X)); X=np.cross(Y,T); by=np.array([0,1.,0]); up=np.array([0,0,1.])
    n=np.cos(ph)*X+np.sin(ph)*Y; w=n[...,1:2]; lee=(1-w)/2; c0=pel*.60+che*.40-T*.012; P0=c0+.146*np.cos(ph)*X+.126*np.sin(ph)*Y; L=.770
    be=R(26.)*(1-sm((v-.50)/.28)*.97)*(1-sm(lee*1.6))+R(23.+44.*v**.80)*sm(lee*1.6); h=n*(1-.75*lee*np.sqrt(v))-by*1.15*lee**.8*v**.7; h=h-up*h[...,2:3]; h/=np.linalg.norm(h,axis=-1,keepdims=True); d=-up*np.cos(be)+h*np.sin(be); P=P0+L*np.cumsum(np.concatenate([np.zeros((1,nu,3)),(d[1:]+d[:-1])/2]),0)/(nv-1)
    N_=np.cross(np.roll(P,-1,1)-np.roll(P,1,1),np.gradient(P,axis=0)); N_/=np.linalg.norm(N_,axis=-1,keepdims=True)+1e-9; N_*=np.sign((N_*n).sum(-1,keepdims=True)+1e-9); pl=ph-R(236); tw=2*np.pi*t
    fc=.62*np.cos(9*ph+1.2*np.sin(2*ph)+2.2*v-.55*tw)+.38*np.cos(15*ph+2.1-1.9*v+.8*np.sin(tw*1.1)); fold=(.007*sm(v/.08)+.034*v**.95*(.55+.45*lee))*(1.7*np.abs(fc)**.75*np.sign(fc)-.12); wave=.074*v**1.35*(.16+.84*lee**1.3)*np.sin(2*np.pi*1.10*v-2.5*tw+1.5*np.sin(pl))+.020*v*np.sin(2*np.pi*2.4*v-3.7*tw+3.*ph)*(.3+.7*lee)
    return P+N_*(fold+wave)
def _santa_dyn(t,pose='fly'):
    """시간에 따라 흔들리는 것들: 머리카락, 케이프(앉은 산타)나 코트 자락(선 산타), 모자"""
    pel,che,nek,H,hc=_santa_frame(pose); D={}
    # 긴 머리: 다발 52개가 검은 불꽃처럼 뒤로 흐른다
    ride=pose=='ride'; rg=np.random.default_rng(11); N=9000 if ride else 6500; M_=38 if ride else 30; K=34; s=np.linspace(0,1,K); a=np.r_[rg.uniform(R(-172),R(-8),N-1500),rg.uniform(R(-30),R(52),750),rg.uniform(R(128),R(210),750)]; el=np.r_[rg.uniform(-.70,.22,N-1500),rg.uniform(-.55,.16,1500)]
    if ride: zt=(.050+.010*np.sin(a)-.040-.016)/.108; el=np.where(el>zt-.02,zt-.02-.30*rg.uniform(size=N)**1.5,el)
    r0=np.stack([.0810*np.cos(a)*np.cos(el),.0980*np.sin(a)*np.cos(el),.108*np.sin(el)+.016],1)*rg.uniform(.97,1.05,N)[:,None]; root=r0@H.T+hc
    ca=np.stack([rg.uniform(-1,1,M_),np.linspace(-1.,.72,M_)[rg.permutation(M_)],rg.uniform(-1,1,M_)],1); key=np.stack([r0[:,0]/.08,r0[:,2]/.08,r0[:,1]/.10],1)+rg.normal(0,.13,(N,3)); idx=((key[:,None]-ca[None])**2).sum(-1).argmin(1); cl=rg.uniform(size=(M_,8)); q=cl[idx]
    mid=np.exp(-((r0[:,2]-.010)/.062)**2); L=(.66+.34*q[:,0]+.30*mid)*(1.03-.24*rg.uniform(size=N)**2.4) if ride else (.90+.44*q[:,0])*rg.uniform(.80,1.05,N); hgt=r0[:,2]/.10; th=R(-3.+12.*(q[:,1]-.5))+.15*hgt; sp=.16*r0[:,0]/.08+.16*(q[:,2]-.5); d=np.stack([sp,-np.cos(th),np.sin(th)],1); d/=np.linalg.norm(d,axis=1)[:,None]
    out=r0*[1.,.50,.75]; out/=np.linalg.norm(out,axis=1)[:,None]; out=out@H.T; grow=(1-np.exp(-s*7.))/7.; P=root[:,None]+(L[:,None]*(s-grow*.55)[None])[...,None]*d[:,None]+(L[:,None]*grow[None]*.40)[...,None]*out[:,None]
    ctr=np.zeros((M_,3)); np.add.at(ctr,idx,root); ctr/=np.maximum(np.bincount(idx,minlength=M_),1)[:,None]; pull=(.86*np.clip(s*1.10,0,1)**1.05)[None,:,None]; P+=(ctr[idx]-root)[:,None]*pull
    if ride: P+=((root.mean(0)-ctr)[idx]*[.7,.5,1.])[:,None]*(.62*np.clip(s*1.05,0,1)**1.3)[None,:,None]      # 모두 한 줄기로 모이며 가늘어진다
    sL=s[None]*L[:,None]/.80; am=(.006+(.098 if ride else .082)*s**1.25)[None]; w1=_wave(sL,t,q[:,3:4]*(.55 if ride else 1.7)+(.55 if ride else .30)*hgt[:,None],1.,1.00,2.5); w2=_wave(sL,t,q[:,4:5]*6.28,1.,.85,2.0); P[...,2]+=am*w1*(.80+.45*q[:,5:6])-.055*s[None]**2+(.016 if ride else .050)*np.sin(np.pi*s)[None]*(hgt[:,None]*.6+.3); P[...,0]+=.50*am*w2*(.6+.8*q[:,6:7])+.16*(q[:,6:7]-.5)*s[None]**1.8; P[...,2]+=((.26*np.sign(q[:,7:8]-.5)*np.abs(2*q[:,7:8]-1)**2.6*.5+.02*hgt[:,None]) if ride else .20*(q[:,7:8]-.52))*s[None]**1.8
    fz=rg.normal(0,1,(N,2)); spr=((.0045+.0070*s*(1-.97*s)) if ride else (.0040+.0100*s*(1-.80*s)))[None]; P[...,2]+=spr*fz[:,:1]*(1+.5*np.sin(8*s+6*q[:,1:2])); P[...,0]+=spr*fz[:,1:]
    fl=rg.uniform(size=N)<(.007 if ride else .035); P[fl]+=((s**1.6)[None,:,None]*rg.normal(0,.040,(fl.sum(),1,3))); D['hair']=P; D['sheen']=np.clip(np.where(q[:,2]<.34,.95,.10)*rg.uniform(.6,1.1,N),0,1)      # 결을 따라 흐르는 윤의 줄
    if pose=='ride':
        C=_skirt(t,pel,che); D['skirt']=C.reshape(-1,3); hem=np.concatenate([C[-1],C[-1,:1]]); V,F=tube(hem,.0270,12); D['skirtfur.core']=V; D['skirtfur']=_fuzz_pts(V,F,20000,.034,21,(0,-.45,0)); D['F.skirtfur']=F
    # 케이프: 어깨를 감싸고 뒤로 날린다
    nu,nv=72,44; u=np.linspace(-1,1,nu)[None]; v=np.linspace(0,1,nv)[:,None]; ph=u*R(118); sm=lambda x: np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); rs=.088+.150*sm(v*2.6)+.055*v; ax=1.+.10*sm(v*2.6)
    x=rs*np.sin(ph)*ax; y=-rs*np.cos(ph)*(1-.45*sm(v*2.)); z=-.035*sm(v*3.)-.105*sm(v*2.4)*np.abs(np.sin(ph))**1.6; flow=np.maximum(v-.16,0)*.60; y=y-flow*(1-.10*np.abs(u)); z=z+.02+flow*(-.16-.30*np.abs(u)**1.5); wa=_wave(v*1.0,t,1.35*u+.4,1.,1.05,2.5)*(.052*np.maximum(v-.12,0)**1.1); wb=_wave(v*1.3,t,4.2*u+2.,1.,1.4,3.1)*(.026*np.maximum(v-.12,0)**1.1); pl=.013*np.sin(9.5*u*(1-.12*v)+.7)*sm(v*2.5)
    z=z+wa+wb+pl*np.cos(ph); x=x+pl*np.sin(ph)+wb*.8*u; back=np.array([0,-.060,-.004]); C=np.stack([x,y,z],-1)+nek+back+[0,0,.018]; D['cape']=C.reshape(-1,3)
    hem=np.concatenate([C[8:,0],C[-1,1:-1],C[8:,-1][::-1]]); hem=CubicSpline(np.linspace(0,1,len(hem)),ndi.gaussian_filter1d(hem,1.0,axis=0,mode='nearest'))(np.linspace(0,1,120)); V,F=tube(hem,.0165,10); D['capefur.core']=V; D['capefur']=_fuzz_pts(V,F,9000,.026,21,(0,-.55,0)); D['F.capefur']=F
    # 모자: 뒤로 접혀 날리는 끝과 방울. 선 산타의 모자는 크고 길다(실루엣의 첫 글자)
    hr=dict(up=(0,-.30,1.),cr=.120,fl=(0,-1.,.30),ln=.400,wv=.040,dr=.045,rad=[.1000,.1010,.0820,.0520,.0310,.0150],pom=.030) if not ride else dict(up=(0,-.34,1.),cr=.165,fl=(0,-1.,.46),ln=.640,wv=.052,dr=.035,rad=[.1090,.1130,.0990,.0680,.0400,.0170],pom=.046)
    s2=np.linspace(0,1,40); up=H@np.array(hr['up']); up/=np.linalg.norm(up); b0=hc+H@np.array([0,-.012,.052]); wv=_wave(s2*.9,t,.6,1.,1.,2.6)*(hr['wv']*s2**1.5); path=b0+up*(hr['cr']*np.sin(np.minimum(s2*2.3,np.pi/2)))[:,None]+np.array(hr['fl'])*(hr['ln']*np.maximum(s2-.12,0)**1.35)[:,None]; path[:,2]+=wv-hr['dr']*s2**3; path[:,0]+=.6*_wave(s2*.9,t,2.6,1.,.8,2.2)*(hr['wv']*s2**1.5)
    rad=PchipInterpolator([0,.10,.28,.50,.75,1.],hr['rad'])(s2); T=np.gradient(path,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; X=np.tile(H@np.array([1.,0,0]),(40,1)); X=X-(X*T).sum(1)[:,None]*T; X/=np.linalg.norm(X,axis=1)[:,None]; Y=np.cross(T,X); q2=np.linspace(0,2*np.pi,64,endpoint=False); md=1+.045*np.sin(3*q2+9*s2[:,None])*np.sin(np.pi*np.clip(s2*1.3,0,1))[:,None]+.030*np.sin(16*s2)[:,None]*np.cos(q2+.6)[None]*(s2>.2)[:,None]; V,F=_loft(path,rad,rad*1.10,X,Y,64,md); D['hat']=V; D['F.hat']=F
    pc=path[-1]+T[-1]*hr['pom']; e=np.linspace(0,np.pi,12); q3=np.linspace(0,2*np.pi,18,endpoint=False); V=pc+hr['pom']*np.stack([np.sin(e)[:,None]*np.cos(q3),np.sin(e)[:,None]*np.sin(q3),np.repeat(np.cos(e)[:,None],18,1)],-1).reshape(-1,3); F=grid_faces(18,12)[:,::-1]; D['pom.core']=V; D['pom']=_fuzz_pts(V,F,9000 if ride else 5200,.034 if ride else .030,23,(0,-.35,0),.35); D['F.pom']=F; return D
_SANTA=[]
def hair(t,o=None):
    """산타의 머리카락, 옷자락, 모자를 t(초)의 모양으로 바꾼다. o 를 안 주면 마지막에 만든 산타"""
    parts=_SANTA[-1] if o is None else [p for p in _SANTA if p['root']==o][0]; D=_santa_dyn(t,parts['pose'])
    for k,ob in parts['dyn'].items():
        P=(D[k]@_SW.T).astype('f4').ravel()
        if ob.type=='CURVES': ob.data.points.foreach_set('position',P)
        else: ob.data.vertices.foreach_set('co',P); ob.data.update()
        ob.data.update_tag()
def m_hair_black(streak=False):
    """검은 머리: 역광에서도 하얗게 타지 않고 결을 따라 가는 빛만 흐른다. streak: 가닥마다의 'sheen' 만큼 윤이 난다"""
    def f():
        t=NT('black hair strands'+('.s' if streak else '')); h=t('BsdfHairPrincipled'); h.parametrization='COLOR'; h.inputs['Color'].default_value=(.0030,.0028,.0036,1); h.inputs['Roughness'].default_value=.30; h.inputs['Radial Roughness'].default_value=.55; h.inputs['IOR'].default_value=1.50 if streak else 1.36; h.inputs['Random Roughness'].default_value=.2
        d=t('BsdfDiffuse',None,None,Color=(.0040,.0036,.0042,1)); fac=.45
        if streak: a=t('Attribute',None); a.attribute_name='sheen'; tip=t.math('SUBTRACT',1.,t.math('MULTIPLY',t.math('POWER',t('HairInfo','Intercept'),1.3),.97)); fac=t.math('SUBTRACT',1.,t.math('MULTIPLY',t.math('ADD',.13,t.math('MULTIPLY',a.outputs['Fac'],.80)),tip))      # 끝으로 갈수록 윤이 죽어 검게 스민다
        return t.end(t('MixShader',None,None,Fac=fac,i1=h.outputs[0],i2=d.outputs[0]))
    return _mat('blackhair'+str(streak),f)
def m_velvet(name,col):
    def f():
        t=NT(name); q=t('TexCoord','Object'); n=t('TexNoise','Fac',None,Vector=q,Scale=34.,Detail=5.,Roughness=.6); w=t('TexNoise','Fac',None,Vector=q,Scale=900.); b=t('Bump','Normal',None,Strength=.35,Distance=.006,Height=n); b=t('Bump','Normal',None,Strength=.15,Distance=.001,Height=w,Normal=b)
        return t.end(t('BsdfPrincipled',None,None,Base_Color=t.mix(n,(*[x*.62 for x in col],1),(*[min(1,x*1.25) for x in col],1)),Roughness=.72,Normal=b,Specular_IOR_Level=.25,Sheen_Weight=.8,Sheen_Roughness=.32,Sheen_Tint=(1.,.34,.28,1)))
    return _mat((name,col),f)
def _sled(put):
    """나무 썰매: 앞이 초승달처럼 말려 올라간 날, 놋쇠 밑날, 살대 자리, 굽은 등받이"""
    yz=np.array([(-.80,-.150),(-.67,-.212),(-.42,-.240),(-.1,-.244),(.30,-.240),(.60,-.200),(.84,-.090),(.985,.085),(1.020,.285),(.945,.455),(.800,.520),(.690,.455),(.685,.355),(.755,.315)]); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(yz,axis=0),axis=1))]; u=np.linspace(0,l[-1],150); c=CubicSpline(l,yz)(u); T=np.gradient(c,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; N=np.stack([T[:,1],-T[:,0]],1); tp=np.interp(u/l[-1],[0,.04,.80,1.],[.55,1.,1.,.45]); wood=[]; brass=[]
    sq=np.array([(-1,-.8),(-1,.8),(-.8,1),(.8,1),(1,.8),(1,-.8),(.8,-1),(-.8,-1)],float)
    def bar(cx,c,N,w,h,tp=1.):
        V=[]; tp=np.broadcast_to(tp,(len(c),))
        for (y,z),n,k in zip(c,N,tp): V+=[(cx+w*a*k,y+n[0]*h*b*k,z+n[1]*h*b*k) for a,b in sq]
        return np.array(V),grid_faces(8,len(c))
    for s in (-1,1): wood.append(bar(s*.245,c,N,.0165,.026,tp)); m=slice(0,118); brass.append(bar(s*.245,c[m]+N[m]*.030*tp[m,None],N[m],.0130,.0055,tp[m])); 
    seat=np.array([(-.62,.340),(-.595,.215),(-.54,.115),(-.45,.068),(-.30,.056),(0,.056),(.36,.060),(.47,.085)]); l2=np.r_[0,np.cumsum(np.linalg.norm(np.diff(seat,axis=0),axis=1))]; q=CubicSpline(l2,seat)(np.linspace(0,l2[-1],60)); T2=np.gradient(q,axis=0); T2/=np.linalg.norm(T2,axis=1)[:,None]; N2=np.stack([T2[:,1],-T2[:,0]],1)
    for i in range(6): wood.append(bar((i-2.5)*.088,q,N2,.0365,.0085))
    for y,z in ((-.600,.235),(-.40,.034),(-.02,.034),(.36,.036),(.915,-.008)): wood.append(tube(np.array([[-.262,y,z],[-.13,y,z-.004],[.13,y,z-.004],[.262,y,z]]),.0165,10))
    for s in (-1,1):
        for y0,y1 in ((-.40,-.46),(-.02,-.02),(.36,.42)): p=np.linspace(0,1,14)[:,None]; wood.append(tube(np.array([s*.236,y0,.034])*(1-p)+np.array([s*.245,y1,-.222])*p+np.stack([s*.030*np.sin(np.pi*p[:,0]),0*p[:,0],0*p[:,0]],1),np.interp(p[:,0],[0,.12,.5,.88,1],[.017,.013,.0165,.013,.018]),10))
        r=np.array([(s*.262,-.612,.315),(s*.270,-.50,.245),(s*.272,-.28,.203),(s*.270,.0,.190),(s*.262,.40,.235),(s*.252,.66,.350),(s*.246,.79,.500)]); wood.append(tube(CubicSpline(np.linspace(0,1,7),r)(np.linspace(0,1,60)),.0115,10))
        for y in (-.40,-.15,.10,.36): wood.append(tube(np.array([[s*.258,y,.040],[s*.268,y,.120],[s*.270,y,float(np.interp(y,r[:,1],r[:,2]))]]),.0085,8))
    wood.append(tube(np.array([[-.262,-.622,.332],[-.13,-.648,.352],[0,-.656,.358],[.13,-.648,.352],[.262,-.622,.332]]),.0185,12)); wood.append(tube(np.array([[-.25,.79,.508],[0,.80,.512],[.25,.79,.508]]),.0125,10))
    def grain():
        t=NT('sled wood'); q=t('TexCoord','Object'); g=t('TexNoise','Fac',None,Vector=t('VectorMath',0,dict(operation='MULTIPLY'),i0=q,i1=(1.1,26.,26.)),Scale=3.2,Detail=7.,Roughness=.65,Distortion=.6); w=t('TexNoise','Fac',None,Vector=q,Scale=7.,Detail=4.); c=t.ramp(g,[(.25,(.050,.020,.009)),(.52,(.165,.070,.028)),(.78,(.300,.140,.055))]); c=t.mix(t.math('MULTIPLY',w,.5),c,(.075,.032,.014,1)); b=t('Bump','Normal',None,Strength=.35,Distance=.0016,Height=g); return t.end(t('BsdfPrincipled',None,None,Base_Color=c,Roughness=t.math('ADD',.30,t.math('MULTIPLY',g,.22)),Normal=b,Coat_Weight=.45,Coat_Roughness=.16))
    v,f,_=join(wood); put('sled.wood',v,f,_mat('sledwood',grain)); v,f,_=join(brass); put('sled.brass',v,f,m_plain('brass',(.78,.50,.18),.24,.5,(80.,.18,.001),metal=1.))
def santa(pose='fly',t=0.):
    """썰매를 모는 산타. 'fly' 앉아서 두 손에 고삐, 'ride' 썰매 끝에 옆으로 서서 한 손은 고삐, 한 손은 앞쪽 하늘. 앞 = +x, 원점 = 썰매 가운데(높이는 자리판 바로 아래). hair(t) 로 머리와 옷자락이 펄럭인다"""
    with _Store('santa',pose,(pose,repr(SAN[pose]))): return (_ride if pose=='ride' else _santa)(t)
def _santa_kit(root):
    """산타의 옷감과 만드는 도구"""
    put=lambda n,V,F,m,**k: mesh(n,np.asarray(V)@_SW.T,F,m,root,**k); M=dict(red=m_velvet('santa red',(.330,.0115,.0135)),fur=m_plain('fur base',(.74,.72,.68),.9,.2,(140.,.5,.004),sheen=.6),furf=m_fiber('fur',(.86,.84,.80)),blk=m_plain('leather',(.012,.011,.011),.30,.5,(120.,.25,.002),coat=.35))
    def solid(name,chs,ks,h,mat,it=2,cut=None):
        f=union([(c,k) for c,k in zip(chs,ks)]); g=f if cut is None else (lambda P: cut(P,f(P))); lo,hi=bounds(chs); V,F=surf(g,lo,hi,h,it,.02); return put(name,V,F,mat),V,F
    def furry(name,path,r,N,L,seed,flow=(0,-.4,0)): V,F=tube(path,r,12); put(name+'.core',V,F,M['fur']); strands(name,_fuzz_pts(V,F,N,L,seed,flow)@_SW.T,.00042,.00016,M['furf'],root)
    return put,solid,furry,M
def _ride(t):
    """썰매 뒤끝에 파도 타듯 옆으로 섰다. 몸은 카메라 반대쪽을 보아 얼굴이 보이지 않는다"""
    root=_empty('santa'); pel,che,nek,H,hc=_santa_frame('ride'); put,solid,furry,M=_santa_kit(root); red,fur,furf,blk=M['red'],M['fur'],M['furf'],M['blk']; _sled(put); rt=lambda a: np.array([math.cos(R(a)),math.sin(R(a)),0.]); Xp,Xs=rt(56),rt(44); up=_n(nek-che); fo_=_folds(.0085,8.,3.,(2,1,4)); fo=lambda v,th,P,q: fo_(v,th,P,q)+.0050*np.exp(-((v-.13)/.07)**2)*np.cos(16*th+3*np.sin(2*th))
    body=Chain([(*(pel+[0,0,-.01]),.158,.128),(*(pel*.62+che*.38),.137,.117),(*(pel*.2+che*.8),.151,.123),(*(che*.75+nek*.25),.161,.121),(*(che*.32+nek*.68),.148,.106),(*(nek-up*.020),.092,.086),(*(nek+up*.050),.062,.066)],np.stack([Xp,Xp*.6+Xs*.4,Xs,Xs,Xs,Xs,Xs]),16,disp=fo); arms=[]; cuffs=[]; gl=[]; reins=[]; bells=[]
    def arm(S,E,W,s):
        d=_n(W-E); i_=_n(nek+[0,0,-.085]-S); arms.append(Chain([(*(S+i_*.045),.060,.064),(*S,.063,.067),(*(S*.5+E*.5),.057,.059),(*E,.055,.055),(*(E*.4+W*.6),.057,.057),(*(W-d*.01),.063,.063)],_n(np.cross(E-S,W-S)),14,disp=lambda v,th,P,q,E=E,s=s:_folds(.0058,9.,3.,(s,1,1))(v,th,P,q)+.009*np.exp(-(np.linalg.norm(P-E,axis=1)/.07)**2)*noise(q,(3.,3.,17.),(1,7,2)),cap=(None,.012)))
        x_=_n(np.cross(d,[0,0,1.])); y_=np.cross(d,x_); a=np.linspace(0,2*np.pi,26); cuffs.append((W-d*.012)+.051*(np.cos(a)[:,None]*x_+np.sin(a)[:,None]*y_)); return d
    # 가까운 팔: 앞쪽 위 하늘을 가리키며 쭉 뻗는다(머리와 겹치지 않는다)
    S=nek+Xs*.150+[0,0,-.080]; pt=_n(np.array([.06,.90,.40])); E,W=ik(S,S+pt*.512,.272,.245,(.1,.1,-1.)); arm(S,E,W,1); gl.append(_point(W,pt,(0,-.40,.90)))
    # 먼 팔: 앞으로 곧게 뻗어 고삐를 당긴다
    S=nek-Xs*.150+[0,0,-.090]; g=np.array([-.045,.340,1.105]); E,W=ik(S,g+np.array([-.004,-.062,.030]),.272,.245,(-.4,-.1,-1.)); d=arm(S,E,W,-1); tg=np.array([0,.800,.505]); gl.append(_fist(W,d,g,_n(np.array([.95,-.10,.25])),.010)); w=np.linspace(0,1,40)[:,None]
    for s in(-1,1):
        p=(g+[s*.035,0,0])*(1-w)+(tg+[s*.235,0,0])*w+np.array([0,0,-.022])*np.sin(np.pi*w); reins.append(tube(p,.0058,8)); bells+=[p[k]+np.array([0,0,-.021]) for k in range(9,38,5)]
    w=np.linspace(0,1,30)[:,None]; reins.append(tube(g+np.concatenate([.03*np.sin(3*w)-.02,-.34*w+.02*np.sin(6*w),-.05*w-.10*w**2+.035*np.sin(8*w)],1),.0052,8))
    solid('santa.coat',[body]+arms,[.02,.022,.022],.0062,red,2)
    for i,c in enumerate(cuffs): furry('santa.cuff%d'%i,c,.0220,4800,.028,31+i)
    a=np.linspace(0,2*np.pi,90); furry('santa.collar',nek+np.array([0,.010,.010])+np.stack([.082*np.cos(a),.088*np.sin(a),.026*np.sin(a)],1),.031,12000,.030,36,(0,-.5,0)); solid('santa.gloves',[c for g_ in gl for c,_ in g_],[k for g_ in gl for _,k in g_],.0036,m_plain('white glove',(.70,.67,.62),.62,.35,(70.,.4,.003),sheen=.4)); v,f,_=join(reins); put('santa.reins',v,f,m_plain('rein',(.085,.040,.020),.45,.4,(160.,.3,.001)))
    e=np.linspace(0,np.pi,10); q=np.linspace(0,2*np.pi,14,endpoint=False); bv=np.stack([np.sin(e)[:,None]*np.cos(q),np.sin(e)[:,None]*np.sin(q),np.repeat(np.cos(e)[:,None],14,1)],-1).reshape(-1,3); bv[np.abs(bv[:,2])<.12]*=1.08; v,f,_=join([(b+bv*.0165,grid_faces(14,10)[:,::-1]) for b in bells]); put('santa.bells',v,f,m_plain('brass',(.78,.50,.18),.24,.5,(80.,.18,.001),metal=1.))
    # 허리띠
    T=_n(che-pel); pb=pel*.60+che*.40; y_=_n(np.cross(T,Xp)); x_=np.cross(y_,T); a=np.linspace(0,2*np.pi,72,endpoint=False); ring=[(.150,.130,-.027),(.156,.136,-.024),(.157,.137,0),(.156,.136,.024),(.147,.127,.027)]; put('santa.belt',np.concatenate([pb+T*z+(p_*np.cos(a))[:,None]*x_+(q_*np.sin(a))[:,None]*y_ for p_,q_,z in ring]),grid_faces(72,5),blk)
    # 다리와 부츠: 앞발은 비스듬히, 뒷발은 등받이에
    bt=[]; ks=[]; lg=[]
    for s,A,th in((1,np.array([.045,.080,.158]),50.),(-1,np.array([-.015,-.385,.158]),78.)):
        hip=pel+Xp*s*.09+[0,0,-.035]; K,_=ik(hip,A,TH,SH,(-math.sin(R(th)),math.cos(R(th))+.25,0)); Z=_rot('z',th); q=lambda x,y,z: tuple(A+Z@np.array([x,y,z-.092])); up_=_n(K-A); lat=Z@[1.,0,0]
        lg.append(Chain([(*hip,.090,.092),(*(hip*.4+K*.6),.080,.082),(*K,.064,.066),(*(K*.55+A*.45),.056,.058)],lat,10,disp=lambda v,th_,P,l:.004*noise(l,(3.,3.,9.),(3,1,2)))); bt+=[Chain([(*(K*.46+A*.54),.058,.061),(*(K*.30+A*.70),.053,.057),(*(K*.12+A*.88),.047,.052),(*A,.045,.050),(*q(0,-.004,.055),.044,.050)],lat,14,disp=lambda v,th_,P,l:.0050*noise(l,(3.,3.,13.),(5,1,1))),Chain([(*q(0,-.040,.048),.035,.040),(*q(0,.03,.050),.041,.042),(*q(0,.105,.036),.044,.031),(*q(0,.178,.028),.032,.022)],lat,12),Chain([(*q(0,-.050,.040),.031,.026),(*q(0,-.054,.004),.027,.024)],lat,4,flat=(None,.004))]; ks+=[.02,.03,.012]
        c=K*.46+A*.54; y_=_n(np.cross(up_,lat)); x_=np.cross(y_,up_); a=np.linspace(0,2*np.pi,40); furry('santa.boot%d'%(s>0),c+.058*(np.cos(a)[:,None]*x_+np.sin(a)[:,None]*y_),.0230,5200,.028,41+s)
    solid('santa.boots',bt,ks,.0050,blk); solid('santa.legs',lg,[.01,.01],.0085,m_plain('trouser',(.013,.012,.015),.75,.3,(240.,.4,.002),sheen=.3))
    _santa_head(solid,furry,nek,H,hc,(.1030,.1190,.0330,15000,.031,.050,.010)); D=_santa_dyn(t,'ride'); dyn=dict(hair=strands('santa.hair',D['hair']@_SW.T,.00100,.00045,m_hair_black(True),root,dict(sheen=D['sheen']))); dyn['skirt']=put('santa.skirt',D['skirt'],grid_faces(168,44),red); _santa_tail(root,put,D,dyn,('skirtfur','pom'),M); _SANTA.append(dict(root=root,dyn=dyn,pose='ride')); return root
def _santa_head(solid,furry,nek,H,hc,band=(.0890,.1050,.0230,9500,.027,.044,.020)):
    """민낯을 만들지 않는다(매끈한 살 바탕, 머리카락과 털에 가린다)"""
    X1=np.array([1.,0,0]); h=lambda *a: tuple(hc+H@np.array(a,float)); hx=H@X1; solid('santa.head',[Chain([(*h(0,-.024,.028),.070,.074),(*h(0,.014,.026),.070,.074)],hx,3),Chain([(*h(0,.026,-.03),.054,.054),(*h(0,.040,-.070),.036,.034)],hx,4),Chain([(*h(0,-.024,-.03),.048,.052),(*(nek+[0,.01,.02]),.048,.050)],hx,5)],[.02,.035,.03],.0052,m_skin(),3)
    a=np.linspace(0,2*np.pi,60); furry('santa.hatband',hc+np.stack([band[0]*np.cos(a),band[1]*np.sin(a)-.004,band[5]+band[6]*np.sin(a)],1)@H.T,band[2],band[3],band[4],37)
def _santa_tail(root,put,D,dyn,furs,M):
    dyn['hat']=put('santa.hat',D['hat'],D['F.hat'],M['red'])
    for k in furs: dyn[k+'.core']=put('santa.'+k+'.core',D[k+'.core'],D['F.'+k],M['fur']); dyn[k]=strands('santa.'+k,D[k]@_SW.T,.00042,.00016,M['furf'],root)
def _santa(t):
    root=_empty('santa'); pel,che,nek,H,hc=_santa_frame('fly'); put,solid,furry,kit=_santa_kit(root); red,fur,furf,blk=kit['red'],kit['fur'],kit['furf'],kit['blk']; _sled(put); X1=np.array([1.,0,0])
    # 옷: 몸판, 무릎까지 덮는 치마
    up=_n(nek-che); fo=_folds(.0055,8.,3.,(2,1,4)); body=Chain([(*(pel+[0,.0,.02]),.168,.140),(*(pel*.62+che*.38),.136,.116),(*(pel*.2+che*.8),.150,.122),(*(che*.75+nek*.25),.160,.120),(*(che*.32+nek*.68),.148,.106),(*(nek-up*.020),.092,.086),(*(nek+up*.050),.062,.066)],X1,16,disp=fo)
    kn=[np.array([s*.092,.275,.345]) for s in (-1,1)]; an=[np.array([s*.098,.560,.045]) for s in (-1,1)]
    def pleat(v,th,P,q): w=np.clip((v-.10)/.30,0,1); n=noise(q,(5.2,5.2,1.25),(1,8,2)); return (.35+.65*w)*.0125*(1.5*np.abs(n)**.62-1.)+w*.0045*np.cos(17*th+2.2*np.sin(3*th)+1.5*v)+.0090*noise(P,(5.,4.,5.),(3,1,2))
    sk=Chain([(*(pel+[0,-.010,.055]),.140,.122),(0,-.055,.262,.178,.124),(0,.090,.310,.200,.120),(0,.235,.330,.214,.118),(0,.345,.285,.228,.114),(0,.400,.210,.240,.110)],X1,18,disp=pleat,flat=(None,.016)); pool=Chain([(0,-.270,.105,.180,.040),(0,-.13,.106,.236,.040),(0,.08,.108,.252,.040),(0,.22,.118,.240,.042)],X1,8,disp=lambda v,th,P,q:.012*noise(P,(6.,6.,3.),(4,4,1))); cav=Chain([(0,.315,.300,.188,.074),(0,.368,.240,.204,.078),(0,.430,.140,.218,.082)],X1,6)
    arms=[]; cuffs=[]; gl=[]; reins=[]
    for s in (-1,1):
        S=nek+np.array([s*.142,-.020,-.075]); E,W=ik(S,np.array([s*.095,.520,.560]),.272,.245,(s*.75,-.75,-.75)); d=_n(W-E); arms.append(Chain([(*(S-[s*.045,0,0]),.060,.064),(*S,.062,.066),(*(S*.5+E*.5),.056,.058),(*E,.054,.054),(*(E*.4+W*.6),.056,.056),(*(W-d*.01),.062,.062)],_n(np.cross(E-S,W-S)),14,disp=lambda v,th,P,q,E=E,s=s:_folds(.0055,9.,3.,(s,1,1))(v,th,P,q)+.008*np.exp(-(np.linalg.norm(P-E,axis=1)/.07)**2)*noise(q,(3.,3.,17.),(1,7,2)),cap=(None,.012)))
        x_=_n(np.cross(d,[0,0,1.])); y_=np.cross(d,x_); a=np.linspace(0,2*np.pi,26); cuffs.append((W-d*.012)+.050*(np.cos(a)[:,None]*x_+np.sin(a)[:,None]*y_)); g=W+d*.070; tg=np.array([s*.235,.800,.505]); ax=_n(_n(tg-g)*.55+np.array([0,-.10,.95])*.6); gl.append(_fist(W,d,g,ax,.010)); w=np.linspace(0,1,26)[:,None]; reins.append(tube(g*(1-w)+tg*w+np.array([0,0,-.030])*np.sin(np.pi*w),.0055,8)); w=np.linspace(0,1,24); lo_=g+np.stack([s*.02*np.sin(3*w),-.30*w+.02*np.sin(6*w),-.05*w-.16*w**2+.02*np.sin(9*w)],1); reins.append(tube(lo_,.0050,8))
    _,V,F=solid('santa.coat',[body,sk,pool]+arms,[.02,.028,.055,.02,.02],.0062,red,2,lambda P,d: smax(d,-cav.field(P),.014)); 
    for i,c in enumerate(cuffs): furry('santa.cuff%d'%i,c,.0200,4200,.026,31+i)
    # 치마 단의 털, 목의 털, 앞섶의 털
    a=np.linspace(0,2*np.pi,90); T=sk.T[-1]; hp=sk.c[-1]-T*.012+(sk.a[-1]*np.cos(a))[:,None]*sk.X[-1]+(sk.b[-1]*np.sin(a))[:,None]*sk.Y[-1]; vL=np.full(90,sk.L); w=pleat(vL,a,hp.astype('f4'),sk.loc(vL,a)); rd=(np.cos(a)[:,None]*sk.X[-1]+np.sin(a)[:,None]*sk.Y[-1]); furry('santa.hem',ndi.gaussian_filter1d(hp+rd*w[:,None],1.,axis=0,mode='wrap'),.0205,11000,.028,35); c0=nek+np.array([0,.018,.030]); furry('santa.collar',c0+np.stack([.082*np.cos(a),.088*np.sin(a),.030*np.sin(a)],1),.036,12000,.034,36,(0,-.5,0))
    solid('santa.gloves',[c for g_ in gl for c,_ in g_],[k for g_ in gl for _,k in g_],.0036,blk); v,f,_=join(reins); put('santa.reins',v,f,m_plain('rein',(.085,.040,.020),.45,.4,(160.,.3,.001)))
    # 허리띠
    ct=body.c; i=4; pb=pel*.60+che*.40; T=_n(che-pel); y_=np.cross(T,X1); a=np.linspace(0,2*np.pi,72,endpoint=False); ring=[(.150,.131,-.026),(.154,.135,-.024),(.155,.136,0),(.154,.135,.024),(.150,.131,.026)]; V=np.concatenate([pb+T*z+(p*np.cos(a))[:,None]*X1+(q*np.sin(a))[:,None]*y_ for p,q,z in ring]); put('santa.belt',V,grid_faces(72,5),blk)
    # 부츠
    bt=[]; ks=[]
    for s,K,A in zip((-1,1),kn,an):
        M=_rot('z',-s*7)@_rot('x',16); q=lambda x,y,z: tuple(A+M@np.array([x,y,z-.085])); up_=_n(K-A); bt+=[Chain([(*(K+[0,.004,-.02]),.066,.066),(*(K*.62+A*.38),.061,.062),(*(K*.25+A*.75),.049,.052),(*A,.045,.050),(*q(0,-.004,.050),.044,.050)],X1,14,disp=lambda v,th,P,l:.0045*noise(l,(3.,3.,13.),(5,1,1))),Chain([(*q(0,-.040,.042),.034,.038),(*q(0,.03,.046),.040,.040),(*q(0,.105,.034),.043,.029),(*q(0,.175,.026),.031,.020)],X1,12),Chain([(*q(0,-.050,.040),.030,.026),(*q(0,-.054,.006),.026,.024)],X1,4,flat=(None,.004))]; ks+=[.02,.03,.012]
    solid('santa.boots',bt,ks,.0050,blk)
    _santa_head(solid,furry,nek,H,hc); D=_santa_dyn(t); dyn=dict(hair=strands('santa.hair',D['hair']@_SW.T,.00080,.00022,m_hair_black(),root)); dyn['cape']=put('santa.cape',D['cape'],grid_faces(72,44,False),red); _santa_tail(root,put,D,dyn,('capefur','pom'),kit); _SANTA.append(dict(root=root,dyn=dyn,pose='fly')); return root
