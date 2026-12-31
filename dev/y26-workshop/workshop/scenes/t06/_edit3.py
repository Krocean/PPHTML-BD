import os; Y='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/t06/'
def edit(f,R):
    s=open(f).read()
    for a,b in R: assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
    open(f+'.new','w').write(s); os.replace(f+'.new',f)
edit(Y+'leap.py',[("return WF.gape(p, 12. * (1 - float(sm(u, 0., .55)))) if u > 0 and hasattr(WF, 'gape') else p","return WF.gape(p, getattr(WF, 'OPEN', 12.) * (1 - float(sm(u, 0., .55)))) if u > 0 and hasattr(WF, 'gape') else p")])
edit(Y+'t06.py',[("SHOTS = {'hill': dict(scene='p05', t=(0, 1 / 3), key=30, build=alone,","SHOTS = {'hill': dict(scene='p05', t=(0, 1 / 3), key=30, size=False, build=alone,"),("'leap': dict(scene='t06', module='leap', t=(0, leap.T1), key=60, pose=leap.pose,","'leap': dict(scene='t06', module='leap', t=(0, leap.T1), key=60, size=False, pose=leap.pose,")])
