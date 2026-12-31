Y='/tmp/claude-0/s/062179889096/scratchpad/y26/'
f=Y+'scenes/t07/t07.py'; s=open(f).read()
def rep(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
rep("def in_pose(S, t):\n    P = S['page']; P.pose(S, 0.); loc","def hop(S, t):\n    \"\"\"공이 떨어지면 '나'가 펄쩍 뛰어올라, 쉬는 그림의 꼭대기에서 멎는다. 바닥의 등불은 그대로 있다\"\"\"\n    P = S['page']; u = min(max((t - TL - .08) / .56, 0.), 1.); d = -(P.UPM + .455 * P.MS) * (1 - u) ** 2; S['me'].location[2] += d\n    for o in S['me'].children:\n        if o.name.startswith('lantern'): S.setdefault('lan', {}).setdefault(o.name, o.location[2]); o.location[2] = S['lan'][o.name] - d / P.MS\ndef in_pose(S, t):\n    P = S['page']; P.pose(S, 0.); hop(S, t); loc")
compile(s,f,'exec'); open(f+'.new','w').write(s); import os; os.replace(f+'.new',f)
