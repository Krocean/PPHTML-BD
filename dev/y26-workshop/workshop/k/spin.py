"""맥 표본(spindump -timeline) 읽기: P k/spin.py <파일> <pid> [시작 표본]  그 프로세스의 주 일손이 오래 붙들린 자리들"""
import re, sys
L = open(sys.argv[1], errors='replace').read().split('\n'); pid = sys.argv[2]; s0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0; least = int(sys.argv[4]) if len(sys.argv) > 4 else 2
i = next(k for k, l in enumerate(L) if l.startswith('Process:') and f'[{pid}]' in l); j = next((k for k in range(i + 1, len(L)) if L[k].startswith('Process:')), len(L)); P = L[i:j]
a = next(k for k, l in enumerate(P) if 'com.apple.main-thread' in l); b = next((k for k in range(a + 1, len(P)) if P[k].startswith('  Thread')), len(P)); print(P[0], '|', P[a].strip()[:160])
dep = lambda l: len(l) - len(l.lstrip(' *')); fr = [l for l in P[a:b] if re.search(r' \d+(-\d+)?$', l) and re.match(r'^ *\*?\d+ ', l)]
for k, l in enumerate(fr):
    if k + 1 == len(fr) or dep(fr[k + 1]) <= dep(l):
        r = re.search(r' (\d+)(?:-(\d+))?$', l); s, e = int(r[1]), int(r[2] or r[1])
        if e - s + 1 >= least and e >= s0:
            anc = []; d = dep(l)
            for q in range(k - 1, -1, -1):
                if dep(fr[q]) < d: d = dep(fr[q]); anc.append(re.sub(r'^ *\*?\d+ +', '', fr[q]).split('(')[0].strip()[-64:])
            keep = [x for x in anc if x and '???' not in x and not re.search(r'CFRunLoop|start_wqthread|dispatch_|^start|NSApplication|xpc_main|WTF::RunLoop|ServiceInitializer|mach_msg|RunCurrentEvent|BlockUntil|ReceiveNext|_DPS|libsystem', x)][:9]
            print(f'{s}-{e} ({e - s + 1})', re.sub(r'^ *\*?\d+ +', '', l).split('[')[0][:60].strip(), re.search(r'\(blocked[^)]*\)', l)[0][:120] if 'blocked' in l else '', '<-', ' | '.join(keep))
