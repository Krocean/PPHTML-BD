# Part of plan.sh (PART=part22.sh): files against each other on one and the same Mac, in turn. AB="name=file name=file": every one is opened afresh, walked through (6.2 s a slide, filmed), closed, and all of that three times round.
# load.txt: every two seconds how busy the computer is, and who makes it so.
( command -v ffmpeg >/dev/null || brew install ffmpeg >"$tmp/brew2.txt" 2>&1 ); command -v ffmpeg >/dev/null && log 'ffmpeg ready' || log "no ffmpeg: $(tail -2 "$tmp/brew2.txt" | tr '\n' ' ')"
( while :; do echo "$(date +%H:%M:%S) $(sysctl -n vm.loadavg) $(ps -Aceo pcpu=,comm= -r | head -8 | awk '{c=$1; $1=""; printf "%s%s; ", c, $0}')"; sleep 2; done ) > "$out/load.txt" 2>&1 & w=$!
mkfifo "$tmp/keys"; osascript -l JavaScript "$here/keyd.js" < "$tmp/keys" > "$out/keys.txt" 2>&1 & exec 3> "$tmp/keys"; echo 0 >&3
quiet=0; for i in $(seq 1 40); do grep -q ready "$out/keys.txt" && { quiet=1; break; }; sleep .5; done; log "keys: $quiet"
press() { if [ $quiet = 1 ]; then echo "$1" >&3; else osascript -e "tell application \"System Events\" to key code $1"; fi; }
shot() { screencapture -x -t jpg "$out/$1.jpg"; }
film() { screencapture -x -v -V "$2" "$tmp/$1.mov" >/dev/null 2>&1 & cap=$!; }
for r in ${ROUNDS:-1 2 3}; do for ab in $AB; do b="${ab%%=*}$r"; f="${ab#*=}"
  cp "$f" "$tmp/$b.pptm"; osascript -e 'tell application "System Events" to keystroke "w" using command down'; sleep 3; open -a "$app" "$tmp/$b.pptm"; sleep 5; ready 3; sleep 8
  log "round $b: $f, load $(sysctl -n vm.loadavg)"; echo "film $b $(python3 -c 'import datetime; print(datetime.datetime.now(datetime.timezone.utc).isoformat())')" >> "$out/keys.txt"
  film "$b" 82; sleep 1; ui show >/dev/null; sleep 10; for n in 2 3 4 5 6 7 8 9 10 11 12; do press 124; sleep 6.2; done; echo "born $b $(stat -f %FB "$tmp/$b.mov" 2>/dev/null)" >> "$out/keys.txt"; wait $cap; shot "$b-end"; press 53; sleep 3
done; done
exec 3>&-; kill $w; log 'reading the films'
for f in "$tmp"/*.mov; do b="$(basename "${f%.mov}")"; ffmpeg -y -loglevel error -i "$f" -vf 'scale=640:-2,fps=30' -an -c:v libx264 -crf 30 -preset veryfast "$out/$b.mp4"; done
log "$(ls "$out" | wc -l | tr -d ' ') files"
