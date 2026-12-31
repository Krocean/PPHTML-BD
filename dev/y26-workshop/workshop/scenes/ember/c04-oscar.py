"""4장(3월 시상식 무대): 갓과 긴 도포의 셋이 한 몸짓으로 돈다(도포 자락이 부채처럼 퍼진다). 앞에서는 나비넥타이 관객들이 둥근 응원봉을 물결친다. 무대에서 솟아오른 매끈한 금빛 사람 상(별을 머리 위로 들고 섰다)을 가운데 사람이 두 손으로 쥐고 머리 위로 번쩍 들어 올린다. 빨강 = 도포 띠"""
import sys; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/k', '/tmp/claude-0/s/062179889096/scratchpad/y26/assets', '/tmp/claude-0/s/062179889096/scratchpad/y26/scenes/ember']
from papercut import *
DUR = 3.9; TL = 2.30; CUES = [(.05, 'drum'), (.45, 'swish'), (1.02, 'drum'), (1.48, 'swish'), (2.08, 'stamp'), (2.30, 'lift'), (2.52, 'shine'), (2.66, 'cheer')]          # TL: 상을 들어 올리는 때
ST = 21.                                                                                     # 무대의 높이
def dancer(S, x, g, h, th, flare, hands, drop=0., lean=0., tilt=0., feet=((-.07, 0), (.07, 0)), v=0., red=True, ph=0., pitch=0., lift=None, hold=None):
    """th: 도는 각(0 = 오른쪽을 본다). hands: 몸의 자로 ((앞, 옆, 위), …) 오른손, 왼손. flare 0..1: 자락이 퍼진 만큼. v: 도는 빠르기의 부호"""
    ct, st = cos(th), sin(th); W = lambda q: A(x, g) + rot(np.asarray(q, float) - (0, 0), 0) * h; low = lambda z: (z - drop * min(1, max(0, (z - .05) / .45)), 0)[0]
    def B(q): q = np.asarray(q, float)[..., :2] * 1.; z = q[..., 1]; q[..., 0] = q[..., 0] + sin(rad(lean)) * np.maximum(z - .30, 0); q[..., 1] = z - drop * np.clip((z - .05) / .45, 0, 1); return W(q)                  # 몸의 자 (옆, 위) -> 창
    pr = lambda p: A(p[0] * ct + p[1] * st, p[2]); wb = .060 + .030 * abs(st)
    # 다리와 신
    legs = []
    for i, (fx, fz) in enumerate(feet): hp = B((.03 * (1 if fx > 0 else -1), .40)); an = W((fx, .035 + fz)); mid = (hp + an) / 2 + A(.03 * h * (1 if fx >= 0 else -1), 0) * drop * 4; d = 1 if ct >= 0 else -1; legs.append(limb([hp, mid, an], [(0, .050), (1, .038), (2, .026)], .4, (True, False), h) + [put(curve([(-.34, .5), (-.42, .0), (-.38, -.20, 1), (.55, -.20), (.86, -.02), (1.0, .30, 1), (.74, .16), (.42, .24), (.28, .5)]), an, 0, .088 * h, d < 0)])
    # 자락
    Rh = .165 + .275 * flare; zh = .100 + .085 * flare; u = np.linspace(-1, 1, 25); sw = .05 * v * flare
    hem = [(a * Rh + sw, zh - .050 * (1 - a * a) * (.35 + flare) + (.007 + .012 * flare) * sin(5.5 * pi * a + ph)) for a in u]; side = lambda s: [(s * wb, .715), (s * (wb + .018), .60), (s * (wb + .03 + .30 * (Rh - wb)) + .3 * sw, .40 - .02 * flare), (s * (wb + .72 * (Rh - wb)) + .7 * sw, .245 + .015 * flare)]
    robe = B(curve([(s_[0], s_[1]) for s_ in side(-1)] + [(*hem[0], 1)] + hem[2:-2:2] + [(*hem[-1], 1)] + [(s_[0], s_[1]) for s_ in side(1)[::-1]])); ple = []
    if flare > .25:
        for a in (-.74, -.40, -.05, .32, .68): z0 = .46 - .10 * abs(a); e_ = a * Rh + sw; w_ = .012 * min(1, (flare - .25) * 2.2); ple.append(B(np.array([(a * (wb + .02), z0), (e_ - w_, zh + .012 - .045 * (1 - a * a)), (e_ + w_, zh + .012 - .045 * (1 - a * a))])))
    # 팔과 소매
    arms = []
    for i, (hd, s) in enumerate(zip(hands, (-1, 1))):
        sh, wr = pr((0, s * .105, .790)), pr(hd); el = (sh + wr) / 2 + A(0, -.022); dep = hd[0] * -st + hd[1] * ct if True else 0; f = min(1, flare * 1.1); r_ = wr - sh; L = max(np.hypot(*r_), 1e-3); tr = A(-v * .10 * (1 if r_[0] > 0 else -1) * min(1, L / .26), -.15); D = A(0, -.255) * (1 - f) + tr * f
        q = [curve([(*(sh + (-.02 if r_[0] > 0 else .02, .035)),), (*(el + (0, .030)),), (*(wr + (0, .024)), 1), (*(wr + D * .95), 1), (*(wr * .72 + sh * .28 + D * 1.06),), (*(wr * .34 + sh * .66 + D * .66),), (*(sh + (0, -.085)),)])]; q = [B(p) for p in q] + limb([B(sh), B(el), B(wr)], [(0, .042), (1, .034), (2, .024)], .3, s=h) + [put(curve(HAND['flat']), B(wr), math.atan2(r_[1] * .8 - .02, r_[0]), .075 * h)]; arms.append((dep, q, L))
    arms.sort(key=lambda a: a[0])
    # 머리와 갓
    cx = (1 if ct >= 0 else -1) * max(abs(ct), .74); jt = B((.012 * ct, .842)); hr_ = rad(-(lean * .35 + tilt)); hh = .150 * h; hp = lambda q: put(np.asarray(curve(q) if not isinstance(q, np.ndarray) else q) * (cx, 1), jt, hr_, hh); G = lambda q: put(np.asarray(q, float), jt + rot(A(0, .80 * hh)[None], hr_)[0], hr_, h); by = .012 + .030 * abs(sin(rad(pitch)))
    gat = [G(disc((0, 0), .185, 60, by)), G(curve([(-.064, -.004, 1), (-.055, .098, 1), (.0, .104), (.055, .098, 1), (.064, -.004, 1)]))]; head = [hp(FACE['man']), hp(HAIR['short'][0])]
    knot = limb([B((0, .70)), B((0, .80)), jt + (0, .02 * h)], [(0, wb, wb), (.6, .082, .082), (1, .070, .070), (1.5, .034, .034), (2, .030, .030)], .4, s=h)
    lift is None and S.cut(arms[0][1], fillet=.4); S.cut(legs[0], join=[]); S.cut(legs[1]); S.cut([robe] + knot, holes=ple, fillet=.8, join=[(*B((0, .79)), .075 * h)]); S.cut(head, gap=0); S.cut(gat, gap=GAP * .8)
    if red:
        band = B(curve([(-wb - .012, .660, 1), (-wb - .010, .692, 1), (wb + .010, .692, 1), (wb + .012, .660, 1)])); S.cut([band], RED, gap=0)
        for k, s in enumerate((-1, 1)): n = np.linspace(0, 1, 16); kx = .035 * ct + .012 * s + (0 if lift is None else .012); P = np.stack([kx + (s * .030 + (-v * .42 * flare if v else s * (.1 if lift is None else .035) * flare)) * n + .018 * np.sin(n * 7 + ph + k) * n, .672 - (.36 - .16 * flare) * n ** (1 + .6 * flare) + k * (.02 if lift is None else .11) * n + (0 if lift is None else -.03 * n)], 1); w_ = np.interp(n, [0, .78, .8, 1], [.011, .012, .020, .024] if lift is None else [.014, .015, .016, .017]); S.cut(strip(B(P), w_ * h, w_ * h, (True, False)), RED, on='all', gap=GAP * .55)
    if lift is None: S.cut(arms[1][1], fillet=.4, gap=GAP * lin(arms[1][2], .20, .28), join=[(*B(pr((0, .105 if arms[1][0] >= 0 else -.105, .77))), .05 * h)]); return
    # 두 손으로 상을 쥔 팔: lift 0 = 무대 바닥의 상을 쥔 팔, 1 = 머리 위로 든 팔(넓은 소매는 팔꿈치까지 흘러내려 걸린다)
    k = lift; bul = .05 * sin(pi * min(max(k, 0), 1)); sz = .785 - drop; M = lambda a, b: A(*a) * (1 - k) + A(*b) * k + (bul, 0)
    hold and hold()
    for s in (-1, 1):
        w = lambda q: W(np.asarray(q, float) * (s, 1)); sh = A(.100, sz); el, wr = M((.215, .335), (.262, sz + .120)), M((.172, .215), (.176, sz + .272)); zb = .03 * (1 - k) + (sz + .330) * k; up = k > .42
        slv = [(.060, sz + .035), M((.155, sz - .000), (.150, sz + .068)), M((.232, .30), (.214, sz + .128)), (*M((.206, .232), (.186, sz + .215)), 1), (*M((.140, .225), (.232, sz + .232)), 1), (*M((.170, .070), (.372, sz + .020)), 1), M((.110, .110), (.300, sz - .066)), M((.078, .22), (.165, sz - .088)), (.058, sz - .062)]
        hand = [(.062, -.085), (.056, -.020), (.036, .040), (.024, .082), (.011, .088), (.0065, .060), (.0065, .008), (-.004, -.007), (-.034, -.010), (-.040, -.020), (-.020, -.030), (.008, -.040), (.034, -.088)]
        S.cut([w(curve(slv))] + limb([w(sh), w(el), w(wr)], [(0, .044), (1, .035), (2, .023)], .25, s=h), fillet=.3, join=[(*w((.070, sz + .02)), .085 * h)]); S.cut([w(curve([(.110 + a, zb + (b if up else .088 - b)) for a, b in hand]))], gap=GAP * .55, join=[(*w(wr), .045 * h)])
def moves(t, who=0):
    """셋이 함께 추는 춤: 두 소매를 펴고 선다 -> 돈다 -> 한 소매를 비껴 든다 -> 거꾸로 돈다 -> 자락을 펼치며 앉아 갓을 잡는다"""
    spin = ease(t, .40, 1.02); back = ease(t, 1.45, 2.05); dn = ease(t, 1.90, 2.12); th = rad(74) + rad(306) * spin - rad(300) * back - rad(60) * dn; a1 = sin(pi * lin(t, .38, 1.10)) ** .8 if .38 < t < 1.10 else 0.; a2 = sin(pi * lin(t, 1.43, 2.12)) ** .8 if 1.43 < t < 2.12 else 0.; fl = max(a1, a2); set_ = damp(t, 2.12, 2.4, .14); v = -1. if t < 1.2 else 1.; mid = ease(t, .86, 1.06) * (1 - ease(t, 1.40, 1.56)); b = .012 * sin(t * 2 * pi * 2)
    p0 = A((.02, -.40, .775), (.02, .40, .775)); ps = A((.0, -.40, .84), (.0, .40, .84)); p1 = A((-.30, -.16, .60), (.36, .10, .98)); p2 = A((-.37, -.14, .60), (.285, .05, .985)); H = p0 * (1 - min(1, max(fl, mid) + dn)) + ps * fl * (1 - mid) * (1 - dn) + p1 * mid * (1 - dn) + p2 * dn; H = H + A((0, 0, b), (0, 0, b))
    up = pop(t, TL, .28, 1.5) if t > TL else 0.; over = 0.
    if who > 0:                                                                                                # 오른쪽 사람은 거울처럼 왼쪽(가운데)을 본다
        th = th + rad(140) * dn; pm = A((.285, -.05, .985), (-.37, .14, .60)); H = H - p2 * dn + pm * dn
    if who == 0:
        th = th + rad(60) * dn; H = H - p2 * dn + A((.0, -.155, .33), (.0, .155, .33)) * dn
        return dict(th=th, flare=min(1, .10 + fl + .74 * dn), hands=H, drop=.02 + .03 * mid + .32 * dn - .03 * min(up, 1.1) + .03 * set_ + abs(b) * .6 * (1 - dn) + .03 * sin(pi * lin(t, TL - .16, TL + .10)), lean=9 * mid, tilt=8 * mid + (12 - 19 * min(up, 1)) * dn, feet=((-.08 - .10 * mid - .13 * dn, 0), (.08 + .10 * mid + .13 * dn, 0)), v=v * fl, ph=t * 9, pitch=10 * sin(t * 6) * (1 - dn), lift=up if t > 2.07 else None)
    return dict(th=th, flare=min(1, .10 + fl + .74 * dn), hands=H, drop=.02 + .03 * mid + .29 * dn + .02 * set_ + abs(b) * .6, lean=9 * mid + (5 - 10 * (who > 0)) * dn, tilt=8 * mid + (12 - 30 * min(up, 1)) * (1 - 2 * (who > 0)) * dn, feet=((-.08 - .10 * mid - .15 * dn, 0), (.08 + .10 * mid + .10 * dn, 0)), v=v * fl, ph=t * 9, pitch=10 * sin(t * 6))
def star(c, r, a=0., k=.42): u = np.arange(10) * pi / 5 + pi / 2 + a; q = np.where(np.arange(10) % 2, r * k, r); return np.stack([c[0] + q * np.cos(u), c[1] + q * np.sin(u)], 1)
TROPHY, BRONZE = (1., .52, .08), (.62, .26, .025)
def statue(S, x, y, k=1.):
    """상(높이 34): 검은 둥근 두 단 받침, 두 발을 모으고 곧게 서서 별을 머리 위로 든 매끈한 금빛 사람(얼굴 없음)"""
    P = lambda q: put(np.asarray(q, float)[..., :2], (x, y)); body = [(0, 1.15), (.35, 1.18), (1.3, 1.62), (2., 1.45), (3.2, 2.05), (4., 2.22), (5., 2.02), (6.4, 2.95), (7., 3.35), (7.6, 1.60), (8., .85)]; J = [A(0, 7.0 + 2.22 * i) for i in range(9)]
    def fig(e): return [P(q) for q in limb(J, [(a, r + e) for a, r in body], .3)] + [P(curve([(-2.05 - e, 5.6, 1), (2.05 + e, 5.6, 1), (1.75 + e, 6.35 + e * .6), (1.1 + e, 7.5), (-1.1 - e, 7.5), (-1.75 - e, 6.35 + e * .6)]))] + [P(disc((0, 26.6), 1.85 + e, ry=2.25 + e))] + [P(q) for s_ in (-1, 1) for q in limb([A(s_ * 2.7, 22.0), A(s_ * 4.35, 25.6), A(s_ * 1.75, 29.6)], [(0, 1.05 + e), (1, .86 + e), (2, .66 + e)], .35)] + [P(star((0, 31.0), 3.35 + e * 1.7, 0., .46))]
    S.cut([P(curve([(-6.6, 0, 1), (6.6, 0, 1), (6.6, 2.5, 1), (5.2, 3.0, 1), (5.0, 5.6, 1), (-5.0, 5.6, 1), (-5.2, 3.0, 1), (-6.6, 2.5, 1)]))], gap=0); S.cut([P([(-5.15, 2.95), (5.15, 2.95), (5.12, 3.45), (-5.12, 3.45)])], TROPHY, gap=0)
    S.cut(fig(.50), 0., gap=0); S.cut(fig(0.), TROPHY, gap=0)
    S.cut([P(q) for q in strip(np.array([(.0, 7.2), (.0, 10.5), (.0, 14.6)]), [.10, .16, .05], [.10, .16, .05])], BRONZE, gap=0); S.cut([P(curve([(3.2, 21.8), (2.65, 20.2), (1.95, 17.6), (2.10, 15.2), (1.90, 13.2), (1.35, 10.8), (1.5, 8.9), (1.1, 6.6), (.55, 6.6), (.80, 9.0), (.75, 11.0), (1.15, 13.6), (1.25, 15.4), (1.10, 17.8), (1.6, 20.2), (2.3, 22.0)]))], BRONZE, gap=0, a=.75)
    S.cut([P(q) for q in strip(np.array([(-1.85, 20.6), (-1.05, 17.6), (-1.55, 15.0), (-1.1, 12.0)]), [.05, .28, .32, .05], [.05, .28, .32, .05])] + [P(disc((-.62, 27.3), .50, ry=.78))], CREAM, gap=0)
def stick(S, x, y, a, glow=.6):
    """응원봉: 별이 든 둥근 빛 구슬을 왕관꼴 받침이 물고 있다. 굵은 손잡이에 빛 띠. (x, y) = 손"""
    P = lambda q: put(np.asarray(q, float), (x, y), a); c = (0, 14.2); S.cut(P(disc(c, 8.8)), AMBER, gap=0, soft=2.1, a=glow)
    S.cut([P(disc(c, 5.75)), P(curve([(-1.75, -4.8, 1), (1.75, -4.8, 1), (1.85, 5.6, 1), (3.3, 7.3), (5.6, 9.0), (6.2, 12.6, 1), (3.6, 11.0), (0, 13.0, 1), (-3.6, 11.0), (-6.2, 12.6, 1), (-5.6, 9.0), (-3.3, 7.3), (-1.85, 5.6, 1)], 6))], holes=[P([(-1.85, 3.6), (1.85, 3.6), (1.85, 4.5), (-1.85, 4.5)])])
    S.cut(P(disc(c, 5.0)), CREAM, gap=0); S.cut(P(star(c, 3.3)), TROPHY, gap=0); S.cut([P(curve([(-4.9, 9.4), (0, 7.4), (4.9, 9.4), (6.2, 12.6, 1), (4.0, 10.9), (2.3, 10.0), (0, 11.6, 1), (-2.3, 10.0), (-4.0, 10.9), (-6.2, 12.6, 1)], 6))], gap=0)
def fan(S, x, y, hd, kind, dx, a, bow=True, glow=.6):
    """앞줄 관객의 뒷모습. dx = 응원봉을 든 손의 자리, a = 흔드는 각"""
    P = lambda q: put(curve(q), (x, y), 0, hd); sx = 1 if dx > 0 else -1; h_ = A(x + dx - 6.5 * sin(a), y + hd * .98 - 1.6 * (1 - cos(a)) * 4); sh = A(x + sx * hd * .84, y - hd * .80); S.cut(limb([sh, (sh + h_) / 2 + A(sx * hd * .10, -hd * .06), h_], [(0, .23), (1, .19), (2, .15)], .3, s=hd) + [disc(h_, hd * .17)]); stick(S, *h_, a, glow); S.cut([P(BACK[kind]), P(BUST)], fillet=.10 * hd)
    if bow: S.cut([P(q) for q in BOW], gap=GAP * .8)
END = (10, 8, -8, -10)                                                                                    # 응원봉이 멎는 기울기(도): 가운데 사람을 비켜 바깥으로
def rest(t, a=3.14, b=3.80): u = min(max((t - a) / (b - a), 0), 1); return min(t, a) + (b - a) * (u - u * u / 2)         # 마지막 0.6초: 모든 흔들림이 스르르 멎는다
def draw(S, t):
    still = ease(t, 3.14, 3.80); t = rest(t); q = ease(t, 2.12, 2.54); z = 1.08 - .08 * q; vy = ST + (50 - (21 - 10.5 * q)) / z; S.view(75, vy, z); S.floor(ST); HC, HS = 60., 53.; m = moves(t); k = m['lift'] or 0.
    go = (-4.0 * ease(t, .80, 1.06) * (1 - ease(t, 1.40, 1.70)) + 1.5 * ease(t, 1.9, 2.12)) * (1 - ease(t, 2.1, 2.3)); sz = .785 - m['drop']; zb = (.03 - .69 * (1 - ease(t, 1.94, 2.17))) * (1 - k) + (sz + .330) * k; yb = ST - .4 + zb * HC
    if t > TL:                                                                                                 # 상 뒤의 둥근 번짐
        g = ease(t, TL + .10, TL + .30); br = 1 + .02 * sin((t - TL) * 5); c = (75, yb + 18.5)
        for r, f, col, a in ((25., 9., AMBER, .62), (17., 7., AMBER, .55), (11.5, 5., CREAM, .95)): S.cut(disc(c, r * br * (.5 + .5 * g)), col, gap=0, soft=f, a=a * g)
        S.floor(ST)
    def hold(): statue(S, 75, yb); S.floor(ST)
    for x, h, g, w in ((29.5, HS, ST - .1, -1), (121.5, HS, ST - .1, 1), (75, HC, ST - .4, 0)): dancer(S, x + go, g, h, red=w == 0, hold=hold if w == 0 and t > 1.94 else None, **(m if w == 0 else moves(t, w)))
    t > 1.94 and m['lift'] is None and hold()
    S.view(75, 50 + 11 * q, 1.); ch = ease(t, 2.5, 2.7)
    for i, (x, k, dx, hd, bow) in enumerate(((13, 'short', 11.5, 14, 1), (43.5, 'bun', 10.5, 13, 0), (106.5, 'short', -11.5, 14, 1), (137.5, 'bob', -11.5, 13, 0))): w = rad(16) * sin(2 * pi * (t - .05 - .10 * i) / 1.0) * (1 + .3 * ch) * (1 - still) + rad(END[i]) * still; fan(S, x, 11.5 + .6 * sin(t * 6.3 + i), hd, k, dx, w, bow, .60 - .22 * q)
    S.view()
if __name__ == '__main__': play('c04-oscar', DUR, draw)
