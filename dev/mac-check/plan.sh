# the slide on the screen, from the square in the corner of the pages (0: none of them)
at() { shot look; python3 -c "from PIL import Image; r,g,b=Image.open('$tmp/look.jpg').convert('RGB').getpixel((1000,648)); n=round(r/25); print(n if abs(b-128)<26 and abs(r+g-255)<26 and 0<n<9 else 0)"; }
begin() { local i; ui show >/dev/null; for i in 1 2 3 4 5 6 7 8; do sleep .7; [ "$(at)" = 1 ] && break; done; sleep .7; }
finish() { local i; for i in 1 2 3; do key 53; sleep 1.3; case "$(ui state)" in *Standard*) return ;; esac; done; log "Esc did not end the show"; osascript -e 'tell application "System Events" to keystroke "." using command down'; sleep 1.5; }
# t NAME STEP... : a new show from slide 1. A step is a key code, cX,Y (a click), pNAME (a photograph)
t() { local name="$1" r="" s; shift; begin
  for s in "$@"; do case $s in p*) shot "$name-${s#p}"; continue ;; c*) click ${s#c} ;; *) key $s ;; esac; sleep .9
    case $s in c*) r="$r $s" ;; *) r="$r $s>$(at)" ;; esac; done
  log "$name:$r | $(ui focus)"; shot "$name"; finish; }
# 49 Space, 36 Return, 124 right, 123 left, 125 down, 126 up, 121 PageDown, 116 PageUp
keys() { open_deck "$1"; sleep 6; local m=c640,300
  t no-click 49 123 121 116 125 126 36 123
  t space-left $m 49 123 124 49; t space-space $m 49 49 123 123; t return-left $m 36 123 124; t space-page $m 49 121 116 125 126
  t click-click $m 49 $m 49 $m 123 123; t page $m 121 49 121 116; t field 124 124 c420,580 124 123 49 123
  t scroll 124 124 124 124 $m 49 p1 49 p2 49 p3 49 p4 49 49 123 123; t scroll-page 124 124 124 124 $m 121 121 p1 116 p2 126 125 124; }
lab() { local i; open_deck "$1"; sleep 9; shot full-lab-edit; begin; sleep 4; shot full-lab-1; key 124; sleep 6; shot full-lab-2; for i in 3 4; do key 124; sleep 4; shot full-lab-$i; done; finish; sleep 8; shot full-lab-end; }
# more pixels show better where the letters stand
shapes() { local line; brew install displayplacer >/dev/null 2>&1; displayplacer list > "$out/displays.txt" 2>&1; line="$(grep '^displayplacer ' "$out/displays.txt" | tail -1)"; eval "${line/res:1024x768/res:1920x1080}" >> "$out/displays.txt" 2>&1
  sleep 3; open_deck "$1"; sleep 4; ui show >/dev/null; sleep 6; local i; for i in 1 2 3 4 5 6; do shot full-shapes-$i; key 124; sleep 2; done; finish; eval "$line"; }
nine() { open_deck "$1"; sleep 9; shot nine-edit; ui show >/dev/null; sleep 6; shot nine-1; local i; for i in 2 3 4 5 6 7 8 9; do key 124; sleep .25; shot nine-$i-a; sleep .2; shot nine-$i-b; sleep 2.2; shot nine-$i-c; done; finish; }
old() { local i; open_deck "$1"; sleep 6; ui show >/dev/null; sleep 6; for i in 1 2 3 4; do shot full-old-$i; key 124; sleep 4; done; finish; }
lines() { local line; brew install displayplacer >/dev/null 2>&1; line="$(displayplacer list | grep '^displayplacer ' | tail -1)"; eval "${line/res:1024x768/res:1920x1080}"
  sleep 3; open_deck "$1"; sleep 4; ui show >/dev/null; sleep 6; local i; for i in 1 2 3; do shot full-lines-$i; key 124; sleep 2; done; finish; eval "$line"; }
wrap() { local i; open_deck "$1"; sleep 8; shot full-wrap-edit; ui show >/dev/null; sleep 6; for i in 1 2 3 4 5 6; do shot full-wrap-$i; key 124; sleep 4; done; finish; }
speed() { :; }
