import ast
f='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p04/dancer.py'; s=open(f).read()
def rep(a,b,n=1):
    global s; assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
rep("st = .0080;","st = .0104;"); rep("q = .0062; P = grid(lo, hi, q); d = smin(ell(P, (0, -.006, .094)","q = .0078; P = grid(lo, hi, q); d = smin(ell(P, (0, -.006, .094)"); rep("lo, hi = (-.115, -.125, -.075), (.115, .125, .235); q = .0062;","lo, hi = (-.115, -.125, -.075), (.115, .125, .235); q = .0078;")
rep("lo, hi = (-.05, -.05, -.115), (.05, .06, .02); q = .0050;","lo, hi = (-.05, -.05, -.115), (.05, .06, .02); q = .0058;"); rep("(.05, .125, .05); q = .0056;","(.05, .125, .05); q = .0072;")
ast.parse(s); open(f,'w').write(s)
f='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p04/seven.py'; s=open(f).read()
rep("K.SC().cycles.samples = SPP if sub > 1 else 9","K.SC().cycles.samples = 5 if sub > 1 else 7")
rep("shot(f / FPS, 3 if v > 16 else 2 if v > 5 else 1)","shot(f / FPS, 2 if v > 7 else 1)")
rep("    if '--check' in sys.argv:","    if '--time' in sys.argv:                                                                    # 한 장에 드는 셈(초)을 갈라 본다\n        import cProfile, pstats; pose(1.7); shot(1.7, 1); q = cProfile.Profile(); a = time.process_time(); q.enable(); shot(1.75, 1); q.disable(); print('한 장', round(time.process_time() - a, 2), [len(x.verts) for x in S['who']]); pstats.Stats(q).sort_stats('tottime').print_stats(9); sys.exit()\n    if '--check' in sys.argv:")
ast.parse(s); open(f,'w').write(s); print('ok')
