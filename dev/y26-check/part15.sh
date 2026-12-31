# Part of plan.sh (PART=part15.sh): a look at the whole deck. First show: every page is filmed long enough to see it leave the one before, arrive, and all of its small scenes (page 13: all of its 75 seconds). Second show: quick, as somebody
# does who comes back. Then turning fast. watch.c writes twice a second how large and how old the graphics process of WebKit is; when it hangs, or a page has not changed 3.6 s after its key, hang.sh asks the system what it waits for.
# The notes of a page (its left half) appear 15.5 s after its arrival in the first show (page 13: 86 s) and 5.2 s after it in the second (try15.py).
( command -v ffmpeg >/dev/null || brew install ffmpeg >"$tmp/brew2.txt" 2>&1 ); command -v ffmpeg >/dev/null && log 'ffmpeg ready' || log "no ffmpeg: $(tail -2 "$tmp/brew2.txt" | tr '\n' ' ')"
W=/tmp/y26-watch; [ -x $W ] || cc -O2 -o $W "$here/watch.c" 2>"$tmp/cc.txt" || log "no watch: $(grep -m3 error "$tmp/cc.txt" | tr '\n' ' ' | cut -c1-300)"
if [ -x $W ]; then $W "$tmp/on" "$here/hang.sh" "$out" > "$out/watch.txt" 2>&1 & w=$!
else ( while :; do echo "$(date +%H:%M:%S) GPU $(ps -axo pid=,rss=,etime=,time=,comm= | grep 'WebKit[.]GPU' | tr '\n' ' ')"; sleep 1; done ) > "$out/watch.txt" 2>&1 & w=$!; fi
mkfifo "$tmp/keys"; osascript -l JavaScript "$here/keyd.js" < "$tmp/keys" > "$out/keys.txt" 2>&1 & exec 3> "$tmp/keys"; echo 0 >&3
quiet=0; for i in $(seq 1 40); do grep -q ready "$out/keys.txt" && { quiet=1; break; }; sleep .5; done; log "keys: $quiet $(head -3 "$out/keys.txt" | tr '\n' ' ' | cut -c1-200)"
t0="$(date '+%Y-%m-%d %H:%M:%S')"; stuck=0
press() { if [ $quiet = 1 ]; then echo "$1" >&3; else osascript -e "tell application \"System Events\" to key code $1"; fi; }
shot() { screencapture -x -t jpg "$out/$1.jpg"; cp "$out/$1.jpg" "$tmp/last.jpg"; }
cat > "$tmp/same.py" <<'P'
import sys
from PIL import Image, ImageChops, ImageStat
def part(f):
    a = Image.open(f).convert('RGB'); w, h = a.size; return a.crop((int(w * .6), int(h * .1), w, int(h * .9))).resize((64, 48))
print(1 if sum(ImageStat.Stat(ImageChops.difference(part(sys.argv[1]), part(sys.argv[2]))).mean) / 3 < 4 else 0)
P
# (the right part only: the notes stand on the left one)   name, seconds of film: the key comes 1.2 s after the film has begun; the notes are photographed when it is over
turn() { screencapture -x -v -V "$2" "$tmp/$1.mov" >/dev/null 2>&1 & cap=$!; sleep 1.2; press 124; sleep 3.6; screencapture -x -t jpg "$tmp/now.jpg"
  if [ "$(python3 "$tmp/same.py" "$tmp/last.jpg" "$tmp/now.jpg" 2>/dev/null)" = 1 ]; then log "$1: still the page before, 3.6 s after the key"; stuck=$((stuck + 1)); [ $stuck -le 3 ] && bash "$here/hang.sh" "$(pgrep -f 'com.apple.WebKit.GPU' | head -1)" "$out" "$1" & fi
  wait $cap; sleep 1; shot "$1"; }
screencapture -x -v -V 14 "$tmp/one-1.mov" >/dev/null 2>&1 & cap=$!; sleep 1; touch "$tmp/on"; ui show >/dev/null; wait $cap; sleep 7; shot one-1
for n in 2 3 4 5 6 7 8 9 10 11 12; do turn "one-$n" 19; done; turn one-13 91
log 'Esc, a second show from page 1'; rm -f "$tmp/on"; press 53; sleep 6; ui show >/dev/null; touch "$tmp/on"; sleep 21; shot two-1
for n in 2 3 4 5 6 7 8 9 10 11 12 13; do turn "two-$n" 9; done
log 'Esc, turning fast'; rm -f "$tmp/on"; press 53; sleep 6; ui show >/dev/null; touch "$tmp/on"; sleep 13; for n in 2 3 4 5 6 7; do press 124; sleep 1; done; sleep 6; shot fast-7; for n in 8 9 10 11 12 13; do press 124; sleep 1; done; sleep 6; shot fast-13
rm -f "$tmp/on"; press 53; sleep 3; exec 3>&-; kill $w; log "the graphics process: $(grep -c 'NEW GPU' "$out/watch.txt") different, $(grep -c HANG "$out/watch.txt") times it hung, $stuck times a page had not changed"; grep -E 'NEW GPU|HANG' "$out/watch.txt" | tee -a "$out/steps.txt"
/usr/bin/log show --start "$t0" --style compact --info --predicate 'process != "runningboardd" AND (eventMessage CONTAINS "GPUProcessProxy" OR eventMessage CONTAINS "gpuProcessExited" OR eventMessage CONTAINS "GPUProcessConnectionDidBecomeUnresponsive" OR eventMessage CONTAINS "GPU process" OR eventMessage CONTAINS "memorystatus: killing")' 2>/dev/null | grep -v RBAssertion | cut -c1-400 > "$tmp/gpu.txt"
{ echo "$(wc -l < "$tmp/gpu.txt") lines, $(grep -c Unresponsive "$tmp/gpu.txt") times unresponsive"; grep -v 'first IPC message in queue' "$tmp/gpu.txt" | head -60; } > "$out/gpu.txt"
log 'reading the films'
# s-…: the whole film on one sheet; g-…: how the page before is left and the turn begins, sixteen pictures in 1.6 s; f-NN-S: the screen as it is, S seconds after the key
for f in "$tmp"/one-*.mov "$tmp"/two-*.mov; do [ -s "$f" ] || continue; b="$(basename "${f%.mov}")"; n=${b#*-}
  case "$b" in one-13) r=0.5; tile=8x6 ;; one-*) r=3; tile=8x7 ;; *) r=4; tile=8x5 ;; esac
  ffmpeg -y -loglevel error -i "$f" -vf "fps=$r,scale=232:-2,tile=$tile" -frames:v 1 -q:v 5 "$out/s-$b.jpg" 2>&1 | tail -1
  [ "$b" = one-1 ] || ffmpeg -y -loglevel error -ss 1.3 -i "$f" -vf "fps=10,scale=464:-2,tile=4x4" -frames:v 1 -q:v 5 "$out/g-$b.jpg" 2>&1 | tail -1
  case "$b" in one-1) at="2 3.5 5 6.5 8 11" ;; one-2|one-5|one-7|one-11) at="4.2 5.5 10 14.5" ;; one-13) at="5 6.5 12 20 30 42 50 56 60 66 70 76 84" ;; one-*) at="5.5 10 14.5" ;; two-7|two-13) at="1.6 3 5" ;; *) at="" ;; esac
  for t in $at; do ffmpeg -y -loglevel error -ss "$(python3 -c "print($t+1.2)")" -i "$f" -frames:v 1 -q:v 4 "$out/f-$b-$t.jpg" 2>&1 | tail -1; done
  case "$b" in one-7|two-5) ffmpeg -y -loglevel error -i "$f" -t 12 -vf "scale=1024:-2" -fps_mode passthrough -c:v libx264 -crf 25 -preset veryfast -pix_fmt yuv420p "$out/$b.mp4" 2>&1 | tail -1 ;; esac; done
python3 - "$out" <<'P'
import glob, sys
from PIL import Image
for f in glob.glob(sys.argv[1] + '/*.jpg'): Image.open(f).convert('RGB').save(f, 'JPEG', quality=76, optimize=True)
P
log "$(ls "$out" | wc -l | tr -d ' ') files"; du -sh "$out"
