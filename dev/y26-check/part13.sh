# Part of plan.sh (PART=part13.sh): two shows of one deck, as in part11.sh. Does the graphics process of WebKit end, when, and of what? watch.c writes twice a second how large and how old it is; when it hangs, or a page has not
# changed 3.6 s after its key, hang.sh asks the system what it waits for. FAST=1: turning fast at the end.
( command -v ffmpeg >/dev/null || brew install ffmpeg >"$tmp/brew2.txt" 2>&1 ); command -v ffmpeg >/dev/null && log 'ffmpeg ready' || log "no ffmpeg: $(tail -2 "$tmp/brew2.txt" | tr '\n' ' ')"
W=/tmp/y26-watch; [ -x $W ] || cc -O2 -o $W "$here/watch.c" 2>"$tmp/cc.txt" || log "no watch: $(grep -m3 error "$tmp/cc.txt" | tr '\n' ' ' | cut -c1-300)"
if [ -x $W ]; then $W "$tmp/on" "$here/hang.sh" "$out" > "$out/watch.txt" 2>&1 & w=$!
else ( while :; do echo "$(date +%H:%M:%S) GPU $(ps -axo pid=,rss=,etime=,time=,comm= | grep 'WebKit[.]GPU' | tr '\n' ' ')"; sleep 1; done ) > "$out/watch.txt" 2>&1 & w=$!; fi
mkfifo "$tmp/keys"; osascript -l JavaScript "$here/keyd.js" < "$tmp/keys" > "$out/keys.txt" 2>&1 & exec 3> "$tmp/keys"; echo 0 >&3
quiet=0; for i in $(seq 1 40); do grep -q ready "$out/keys.txt" && { quiet=1; break; }; sleep .5; done; log "keys: $quiet $(head -3 "$out/keys.txt" | tr '\n' ' ' | cut -c1-200)"
t0="$(date '+%Y-%m-%d %H:%M:%S')"; day="$(date +%Y-%m-%d)"; stuck=0
press() { if [ $quiet = 1 ]; then echo "$1" >&3; else osascript -e "tell application \"System Events\" to key code $1"; fi; }
shot() { screencapture -x -t jpg "$out/$1.jpg"; cp "$out/$1.jpg" "$tmp/last.jpg"; }
cat > "$tmp/same.py" <<'P'
import sys
from PIL import Image, ImageChops, ImageStat
def part(f):
    a = Image.open(f).convert('RGB'); w, h = a.size; return a.crop((int(w * .6), int(h * .1), w, int(h * .9))).resize((64, 48))
print(1 if sum(ImageStat.Stat(ImageChops.difference(part(sys.argv[1]), part(sys.argv[2]))).mean) / 3 < 4 else 0)
P
# name, key: films 7 s of the screen, presses the key 1.7 s after the start, looks 3.6 s after the key whether the page has changed at all, photographs the notes 7.5 s after it
turn() { screencapture -x -v -V 7 "$tmp/$1.mov" >/dev/null 2>&1 & cap=$!; sleep 1.7; press "$2"; sleep 3.6; screencapture -x -t jpg "$tmp/now.jpg"
  if [ "$(python3 "$tmp/same.py" "$tmp/last.jpg" "$tmp/now.jpg" 2>/dev/null)" = 1 ]; then log "$1: still the page before, 3.6 s after the key"; stuck=$((stuck + 1)); [ $stuck -le 3 ] && bash "$here/hang.sh" "$(pgrep -f 'com.apple.WebKit.GPU' | head -1)" "$out" "$1" & fi
  sleep 3; shot "$1"; wait $cap; sleep 2; }
screencapture -x -v -V 13 "$tmp/one-1.mov" >/dev/null 2>&1 & cap=$!; sleep 1; touch "$tmp/on"; ui show >/dev/null; wait $cap; sleep 5; shot one-1
for n in 2 3 4 5 6 7 8 9 10 11 12 13; do turn "one-$n" 124; done; sleep 2
log 'Esc, a second show from page 1'; rm -f "$tmp/on"; press 53; sleep 6; ui show >/dev/null; touch "$tmp/on"; sleep 19; shot two-1
for n in 2 3 4 5 6 7 8 9 10 11 12 13; do turn "two-$n" 124; done
if [ -n "${FAST:-}" ]; then log 'Esc, turning fast'; rm -f "$tmp/on"; press 53; sleep 6; ui show >/dev/null; touch "$tmp/on"; sleep 13; for n in 2 3 4 5 6 7; do press 124; sleep 1; done; sleep 4; shot fast-7; for n in 8 9 10 11 12 13; do press 124; sleep 1; done; sleep 4; shot fast-13; fi
rm -f "$tmp/on"; press 53; sleep 3; exec 3>&-; kill $w; log "the graphics process: $(grep -c 'NEW GPU' "$out/watch.txt") different, $(grep -c HANG "$out/watch.txt") times it hung, $stuck times a page had not changed"; grep -E 'NEW GPU|HANG' "$out/watch.txt" | tee -a "$out/steps.txt"
# what the system wrote about it: all of it in short, and everything from 25 s before to 12 s after a loss during a show
/usr/bin/log show --start "$t0" --style compact --info --predicate 'process != "runningboardd" AND (eventMessage CONTAINS "GPUProcessProxy" OR eventMessage CONTAINS "gpuProcessExited" OR eventMessage CONTAINS "GPUProcessConnectionDidBecomeUnresponsive" OR eventMessage CONTAINS "GPU process" OR eventMessage CONTAINS "memorystatus: killing")' 2>/dev/null | grep -v RBAssertion | cut -c1-400 > "$tmp/gpu.txt"
{ echo "$(wc -l < "$tmp/gpu.txt") lines, $(grep -c Unresponsive "$tmp/gpu.txt") times unresponsive"; grep -v 'first IPC message in queue' "$tmp/gpu.txt" | head -150; echo ...; grep 'first IPC message in queue' "$tmp/gpu.txt" | head -5; } > "$out/gpu.txt"
i=0; for t in $(grep 'NEW GPU' "$out/watch.txt" | grep -v 'after 0$' | awk '{print $1}' | head -2); do i=$((i + 1)); e="$(date -j -f '%Y-%m-%d %H:%M:%S' "$day $t" +%s)"; log "the log around $t"
  /usr/bin/log show --start "$(date -r $((e - 25)) '+%Y-%m-%d %H:%M:%S')" --end "$(date -r $((e + 12)) '+%Y-%m-%d %H:%M:%S')" --style compact --info --debug --predicate 'process BEGINSWITH "com.apple.WebKit" OR process == "Microsoft PowerPoint" OR process CONTAINS "VTDecoder" OR process CONTAINS "VTEncoder" OR process == "WindowServer" OR (process == "kernel" AND (eventMessage CONTAINS "memorystatus" OR eventMessage CONTAINS[c] "gpu" OR eventMessage CONTAINS[c] "paravirt"))' 2>/dev/null | cut -c1-500 | gzip -9 > "$out/log-$i.txt.gz"; done
ls -la ~/Library/Logs/DiagnosticReports /Library/Logs/DiagnosticReports 2>/dev/null | grep -iE 'webkit|powerpoint|jetsam|vtdecoder' >> "$out/gpu.txt"
for f in $(ls -t ~/Library/Logs/DiagnosticReports/*WebKit*.ips /Library/Logs/DiagnosticReports/*WebKit*.ips /Library/Logs/DiagnosticReports/Jetsam*.ips 2>/dev/null | head -3); do sudo -n head -c 20000 "$f" > "$out/$(basename "$f").txt"; done
log 'reading the films'   # (four pictures a second of every turn on one sheet, and some of them whole)
for f in "$tmp"/one-*.mov "$tmp"/two-*.mov; do [ -s "$f" ] || continue; b="$(basename "${f%.mov}")"; ffmpeg -y -loglevel error -i "$f" -vf "fps=4,scale=232:-2,tile=8x4" -frames:v 1 -q:v 5 "$out/s-$b.jpg" 2>&1 | tail -1
  case "$b" in one-10|two-6) ffmpeg -y -loglevel error -i "$f" -vf "scale=1024:-2" -fps_mode passthrough -c:v libx264 -crf 25 -preset veryfast -pix_fmt yuv420p "$out/$b.mp4" 2>&1 | tail -1 ;; esac; done
python3 - "$out" <<'P'
import glob, sys
from PIL import Image
for f in glob.glob(sys.argv[1] + '/*.jpg'): Image.open(f).convert('RGB').save(f, 'JPEG', quality=74, optimize=True)
P
log "$(ls "$out" | wc -l | tr -d ' ') files"; du -sh "$out"
