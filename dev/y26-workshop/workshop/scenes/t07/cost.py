"""토막마다 열쇠 한 장의 CPU 초를 표본 수 둘로 재서 마지막 화질(1600x900)의 시간을 셈한다: cost.py 토막 초"""
import sys, time, importlib; Y='/tmp/claude-0/s/062179889096/scratchpad/y26'; sys.path[:0]=[Y+'/k',Y+'/assets',Y+'/scenes',Y+'/scenes/p06',Y+'/scenes/t07',Y+'/scenes/p07',Y+'/scenes/p05',Y+'/scenes/t04']
import t07 as X, k26 as K, film as FL, numpy as np, bpy
n,t=sys.argv[1],float(sys.argv[2]); s=X.SHOTS[n]; m=importlib.import_module(s.get('module',s['scene'])); st={**getattr(m,'START',{}),**s.get('start',{})}; K.start(480,270,6,threads=2,**st); S=m.build(); S['page']=m; s.get('build') and s['build'](S); FL._vec(K.SC(),True); r=[]
for q in (4,4,20): K.SC().cycles.samples=q; s['pose'](S,t); bpy.context.view_layer.update(); c=time.process_time(); L=K.shoot(); r.append(time.process_time()-c)
b=(r[2]-r[1])/16; a=r[1]-4*b; g=1600*900/(480*270); print(n,t,'cpu',[round(q,1) for q in r],'붙박이',round(a,1),'표본당',round(b,3),'→ 1600x900: ',{k:round((a+k*b*g)/4+3) for k in (8,10,12,16)},'초(4코어)',flush=True)
