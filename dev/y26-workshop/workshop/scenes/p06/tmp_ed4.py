Y='/tmp/claude-0/s/062179889096/scratchpad/y26/'
f=Y+'scenes/p06/p06.py'; s=open(f).read()
def rep(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
rep(", (-74, 61, 11., 24, 46, 22.)]; V, Fc = kit.boxes(B); S['walls']","]; V, Fc = kit.boxes(B); S['walls']")
rep("    # (마지막 네모: 벽 너머 공장. 글자 뒤로 비치던 하늘 조각을 가려 그 자리를 어둡고 고요하게 둔다)\n","")
rep("    V, Fc = kit.boxes(np.concatenate(B)); S['cranes']","    V, Fc = kit.boxes([(-76, 63, 11., 27, 50, 22.)]); S['shed'] = K.mesh('shed', V, Fc, K.plain('shed', (.007, .005, .004), .95), smooth=False)              # 벽 너머 공장: 글자 뒤로 비치던 하늘 조각을 가려 그 자리를 어둡고 고요하게 둔다\n    V, Fc = kit.boxes(np.concatenate(B)); S['cranes']")
rep("spare(S['key'], [o for o in S['me'].children_recursive if o.type in ('MESH', 'CURVES')])","[spare(S[k], [o for o in S['me'].children_recursive if o.type in ('MESH', 'CURVES')]) for k in ('key', 'cool')]")
compile(s,f,'exec'); open(f+'.new','w').write(s); import os; os.replace(f+'.new',f)
