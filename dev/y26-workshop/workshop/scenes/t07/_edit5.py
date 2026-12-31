import os; f='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/t07/t07.py'; s=open(f).read()
for a,b in (("SHOTS = {'clean': dict(scene='p06', t=(0, TK), pose=out_pose,","SHOTS = {'clean': dict(scene='p06', t=(0, TK), size=False, pose=out_pose,"),("'out': dict(scene='p06', t=(0, TB), pose=out_pose, post=out_post,","'out': dict(scene='p06', t=(0, TB), size=False, pose=out_pose, post=out_post,")): assert s.count(a)==1,a; s=s.replace(a,b)
s=s.replace("SHOTS = {'clean'","# size=False: 도는 날개를 깊이로 오려 내므로 열쇠를 작게 그리지 않는다\nSHOTS = {'clean'",1); open(f+'.new','w').write(s); os.replace(f+'.new',f)
