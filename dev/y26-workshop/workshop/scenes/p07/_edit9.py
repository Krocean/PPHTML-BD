import os; f='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p07/p07.py'; s=open(f).read()
a="w = np.full(len(q), .40); S['hero'], C3"; assert s.count(a)==1
s=s.replace(a,"w = np.full(len(q), .40); h[:2] = .3; S['hero'], C3")
a="    # '나' 둘레의 키 큰 잎\n"; assert s.count(a)==1
s=s.replace(a,"    # '나' 둘레의 키 큰 잎(처음 둘은 공의 밑동 앞을 긁힌 자국처럼 가려서 눕혀 없앴다)\n")
open(f+'.new','w').write(s); os.replace(f+'.new',f)
