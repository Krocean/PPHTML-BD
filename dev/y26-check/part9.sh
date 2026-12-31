# Part of plan.sh (PART=part9.sh): the first show with every turn filmed, Esc, and a second show from page 1 with every turn filmed. On the even pages the still that turns its back on us is switched on, on the odd ones it is not.
( command -v ffmpeg >/dev/null || brew install ffmpeg >"$tmp/brew2.txt" 2>&1 ); command -v ffmpeg >/dev/null && log 'ffmpeg ready' || log "no ffmpeg: $(tail -2 "$tmp/brew2.txt" | tr '\n' ' ')"
mkfifo "$tmp/keys"; osascript -l JavaScript "$here/keyd.js" < "$tmp/keys" > "$out/keys.txt" 2>&1 & exec 3> "$tmp/keys"; echo 0 >&3
quiet=0; for i in $(seq 1 40); do grep -q ready "$out/keys.txt" && { quiet=1; break; }; sleep .5; done; log "keys: $quiet $(head -3 "$out/keys.txt" | tr '\n' ' ' | cut -c1-200)"
press() { if [ $quiet = 1 ]; then echo "$1" >&3; else osascript -e "tell application \"System Events\" to key code $1"; fi; }
shot() { screencapture -x -t jpg "$out/$1.jpg"; }
# name, key: films 7 s of the screen, presses the key 1.7 s after the start and photographs the notes 5.6 s after that
turn() { screencapture -x -v -V 7 "$tmp/$1.mov" >/dev/null 2>&1 & cap=$!; sleep 1.7; press "$2"; sleep 5.6; shot "$1"; wait $cap; sleep 2.5; }
ui show >/dev/null; sleep 19; shot one-1
for n in 2 3 4 5 6 7 8 9 10 11 12 13; do turn "one-$n" 124; done
log 'Esc, a second show from page 1'; press 53; sleep 6; ui show >/dev/null; sleep 19; shot two-1
for n in 2 3 4 5 6 7 8 9 10 11 12 13; do turn "two-$n" 124; done
press 53; exec 3>&-; log 'reading the films'
for f in "$tmp"/one-*.mov "$tmp"/two-*.mov; do [ -s "$f" ] && ffmpeg -y -loglevel error -i "$f" -vf "scale=1024:-2" -fps_mode passthrough -c:v libx264 -crf 23 -preset fast -pix_fmt yuv420p "$out/$(basename "${f%.mov}").mp4" 2>&1 | tail -2; done
ls -la "$out" | awk '{print $5,$9}' | grep mp4 | tee -a "$out/steps.txt"
. "$here/gpu.sh" 14m
