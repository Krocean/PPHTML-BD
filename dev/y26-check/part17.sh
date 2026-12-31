# Part of plan.sh (PART=part17.sh): the start of a freshly opened show filmed from before the first picture, every turn filmed, the last page filmed whole; then a show that starts at slide 5, and one step back.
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
for n in 2 3 4 5 6 7 8 9 10 11 12; do turn "a-$n" 9; sleep 3.4; shot "n-$n"; done
log 'page 13'; film a-13 84; sleep 1.2; press 124; wait $cap; shot a-13; sleep 14; shot n-13
log 'one step back'; turn back-12 8 123
rm -f "$tmp/on"; press 53; sleep 4
log 'show b: from slide 5'; for i in 1 2 3 4 5 6 7; do osascript -e 'tell application "System Events" to key code 116'; sleep .7; done; sleep 2; shot edit-5; touch "$tmp/on"; film b-5 14; sleep 1; osascript -e 'tell application "System Events" to key code 36 using command down'; wait $cap; shot b-5; turn b-6 9
rm -f "$tmp/on"; press 53; sleep 3; exec 3>&-; kill $w; log "the graphics process: $(grep -c 'NEW GPU' "$out/watch.txt") different, $(grep -c HANG "$out/watch.txt") times it hung"
log 'reading the films'
sheet() { ffmpeg -y -loglevel error -ss "$2" -i "$tmp/$1.mov" -vf "fps=$3,scale=$4:-2,tile=$5" -frames:v 1 -q:v 5 "$out/g-$1.jpg" 2>&1 | tail -1; }
sheet a-1 .6 6 256 10x12; sheet a-13 1.2 1 384 7x12; sheet b-5 .6 6 256 10x8
for f in "$tmp"/*.mov; do [ -s "$f" ] || continue; b="$(basename "${f%.mov}")"
  case $b in a-1|a-13|b-5) ;; *) sheet "$b" 1.3 10 464 6x5 ;; esac
  echo "$b $(ffmpeg -hide_banner -i "$f" -vf 'crop=iw:iw*9/16,scale=480:-2,freezedetect=n=0.0008:d=0.2' -an -f null - 2>&1 | grep -o 'freeze_start: [0-9.]*\|freeze_duration: [0-9.]*' | tr '\n' ' ' | sed 's/freeze_start: /@/g; s/freeze_duration: /for /g')"
done > "$out/still.txt"
for b in a-1 a-13; do ffmpeg -y -loglevel error -i "$tmp/$b.mov" -vf 'scale=640:-2,fps=30' -an -c:v libx264 -crf 32 -preset veryfast "$out/$b.mp4"; done
python3 - "$out" <<'P'
import glob, sys
from PIL import Image
for f in glob.glob(sys.argv[1] + '/*.jpg'): Image.open(f).convert('RGB').save(f, 'JPEG', quality=74, optimize=True)
P
log "$(ls "$out" | wc -l | tr -d ' ') files"
