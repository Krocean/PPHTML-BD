"""7장 판을 띠로 나누어 다시 그린다(띠마다 남겨 두므로 도중에 멈춰도 이어서 그린다): strips.py [--spp 64] [--threads 4] [--from 0 --to 656] [--n 8] → scenes/p07/strip/<i>.npz. 다 되면 --join 으로 film/p07-light.npz 에 끼운다"""
import sys, os, time, argparse; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes/p07']
import numpy as np
a=argparse.ArgumentParser(); [a.add_argument('--'+n,type=t,default=d) for n,t,d in (('spp',int,64),('threads',int,4),('top',int,0),('bottom',int,656),('n',int,8),('dir',str,'strip'))]; a.add_argument('--join',action='store_true'); a=a.parse_args(); D=f'{Y}/scenes/p07/{a.dir}'; os.makedirs(D,exist_ok=True); W,H=2560,1440; O=12; e=np.linspace(a.top*2,a.bottom*2,a.n+1).round().astype(int); box=lambda i: (max(0,e[i]-O),min(H,e[i+1]+O))
if a.join:
    R=f'{Y}/film/p07-light.npz'; B=f'{Y}/scenes/p07/p07-light.r2.npz'; os.path.exists(B) or __import__('shutil').copy(R,B); Q={k:v for k,v in np.load(B).items()}; X=Q['rgb'].astype(np.float32); acc=np.zeros((H,1),np.float32); S=np.zeros_like(X)
    for i in range(a.n):
        y0,y1=box(i); L=np.load(f'{D}/{i}.npz'); yy=np.arange(y0,y1)+.5; up=np.clip((yy-(e[i]-O))/(2*O),0,1) if e[i]>0 else np.ones(len(yy)); dn=np.clip(((e[i+1]+O)-yy)/(2*O),0,1); m=np.minimum(up,dn)[:,None].astype(np.float32); S[y0:y1]+=L['rgb'].astype(np.float32)*m[...,None]; acc[y0:y1]+=m; g=(yy>=e[i])&(yy<e[i+1]); Q['z'][y0:y1][g]=L['z'][g]; Q['a'][y0:y1][g]=L['a'][g]
    acc=np.clip(acc,0,1)[...,None]; X=X*(1-acc)+S; import touch; X=touch.touch(X); np.savez(R+'.tmp.npz',rgb=np.minimum(X,6e4).astype(np.float16),z=Q['z'],a=Q['a']); os.replace(R+'.tmp.npz',R); print('끼움',acc[:5].ravel(),acc[-5:].ravel()); raise SystemExit
import k26 as K, p07 as P, bpy; t0=time.time(); todo=[i for i in range(a.n) if not os.path.exists(f'{D}/{i}.npz')]
if todo:
    K.start(W,H,a.spp,threads=a.threads,**P.START); S=P.build(); P.pose(S,0.); bpy.context.view_layer.update(); r=K.SC().render; print('짓기',round(time.time()-t0,1),flush=True)
    for i in sorted(todo,key=lambda i: abs(i-a.n*.45)):
        y0,y1=box(i); r.use_border=r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=0,1,1-(y1-.1)/H,1-(y0-.1)/H; L=K.shoot(); assert L['rgb'].shape==(y1-y0,W,3),L['rgb'].shape; np.savez(f'{D}/{i}.tmp.npz',rgb=np.minimum(L['rgb'],6e4).astype(np.float16),z=L['z'],a=L['a']); os.replace(f'{D}/{i}.tmp.npz',f'{D}/{i}.npz'); print('띠',i,round(L['sec']),'s',round(time.time()-t0),'s',flush=True)
print('ALLDONE',flush=True)
