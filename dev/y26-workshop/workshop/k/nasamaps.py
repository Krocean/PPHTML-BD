"""nasamaps.py: 달과 지구의 겉모습 지도 넷(scenes/p05/moon-color.jpg, moon-lola.jpg, moon-m0.png, earth.jpg)이 없으면 만든다(1분). 4장과 5장으로 가는 영화(t04, t05)가 묶을 때 쓴다.   P k/nasamaps.py
  npm 의 공개 묶음에 든 NASA 공공영역 그림: globe.gl 2.46.2 의 예제(LROC WAC, LOLA), three-globe 2.45.7 의 예제(Blue Marble)"""
import io, os, sys, tarfile, urllib.request, numpy as np, cv2
Y = '/tmp/claude-0/s/062179889096/scratchpad/y26'; D = Y + '/scenes/p05/'; sys.path.insert(0, Y + '/scenes')
def pick(url, *names):
    t = tarfile.open(fileobj=io.BytesIO(urllib.request.urlopen(url, timeout=120).read())); return [t.extractfile('package/example/' + n).read() for n in names]
if not (os.path.exists(D + 'moon-color.jpg') and os.path.exists(D + 'moon-lola.jpg')):
    for n, b in zip(('moon-color.jpg', 'moon-lola.jpg'), pick('https://registry.npmjs.org/globe.gl/-/globe.gl-2.46.2.tgz', 'moon-landing-sites/lunar_surface.jpg', 'moon-landing-sites/lunar_bumpmap.jpg')): open(D + n, 'wb').write(b)
if not os.path.exists(D + 'earth.jpg'):
    b, = pick('https://registry.npmjs.org/three-globe/-/three-globe-2.45.7.tgz', 'img/earth-blue-marble.jpg'); cv2.imwrite(D + 'earth.jpg', cv2.resize(cv2.imdecode(np.frombuffer(b, np.uint8), 1), (1024, 512), interpolation=cv2.INTER_AREA), [1, 95])
if not os.path.exists(D + 'moon-m0.png'): import moon; moon.bake()
print({n: os.path.getsize(D + n) for n in ('moon-color.jpg', 'moon-lola.jpg', 'moon-m0.png', 'earth.jpg')})
