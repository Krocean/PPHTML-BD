import sys; sys.path.insert(0,'/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p01')
import p01 as P, k26 as K, numpy as np, bpy, horse as H, time
u=float(sys.argv[1]); out=sys.argv[2]; w=int(sys.argv[3]) if len(sys.argv)>3 else 640; spp=int(sys.argv[4]) if len(sys.argv)>4 else 24; th=int(sys.argv[5]) if len(sys.argv)>5 else 2
K.start(w,w*9//16,spp,threads=th,world=(.0006,.0009,.0016)); t=time.time(); S=P.stage(); K.camera(**P.CAM)
v,f,p=H.mesh((u*6)%1,h=.018,z0=H.ground(24)); v=P.place(v,u)
n=K.N('ember'); c=n.coord('Object'); q=n('TexNoise',Vector=c,Scale=1.6,Detail=8,Distortion=.8).outputs[0]; e=n.ramp(q,(.40,(.02,.003,.001)),(.52,(.9,.12,.01)),(.62,(1.,.45,.1)),(.75,(1.,.8,.45))); m=n.out(n.bsdf(Base_Color=(.01,.005,.004),Roughness=.8,Emission_Color=e,Emission_Strength=9.))
K.mesh('horse',v,f,m); P.horse_light(v)
cx=K.light('AREA',(0,-6,37),(0,0,0),e=2600,col=(.35,.55,1.),size=26); print('build',round(time.time()-t,1))
L=K.shoot(); print('sec',round(L['sec'],1)); np.savez_compressed(out.replace('.jpg','.npz'),rgb=L['rgb'].astype(np.float16),z=L['z'])
K.save(K.finish(L['rgb'],ev=0.,bloom=.16),out)
