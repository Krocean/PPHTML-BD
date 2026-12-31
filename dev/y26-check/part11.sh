# Part of plan.sh (PART=part11.sh): films in HEVC on every page but 5, 10 and 11 (those in H.264); at its second visit page 9 tells which kinds of film can be played. First show with every turn filmed, Esc, second show with every turn filmed (the notes later: the speed of the decoder stands in them), turning fast.
( command -v ffmpeg >/dev/null || brew install ffmpeg >"$tmp/brew2.txt" 2>&1 ); command -v ffmpeg >/dev/null && log 'ffmpeg ready' || log "no ffmpeg: $(tail -2 "$tmp/brew2.txt" | tr '\n' ' ')"
mkfifo "$tmp/keys"; osascript -l JavaScript "$here/keyd.js" < "$tmp/keys" > "$out/keys.txt" 2>&1 & exec 3> "$tmp/keys"; echo 0 >&3
quiet=0; for i in $(seq 1 40); do grep -q ready "$out/keys.txt" && { quiet=1; break; }; sleep .5; done; log "keys: $quiet $(head -3 "$out/keys.txt" | tr '\n' ' ' | cut -c1-200)"
press() { if [ $quiet = 1 ]; then echo "$1" >&3; else osascript -e "tell application \"System Events\" to key code $1"; fi; }
shot() { screencapture -x -t jpg "$out/$1.jpg"; }
# name, key, seconds from the key to the photograph of the notes: films 7 s of the screen, presses the key 1.7 s after the start
turn() { screencapture -x -v -V 7 "$tmp/$1.mov" >/dev/null 2>&1 & cap=$!; sleep 1.7; press "$2"; sleep "$3"; shot "$1"; wait $cap; sleep 2.5; }
screencapture -x -v -V 13 "$tmp/one-1.mov" >/dev/null 2>&1 & cap=$!; sleep 1; ui show >/dev/null; wait $cap; sleep 5; shot one-1
for n in 2 3 4 5 6 7 8 9 10 11 12 13; do turn "one-$n" 124 5.6; done
log 'Esc, a second show from page 1'; press 53; sleep 6; ui show >/dev/null; sleep 19; shot two-1
for n in 2 3 4 5 6 7 8 9 10 11 12 13; do turn "two-$n" 124 9; done
log 'Esc, turning fast'; press 53; sleep 6; ui show >/dev/null; sleep 13
screencapture -x -v -V 11 "$tmp/fast-a.mov" >/dev/null 2>&1 & cap=$!; sleep 1.7; for n in 2 3 4 5 6 7; do press 124; sleep 1; done; sleep 3; shot fast-7; wait $cap; sleep 2
screencapture -x -v -V 11 "$tmp/fast-b.mov" >/dev/null 2>&1 & cap=$!; sleep 1.7; for n in 8 9 10 11 12 13; do press 124; sleep 1; done; sleep 3; shot fast-13; wait $cap; sleep 2
press 53; exec 3>&-; log 'reading the films'
for f in "$tmp"/one-*.mov "$tmp"/two-*.mov "$tmp"/fast-*.mov; do [ -s "$f" ] && ffmpeg -y -loglevel error -i "$f" -vf "scale=1024:-2" -fps_mode passthrough -c:v libx264 -crf 23 -preset fast -pix_fmt yuv420p "$out/$(basename "${f%.mov}").mp4" 2>&1 | tail -2; done
ls -la "$out" | awk '{print $5,$9}' | grep mp4 | tee -a "$out/steps.txt"
. "$here/gpu.sh" 14m
