# the slide on the screen, from the square in the corner of the pages (0: none of them)
at() { shot look; python3 -c "from PIL import Image; r,g,b=Image.open('$tmp/look.jpg').convert('RGB').getpixel((1000,648)); n=round(r/25); print(n if abs(b-128)<26 and abs(r+g-255)<26 and 0<n<9 else 0)"; }
begin() { local i; ui show >/dev/null; for i in 1 2 3 4 5 6 7 8; do sleep .7; [ "$(at)" = 1 ] && break; done; sleep .7; }
finish() { local i; for i in 1 2 3; do key 53; sleep 1.3; case "$(ui state)" in *Standard*) return ;; esac; done; log "Esc did not end the show"; osascript -e 'tell application "System Events" to keystroke "." using command down'; sleep 1.5; }
# t NAME STEP... : a new show from slide 1. A step is a key code, cX,Y (a click), pNAME (a photograph)
t() { local name="$1" r="" s; shift; begin
  for s in "$@"; do case $s in p*) shot "$name-${s#p}"; continue ;; w*) sleep ${s#w}; continue ;; c*) click ${s#c} ;; *) key $s ;; esac; sleep .9
    case $s in c*) r="$r $s" ;; *) r="$r $s>$(at)" ;; esac; done
  log "$name:$r | $(ui focus)"; shot "$name"; finish; }
# 49 Space, 36 Return, 124 right, 123 left, 125 down, 126 up, 121 PageDown, 116 PageUp
keys() { open_deck "$1"; sleep 6; local m=c640,300
  t no-click 49 123 121 116 125 126 36 123
  t space-left $m 49 123 124 49; t space-space $m 49 49 123 123; t return-left $m 36 123 124; t space-page $m 49 121 116 125 126
  t click-click $m 49 $m 49 $m 123 123; t page $m 121 49 121 116; t field 124 124 c420,580 124 123 49 123
  t left-wait $m 36 w3 123 w3 124; t page-wait $m 49 w3 121 w3 116 w3 125 w3 126
  t scroll 124 124 124 124 $m 49 p1 49 p2 49 p3 49 p4 49 49 123 123; t scroll-page 124 124 124 124 $m 121 121 p1 116 p2 126 125 124; }
lab() { local i; open_deck "$1"; sleep 9; shot full-lab-edit; begin; sleep 4; shot full-lab-1; key 124; sleep 6; shot full-lab-2; for i in 3 4; do key 124; sleep 9; shot full-lab-$i; done; finish; sleep 8; shot full-lab-end; }
display() { eval "$(sed -E "s/res:[0-9]+x[0-9]+/res:$1/" <<<"$line")" >> "$out/displays.txt" 2>&1; sleep 4; }
# more pixels show better where the letters stand
shapes() { display 1920x1080; open_deck "$1"; sleep 4; ui show >/dev/null; sleep 6; local i; for i in 1 2 3 4 5 6; do shot full-shapes-$i; key 124; sleep 2; done; finish; display 1024x768; }
ruler() { local m i at=(0 135.067) up=(0 76.933) name="$(basename "$1" .pptm)"; open_deck "$1"; sleep 6; screencapture -x -t png "$tmp/r.png"; python3 -c "from PIL import Image; Image.open('$tmp/r.png').convert('RGB').crop((250,220,1024,690)).save('$out/$name-edit.png')"
  for m in 1024x768 1280x720 1344x1008 1600x900 1920x1080; do display $m; ui show >/dev/null; sleep 7
    for i in 0 1; do screencapture -x -t png "$tmp/r.png"; python3 "$here/strips.py" "$tmp/r.png" "$out" "$name-$m-$i" "${2:-1280}" ${at[$i]} ${up[$i]} | tee -a "$out/steps.txt"; key 124; sleep 2.5; done; finish; done; display 1024x768; }
ruler43() { ruler "$1" 960; }
turns() { local i k; open_deck "$1"; sleep 9; ui show >/dev/null; sleep 7; shot turn-1; for i in 2 3 4 5 6 7 8; do log "key to $i"; key 124; log "pressed"; for k in 1 2 3 4 5 6 7; do shot turn-$i-$k; done; done; finish; }
nine() { open_deck "$1"; sleep 9; shot nine-edit; ui show >/dev/null; sleep 6; shot nine-1; local i; for i in 2 3 4 5 6 7 8 9; do key 124; sleep .25; shot nine-$i-a; sleep .2; shot nine-$i-b; sleep 2.2; shot nine-$i-c; done; finish; }
free() { local i; open_deck "$1"; sleep 8; shot full-free-edit; ui show >/dev/null; sleep 7; for i in 1 2 3 4 5 6 7 8 9 10 11; do shot full-free-$i; key 124; sleep 3.5; done; finish; }
over() { open_deck "$1"; sleep 6; shot full-over-edit; ui show >/dev/null; sleep 7; shot full-over-1; click 140 330; sleep 1; shot full-over-2; key 49; sleep 2; shot full-over-3; finish; }
memory() { log "$1: $(ps -axo rss=,comm= | awk '/PowerPoint|WebKit/ { s += $1; n++ } END { printf "%d MB in %d processes", s / 1024, n }')"; }
# 69 slides: the first ones, then by its number the 60th and those after it
long() { local i; open_deck "$1"; sleep 12; memory opened; ui show >/dev/null; sleep 6; shot long-01; for i in 02 03 04 05; do key 124; sleep .25; shot long-$i-a; sleep .2; shot long-$i-b; sleep 1.6; done; memory "slide 5"
  osascript -e 'tell application "System Events" to keystroke "60"'; key 36; sleep 3; shot long-60; for i in 61 62 63 64 65 66; do key 124; sleep .25; shot long-$i-a; sleep .2; shot long-$i-b; sleep 1.6; done; memory "slide 66"; finish; }
front() { osascript -e 'tell application "System Events" to name of first process whose frontmost is true'; }
mid() { shot look; python3 -c "from PIL import Image; w, h = Image.open('$tmp/look.jpg').size; print(w // 2, h // 2)"; }
# one kind of link a slide, in the middle of it: what does a click do?
links() { local i; open_deck "$1"; sleep 8; shot full-links-edit; ui show >/dev/null; sleep 9
  for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15; do click "$(mid)"; sleep 1.4; shot full-links-$i-a; sleep 1.7; shot full-links-$i-b; log "link $i: in front $(front); browsers $(pgrep -lf 'Safari.app|Chrome.app|Firefox.app|Edge.app' | cut -c1-70 | head -2 | tr '\n' ' ')"; open -a "$app"; sleep 1.5
    [ $i = 12 ] && { key 123; sleep 3; shot full-links-$i-c; key 124; sleep 3; shot full-links-$i-d; }          # is a page that one comes back to loaded anew?
    [ $i = 15 ] || { key 124; sleep 3; }; done
  for i in 14 13 12 11 10 9 8 7 6 5 4 3 2 1; do key 123; sleep 2; case $i in 13|9|5|1) shot full-links-back-$i ;; esac; done
  key 53; sleep 2; finish; }
# the places are canvas px; the slide fills the width of the screen
wide=
press() { local p; [ -n "$wide" ] || { shot look; read -r wide high <<<"$(python3 -c "from PIL import Image; print(*Image.open('$tmp/look.jpg').size)")"; log "screen $wide x $high"; }
  for p in "$@"; do click $((${p%,*} * wide / 1280)) $(((high - wide * 9 / 16) / 2 + ${p#*,} * wide / 1280)); sleep .25; done; }
presses() { open_deck "$1"; sleep 6; ui show >/dev/null; sleep 14
  press 60,60 240,80 250,60 400,60 620,60 640,80 900,60 950,70 1035,60 100,220 300,190 560,175 600,200 870,200 900,210 100,400 150,360 300,350 600,360 760,360 1100,500; sleep 2; shot full-presses-1; key 124; sleep 16; shot full-presses-2; finish; }
# pages that compare themselves with what Chrome on Windows says
same() { local i; display 1920x1080; open_deck "$1"; sleep 9; shot full-same-edit; ui show >/dev/null; sleep 20; shot full-same-1; for i in 2 3 4 5 6 7 8 9; do key 124; sleep 16; shot full-same-$i; done; finish; display 1024x768; }
flash() { local i k; display 1920x1080; open_deck "$1"; sleep 9; ui show >/dev/null; sleep 20; shot full-flash-1
  for i in 2 3 4 5 6 7; do case $i in 6|7) sleep 25 ;; esac; log "key to $i"; key 124; log "pressed"; for k in 01 02 03 04 05 06 07 08 09 10 11 12 13 14 15 16 17 18 19 20; do shot flash-$i-$k; done; sleep 4; shot full-flash-$i; done; finish; display 1024x768; }
# the next slide before its page can have been prepared: what is seen then? a: some seconds a slide, b: at once
quick() { local i k p; display 1920x1080; open_deck "$1"; sleep 9
  for p in a b; do ui show >/dev/null; sleep 20; for i in 2 3 4 5 6 7 8; do log "$p: key to $i"; key 124; case $p$i in a*) k=8 ;; b8) k=14 ;; *) k=2 ;; esac; while [ $k -gt 0 ]; do shot quick-$p-$i-$(printf %02d $((20 - k))); k=$((k - 1)); done; done
    sleep 4; shot full-quick-$p; finish; sleep 4; done; display 1024x768; }
walk() { local i=1; while [ $i -le $2 ]; do shot $1-$(printf %02d $i); key 124; [ $i -lt $3 ] && sleep 13 || sleep $rest; i=$((i + 1)); done; }          # NAME COUNT SLOW: the first ones need longer
rest=$([ "$(uname -m)" = arm64 ] && echo 6 || echo 15)
zoom() { display 1920x1080; open_deck "$1"; sleep 9; ui show >/dev/null; sleep 20; walk full-zoom-1920 24 6; finish; [ $rest = 6 ] || { display 1024x768; return; }; sleep 3; display 1344x756; ui show >/dev/null; sleep 20; walk full-zoom-1344 8 5; finish; display 1024x768; }
real() { local n=$(grep -o '^slides:.*' "$out/steps.txt" | wc -w); display 1920x1080; open_deck "$1"; sleep 12; shot mid-real-edit; ui show >/dev/null; sleep 20; walk mid-real $((n - 1)) 4; finish; display 1024x768; }
ua() { display 1920x1080; open_deck "$1"; sleep 6; ui show >/dev/null; sleep 20; shot full-ua-1; key 124; sleep 14; shot full-ua-2; finish; display 1024x768; }
facts() { local n; open_deck "$1"; sleep 6; shot full-facts-edit; ui show >/dev/null; sleep 10; shot full-facts-1; key 124; sleep 6; shot full-facts-2; key 124; sleep 4
  press 60,60 240,80 250,60 400,60 620,60 640,80 900,60 950,70 1035,60 100,220 300,190 560,175 600,200 870,200 900,210 100,400 150,360 300,350 600,360 760,360 1100,500; sleep 1; shot full-facts-3
  for n in 4 5; do key 124; sleep 5.5; shot full-facts-$n-a; sleep 9; shot full-facts-$n-b; done; key 124; sleep 3
  for n in 200 500 800 1100; do press $n,120; sleep 1.5; shot full-facts-6-$n; press 640,650; sleep 1; done; shot full-facts-6-end; log "$(ui state)"; finish; }
final() { local g; open_deck "$1"; sleep 6; shot full-final-edit; ui show >/dev/null; sleep 10; shot full-final-1; key 124; sleep 4
  press 60,60 240,80 250,60 400,60 620,60 640,80 900,60 950,70 1035,60 100,220 300,190 560,175 600,200 870,200 900,210 100,400 150,360 300,350 600,360 760,360 1100,500; sleep 1; shot full-final-2; key 124; sleep 4
  cliclick m:700,384; for g in "swipe d" "notch d" "swipe u" "notch u"; do "$tmp/wheel" $g; sleep 2.5; done; shot full-final-3; key 124; sleep 4; shot full-final-4-a
  cliclick m:512,300; for g in "swipe u" "notch u" "notch d"; do "$tmp/wheel" $g; sleep 2.5; done; shot full-final-4-b; cliclick dd:512,300 w:200 dm:560,320 w:200 dm:612,350 w:200 du:612,350; sleep 1.5; shot full-final-4-c; key 49; sleep 5; shot full-final-5; key 124; sleep 5; shot full-final-6; log "$(ui state)"; finish; }
wheel() { local i g; open_deck "$1"; sleep 6; ui show >/dev/null; sleep 8; set -- $(mid)
  for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14; do cliclick "m:$(($1 + $1 / 2)),$2"; sleep .5; for g in "swipe d" "notch d"; do "$tmp/wheel" $g; sleep 3; done; shot full-wheel-$i; key 124; sleep 4; done; finish; }
# a slide by its number, and clicks on its link from the first moment on: is the page still there?
early() { local n m c; open_deck "$1"; sleep 6; ui show >/dev/null; sleep 6; m="$(mid | tr " " ,)"
  for n in 4 8 12 16 20 24; do osascript -e "tell application \"System Events\" to keystroke \"$n\""; key 36; log "slide $n"
    for c in 1 2 3 4 5 6; do cliclick -w 70 "c:$m" "c:$m" "c:$m" "c:$m"; done; log "24 clicks"; sleep 4; shot full-early-$n; done; finish; }
# the links stand side by side at the top of the page: 200 px wide, 10 px apart, half the height 40 px
last() { local i; open_deck "$1"; sleep 8; shot full-last-edit; ui show >/dev/null; sleep 9; shot full-last-1; key 124; sleep 3; shot full-last-2
  for i in 0 1 2 3 4 5; do click $((88 + i * 168)) 128; sleep 2.5; shot full-last-2-$((i + 1)); log "link $((i + 1)): in front $(front) | $(ui focus)"; done
  open -a "$app"; sleep 2; shot full-last-2-7; key 124; sleep .6; shot full-last-3-1; sleep 3; shot full-last-3-2; key 49; sleep 2; shot full-last-3-3; log "in front $(front)"; finish; }
# every page twice: some seconds after it came, and later
packs() { local i n; display 1920x1080; open_deck "$1"; sleep 12; shot mid-packs-edit; ui show >/dev/null; sleep 5; for i in 01 02 03 04 05 06 07; do shot mid-packs-$i-0; sleep 2.5; shot mid-packs-$i-a; sleep 7; shot mid-packs-$i-b; key 124; done; finish; display 1024x768; }
# a page in its first seconds; the second one soon after the start of the show, a photograph every second
stops() { local n k; display 1920x1080; open_deck "$1"; sleep 9; shot mid-stops-edit; ui show >/dev/null; sleep 8; shot mid-stops-01; key 124; for k in 1 2 3 4 5 6 7 8 9 10 11 12 13 14; do shot mid-stops-02-$k; sleep .6; done
  for n in 03 04 05 06 07 08 09 10 11 12; do key 124; sleep 1; shot mid-stops-$n-a; sleep 6.5; [ $rest = 6 ] || sleep 5; shot mid-stops-$n-b; done; finish; display 1024x768; }
# two shows of the deck are filmed while the slides turn; film.py reads from the films what was seen
film() { filmed film "$1"; }
flibs() { filmed flibs "$1"; }
flock() { filmed flock "$1" 2 3; }
# the pace of a long deck: a hundred pages that say when they were seen (pace.py), without anything of this tool and with it
pace() { osascript -e 'quit app "Microsoft PowerPoint"' >/dev/null 2>&1; sleep 6; display 1920x1080; open_deck "$2"; sleep 12; memory "$1 is open"; ui show >/dev/null; sleep 14; python3 "$here/pace.py" 100 $3 "$out/pace-$1.txt" 2>&1 | tee -a "$out/steps.txt"; shot mid-$1-end; finish; memory "$1 after its show"; display 1024x768; }
bare() { pace bare "$1" 2; }
own() { pace own "$1" 1.5; }
# a deck of pages with a log: forward, two back, forward again, the end; then the second show
two() { local i; display 1920x1080; open_deck "$1"; sleep 10; shot mid-two-0; ui show >/dev/null; sleep 9; for i in 49 49 49 123 123; do key $i; sleep 3; done; shot mid-two-1-2; key 49; sleep 3; shot mid-two-1-3; key 49; sleep 3; shot mid-two-1-4; finish; log "the first show is over"; sleep 12; shot mid-two-between
  log "second show"; ui show >/dev/null; sleep 9; for i in 1 2 3 4; do shot mid-two-2-$i; key 49; sleep 3.5; done; finish; display 1024x768; }
white() { python3 -c "import sys; from PIL import Image; im = Image.open('$tmp/$1.jpg').convert('L'); w, h = im.size; sys.exit(im.crop((w // 20, h // 20, w * 19 // 20, h * 8 // 10)).resize((90, 40)).getextrema()[0] < 245)"; }
late2() { local i k n=$(wc -w < "$tmp/decks/late2.names"); display 1920x1080; open_deck "$1"; sleep 12; ui show >/dev/null; sleep 9; for i in $(seq -w 1 $n); do sleep .3; shot late2-$i; sleep 2.2; shot mid-late2-$i
    for k in 3 8; do white mid-late2-$i || break; log "slide $i is white"; sleep $k; shot mid-late2-$i-w$k; done; log "key after $i"; key 49; done; finish; display 1024x768; }
cases2() { local i=0 n; display 1920x1080; open_deck "$1"; sleep 12; ui show >/dev/null; sleep 9; for n in $(cat "$tmp/decks/cases2.names"); do i=$((i + 1)); sleep .4; shot cases2-$i; sleep 4; shot mid-cases2-$(printf %02d $i)-$n; key 49; done; finish
  "$here/gl" "$here/pages/gl2.html" 9 > "$tmp/gl.txt" 2>&1 & sleep 5; shot mid-gl-plain; wait $!; cut -c1-700 "$tmp/gl.txt" | tee -a "$out/steps.txt"; display 1024x768; }
# what is seen of a page that holds back: four photographs of each slide, the last one when it is there
hold() { local i k; display 1920x1080; open_deck "$1"; sleep 8; shot mid-hold-1-edit; ui show >/dev/null; sleep 5; for i in 1 2 3 4 5 6 7 8 9; do shot mid-hold-$i-a; sleep 1; shot mid-hold-$i-b; sleep 1; shot mid-hold-$i-c; sleep 3; [ $i = 1 ] && sleep 30; shot mid-hold-$i-d; key 49; sleep .4; done; finish; display 1024x768; }
pick() { local n; display 1920x1080; open_deck "$1"; sleep 8; for n in 3 1 2; do osascript -e "tell application \"Microsoft PowerPoint\" to go to slide (view of document window 1) number $n" 2>&1 | tee -a "$out/steps.txt"; sleep 7; shot full-pick-$n; done; ui show >/dev/null; sleep 9; shot full-pick-show; key 49; sleep 4; shot full-pick-show-2; finish; display 1024x768; }
# two screens: a photograph of each
both() { screencapture -x -t jpg "$tmp/full-$1.jpg" "$tmp/full-$1-ii.jpg"; echo "$1 $(ms)" >> "$out/shots.txt"; }
stage() { local i vd; clang -fobjc-arc -framework Foundation -framework CoreGraphics -o "$tmp/vd" "$here/vd.m" 2>&1 | tail -5 | tee -a "$out/steps.txt"; display 1920x1080; "$tmp/vd" 1920 1080 1 420 > "$tmp/vd.txt" 2>&1 & vd=$!; sleep 22
  tee -a "$out/steps.txt" < "$tmp/vd.txt" | tail -4; displayplacer list >> "$out/displays.txt"; open_deck "$1"; sleep 8; both stage-0; ui show >/dev/null; sleep 11; both stage-1; log "$(ui state | tr '\n' ' ' | cut -c1-300)"; key 49; sleep 4; both stage-2; key 49; sleep 4; both stage-3; key 123; sleep 4; both stage-4
  for i in 1 2 3 4 5 6 7 8; do key 49; sleep 4; [ $i -ge 4 ] && both stage-5-$i; done; finish; sleep 4; both stage-6; memory "after the show on two screens"; kill $vd; sleep 6; display 1024x768; }
fsplit() { filmed fsplit "$1" 1 3; }
# a film of the screen, which goes on in the background: FILE SECONDS [DISPLAY]; and its end
rec() { screencapture -x -v -V $2 ${3:+-D $3} "$1" >>"$out/steps.txt" 2>&1 & cap=$!; }
reel() { local i; for i in $(seq 1 25); do kill -0 $1 2>/dev/null || return; sleep 1; done; kill -INT $1; for i in $(seq 1 60); do kill -0 $1 2>/dev/null || break; sleep 1; done; log "the film did not end by itself, $i s"; sleep 3; }
filmed() { local n i cap names count secs f; (sleep 600; log "still at the film"; screencapture -x -t jpg "$out/full-stuck.jpg"; ps -axo pid,etime,command | grep -E 'brew|screencapture|osascript|ffmpeg|film.py' | grep -v grep | cut -c1-160 | tee -a "$out/steps.txt"; log "$(ui dump | tr '\n' ' ' | cut -c1-600)"; pkill -INT screencapture; pkill brew) & watch=$!
  command -v ffmpeg >/dev/null || brew install ffmpeg >"$tmp/brew2.txt" 2>&1; command -v ffmpeg >/dev/null || { log "no ffmpeg: $(tail -2 "$tmp/brew2.txt" | tr '\n' ' ')"; return; }
  names="$(cat "$tmp/decks/$1.names")"; count=$(wc -w <<<"$names"); secs=$((22 + ${4:-6} * (count - 1) + count / 2)); log "ffmpeg is there; $count slides, $secs s"; display 1280x720; open_deck "$2"; sleep 9; [ -z "${5:-}" ] || { ui show >/dev/null; sleep 4; finish; sleep 2; }; perl -e 'alarm 25; exec @ARGV' screencapture -x -v -V 2 "$tmp/none.mov" >/dev/null 2>&1; log "the first film: $(ls -la "$tmp/none.mov" 2>&1 | awk '{print $5}')"; sleep 8
  case "$(sw_vers -productVersion)" in 26*) short "$1" $count ${3:-2} ${4:-6}; kill $watch; display 1024x768; return ;; esac
  for n in $(seq 1 ${3:-2}); do f="$tmp/$1$n.mov"; rec "$f" $secs; sleep 3; ui show >/dev/null; sleep 11; for i in $(seq 2 $count); do key 49; log "key to $i"; sleep ${4:-6}; done; log "show $n is over"; finish
    reel $cap; log "film $n: $(ls -la "$f" | awk '{print $5}')"; done
  for n in $(seq 1 ${3:-2}); do f="$tmp/$1$n.mov"; log "film $n: $(ffprobe -v error -select_streams v -show_entries stream=avg_frame_rate,nb_frames,width,height -of csv=p=0 "$f")"; case "$1" in fsplit|flock|fast*) ;; *) python3 "$here/film.py" "$f" "$out/$1$n.jpg" $names 2>&1 | tee "$out/$1$n.txt" ;; esac
    ffmpeg -y -v error -i "$f" -vf scale=640:-2,fps=60 -c:v libx264 -crf 30 -pix_fmt yuv420p "$out/$1$n.mp4"; log "read"; done; kill $watch; display 1024x768; }
# every page some seconds after it came
libs() { local i; display 1920x1080; open_deck "$1"; sleep 12; ui show >/dev/null; sleep 9; for i in $(seq -w 1 44); do shot mid-libs-$i; key 124; sleep 5.5; done; finish; display 1024x768; }
# decks in one HTML file, a slide for each of theirs: just after the space bar, and later
split() { local i n=$(wc -w < "$tmp/decks/split.names"); display 1920x1080; open_deck "$1"; sleep 12; ui show >/dev/null; sleep 9; for i in $(seq -w 1 $n); do sleep .3; shot split-$i; sleep 1.9; shot mid-split-$i; key 49; done; finish; display 1024x768; }
cases() { local i=0 n; display 1920x1080; open_deck "$1"; sleep 12; ui show >/dev/null; sleep 9; for n in $(cat "$tmp/decks/cases.names"); do i=$((i + 1))
    case $n in late) sleep 5 ;; short) sleep 3; cliclick m:1000,500; "$tmp/wheel" swipe d; sleep 2.5; "$tmp/wheel" notch d; sleep 2.5 ;; esac; sleep 3.6; shot mid-cases-$(printf %02d $i)-$n; key 124; sleep .8; done; finish; display 1024x768; }
# pages that scroll and say themselves, twice, how far they are from what Chrome does: the corner with that of all of them in one picture
scroll() { local i n=$(wc -w < "$tmp/decks/scroll.names"); display 1920x1080; open_deck "$1"; sleep 12; ui show >/dev/null; sleep 9; for i in $(seq -w 1 $n); do shot scroll-$i; key 124; sleep 4.4; done; finish
  python3 -c "import glob; from PIL import Image; a = [Image.open(f).convert('RGB') for f in sorted(glob.glob('$tmp/scroll-*.jpg'))]; w = a[0].width; h = w * 5 // 64; a = [i.crop((0, 0, w // 2, h)).resize((960, 150)) for i in a]; o = Image.new('RGB', (1920, 150 * -(-len(a) // 2))); [o.paste(x, (k % 2 * 960, k // 2 * 150)) for k, x in enumerate(a)]; o.save('$out/full-scroll.jpg', quality=80)" 2>&1 | tail -2 | tee -a "$out/steps.txt"; display 1024x768; }
# what comes in over five seconds, in two shows; then the four screens that move themselves
seen() { local k i j; display 1920x1080; open_deck "$1"; sleep 10; shot mid-seen-edit; for k in 1 2; do ui show >/dev/null; for i in 1 2 3 4; do for j in 1 2 3 4 5 6 7 8; do shot seen-$k-$i-$j; sleep .2; done; sleep 2; key 124; done; finish; sleep 5; done; display 1024x768; }
screens() { local k i; display 1920x1080; open_deck "$1"; sleep 10; for k in 1 2; do ui show >/dev/null; sleep 4; for i in 1 2 3 4; do shot mid-screens-$k-$i; key 49; sleep 3.5; done; finish; sleep 4; done; display 1024x768; }
# the show from the slide that is chosen in the editing view, filmed: NAME SECONDS
small() { ffmpeg -y -v error -i "$1" -vf scale=640:-2,fps=60 -c:v libx264 -crf 30 -pix_fmt yuv420p "$2" 2>&1 | tail -2 | tee -a "$out/steps.txt"; }
# macOS 26 never writes a film of more than a quarter of a minute: one of the beginning, then one for every few slides. NAME SLIDES SHOWS SECONDS
short() { local n i k f each=$((30 / ($4 * 3 + 1))); for n in $(seq 1 $3); do rec "$tmp/$1$n-01.mov" 14; sleep 3; ui show >/dev/null; sleep 9; reel $cap; i=2
    while [ $i -le $2 ]; do rec "$tmp/$1$n-$(printf %02d $i).mov" 14; sleep 2.5; for k in $(seq 1 $each); do [ $i -le $2 ] || break; key 49; log "key to $i"; sleep $4; i=$((i + 1)); done; reel $cap; done; log "show $n is over"; finish; sleep 3; done
  for f in "$tmp/$1"?-??.mov; do small "$f" "$out/$(basename "$f" .mov).mp4"; done; log "$(ls "$out" | grep -c mp4) films"; }
current() { local f="$tmp/$1.mov"; rec "$f" $2; sleep 3; osascript -e 'tell application "System Events" to key code 36 using command down'; log "$1: from the slide that is chosen"; sleep 7; shot full-$1; reel $cap; small "$f" "$out/$1.mp4"; }
# the window over the whole screen, the first slide chosen in the strip at its left, then two more; a click into the page there
play() { local i; filmed play "$1" 2 4; display 1280x720; sleep 3
  osascript -e 'tell application "System Events" to tell process "Microsoft PowerPoint"' -e 'set position of window 1 to {0, 25}' -e 'set size of window 1 to {1280, 640}' -e 'end tell' 2>&1 | tee -a "$out/steps.txt"
  sleep 4; shot mid-play-edit-0; click 120 400; sleep 2; key 115; sleep 4; shot mid-play-edit-1; key 125; sleep 4; shot mid-play-edit-2; key 125; sleep 4; key 125; sleep 4; shot mid-play-edit-4; current play-from4 14; finish; sleep 3; shot mid-play-edit-back
  for i in 1 2; do click 765 400; sleep .5; shot mid-play-click$i-a; sleep .5; shot mid-play-click$i-b; sleep 3; shot mid-play-click$i-c; log "click $i: $(ui focus)"; done; cliclick dc:765,400; sleep .5; shot mid-play-click3-a; sleep 3; shot mid-play-click3-b; log "two clicks: $(ui focus)"
  current play-woken 14; finish; sleep 2; shot mid-play-edit-end; display 1024x768; }
win() { local i; display 1920x1080; open_deck "$1"; sleep 8; shot mid-win-edit; ui show >/dev/null; sleep 1; for i in a b c d; do shot mid-win-1-$i; sleep .7; done; sleep 2; log "$(ui state)"; for i in 2 3 4; do key 49; sleep .4; shot mid-win-$i-a; sleep .5; shot mid-win-$i-b; sleep 3; shot mid-win-$i-c; done; finish; sleep 3; shot mid-win-after
  ui show >/dev/null; sleep 1; for i in a b c d; do shot mid-win-again-$i; sleep .7; done; finish; display 1024x768; }
# (on macOS 26 a film that sees the first show of all does not end)
fast() { filmed fast "$1" 1 1 "$(sw_vers -productVersion | grep '^26')"; }
# other pages at the same pace, after PowerPoint has been started anew
anew() { osascript -e 'quit app "Microsoft PowerPoint"' >/dev/null 2>&1; sleep 6; filmed $1 "$2" 1 1 "$(sw_vers -productVersion | grep '^26')"; }
fastbare() { anew fastbare "$1"; }
fastown() { anew fastown "$1"; }
# every page just after it came and some seconds later, in two shows
made() { local i k; display 1920x1080; open_deck "$1"; sleep 10; shot mid-made-edit; for k in 1 2; do ui show >/dev/null; sleep 9; for i in 1 2 3 4 5 6; do shot made-$k-$i; sleep 3.5; shot mid-made-$k-$i; key 124; sleep .5; done; finish; sleep 4; done; "$here/gl" "$tmp/decks/exif.html" 6 2>&1 | tee -a "$out/steps.txt"; swift "$here/props.swift" "$tmp"/decks/exif-*.jpg 2>&1 | tr -s "\n\t " " " | sed "s/exif-/\n&/g" | cut -c1-900 >> "$out/steps.txt"; display 1024x768; }
# two screens, both filmed while the slides turn
duo() { local i vd a b; command -v ffmpeg >/dev/null || brew install ffmpeg >"$tmp/brew2.txt" 2>&1; clang -fobjc-arc -framework Foundation -framework CoreGraphics -o "$tmp/vd" "$here/vd.m" 2>&1 | tail -5 | tee -a "$out/steps.txt"; display 1280x720; "$tmp/vd" 1280 720 0 400 > "$tmp/vd.txt" 2>&1 & vd=$!; sleep 22
  tail -4 "$tmp/vd.txt" | tee -a "$out/steps.txt"; displayplacer list >> "$out/displays.txt"; open_deck "$1"; sleep 8; both duo-0
  rec "$tmp/duo1.mov" 58 1; a=$cap; rec "$tmp/duo2.mov" 58 2; b=$cap; sleep 4; ui show >/dev/null; sleep 9; log "$(ui state | tr '\n' ' ' | cut -c1-300)"; for i in 2 3 4 5 6 7 8; do key 49; log "key to $i"; sleep 4; done; reel $a; reel $b; both duo-1; finish; sleep 4; both duo-2; kill $vd; sleep 5
  for i in 1 2; do ls -la "$tmp/duo$i.mov" | tee -a "$out/steps.txt"; ffmpeg -y -v error -i "$tmp/duo$i.mov" -vf scale=640:-2,fps=60 -c:v libx264 -crf 30 -pix_fmt yuv420p "$out/duo$i.mp4"; done; display 1024x768; }
