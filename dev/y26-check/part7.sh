# Part of plan.sh (PART=part7.sh): films every turn on its own, so that it can be read when the screen stood still.
( command -v ffmpeg >/dev/null || brew install ffmpeg >"$tmp/brew2.txt" 2>&1 ); command -v ffmpeg >/dev/null && log 'ffmpeg ready' || log "no ffmpeg: $(tail -2 "$tmp/brew2.txt" | tr '\n' ' ')"
mkfifo "$tmp/keys"; osascript -l JavaScript "$here/keyd.js" < "$tmp/keys" > "$out/keys.txt" 2>&1 & exec 3> "$tmp/keys"; echo 0 >&3
quiet=0; for i in $(seq 1 40); do grep -q ready "$out/keys.txt" && { quiet=1; break; }; sleep .5; done; log "keys: $quiet $(head -3 "$out/keys.txt" | tr '\n' ' ' | cut -c1-200)"
press() { if [ $quiet = 1 ]; then echo "$1" >&3; else osascript -e "tell application \"System Events\" to key code $1"; fi; }
ui show >/dev/null; sleep 19; screencapture -x -t jpg "$out/1-14.jpg"
for n in 2 3 4 5 6 7 8 9 10 11 12 13; do
  screencapture -x -v -V 6 "$tmp/rec-$n.mov" >/dev/null 2>&1 & cap=$!; sleep 1.7; press 124; sleep 5; screencapture -x -t jpg "$out/$n-5.jpg"; wait $cap; sleep 4; done
press 53; exec 3>&-; ls -la "$tmp" | grep rec- | awk '{print $5,$9}' | tee -a "$out/steps.txt"
for n in 2 3 4 5 6 7 8 9 10 11 12 13; do [ -s "$tmp/rec-$n.mov" ] || { log "no film of $n"; continue; }
  ffprobe -v error -select_streams v -show_entries stream=width,height,nb_frames,avg_frame_rate -of csv=p=0 "$tmp/rec-$n.mov" | tee -a "$out/steps.txt"
  ffmpeg -y -loglevel error -i "$tmp/rec-$n.mov" -vf "scale=1024:-2" -fps_mode passthrough -c:v libx264 -crf 23 -preset medium -pix_fmt yuv420p "$out/rec-$n.mp4" 2>&1 | tail -2; done
ls -la "$out" | awk '{print $5,$9}' | grep mp4 | tee -a "$out/steps.txt"
. "$here/gpu.sh" 9m
