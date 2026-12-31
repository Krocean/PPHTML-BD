"""2월의 새긴 말에서 '일' 과 '났' 을 또렷하게 다시 쓴다: 이응은 닫힌 고리로 크게, 쌍시옷은 둘로 떼어서(심사: '실', '뭉개진 덩어리' 로 읽혔다). words.png 를 고쳐 쓴다. 획(ST)은 deck/.build/ink3.py 와 letters.py 도 쓴다"""
import numpy as np, cv2, os
H = os.path.dirname(os.path.abspath(__file__)); Y = '/tmp/claude-0/s/062179889096/scratchpad/y26/'
def smooth(p, n=60):
    p = np.array(p, float); 
    if len(p) == 2: return np.linspace(p[0], p[1], n)
    q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(1, len(q) - 2):
        t = np.linspace(0, 1, n, endpoint=i == len(q) - 3)[:, None]; a, b, c, d = q[i - 1:i + 3]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.concatenate(o)
ring = lambda x, y, a, b, s=-1.9, e=4.55, n=26: [(x + a * np.cos(w), y + b * np.sin(w)) for w in np.linspace(s, e, n)]
# 획 하나 = (붓길, 처음 굵기, 끝 굵기). 화소는 words.png
IL = [(ring(112, 622, 84, 98)[::-1], 50, 46), ([(352, 446), (334, 560), (312, 770)], 62, 54), ([(116, 852), (220, 850), (338, 836)], 46, 46), ([(334, 840), (330, 890), (322, 938)], 46, 46), ([(322, 940), (230, 948), (132, 956)], 46, 46), ([(130, 958), (124, 1000), (126, 1052)], 46, 46), ([(126, 1054), (230, 1056), (362, 1034)], 46, 40)]
NA = [([(990, 496), (978, 590), (966, 708), (1040, 702), (1140, 676)], 58, 40), ([(1264, 470), (1248, 600), (1232, 776)], 62, 54), ([(1244, 628), (1320, 618), (1400, 606)], 46, 34), ([(1064, 806), (1030, 900), (962, 1050)], 50, 40), ([(1036, 896), (1080, 950), (1132, 1010)], 44, 36), ([(1282, 822), (1246, 920), (1180, 1076)], 50, 40), ([(1252, 906), (1320, 968), (1408, 1036)], 44, 34)]
if __name__ == '__main__':
    A = cv2.imread(Y + 'ship/src/p03-words.before-r4.png', 0); A[452:, :404] = 0; A[452:, 914:1424] = 0; rg = np.random.default_rng(3); B = np.zeros_like(A)
    for L in (IL, NA):
        for p, w0, w1 in L:
            q = smooth(p); n = len(q); k = np.linspace(0, 1, n); w = w0 + (w1 - w0) * k; w = w * (1 + .07 * np.interp(k, np.linspace(0, 1, 9), rg.uniform(-1, 1, 9)))
            for (x, y), r in zip(q, w): cv2.circle(B, (int(round(x * 16)), int(round(y * 16))), int(r * 8), 255, -1, cv2.LINE_AA, 4)
    N = cv2.GaussianBlur(rg.normal(0, 1, B.shape).astype(np.float32), (0, 0), 7.); N /= N.std(); B = np.where(cv2.GaussianBlur(B.astype(np.float32), (0, 0), 6.) + 26 * N > 122, 255, 0).astype(np.uint8); B = cv2.GaussianBlur(B, (0, 0), 1.)      # 가장자리를 다른 글자처럼 거칠게
    A = np.maximum(A, B); cv2.imwrite(H + '/words.png', A); cv2.imwrite(Y + 'look/words2.png', cv2.resize(A, None, fx=.6, fy=.6, interpolation=cv2.INTER_AREA)); print(A.shape)
