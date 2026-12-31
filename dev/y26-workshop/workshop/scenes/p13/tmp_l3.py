f = '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p13/lamb13.py'; s = open(f).read()
def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
sub("UNIT = .72;", "UNIT = .77;"); sub("LOOKSUN = 64., 146.", "LOOKSUN = 64., 126.")
sub("    SP.eye = h + (SP.eye - h) * big;", """    F = SP.f; n = np.cross(SP.v[F[:, 1]] - SP.v[F[:, 0]], SP.v[F[:, 2]] - SP.v[F[:, 0]]); W = np.zeros_like(SP.v); [np.add.at(W, F[:, i], n) for i in range(3)]; W /= np.maximum(np.linalg.norm(W, axis=1), 1e-9)[:, None]; m = np.clip((SP.v[:, 2] - .44) / .10, 0, 1) * np.where(SP.part == 0, 1., np.where(SP.part == 1, .55, np.where((SP.part == 3) | (SP.part == 4), .5, 0.)))
    import scipy.sparse as sp; E = np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]); G = sp.coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(len(m),) * 2).tocsr(); G = G + G.T; d = np.asarray(G.sum(1)).ravel(); q = np.c_[m, W * m[:, None]]
    for _ in range(14): q = .4 * q + .6 * (G @ q) / d[:, None]
    SP.v = SP.v + q[:, 1:] * .034                                                                                                                  # 몸통의 털을 폭신하게 부풀린다
    SP.eye = h + (SP.eye - h) * big;""")
sub("(fur, 15000, .034, .072)", "(fur, 16000, .040, .088)"); sub("arg('--spp', 10 if tr else 28)", "arg('--spp', 8 if tr else 11)")
open(f, 'w').write(s)
