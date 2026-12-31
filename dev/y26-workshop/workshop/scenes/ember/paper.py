"""종이 그림자극의 색종이 표(k/cut.py 가 읽는다). 규칙은 위에서부터, (물건/물감 이름의 정규식, 종이).
종이: None = 지운다, 0. = 검은 종이, .3 = 얇은 종이(비침), (r,g,b) = 비치는 색종이, 'col' = 제 색의 색종이, 'glow' = 구멍(빛)
OPT: gap(틈이 나는 깊이), line(틈 굵기), seam(물감 경계의 가는 틈), haze(먼 것이 옅어지는 만큼), same(서로 틈을 내지 않는 무리)
NIGHT: 때 -> 밤 종이의 색(없으면 환한 종이). POSE: 자세 뒤에 더 할 일. MAKE: 처음에 한 번 더 만들 물건. AFTER: 다 오린 그림을 손보는 일"""
RED, DEEP, GOLD, ORANGE, AMBER = (.88, .055, .03), (.42, .02, .015), (1., .58, .07), (1., .30, .03), (1., .66, .26)
GREEN, LEAF, BLUE, SEA, SKY = (.36, .66, .09), (.16, .40, .10), (.08, .25, .74), (.16, .44, .56), (.42, .70, .86)
YELLOW, CREAM, BROWN, PINK, PALE, STEAM, ICE = (1., .76, .10), (1., .86, .60), (.24, .085, .022), (1., .26, .32), (.80, .70, .56), (.74, .56, .36), (.80, .88, .96)
ALL = []
NORIM = r'^(steam|heat|arc|sea|beam|torch|ray\d?|burst|mini|puff|dust|drop|rain|big/|rip|spl|sweat|bub/|bubs|bang|dash|sw|line|ln|crumb|bits|ropes|grains|straw|win|lamp f|circ|mid|eye|grass|turf|ground)'      # 테를 두르지 않는 것: 빛, 김, 물, 가는 줄
DARK, NAVY, WINE, TOAST = (.085, .030, .012), (.050, .085, .30), (.30, .05, .05), (.86, .40, .09)
lamp = lambda on, off=DARK, k=.4: lambda p: on if p[3].max() > k else off      # 켜져 있을 때와 꺼졌을 때
fade = lambda how, k=.35: lambda p: how if p[3].max() > k else None              # 빛이 스러지면 없어진다
COASTER = [('^ca', RED), ('^up/', RED), ('^dn/', BLUE), ('actor-scarf', RED)]
TAN = (.66, .27, .085)
GYARU = [('gyaru-skin', TAN), ('gyaru-shoes', (.30, .09, .03)), ('gyaru-hai', GOLD), ('gyaru-(scarf|bag)|^nail', PINK), ('gyaru-bottom', BLUE), ('gyaru-(top|white)', CREAM), ('gyaru-gold', YELLOW), ('^big[rl].*/big[rl]-[12]', CREAM), ('^big[rl]', TAN), ('^sea', SEA)]
PAPER = {
    'c02-dujjonku': [('^(skin|dough|bits)/', BROWN), ('^(fill|hair|ropes)/', GREEN), ('^mallow/', CREAM), ('hand-2', DEEP)],
    'c02-jorim': [('^steam/', STEAM), ('^(stew|food)/', ORANGE), ('^pot/', (.50, .15, .03)), ('^cup/', GREEN), ('hat/', CREAM), ('apron', DEEP)],
    'c02-coaster': COASTER, 'c04-coaster': COASTER, 'c07-coaster': COASTER, 'c12-coaster': COASTER,
    'c03-fall': [('^board/', ORANGE), ('^(burst)/', ICE), ('^floor/', (.62, .70, .80)), ('^medal/', YELLOW), ('^band/', RED), ('^goggle/', 'glow'), ('^grains/', 'glow'), ('actor-bag', YELLOW)],
    'c03-coins': [('^(coins|hero)/(rim|relief)', YELLOW), ('^(coins|hero)/field', (.95, .44, .04)), ('^mound/', (.62, .26, .03)), ('^screen/', 'glow')],
    'c03-king': [('king-top', RED), ('king-gold', YELLOW), ('^tis', 'glow'), ('^box/', (.26, .07, .03))],
    'c04-dino': [('^(blob|mini)', RED), ('^dust', PALE)],
    'c04-oscar': [('^box/', RED), ('stick', 'glow'), (r'dan\d-(top|bottom)', (1., .64, .20)), (r'dan\d-(white|trim)', (1., .90, .70))],
    'c05-wolf': [('^(beam|torch)', 'glow'), ('^(back)/', AMBER), ('^(dark|side)/', AMBER), ('^straw/', GOLD), ('^eye', 'glow'), ('^(win|lamp)', 'glow'), ('^denroof/', DEEP)],
    'c05-toilet': [('^drop', SKY), ('^label/', CREAM), ('^glass/', BROWN), ('^cap/', CREAM), ('^(seat|lid)/', SEA), ('actor-top', ORANGE), ('actor-white', CREAM), ('actor-gold', YELLOW)],
    'c06-yaho': [('^arc', fade(ORANGE))] + GYARU + [('^stack/', ORANGE), ('^crane/', RED), ('^hull/', RED), ('^(cabin|mast)/', CREAM)],
    'c06-vest': [('^roll', RED), ('^(ring|core)/', 'glow'), ('^box/', lambda p: RED if p[2][1] < .25 else AMBER), ('^chip/', 'glow'), ('^core/', 'glow'), ('^(roll|ring)/', RED)],
    'c06-palm': [('^palm/', GOLD), ('^carpet/', RED)],
    'c07-goal': [(r'c\d+-(top|bottom|bag)', RED), ('pl-(top|bottom|bag)', RED), ('^fb/fb0', CREAM), ('^steam/', STEAM), ('^towel/towel0', CREAM), ('^towel/towel1', SKY)],
    'c07-pray': [(r'p\d-(top|bottom|bag)', RED), ('^lamp', lamp((1., .72, .20))), ('^scr/', LEAF), ('^(circ|mid)/', 'glow')],
    'c07-para': GYARU + [('pal-skin', TAN), ('pal-top', GREEN), ('pal-trim', CREAM), ('^rod/', GOLD)],
    'c08-bath': [('^B/B-top', lambda p: RED if p[2][1] < .3 else 0.), ('^M/M-top', SKY), ('^M/M-(white|scarf)', CREAM), ('^tub/', GOLD), ('^(foam|hat|puff)/', CREAM), ('^(bub|drop)/', SKY), ('^grass/', LEAF)],
    'c08-five': [('^(pearl|crown|ray|bang)', GOLD), ('^digit', 'glow'), ('^rim/', GOLD), ('^box/', DARK), ('pj0-(top|bag|trim)', ORANGE), ('pj1-(top|bag|trim)', BLUE), ('pj2-(top|bag|trim)', YELLOW), ('pj3-(top|bag|trim)', RED), ('pj4-(top|bag|trim)', GREEN)],
    'c08-half': [('^(row|oar|step)', None), (r'^d\d/d\d-(top|bottom)', RED), ('^line/', 'glow'), ('^turf/t1', (.10, .28, .06)), ('^turf/t2', (.16, .38, .08)), ('^side/', (.05, .14, .03))],
    'c09-sun': [('^can', 'col'), ('^heat/', ORANGE), ('^sweat/', SKY)],
    'c09-run': [('^flag/', 'raw'), ('^pole/', GOLD)],
    'c09-rain': [('^(big|rain|rip|spl)/', SKY), ('^ground/', (.40, .17, .05)), ('^sprout/', GREEN), ('hat', GOLD)],
    'c10-fire': [('^(burst|mini)', 'col'), ('^screen/', (.16, .08, .09))],
    'c10-quit': [('^(lintel|jamb)/', None), ('^door/', (.13, .36, .30)), ('^panel/', (.06, .19, .16)), ('^knob', YELLOW), ('^mic head', PALE), ('^envelope/', CREAM), ('^(bang|line|photo)', 'glow'), ('scarf', RED), ('page', PALE), ('^top/', 0.)],
    'c10-rest': [('sofa|cush', (.10, .30, .24)), ('^cloth', 'col'), ('^(body|rib)/', ORANGE), ('^(bang|dash|sw)', PALE), ('^rug/', DEEP), ('^btn', RED), ('runner-top', RED)],
    'c11-coin': [('^(gap|pool)/', None), ('^heart', RED), ('^num/', 0.), ('^coin/', CREAM), (r'^coins\d?/[sc]r', CREAM), ('^coins', (.80, .50, .12)), ('^note', (.13, .40, .70)), (r'^face\d/', CREAM), ('^(bang|hi|star|ray)', 'glow'), ('^(cheese)/', YELLOW), ('^pep', RED), ('^stripe/', RED), ('^(base|flap|top)/cream', CREAM), ('^steam', STEAM), ('^(rim|zip|lip)', SKY), ('actor-cube', ORANGE), ('^knob/', YELLOW), ('^leaf/', (.05, .20, .16)), ('^film/', None)],
    'c11-gotgam': [('^gam/', ORANGE), ('^old/', (.62, .14, .02)), ('^(puff|bang|many)', CREAM), ('^(bubble|face|dial|bulb|screen|phone)/', 'glow'), ('towel', SKY), ('late-(top|bottom)', PINK), ('friend-top', LEAF), ('^glass/', AMBER)],
    'c11-ham': [('^fork/', PALE), ('^rind/', (.70, .06, .10)), ('^slice/', PINK), ('^fatd/', CREAM), ('^(cans|curl|open)/(can|lid)', GOLD), ('^(cans|curl|open)/rim', CREAM), ('/ham|^meat', PINK), ('^fat/', CREAM), ('^crown/', YELLOW)],
    'c12-gate': [('^lamp0/', lamp((1., .06, .03), WINE, 1.)), ('^lamp1/', lamp((.05, .22, 1.), NAVY, 1.)), ('^ray0', fade((1., .16, .08), 1.)), ('^ray1', fade((.12, .34, 1.), 1.)), ('^lamp f/', 'glow'), ('^(body|cabin|bonnet|boot|door)/white', CREAM), ('/white$', CREAM), ('^stripe/', BLUE), ('^stripe2/', YELLOW), ('/glass$', (.20, .30, .40)), ('/chrome$', PALE), ('^pillar/', (.34, .13, .05)), ('^(foot|cap|ball)/', PALE), ('/iron$', (.05, .11, .09)), ('^puff', PALE), ('actor-top', lambda p: BLUE if p[5].endswith('.001') else GREEN if p[5].endswith('.002') else RED), ('actor-(bag|scarf)', YELLOW), ('glove', CREAM), ('^(crown|visor|badge|band)/', NAVY)],
    'c12-banana': [('banana$', YELLOW), ('/flesh', CREAM), ('^(eye|chest|lamp)', 'glow'), ('^hand/arm', RED)],
    'c12-catch': [('^box/', (.40, .16, .05)), ('^mask/', DARK), (r'mate\d-(top|bag)', BLUE), ('old-(top|bottom)', CREAM), ('old-bag', BLUE)],
    'c13-toast': [('^gold/', TOAST), ('^crust/', (.56, .20, .04)), ('^mark/', (.40, .13, .03)), ('^crumb/', (1., .80, .46)), ('awning red', RED), ('awning white', CREAM), ('^griddle/', .0), ('^(cuff)/', BLUE), ('^bottle/', RED), ('^ring/dish', BLUE), ('^line/', .0), ('^(jam|sauce)/', RED), ('^dish/', CREAM), ('^(slip|paper)/', CREAM), ('^band/', RED), ('^steam', STEAM)],
}
OPT = {'c09-run': dict(haze=.3), 'c02-jorim': dict(same=('^hat/',)), 'c03-fall': dict(same=('^(floor|burst)/',)), 'c02-dujjonku': dict(gap=.30, same=('^(skin|dough|bits)/', '^(fill|hair|ropes)/')), 'c03-coins': dict(line=4.), 'c08-half': dict(haze=.2), 'c10-fire': dict(same=('^(burst|mini)',))}
import numpy as np
def _wolf(t, w, h): return (.10, .125, .26) if 1.30 <= t < 2.62 else None
def _heat(t, w, h):
    """숨막히는 더위: 종이가 달아오르고 커다란 해가 사람들 뒤에 걸린다. 양산이 다 펴지면 해가 식는다"""
    x, y = np.meshgrid(np.arange(w, dtype=np.float32) / h, np.arange(h, dtype=np.float32) / h); k = np.clip((t - 2.1) / .5, 0, 1); k = k * k * (3 - 2 * k); R = 1.02 + .02 * np.sin(t * 5); d = np.hypot(x - w / h * .5, y - 1.10 - .10 * k); a = np.clip((R - d) * h / 3, 0, 1)[..., None]
    sky = np.array([1., .74, .40], np.float32) * (1 - k) + np.array([1., .90, .70], np.float32) * k; sun = np.array([.98, .20, .03], np.float32) * (1 - k) + np.array([1., .56, .14], np.float32) * k; return np.float32(sky * (1 - a) + sun * a)
def _dusk(c): return lambda t, w, h: c
def _fire(t, w, h):
    """불꽃 축제의 밤: 위는 짙은 자주, 아래는 강 건너 도시의 불빛(검은 머리와 휴대폰이 또렷하다). 불꽃이 터지면 그 둘레의 종이가 함께 물든다"""
    k0 = 640 / w; x, y = np.meshgrid(np.arange(w, dtype=np.float32) * k0, np.arange(h, dtype=np.float32) * k0); X, Z, g = (x - 320) / 190, 2.25 - (y - 480) / 190, y / 960; sm = lambda q: np.clip(q, 0, 1) ** 2 * (3 - 2 * np.clip(q, 0, 1)); c = lambda *v: np.array(v, np.float32)
    m1, m2 = sm(g / .60)[..., None], sm((g - .56) / .30)[..., None]; L = (c(.040, .030, .085) * (1 - m1) + c(.115, .060, .105) * m1) * (1 - m2) + c(.86, .52, .24) * m2
    for i, (cx, cz, R, T, col) in enumerate(((-.62, 3.18, .80, .12, (1., .20, .16)), (.72, 2.92, .74, .82, (.34, .80, .30)), (.06, 3.42, 1.22, 1.55, (1., .56, .16)))):
        a = t - T
        if a > 0: k = (1 - np.exp(-a * 9)) * (np.exp(-a * 1.7) if i < 2 else .45 + .55 * np.exp(-a * 1.4)); d = np.hypot(X - cx, Z - cz) / R; L = L + c(*col) * (.50 * k * np.exp(-(d / .80) ** 2))[..., None]
    return np.minimum(L, .92)
NIGHT = {'c10-fire': _fire, 'c05-wolf': _wolf, 'c09-sun': _heat, 'c09-run': _dusk((.98, .66, .30))}
