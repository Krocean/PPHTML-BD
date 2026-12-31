# Part of run40.sh: films the slide show in PowerPoint for Mac, so that the joins between slides can be looked at.
command -v ffmpeg >/dev/null || brew install ffmpeg >"$tmp/brew2.txt" 2>&1; command -v ffmpeg >/dev/null || { log 'no ffmpeg'; tail -3 "$tmp/brew2.txt"; }
screencapture -x -v -V "$FILM" "$tmp/film.mov" & cap=$!; sleep 2; ui show >/dev/null; t0=$(python3 -c 'import time; print(time.time())'); log show
for s in $at; do python3 -c "import time; time.sleep(max(0, $t0 + $s - time.time()))"; osascript -e 'tell application "System Events" to key code 124'; done
wait $cap; osascript -e 'tell application "System Events" to key code 53'; ls -la "$tmp" | grep mov
ffprobe -v error -select_streams v -show_entries stream=avg_frame_rate,nb_frames,width,height -of csv=p=0 "$tmp/film.mov" | tee -a "$out/steps.txt"
ffmpeg -y -loglevel error -i "$tmp/film.mov" -vf "scale=854:-2,fps=20" -c:v libx264 -crf 27 -preset medium -pix_fmt yuv420p "$out/film.mp4" 2>&1 | tail -2
# how many different pictures reached the screen in each second
ffmpeg -loglevel info -i "$tmp/film.mov" -vf "scale=640:-2,mpdecimate=hi=64*6:lo=64*3:frac=0.05,showinfo" -an -f null - 2>&1 | grep -o 'pts_time:[0-9.]*' | cut -d: -f2 | python3 -c "
import sys, collections; t = [float(x) for x in sys.stdin]; c = collections.Counter(int(x) for x in t); print('pictures a second:', ' '.join(f'{k}:{c[k]}' for k in range(int(max(t or [0])) + 1)))" | tee -a "$out/steps.txt"
log "film $(ls -la "$out/film.mp4" | awk '{print $5}')"
