# the slide on the screen, from the square in the corner of the pages (0: none of them)
at() { shot look; python3 -c "from PIL import Image; r,g,b=Image.open('$tmp/look.jpg').convert('RGB').getpixel((1000,648)); n=round(r/25); print(n if abs(b-128)<26 and abs(r+g-255)<26 and 0<n<9 else 0)"; }
zone() { click $((84 + 120 * $1)) 584; }
begin() { local i; ui show >/dev/null; for i in 1 2 3 4 5 6 7 8; do sleep .7; [ "$(at)" = 1 ] && break; done; sleep .7; }
finish() { local i; for i in 1 2 3; do key 53; sleep 1.3; case "$(ui state)" in *Standard*) return ;; esac; done; log "Esc did not end the show"; osascript -e 'tell application "System Events" to keystroke "." using command down'; sleep 1.5; }
# t NAME STEP... : a new show from slide 1. A step is a key code, cX,Y (a click), zN (a click on zone N of the page), nN (the number of a slide and Return)
t() { local name="$1" r="" s; shift; begin
  for s in "$@"; do case $s in c*) click ${s#c} ;; z*) zone ${s#z} ;; n*) osascript -e "tell application \"System Events\" to keystroke \"${s#n}\"" ; key 36 ;; *) key $s ;; esac; sleep .9
    case $s in c*|z*) r="$r $s" ;; *) r="$r $s>$(at)" ;; esac; done
  log "$name:$r | $(ui focus)"; shot "$name"; finish; }
# 49 Space, 36 Return, 124 right, 123 left, 125 down, 126 up, 121 PageDown, 116 PageUp
keys() { open_deck "$1"; sleep 6; local m=c640,300
  t no-click 49 123 121 116 125 126 36 123
  t space-left $m 49 123 123 124 123; t space-space $m 49 49 49 123; t space-right $m 49 124 123 123; t return-left $m 36 123 124; t right-left $m 124 123 49 123
  t space-page $m 49 121 116 125 126; t space-click $m 49 $m 123 123; t space-number $m 49 n1 124; t page $m 121 125 116 126 124 123; t left $m 124 $m 123
  local i; for i in 1 2 3 4 5 6; do t zone-$i z$i 49 123 123; t zone-page-$i z$i 121 116; done
  t next-focuses 124 124 $m 49 123 123; t to-native 124 124 124 124 $m 49 123 123; t scroll 124 124 124 124 124 124 49 49 49 49 49 49 49; t scroll-click 124 124 124 124 124 124 $m 49 49 49 49 49 49 49 123
  t link 124 124 124 124 124 124 124 c680,490 124; t link-click 124 124 124 124 124 124 124 c200,200 c680,490 124; }
lab() { local n="$(basename "$1" .pptm)" i; open_deck "$1"; sleep 9; shot full-$n-edit; begin; sleep 4; for i in 1 2; do shot full-$n-$i; pbcopy </dev/null; zone 7; sleep .8; pbpaste > "$out/$n-$i.txt"; key 124; sleep 5; done; shot full-$n-3; key 124; sleep 4; shot full-$n-4; finish; sleep 8; shot full-$n-end; }
lab2() { lab "$1"; }
nine() { open_deck "$1"; sleep 9; shot nine-edit; ui show >/dev/null; sleep 6; shot nine-1; local i; for i in 2 3 4 5 6 7 8 9; do key 124; sleep .25; shot nine-$i-a; sleep .2; shot nine-$i-b; sleep 2.2; shot nine-$i-c; done; finish; }
nine2() { nine "$1"; }
