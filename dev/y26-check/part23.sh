# Part of plan.sh (PART=part23.sh): part22.sh with a guard (on macOS 26 screencapture did not come back once, and the whole hour was gone), a picture every two seconds beside every film, and the last page whole in the first round.
# files against each other on one and the same Mac, in turn. AB="name=file name=file": every one is opened afresh, walked through (6.2 s a slide, filmed), closed, and all of that three times round.
# load.txt: every two seconds how busy the computer is, and who makes it so.
( command -v ffmpeg >/dev/null || brew install ffmpeg >"$tmp/brew2.txt" 2>&1 ); command -v ffmpeg >/dev/null && log 'ffmpeg ready' || log "no ffmpeg: $(tail -2 "$tmp/brew2.txt" | tr '\n' ' ')"
( while :; do echo "$(date +%H:%M:%S) $(sysctl -n vm.loadavg) $(ps -Aceo pcpu=,comm= -r | head -8 | awk '{c=$1; $1=""; printf "%s%s; ", c, $0}')"; sleep 2; done ) > "$out/load.txt" 2>&1 & w=$!
mkfifo "$tmp/keys"; osascript -l JavaScript "$here/keyd.js" < "$tmp/keys" > "$out/keys.txt" 2>&1 & exec 3> "$tmp/keys"; echo 0 >&3
quiet=0; for i in $(seq 1 40); do grep -q ready "$out/keys.txt" && { quiet=1; break; }; sleep .5; done; log "keys: $quiet"
press() { if [ $quiet = 1 ]; then echo "$1" >&3; else osascript -e "tell application \"System Events\" to key code $1"; fi; }
most() { perl -e "alarm shift; exec @ARGV" "$@"; }   # most seconds command: no longer than that
shot() { most 12 screencapture -x -t jpg "$out/$1.jpg"; }
film() { most $(( $2 + 25 )) screencapture -x -v -V "$2" "$tmp/$1.mov" >/dev/null 2>&1 & cap=$!; }
beside() { local t0=$(date +%s) i=0; while [ $(( $(date +%s) - t0 )) -lt "$2" ]; do i=$((i + 1)); most 8 screencapture -x -t jpg "$out/$1-$(printf %02d $i)-$(( $(date +%s) - t0 )).jpg"; sleep 1.6; done; }
# a Mac that was made a minute ago is busy with itself: wait until it is quiet (CALM: how many times five seconds at the most)
for i in $(seq 1 ${CALM:-0}); do sysctl -n vm.loadavg | awk -v most=${LOAD:-5} '{exit !($2 < most)}' && break; sleep 5; done; log "load $(sysctl -n vm.loadavg)"
for r in ${ROUNDS:-1 2 3}; do for ab in $AB; do b="${ab%%=*}$r"; f="${ab#*=}"
  cp "$f" "$tmp/$b.pptm"; osascript -e 'tell application "System Events" to keystroke "w" using command down'; sleep 3; open -a "$app" "$tmp/$b.pptm"; sleep 5; ready 3; sleep 8
  log "round $b: $f, load $(sysctl -n vm.loadavg)"; [ -n "${EAR:-}" ] && echo "ear $b $(python3 -c 'import time; print(time.time())')" >> "$out/ear.txt"; echo "film $b $(python3 -c 'import datetime; print(datetime.datetime.now(datetime.timezone.utc).isoformat())')" >> "$out/keys.txt"
  [ -n "${EAR:-}" ] && { most $(( ${LEN:-82} + 20 )) ffmpeg -y -loglevel error -f avfoundation -i ":$EAR" -t ${LEN:-82} -ac 2 -c:a aac -b:a 128k "$out/$b.m4a" > "$out/$b-mic.txt" 2>&1 & }   # (what comes out of the loudspeaker)
  film "$b" ${LEN:-82}; [ $r = 1 ] && [ -z "${QUIET:-}" ] && { beside "$b" ${LEN:-82} & bes=$!; } || bes=; sleep 1; ui show >/dev/null; sleep 10; for n in $(seq 2 ${TO:-12}); do press 124; sleep ${PACE:-6.2}; done; echo "born $b $(stat -f %FB "$tmp/$b.mov" 2>/dev/null)" >> "$out/keys.txt"; wait $cap; log "the film of $b: $(stat -f %z "$tmp/$b.mov" 2>/dev/null || echo none) bytes"; [ -n "$bes" ] && wait $bes; shot "$b-end"; if [ "$b" = new1 ]; then for i in $(seq 1 16); do sleep 4; shot "$b-last-$(printf %02d $i)"; done; fi; press 53; sleep 3
done; done
exec 3>&-; kill $w; log 'reading the films'
for f in "$tmp"/*.mov; do b="$(basename "${f%.mov}")"; ffmpeg -y -loglevel error -i "$f" -vf 'scale=640:-2,fps=30' -an -c:v libx264 -crf 30 -preset veryfast "$out/$b.mp4"; done
python3 - "$out" <<'P'
import glob, sys
from PIL import Image
for f in glob.glob(sys.argv[1] + '/*.jpg'):
    try: i = Image.open(f).convert('RGB'); i.thumbnail((1280, 1280)); i.save(f, 'JPEG', quality=72, optimize=True)
    except Exception as e: print(f, e)
P
log "$(ls "$out" | wc -l | tr -d ' ') files"
