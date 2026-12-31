Y='/tmp/claude-0/s/062179889096/scratchpad/y26/'
f=Y+'scenes/p06/p06.py'; s=open(f).read()
def rep(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
rep("    for x in (-44, -36, -28, -20, -12.5):\n","    for x in (-28, -20, -12.5):                                                                       # 왼쪽 두 줄(-44, -36)은 글자 '거제 야호!' 뒤라서 비웠다(t06/yard.py 와 함께)\n")
rep(" ('hips', 13., 3.1, 6.07, .5), ('kneel', 9.75, 3.4, 6.07, 1.2),"," ('hips', 13., 3.1, 6.07, .5),")
open(f,'w').write(s)
