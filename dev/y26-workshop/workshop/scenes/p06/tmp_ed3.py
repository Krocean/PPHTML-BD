Y='/tmp/claude-0/s/062179889096/scratchpad/y26/'
f=Y+'scenes/p06/p06.py'; s=open(f).read()
def rep(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:90]); s=s.replace(a,b)
rep("(0, 262, 5.2, 180, 4, 10.4)]; V, Fc = kit.boxes(B); S['walls']","(0, 262, 5.2, 180, 4, 10.4), (-74, 61, 11., 24, 46, 22.)]; V, Fc = kit.boxes(B); S['walls']")
rep("    # 멀리: 골리앗 크레인과 언덕","    # (마지막 네모: 벽 너머 공장. 글자 뒤로 비치던 하늘 조각을 가려 그 자리를 어둡고 고요하게 둔다)\n    # 멀리: 골리앗 크레인과 언덕")
rep("o = people.me(page=6, power=60.)","o = people.me(page=6, power=170.)")
rep("def lights(S):\n","def spare(l, objs):\n    \"\"\"이 빛은 이 물체들만 비켜 간다\"\"\"\n    c = bpy.data.collections.new(l.name + '.spare'); [c.objects.link(o) for o in objs]; l.light_linking.receiver_collection = c\n    for q in c.collection_objects: q.light_linking.link_state = 'EXCLUDE'\ndef lights(S):\n")
rep("cam=False, name='cool')\n","cam=False, name='cool'); spare(S['key'], [o for o in S['me'].children_recursive if o.type in ('MESH', 'CURVES')])                    # '나'는 해를 등진 그림자로 선다\n")
compile(s,f,'exec'); open(f+'.new','w').write(s); import os; os.replace(f+'.new',f)
