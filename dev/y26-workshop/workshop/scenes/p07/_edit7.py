import os; Y='/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/p07/'
f=Y+'crowd.py'; s=open(f).read()
def rep(a,b,n=1): global s; assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
# 머플러: 흰 줄은 가늘게, 늘어진 끝은 붉게
rep("(abs(q - .13) < .035 or abs(q - .87) < .035 or abs(q - .21) < .02 or abs(q - .79) < .02) if 0 < q < 1 else (py - (A[i, 0, 3] if q < .5 else A[i, 1, 3])) > 1.9","(abs(q - .12) < .022 or abs(q - .88) < .022) if 0 < q < 1 else (py - (A[i, 0, 3] if q < .5 else A[i, 1, 3])) > 2.35")
# 글자와 그림자극 자리 뒤에는 흰 것(태극기, 흰 옷)을 두지 않는다
rep("            hat = (g.random(n) < .16).astype(np.int64);","            calm = x > 700; H[calm & (H == 2)] = 0; c[calm] = np.minimum(c[calm], [.70, .05, .045]); hat = (g.random(n) < .16).astype(np.int64);")
# 연막: 크게 뭉친 덩이, 밝고 어두운 결이 뚜렷하고 뒤가 비친다
i=s.index('SMOKE = (('); j=s.index('\n',i); s=s[:i]+"SMOKE = ((150, 480, 372, 23, .02, 5, .40), (684, 486, 380, 21, -.06, 9, .36))           # 붉은 연막: 밑동 x, y, 솟은 높이, 굵기, 기울기, 씨앗, 짙기"+s[j:]
rep("N = np.clip(_fbm(h, w, 74, 31, 5) * 1.5 - .25, 0, 1).astype(np.float32)","N = np.clip(_fbm(h, w, 118, 31, 5) * 2.1 - .55, 0, 1).astype(np.float32)")
rep("l = max(.30 + .55 * (-.72 * dy + .30 * dx + .50 * nz) + .35 * (N[v, u] - .5), .06)","l = max(.16 + .95 * (-.80 * dy + .34 * dx + .30 * nz) + .75 * (N[v, u] - .5), .05)")
rep("n = 170; u = np.sort(g.random(n) ** .8)[::-1]","n = 74; u = np.sort(g.random(n) ** .8)[::-1]")
rep("np.array([.60, .034, .030]) * (.55 + .45 * g.random((n, 1)))","np.array([.74, .062, .050]) * (.55 + .60 * g.random((n, 1)))")
rep("a = A * (1 - _ss(u, .50, 1.)) * (.55 + .45 * g.random(n))","a = A * (1 - _ss(u, .42, 1.)) * (.60 + .40 * g.random(n))")
# 글자 자리는 아주 고르게
rep("im = (im * (1 - .95 * k)[..., None] + (.95 * k)[..., None] * flat).astype(np.float32)","im = (im * (1 - k)[..., None] + k[..., None] * flat).astype(np.float32)")
rep("k = _ss(X, a - 70, a + 40) * (1 - _ss(X, c + 10, c + 170)) * _ss(Y, b - 150, b + 4)","k = _ss(X, a - 74, a + 26) * (1 - _ss(X, c + 10, c + 170)) * _ss(Y, b - 150, b - 14)")
# 조명탑: 등이 서로 녹아 한 덩이로 밝고, 빛줄기는 더 넓고 옅게
rep("e_ * .50 * math.exp(rg.normal(0, .25)); glint(im, bx + u * s + v * tilt - x0, by + v * s * .92 + u * tilt * .5 - y0, s * .50, c)","e_ * .40 * math.exp(rg.normal(0, .30) - .10 * (u * u + v * v)); glint(im, bx + u * s + v * tilt - x0, by + v * s * .92 + u * tilt * .5 - y0, s * .62, c)")
rep("glint(im, bx - x0, by - y0, s * 1.9, np.array([.95, .97, 1.]) * e_ * .22,","glint(im, bx - x0, by - y0, s * 2.1, np.array([.95, .97, 1.]) * e_ * .30,")
rep("for a in np.linspace(-1.75, 1.75, 11): s += q.uniform(.35, 1.) * np.exp(-((t - a - q.normal(0, .07)) / q.uniform(.045, .10)) ** 2)\n        g = g + .20 * (s + .22)","for a in np.linspace(-1.75, 1.75, 10): s += q.uniform(.25, 1.) * np.exp(-((t - a - q.normal(0, .08)) / q.uniform(.06, .15)) ** 2)\n        g = g + .105 * (s + .30)")
open(f+'.new','w').write(s); os.replace(f+'.new',f)
f=Y+'ball.py'; s=open(f).read()
rep("r = np.array([.25, .15, .19, .14, .22, .13, .17, .15, .20, .13, .16, .14])[:len(G)]","r = np.array([.33, .21, .26, .20, .30, .19, .24, .21, .28, .19, .23, .20])[:len(G)]")
open(f+'.new','w').write(s); os.replace(f+'.new',f)
f=Y+'p07.py'; s=open(f).read()
rep("kit.cached('crowd3', ","kit.cached('crowd4', "); rep("kit.cached('ball3', make, HERE)","kit.cached('ball4', make, HERE)")
rep("Coat_Weight=n.math('MULTIPLY', far, .62), Coat_Roughness=.17","Coat_Weight=n.math('MULTIPLY', far, .74), Coat_Roughness=.15")
rep("for (dx, dz, rot) in ((.52, .56, .4), (-.60, .30, 1.7), (.18, -.44, 2.6)):","for (dx, dz, rot, sd) in ((.40, .69, .4, -1), (-.60, .30, 1.7, 1), (.18, -.44, 2.6, -1)):")
rep("q = np.array([dx, -math.sqrt(max(1 - dx * dx - dz * dz, 0)), dz]);","q = np.array([dx, sd * math.sqrt(max(1 - dx * dx - dz * dz, 0)), dz]);")
rep("shun=((.52, .56), (-.60, .30), (.18, -.44))","shun=((.40, .69), (.18, -.44))")
open(f+'.new','w').write(s); os.replace(f+'.new',f)
