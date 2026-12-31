"""rejoin: 잘라 둔 그림자극 장면(film/cut/*/done) 가운데 장의 영화(deck/media/eNN.mp4)보다 새것이 있는 장의 번호를 낸다"""
import os, glob, re
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26/'; s = open(Y + 'tools/ember.py', encoding='utf-8').read(); O = eval(re.search(r'ORDER\s*=\s*(\{.*?\})', s, re.S).group(1)); old = []
for n, v in O.items():
    m = os.path.getmtime(f'{Y}deck/media/e{n:02d}.mp4')
    for w in v.split():
        for q in glob.glob(f'{Y}film/cut/c*-{w}'):
            t = q + '/done'
            if os.path.exists(t) and os.path.getmtime(t) > m and n not in old: old.append(n)
print(*old)
