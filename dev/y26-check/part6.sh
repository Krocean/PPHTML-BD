# Part of plan.sh (PART=part6.sh): quiet key presses, what the whole computer does during two turns, a second time through, and turning fast.
mkfifo "$tmp/keys"; osascript -l JavaScript "$here/keyd.js" < "$tmp/keys" > "$out/keys.txt" 2>&1 & exec 3> "$tmp/keys"; echo 0 >&3
quiet=0; for i in $(seq 1 40); do grep -q ready "$out/keys.txt" && { quiet=1; break; }; sleep .5; done; log "keys: $quiet $(head -3 "$out/keys.txt" | tr '\n' ' ' | cut -c1-200)"
press() { if [ $quiet = 1 ]; then echo "$1" >&3; else osascript -e "tell application \"System Events\" to key code $1"; fi; }
shot() { screencapture -x -t jpg "$out/$1.jpg"; }
ui show >/dev/null; sleep 19; shot 1-14
for n in 2 3 4 5 6 7 8 9 10 11 12 13; do sp=''
  if [ $n = 7 ] || [ $n = 10 ]; then sudo spindump -notarget 5 10 -timeline -file "$tmp/spin-$n.txt" > "$tmp/spin-$n.log" 2>&1 & sp=$!; sleep 1.5; date '+%Y-%m-%d %H:%M:%S' > "$tmp/at-$n"; fi
  press 124; sleep 5; shot "$n-5"
  if [ -n "$sp" ]; then for i in $(seq 1 60); do kill -0 $sp 2>/dev/null || break; sleep 2; done; log "spindump $n: $(ls -la "$tmp/spin-$n.txt" 2>&1 | awk '{print $5}') $(tail -1 "$tmp/spin-$n.log" | cut -c1-160)"; sleep 4; else sleep 4; fi; done
log 'second time through'; press 18; sleep .3; press 36; sleep 11; shot again-1
for n in 2 3 4 5 6 7 8 9 10 11 12 13; do press 124; case $n in 4|7|10|13) sleep 5; shot "again-$n-5" ;; *) sleep 3 ;; esac; done
log 'fast'; press 53; sleep 5; ui show >/dev/null; sleep 13
for n in 2 3 4 5 6; do press 124; sleep 1; done; shot fast-6-1; sleep 1.5; shot fast-6-3; sleep 3; shot fast-6-6
for n in 7 8 9 10 11 12; do press 124; sleep 1; done; shot fast-12-1; sleep 1.5; shot fast-12-3; sleep 3; shot fast-12-6
press 124; sleep 5; shot fast-13-5; press 53; exec 3>&-
for n in 7 10; do a="$(cat "$tmp/at-$n")"; log "turn to $n at $a"; gzip -9 -c "$tmp/spin-$n.txt" > "$out/spin-$n.txt.gz"
  /usr/bin/log show --start "$(date -j -v-3S -f '%Y-%m-%d %H:%M:%S' "$a" '+%Y-%m-%d %H:%M:%S')" --end "$(date -j -v+5S -f '%Y-%m-%d %H:%M:%S' "$a" '+%Y-%m-%d %H:%M:%S')" --style compact --info 2>/dev/null | gzip -9 > "$out/log-$n.txt.gz"; done
ls -la "$out" | awk '{print $5,$9}' | grep gz | tee -a "$out/steps.txt"
. "$here/gpu.sh" 14m
