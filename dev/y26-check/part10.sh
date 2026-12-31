# Part of plan.sh (PART=part10.sh): a first show that nobody photographs (is there a flash at the second visit then, too?), Esc, a second show from page 1 with every turn filmed, some pages back, and turning fast.
( command -v ffmpeg >/dev/null || brew install ffmpeg >"$tmp/brew2.txt" 2>&1 ); command -v ffmpeg >/dev/null && log 'ffmpeg ready' || log "no ffmpeg: $(tail -2 "$tmp/brew2.txt" | tr '\n' ' ')"
mkfifo "$tmp/keys"; osascript -l JavaScript "$here/keyd.js" < "$tmp/keys" > "$out/keys.txt" 2>&1 & exec 3> "$tmp/keys"; echo 0 >&3
quiet=0; for i in $(seq 1 40); do grep -q ready "$out/keys.txt" && { quiet=1; break; }; sleep .5; done; log "keys: $quiet $(head -3 "$out/keys.txt" | tr '\n' ' ' | cut -c1-200)"
press() { if [ $quiet = 1 ]; then echo "$1" >&3; else osascript -e "tell application \"System Events\" to key code $1"; fi; }
shot() { screencapture -x -t jpg "$out/$1.jpg"; }
turn() { screencapture -x -v -V 7 "$tmp/$1.mov" >/dev/null 2>&1 & cap=$!; sleep 1.7; press "$2"; sleep 5.6; shot "$1"; wait $cap; sleep 2.5; }
ui show >/dev/null; sleep 19
for n in 2 3 4 5 6 7 8 9 10 11 12 13; do press 124; sleep 7.5; done
log 'Esc, a second show from page 1'; press 53; sleep 6; ui show >/dev/null; sleep 19; shot again-1
for n in 2 3 4 5 6 7 8 9 10 11 12 13; do turn "again-$n" 124; done
log 'back'; for n in 12 11 10 9; do turn "back-$n" 123; done
log 'fast'; press 53; sleep 5; ui show >/dev/null; sleep 13
for n in 2 3 4 5 6; do press 124; sleep 1; done; shot fast-6-1; sleep 1.5; shot fast-6-3; sleep 3; shot fast-6-6
for n in 7 8 9 10 11 12; do press 124; sleep 1; done; shot fast-12-1; sleep 1.5; shot fast-12-3; sleep 3; shot fast-12-6
press 124; sleep 5.6; shot fast-13-5; press 53; exec 3>&-; log 'reading the films'
for f in "$tmp"/again-*.mov "$tmp"/back-*.mov; do [ -s "$f" ] && ffmpeg -y -loglevel error -i "$f" -vf "scale=1024:-2" -fps_mode passthrough -c:v libx264 -crf 23 -preset fast -pix_fmt yuv420p "$out/$(basename "${f%.mov}").mp4" 2>&1 | tail -2; done
ls -la "$out" | awk '{print $5,$9}' | grep mp4 | tee -a "$out/steps.txt"
. "$here/gpu.sh" 14m
