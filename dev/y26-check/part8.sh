# Part of plan.sh (PART=part8.sh): the graphics context is thrown away on purpose on some pages; photographs show how the page comes back, also on a second visit and when turning fast.
mkfifo "$tmp/keys"; osascript -l JavaScript "$here/keyd.js" < "$tmp/keys" > "$out/keys.txt" 2>&1 & exec 3> "$tmp/keys"; echo 0 >&3
quiet=0; for i in $(seq 1 40); do grep -q ready "$out/keys.txt" && { quiet=1; break; }; sleep .5; done; log "keys: $quiet $(head -3 "$out/keys.txt" | tr '\n' ' ' | cut -c1-200)"
press() { if [ $quiet = 1 ]; then echo "$1" >&3; else osascript -e "tell application \"System Events\" to key code $1"; fi; }
shot() { screencapture -x -t jpg "$out/$1.jpg"; }
turn() { screencapture -x -v -V 9 "$tmp/$1.mov" >/dev/null 2>&1 & cap=$!; sleep 1.7; press 124; sleep 5; shot "$1-5"; wait $cap; }
ui show >/dev/null; sleep .8; for q in a b c d e f g h; do shot "start-$q"; sleep .5; done; sleep 13; shot 1-19
for n in 2 3 4 5 6 7 8 9 10 11 12 13; do case $n in 4|6|8|10) turn "first-$n" ;; *) press 124; sleep 5; shot "first-$n-5" ;; esac; done
log 'second time through'; press 18; sleep .3; press 36; sleep 11; shot again-1
for n in 2 3 4 5 6 7 8 9 10 11 12 13; do case $n in 4|7|10|13) turn "again-$n" ;; *) press 124; sleep 3 ;; esac; done
log 'back'; press 123; sleep 4; shot back-12; press 123; sleep 4; shot back-11
log 'fast'; press 53; sleep 5; ui show >/dev/null; sleep 13
for n in 2 3 4 5 6; do press 124; sleep 1; done; shot fast-6-1; sleep 1.5; shot fast-6-3; sleep 3; shot fast-6-6
for n in 7 8 9 10 11 12; do press 124; sleep 1; done; shot fast-12-1; sleep 1.5; shot fast-12-3; sleep 3; shot fast-12-6
press 124; sleep 5; shot fast-13-5; press 53; exec 3>&-
for f in "$tmp"/first-*.mov "$tmp"/again-*.mov; do [ -s "$f" ] && ffmpeg -y -loglevel error -i "$f" -vf "scale=1024:-2" -fps_mode passthrough -c:v libx264 -crf 23 -preset medium -pix_fmt yuv420p "$out/$(basename "${f%.mov}").mp4" 2>&1 | tail -2; done
. "$here/gpu.sh" 14m
