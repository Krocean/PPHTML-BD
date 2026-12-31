# Part of plan.sh (PART=part21.sh): part20.sh, and at the end the deck opened once more by somebody who turns every two seconds. part20.sh: part19.sh, and at the end a show in which the propeller of page 6 is touched. the start of a freshly opened show filmed from before the first picture, every turn filmed, the last page filmed whole; then the deck is opened again and turned quickly (3.6 s a slide).
( command -v ffmpeg >/dev/null || brew install ffmpeg >"$tmp/brew2.txt" 2>&1 ); command -v ffmpeg >/dev/null && log 'ffmpeg ready' || log "no ffmpeg: $(tail -2 "$tmp/brew2.txt" | tr '\n' ' ')"
W=/tmp/y26-watch; [ -x $W ] || cc -O2 -o $W "$here/watch.c" 2>"$tmp/cc.txt" || log "no watch: $(grep -m3 error "$tmp/cc.txt" | tr '\n' ' ' | cut -c1-300)"
if [ -x $W ]; then $W "$tmp/on" "$here/hang.sh" "$out" > "$out/watch.txt" 2>&1 & w=$!
else ( while :; do echo "$(date +%H:%M:%S) GPU $(ps -axo pid=,rss=,etime=,time=,comm= | grep 'WebKit[.]GPU' | tr '\n' ' ')"; sleep 1; done ) > "$out/watch.txt" 2>&1 & w=$!; fi
mkfifo "$tmp/keys"; osascript -l JavaScript "$here/keyd.js" < "$tmp/keys" > "$out/keys.txt" 2>&1 & exec 3> "$tmp/keys"; echo 0 >&3
quiet=0; for i in $(seq 1 40); do grep -q ready "$out/keys.txt" && { quiet=1; break; }; sleep .5; done; log "keys: $quiet"
press() { if [ $quiet = 1 ]; then echo "$1" >&3; else osascript -e "tell application \"System Events\" to key code $1"; fi; }
shot() { screencapture -x -t jpg "$out/$1.jpg"; }
film() { screencapture -x -v -V "$2" "$tmp/$1.mov" >/dev/null 2>&1 & cap=$!; }
turn() { film "$1" "$2"; sleep 1.2; press "${3:-124}"; wait $cap; sleep .6; shot "$1"; }
touch "$tmp/on"; log 'show a: from the beginning'
film a-1 22; sleep 1; ui show >/dev/null; wait $cap; shot a-1
for n in 2 3 4 5 6 7 8 9 10 11 12; do turn "a-$n" 9; sleep 3.2; shot "n-$n"; done
log 'page 13'; film a-13 84; sleep 1.2; press 124; wait $cap; shot a-13; sleep 14; shot n-13
rm -f "$tmp/on"; press 53; sleep 4
log 'show c: the deck opened again, somebody who turns quickly'; cp "$tmp/deck.pptm" "$tmp/again.pptm"; osascript -e 'tell application "System Events" to keystroke "w" using command down'; sleep 3; open -a "$app" "$tmp/again.pptm"; sleep 5; ready 3; sleep 8; touch "$tmp/on"
film c-all 57; sleep 1; ui show >/dev/null; sleep 9.5; for n in 2 3 4 5 6 7 8 9 10 11 12; do press 124; sleep 3.6; done; wait $cap; shot c-end
rm -f "$tmp/on"; press 53; sleep 3
log 'show d: the propeller of page 6 is touched, then the arrow, Esc, the arrow'; touch "$tmp/on"; ui show >/dev/null; sleep 10; for n in 2 3 4 5 6; do press 124; sleep 4.6; done; sleep 3; shot d-0-rest
film d-tap 17; sleep 1.4; log "$(osascript -l JavaScript "$here/tap.js" 860 330 2>&1 | tail -1)"; sleep .5; shot d-1-tapped; sleep 1.5; shot d-2-later; press 124; sleep 1.6; shot d-3-arrow; press 53; sleep 1.2; shot d-4-esc; press 124; sleep 3; shot d-5-arrow; wait $cap
rm -f "$tmp/on"; press 53; sleep 3
log 'show e: the deck opened again, somebody in a great hurry'; cp "$tmp/deck.pptm" "$tmp/hurry.pptm"; osascript -e 'tell application "System Events" to keystroke "w" using command down'; sleep 3; open -a "$app" "$tmp/hurry.pptm"; sleep 5; ready 4; sleep 6; touch "$tmp/on"
film e-all 34; sleep 1; ui show >/dev/null; sleep 4; for n in 2 3 4 5 6 7 8 9 10 11 12; do press 124; sleep 1.8; done; wait $cap; shot e-end
rm -f "$tmp/on"; press 53; sleep 3; exec 3>&-; kill $w; log "the graphics process: $(grep -c 'NEW GPU' "$out/watch.txt") different, $(grep -c HANG "$out/watch.txt") times it hung"
log 'reading the films'
sheet() { ffmpeg -y -loglevel error -ss "$2" -i "$tmp/$1.mov" -vf "fps=$3,scale=$4:-2,tile=$5" -frames:v 1 -q:v 5 "$out/g-$1.jpg" 2>&1 | tail -1; }
sheet a-1 0.6 6 256 10x12; sheet a-13 1.2 1 384 7x12; sheet c-all 0.6 3 256 12x14; sheet d-tap 0.6 4 256 10x7; sheet e-all 0.6 5 256 12x14
for f in "$tmp"/*.mov; do [ -s "$f" ] || continue; b="$(basename "${f%.mov}")"
  echo "$b $(ffmpeg -hide_banner -i "$f" -vf 'crop=iw:iw*9/16,scale=480:-2,freezedetect=n=0.0008:d=0.2' -an -f null - 2>&1 | grep -o 'freeze_start: [0-9.]*\|freeze_duration: [0-9.]*' | tr '\n' ' ' | sed 's/freeze_start: /@/g; s/freeze_duration: /for /g')"
done > "$out/still.txt"
for f in "$tmp"/*.mov; do b="$(basename "${f%.mov}")"; ffmpeg -y -loglevel error -i "$f" -vf 'scale=640:-2,fps=30' -an -c:v libx264 -crf 30 -preset veryfast "$out/$b.mp4"; done
python3 - "$out" <<'P'
import glob, sys
from PIL import Image
for f in glob.glob(sys.argv[1] + '/*.jpg'): Image.open(f).convert('RGB').save(f, 'JPEG', quality=74, optimize=True)
P
log "$(ls "$out" | wc -l | tr -d ' ') files"
