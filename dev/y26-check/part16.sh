# Part of plan.sh (PART=part16.sh): three times the first show of a freshly opened file. Does every page come with its turn film? (On 2026-12-30 03:1x page 9 did not: its page had been put to sleep while a film picture was on its way to the graphics card.)
( command -v ffmpeg >/dev/null || brew install ffmpeg >"$tmp/brew2.txt" 2>&1 ); command -v ffmpeg >/dev/null && log 'ffmpeg ready' || log "no ffmpeg: $(tail -2 "$tmp/brew2.txt" | tr '\n' ' ')"
W=/tmp/y26-watch; [ -x $W ] || cc -O2 -o $W "$here/watch.c" 2>"$tmp/cc.txt" || log "no watch: $(grep -m3 error "$tmp/cc.txt" | tr '\n' ' ' | cut -c1-300)"
if [ -x $W ]; then $W "$tmp/on" "$here/hang.sh" "$out" > "$out/watch.txt" 2>&1 & w=$!
else ( while :; do echo "$(date +%H:%M:%S) GPU $(ps -axo pid=,rss=,etime=,time=,comm= | grep 'WebKit[.]GPU' | tr '\n' ' ')"; sleep 1; done ) > "$out/watch.txt" 2>&1 & w=$!; fi
mkfifo "$tmp/keys"; osascript -l JavaScript "$here/keyd.js" < "$tmp/keys" > "$out/keys.txt" 2>&1 & exec 3> "$tmp/keys"; echo 0 >&3
quiet=0; for i in $(seq 1 40); do grep -q ready "$out/keys.txt" && { quiet=1; break; }; sleep .5; done; log "keys: $quiet"
press() { if [ $quiet = 1 ]; then echo "$1" >&3; else osascript -e "tell application \"System Events\" to key code $1"; fi; }
shot() { screencapture -x -t jpg "$out/$1.jpg"; }
turn() { screencapture -x -v -V "$2" "$tmp/$1.mov" >/dev/null 2>&1 & cap=$!; sleep 1.2; press 124; wait $cap; sleep .6; shot "$1"; }
for r in a b c; do
  if [ $r != a ]; then rm -f "$tmp/on"; press 53; sleep 4; osascript -e 'tell application "System Events" to keystroke "w" using command down'; sleep 4; cp "$file" "$tmp/deck-$r.pptm"; open -a "$app" "$tmp/deck-$r.pptm"; sleep 5; ready 2; sleep 2; fi
  log "show $r"; touch "$tmp/on"; ui show >/dev/null; sleep 15; shot "$r-1"; for n in 2 3 4 5 6 7 8 9 10 11 12 13; do turn "$r-$n" 8; done; done
rm -f "$tmp/on"; press 53; sleep 3; exec 3>&-; kill $w; log "the graphics process: $(grep -c 'NEW GPU' "$out/watch.txt") different, $(grep -c HANG "$out/watch.txt") times it hung"
log 'reading the films'
for f in "$tmp"/[abc]-*.mov; do [ -s "$f" ] || continue; b="$(basename "${f%.mov}")"
  ffmpeg -y -loglevel error -ss 1.3 -i "$f" -vf "fps=10,scale=464:-2,tile=6x5" -frames:v 1 -q:v 5 "$out/g-$b.jpg" 2>&1 | tail -1; done
python3 - "$out" <<'P'
import glob, sys
from PIL import Image
for f in glob.glob(sys.argv[1] + '/*.jpg'): Image.open(f).convert('RGB').save(f, 'JPEG', quality=74, optimize=True)
P
log "$(ls "$out" | wc -l | tr -d ' ') files"
