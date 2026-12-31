import os; f='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p07/p07.py'; s=open(f).read()
a="h[:2] = .3; S['hero'], C3"; assert s.count(a)==1; s=s.replace(a,"h[:2] = .3; h[[2, 3, 7]] = 3.3, 3.2, 3.1; S['hero'], C3")
a="(처음 둘은 공의 밑동 앞을 긁힌 자국처럼 가려서 눕혀 없앴다)"; assert s.count(a)==1; s=s.replace(a,"(처음 둘은 공의 밑동 앞을 긁힌 자국처럼 가려서 없앴고, 셋은 글자 자리(690~1250, 450~606)로 솟지 않게 낮췄다)")
open(f+'.new','w').write(s); os.replace(f+'.new',f)
