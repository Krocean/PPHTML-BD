"""등이 한 칸(30도) 도는 되풀이 66장. 각도가 고르다: f번째 장 = -30도 * f / 66. 웹이 박자에 맞춰 장 번호를 고른다.
  python l13.py            빠른 시험        python l13.py --panels     film/l13-panels.json 만 다시 쓴다(그리지 않는다)"""
import sys, os, json, math; sys.path[:0] = ['/tmp/claude-0/s/062179889096/scratchpad/y26/' + d for d in ('k', 'assets', 'scenes/p13')]
import film as FL, k26 as K, lantern as M, numpy as np
FR = 66; DUR = FR / 60; STEP = 2 * np.pi / 12; CUES = []
def angle(t): return -STEP * t / DUR
def pose(S, t): M.pose(S, 0.); M.turn(S, angle(t)); M.burn(S, 1.)
SHOTS = {'turn': dict(scene='p13', module='lantern', t=(0, DUR), pose=pose, blur=0)}
def panels(out='/tmp/claude-0/s/062179889096/scratchpad/y26/film/l13-panels.json'):
    """장마다 정면 쪽 다섯 칸의 네 귀퉁이(1280x720 px). i = 첫 장의 정면 칸에서 오른쪽으로 몇 번째 칸인가(-왼쪽). face = 얼마나 정면인가(1 정면, 0 옆)"""
    K.start(320, 180, 1); K.camera(**{**M.CAM, 'fstop': None}); cam = np.array(M.CAM['loc']); F = []
    for f in range(FR + 1):
        q = M.panels(-STEP * f / FR); L = []
        for j in range(12): c = q[j].mean(0); e1, e2 = q[j][1] - q[j][0], q[j][3] - q[j][0]; n = np.cross(e2, e1); n /= np.linalg.norm(n); v = cam - c; v /= np.linalg.norm(v); L.append((float(n @ v), j if j <= 6 else j - 12, K.px(q[j])[0]))
        L = sorted(sorted(L, key=lambda x: -x[0])[:5], key=lambda x: x[1]); F.append([dict(i=i, face=round(g, 3), q=[[round(float(a), 2), round(float(b), 2)] for a, b in p]) for g, i, p in L])
    json.dump(dict(w=1280, h=720, frames=FR, order='왼위 오위 오아래 왼아래', flame=[round(float(v), 1) for v in K.px([M.flame_at()])[0][0]], circle=M.CIRCLE, px=F[:FR]), open(out, 'w'), ensure_ascii=False, separators=(',', ':')); a, b = F[0], F[FR]; print(out, os.path.getsize(out), '바이트, 정면 칸', a[2], ' 이음매 어긋남 px', max(abs(np.array(x['q']) - np.array(y['q'])).max() for x, y in zip(a, b)))
if __name__ == '__main__':
    if '--panels' in sys.argv: panels()
    else: FL.main(globals())
