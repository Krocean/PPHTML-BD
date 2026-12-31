import os; f='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/t06/t06.py'; s=open(f).read()
a="    elif t < W_OUT:\n        L = (G.get('land') if t < TL - 1e-6 else G.get('yard') if t < TD - 1e-6 else G.get('dive'))['rgb']; L = over("; assert s.count(a)==1
s=s.replace(a,"    elif t < W_OUT:\n        L = tint((G.get('land') if t < TL - 1e-6 else G.get('yard') if t < TD - 1e-6 else G.get('dive'))['rgb']); L = over(")
a="def mix(t, G):\n"; assert s.count(a)==1
s=s.replace(a,'''SEAY = .70                                                                                     # 조선소 마당에 씌우는 바닷빛의 세기
def tint(rgb):
    """이미 이어 붙인 마당 그림(land·yard·dive)에 6장과 같은 색 나누기를 씌운다. hull·rest 는 p06.post 가 이미 씌웠다(이을 때마다 저절로)"""
    import p06; return p06.sea(rgb, None, SEAY)
'''+a)
open(f+'.new','w').write(s); os.replace(f+'.new',f)
