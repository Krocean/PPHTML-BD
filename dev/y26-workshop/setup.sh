#!/bin/bash
# 새 컨테이너에서 한 번: 작업실을 처음과 똑같은 자리에 세운다. 다시 돌려도 괜찮다(작업실의 더 새로운 파일은 덮지 않는다).
#   bash setup.sh            1~3분
set -uo pipefail
H="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; S=/tmp/claude-0/s/062179889096/scratchpad; Y=$S/y26; T0=$(date +%s)
say() { echo "[$(( $(date +%s) - T0 ))초] $*"; }
die() { say "멈췄다: $*"; exit 1; }
mkdir -p "$Y" "$S/tools" || die '자리를 만들지 못했다'
python3 "$H/hand.py" unpack || die '작업실을 풀지 못했다'
cd "$Y" || die '작업실이 없다'

# 1. 소리를 만들고 영화를 굽는 파이썬 (Blender 는 넣지 않는다: 3D 재료가 여기 없다)
if ! bl/bin/python -c 'import numpy' 2>/dev/null; then
  if command -v uv >/dev/null; then uv venv -q --python 3.13 bl && uv pip install -q --python bl/bin/python -r "$H/requirements.txt"
  else python3.13 -m venv bl && bl/bin/python -m pip install -q -r "$H/requirements.txt"; fi || die '파이썬 묶음을 깔지 못했다 (pypi.org 가 열려 있어야 한다)'
fi
say '파이썬 묶음'
command -v ffmpeg >/dev/null || (apt-get update -qq; DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg) >/dev/null 2>&1
enc="$(ffmpeg -hide_banner -encoders 2>/dev/null)"; case "$enc" in *libsvtav1*) ;; *) say '주의: ffmpeg 에 libsvtav1 이 없다. 윈도우용 AV1 을 굽지 못한다';; esac

# 글꼴을 오리는 일은 시스템의 python3 이 한다(deck.mjs → tools/fonts.py)
python3 -c 'import fontTools, brotli, PIL, numpy' 2>/dev/null || python3 -m pip install -q --break-system-packages fonttools brotli pillow numpy >/dev/null 2>&1; python3 -c 'import fontTools, brotli, PIL, numpy' || die '시스템 python3 에 fonttools, brotli, pillow, numpy 를 깔지 못했다'

# 2. 노드 묶음
if [ ! -d "$S/tools/node_modules/esbuild" ]; then cp "$H/node/package.json" "$H/node/package-lock.json" "$S/tools/" && (cd "$S/tools" && npm ci --no-audit --no-fund 2>&1 | tail -3) || die '노드 묶음을 깔지 못했다'; fi
ln -sfn "$S/tools/node_modules" "$Y/tools/node_modules"
[ -d /opt/node22/lib/node_modules/playwright ] || say '주의: /opt/node22/lib/node_modules/playwright 가 없다. 사진 찍는 도구는 전역 playwright 와 크롬이 있어야 한다'
say '노드 묶음'

# 3. 글꼴 (npm 의 자유 글꼴)
python3 - <<'PYFONT' || die '글꼴을 받지 못했다 (registry.npmjs.org 가 열려 있어야 한다)'
import io, os, sys, tarfile, urllib.request
from pathlib import Path
S = '/tmp/claude-0/s/062179889096/scratchpad'; sys.path.insert(0, S + '/y26/tools'); import fonts as F
F.npm_file('@expo-google-fonts/noto-serif-kr'); F.npm_file('pretendard')
F.CACHE = Path(S + '/tools/cache'); F.CACHE.mkdir(parents=True, exist_ok=True); F.npm_file('@noonnu/nanum-barun-gothic')
pen = S + '/y26/tools/cache/npm_pen'
if not os.path.exists(pen + '/package'):
    os.makedirs(pen, exist_ok=True); tarfile.open(fileobj=io.BytesIO(urllib.request.urlopen('https://registry.npmjs.org/@expo-google-fonts/nanum-pen-script/-/nanum-pen-script-0.4.0.tgz', timeout=60).read())).extractall(pen, filter='data')
PYFONT
say '글꼴'

# 4. 빠른 C 조각 (그림자극을 다시 오릴 때)
[ -f k/rast2.so ] || gcc -O3 -march=native -ffast-math -fno-finite-math-only -shared -fPIC -o k/rast2.so k/rast2.c -lm 2>/dev/null
[ -f k/cut.so ] || gcc -O3 -march=native -ffast-math -shared -fPIC -o k/cut.so k/cut.c -lm 2>/dev/null
[ -f k/rast2.so ] && [ -f k/cut.so ] || say '주의: C 조각이 지어지지 않았다(그림자극을 다시 오릴 때만 필요하다)'

# 5. 정말 되는지
(cd tools && node deck.mjs build ../deck) 2>&1 | tail -4 || die '덱이 지어지지 않는다'
[ -s deck/index.html ] || die '덱이 지어지지 않았다'
say '덱을 지었다'
say '다 됐다. 이어하기.md 의 2번부터.'
