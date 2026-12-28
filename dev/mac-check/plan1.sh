PROBE=lab.pptm; ok_probe() { :; }
PROBED=probed; probed() { [ "$1" -lt 245 ] || [ "$3" -gt 236 ] || return 1; }    # the bar of the message is yellow
lab() {
  open_deck "$1"; sleep 5; shot full-edit1; ui show >/dev/null; sleep 1; burst start 6; sleep 5; shot full-s1
  key 124; burst turn2 5; sleep 4; shot full-s2
  key 124; sleep 5; shot full-s3
  local i x k c; for k in 124 49; do for i in 0 1 2 3 4; do x=$((120 + i * 192)); click $x 580; sleep .7; key $k; sleep 1.2; c="$(colour 60 600)"; log "key $k zone $i: $c"; cp "$tmp/look.jpg" "$tmp/zone-$k-$i.jpg"
    case "$c" in 2?\ 1[56]?\ [67]?) key 123; sleep 2.5 ;; esac; done; done
  shot full-zones; key 53; sleep .8; shot esc; key 124; sleep 2; shot s4; key 124; sleep 4; shot s5
  click 400 400; sleep .5; key 49; sleep 1; key 49; sleep 1.2; shot full-s5; for i in 1 2 3 4; do key 49; sleep .9; done; shot s5end; key 53; sleep .8
  key 124; sleep 4; shot full-s6; key 124; burst late 8; sleep 9; shot full-s7
  key 124; sleep 4; shot full-s8; click 680 524; sleep 3; shot full-link; key 53; sleep 2; shot after; case "$(ui state)" in *Standard*) ;; *) key 53; sleep 2 ;; esac; sleep 3; shot full-edit2; }
back() { open_deck "$1"; sleep 4; shot back-edit; ui show >/dev/null; sleep 5; shot back-s1; key 124; sleep 2; shot back-s2; key 53; sleep 2; }
nine() { open_deck "$1"; sleep 5; shot nine-edit; ui show >/dev/null; sleep 8; shot nine-1; local i; for i in 2 3 4 5 6 7 8 9; do key 124; sleep .25; shot nine-$i-a; sleep 2.6; shot nine-$i-b; done; key 53; sleep 2; }
