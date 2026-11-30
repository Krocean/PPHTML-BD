#!/bin/bash
# Can a content block move the slide show on a Mac? agave-lab.pptm: slide 1 = agave-probe.html (logs the
# bridge), slides 2-5 = nav-N.html, which after 6 s send what Office.js sends for goToByIdAsync over
# window.webkit.messageHandlers.Agave: 2 -> next, 3 -> slide 5, 5 -> previous (4 should be skipped).
# Screenshots every 3 s show which slide is on screen; each page lists what it sent and got (kept in localStorage).
#
#   bash dev/mac-lab/agave/agave.sh agave-lab.pptm out-folder
set -u
deck="$1"; out="$2"; mkdir -p "$out"
here="$(cd "$(dirname "$0")/.." && pwd)"
tools="python3 $here/deck_tools.py"
log() { echo "[$(date +%T)] $*" | tee -a "$out/steps.log"; }
shot() { if screencapture -x "$out/$1.png" 2>>"$out/steps.log"; then log "shot $1"; else log "screencapture failed for $1"; fi; }
ui() { log "ui.js $1"; osascript -l JavaScript "$here/ui.js" "$1" >>"$out/steps.log" 2>&1; log "  -> exit $?"; }
click() { log "click $1 ($2)"; cliclick "c:$1" >>"$out/steps.log" 2>&1; }
key() { log "key $1"; cliclick "kp:$1" >>"$out/steps.log" 2>&1; }
at() { awk -v l="$fl" -v t="$ft" -v w="$fw" -v x="$1" -v y="$2" 'BEGIN { s = w / 1280; printf "%d,%d", l + x * s, t + y * s }'; }

if ! brew install --cask microsoft-powerpoint >"$out/brew.log" 2>&1; then log 'install failed'; exit 1; fi
app='/Applications/Microsoft PowerPoint.app'
log "PowerPoint $(defaults read "$app/Contents/Info.plist" CFBundleShortVersionString 2>/dev/null)"
defaults write com.microsoft.PowerPoint kSubUIAppCompletedFirstRunSetup1507 -bool true
defaults write com.microsoft.autoupdate2 HowToCheck -string Manual
brew install cliclick >/dev/null 2>&1

open -a "$app" "$deck"
sleep 60
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14; do
  state="$(osascript -l JavaScript "$here/ui.js" state 2>&1)"
  case "$state" in dialog*) ;; *) break ;; esac
  log "macro sheet: $(osascript -l JavaScript "$here/ui.js" macros disable 2>&1 | tail -1)"
  ui dismiss; sleep 6
done
shot 00-ready

for pass in timer click; do
  log "pass: $pass"
  $tools ppsm "$deck" "$out/agave-$pass.ppsm"
  open -a "$app" "$out/agave-$pass.ppsm"
  sleep 30; shot "$pass-01-probe"
  read -r fl ft fw fh <<<"$($tools frame "$deck" "$out/$pass-01-probe.png" 1)"
  key arrow-right
  t=0
  while [ "$t" -lt 60 ]; do
    sleep 3; t=$((t + 3)); shot "$pass-t$(printf '%02d' "$t")"
    # The click pass presses the page's own button on every slide it lands on (a user gesture, in case the
    # bridge wants one); the timer pass only watches.
    if [ "$pass" = click ] && [ $((t % 9)) -eq 0 ]; then click "$(at 1115 90)" 'page button'; fi
  done
  key esc; sleep 3; key esc; sleep 5
done
# WebGL inside a content block: slide 1 reports the context and the GPU, slide 2 is a SpaceX example page
# (three.js), which showed only its text on the runner's PowerPoint.
webgl="$(dirname "$deck")/webgl-lab.pptm"
if [ -f "$webgl" ]; then
  $tools ppsm "$webgl" "$out/webgl.ppsm"
  open -a "$app" "$out/webgl.ppsm"
  sleep 30; shot webgl-1-probe
  key arrow-right; sleep 25; shot webgl-2-spacex
  key esc; sleep 3; key esc; sleep 4
fi
log 'done'