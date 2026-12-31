"""훈민정음 스물여덟 글자를 곧은 선과 동그라미로만 그린다(1446년의 처음 글자꼴: 획 끝이 곧고 굵기가 고르다)."""
import numpy as np, math
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
ORDER = 'ㄱㅋㆁㄷㅌㄴㅂㅍㅁㅈㅊㅅㆆㅎㅇㄹㅿㆍㅡㅣㅗㅏㅜㅓㅛㅑㅠㅕ'
SW = .135                                                          # 획의 굵기 (글자 상자 한 변 = 1)
def L(*p, w=SW): return LineString(p).buffer(w / 2, cap_style=2, join_style=2, mitre_limit=8)
def ring(x, y, r, w=SW): return Point(x, y).buffer(r + w / 2, 96).difference(Point(x, y).buffer(r - w / 2, 96))
def dot(x, y, r=.105): return Point(x, y).buffer(r, 64)
def glyph(c):
    """가운데가 (0,0), 크기 1 안쪽"""
    a, h = .40, SW / 2; U = unary_union
    if c == 'ㄱ': return L((-a, .38), (.36, .38), (.36, -.44))
    if c == 'ㅋ': return U([L((-a, .38), (.36, .38), (.36, -.44)), L((-a, .02), (.36, .02))])
    if c == 'ㆁ': return U([ring(0, -.10, .31), L((0, .20), (0, .52))])
    if c == 'ㄷ': return U([L((-.44, .38), (.42, .38)), L((-.33, .38), (-.33, -.38), (.42, -.38))])
    if c == 'ㅌ': return U([L((-.44, .38), (.42, .38)), L((-.33, .38), (-.33, -.38), (.42, -.38)), L((-.33, .0), (.42, .0))])
    if c == 'ㄴ': return L((-.36, .44), (-.36, -.38), (.42, -.38))
    if c == 'ㅂ': return U([L((-.34, .46), (-.34, -.38), (.34, -.38), (.34, .46)), L((-.34, .06), (.34, .06))])
    if c == 'ㅍ': return U([L((-.46, .36), (.46, .36)), L((-.46, -.36), (.46, -.36)), L((-.18, .36), (-.18, -.36)), L((.18, .36), (.18, -.36))])
    if c == 'ㅁ': return box(-.40, -.40, .40, .40).difference(box(-.40 + SW, -.40 + SW, .40 - SW, .40 - SW))
    leg = lambda y0, y1, x=.42: U([L((h * .35, y0 + .06), (-x, y1)), L((-h * .35, y0 + .06), (x, y1))]).intersection(box(-1, y1 + .02, 1, y0))
    if c == 'ㅅ': return leg(.44, -.46)
    if c == 'ㅈ': return U([L((-.42, .38), (.42, .38)), leg(.38, -.46)])
    if c == 'ㅊ': return U([L((-.42, .24), (.42, .24)), leg(.24, -.48, .40), L((0, .24), (0, .52))])
    if c == 'ㆆ': return U([L((-.42, .40), (.42, .40)), ring(0, -.13, .30)])
    if c == 'ㅎ': return U([L((-.42, .26), (.42, .26)), ring(0, -.22, .25), L((0, .26), (0, .52))])
    if c == 'ㅇ': return ring(0, 0, .37)
    if c == 'ㄹ': return U([L((-.40, .40), (.36, .40), (.36, .0), (-.36, .0), (-.36, -.40), (.42, -.40))])
    if c == 'ㅿ': t = LineString([(0, .44), (-.46, -.38), (.46, -.38), (0, .44)]); p = __import__('shapely').geometry.Polygon(t.coords); return p.buffer(h, join_style=2, mitre_limit=4).difference(p.buffer(-h, join_style=2, mitre_limit=4))
    if c == 'ㆍ': return dot(0, 0, .15)
    if c == 'ㅡ': return L((-.46, 0), (.46, 0))
    if c == 'ㅣ': return L((0, .46), (0, -.46))
    g = .07
    if c == 'ㅗ': return U([L((-.46, -.18), (.46, -.18)), dot(0, -.18 + h + .105 + g)])
    if c == 'ㅜ': return U([L((-.46, .18), (.46, .18)), dot(0, .18 - h - .105 - g)])
    if c == 'ㅏ': return U([L((-.14, .46), (-.14, -.46)), dot(-.14 + h + .105 + g, 0)])
    if c == 'ㅓ': return U([L((.14, .46), (.14, -.46)), dot(.14 - h - .105 - g, 0)])
    if c == 'ㅛ': return U([L((-.46, -.18), (.46, -.18)), dot(-.20, -.18 + h + .105 + g), dot(.20, -.18 + h + .105 + g)])
    if c == 'ㅠ': return U([L((-.46, .18), (.46, .18)), dot(-.20, .18 - h - .105 - g), dot(.20, .18 - h - .105 - g)])
    if c == 'ㅑ': return U([L((-.14, .46), (-.14, -.46)), dot(-.14 + h + .105 + g, .20), dot(-.14 + h + .105 + g, -.20)])
    if c == 'ㅕ': return U([L((.14, .46), (.14, -.46)), dot(.14 - h - .105 - g, .20), dot(.14 - h - .105 - g, -.20)])
def band(px=128, h=5.2, mid=17.4, size=2.7):
    """고리를 편 띠의 새김 깊이 0..1. (행 = 안쪽 -> 바깥쪽, 열 = 각도). 한 글자 칸 = px 열 x 28. 맨 위에서 시작해 시계 방향"""
    import cv2; cw = 2 * math.pi * mid / 28; W, H = px * 28, int(round(px * h / cw)); ss = 4; m = np.zeros((H * ss, W * ss), np.uint8); k = px * ss / cw
    for i, c in enumerate(ORDER):
        g = glyph(c); cx = (i + .5) * px * ss; cy = H * ss / 2
        for q in (g.geoms if hasattr(g, 'geoms') else [g]):
            f = lambda r: np.array([[cx + x * size * k, cy + y * size * k] for x, y in r.coords]).round().astype(np.int32); cv2.fillPoly(m, [f(q.exterior)], 255, cv2.LINE_AA); [cv2.fillPoly(m, [f(r)], 0, cv2.LINE_AA) for r in q.interiors]
    return cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
if __name__ == '__main__':
    import cv2, sys; m = band(96)[::-1]; h, w = m.shape; cv2.imwrite(sys.argv[1], (255 - 230 * np.concatenate([m[:, i * w // 4:(i + 1) * w // 4] for i in range(4)], 0)).astype(np.uint8))
