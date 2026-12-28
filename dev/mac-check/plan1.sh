PROBE=lab.pptm
PROBED=probed; probed() { [ "$1" -lt 245 ] || [ "$3" -gt 236 ] || return 1; }    # the bar of the message is yellow
# the slide on the screen, from the square in the corner of the lab pages (0: none of them)
at() { shot look; python3 -c "from PIL import Image; r,g,b=Image.open('$tmp/look.jpg').convert('RGB').getpixel((1000,648)); n=round(r/25); print(n if abs(b-128)<26 and abs(r+g-255)<26 and 0<n<9 else 0)"; }
to() { local i c; for i in 1 2 3 4 5 6 7 8 9; do c=$(at); [ "$c" = "$1" ] && return; if [ "$c" -gt "$1" ]; then key 123; else key 124; fi; sleep 1.6; done; log "slide $1 not reached: $c"; }
lab() {
  open_deck "$1"; sleep 9; shot full-edit1; ui show >/dev/null; sleep 1; burst start 6; sleep 6; shot full-s1; screencapture -x -t png "$tmp/edge.png"
  key 124; burst turn2 8; sleep 3; shot full-s2; key 124; sleep 5; shot full-s3
  local k x; for k in 49 121 125 36 124 123; do for x in "500 330" "120 580"; do to 3; click $x; sleep .7; key $k; sleep 1.3; log "after a click at $x, key $k: slide 3 -> $(at)"; cp "$tmp/look.jpg" "$tmp/key-$k-${x%% *}.jpg"; done; done
  to 3; click 500 330; sleep .5; shot full-keys
  to 5; sleep 2; shot full-s5; for k in 1 2 3 4 5 6 7; do key 49; sleep 1; log "scrolling page, space $k: slide $(at)"; cp "$tmp/look.jpg" "$tmp/space-$k.jpg"; done
  to 8; sleep 3; shot full-s8; click 680 524; sleep 2.5; log "link above the block: slide 8 -> $(at)"; shot link; to 8; click 250 300; sleep .6; click 680 524; sleep 2.5; log "link after a click into the block: slide 8 -> $(at)"
  to 9; key 53; sleep 1; key 53; sleep 3; case "$(ui state)" in *Standard*) ;; *) key 53; sleep 2 ;; esac; sleep 6; shot full-edit2; }
nine() { open_deck "$1"; sleep 9; shot nine-edit; ui show >/dev/null; sleep 6; shot nine-1; local i; for i in 2 3 4 5 6 7 8 9; do key 124; sleep .25; shot nine-$i-a; sleep .2; shot nine-$i-b; sleep 2.2; shot nine-$i-c; done; key 53; sleep 2; }
