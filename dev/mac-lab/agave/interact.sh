#!/bin/bash
# Real clicks on example slides in the show: a scroll-driven slide, a modal dialog, a free page's own background.
# Steps (one per line): "shot NAME", "click X Y" in the page's 1280x720 canvas px, "wait S", "next" (tool bar arrow).
# The slide fills the 1024x768 screen's width at y 96..672, so canvas (x, y) is screen (0.8 x, 96 + 0.8 y).
#   bash dev/mac-lab/agave/interact.sh interact-lab.pptm steps.txt out-folder
set -u
deck="$1"; steps="$2"; out="$3"; mkdir -p "$out"
here="$(cd "$(dirname "$0")/.." && pwd)"
tools="python3 $here/deck_tools.py"
log() { echo "[$(date +%T)] $*" | tee -a "$out/steps.log"; }
ui() { osascript -l JavaScript "$here/ui.js" "$1" >>"$out/steps.log" 2>&1; }
if ! brew install --cask microsoft-powerpoint >"$out/brew.log" 2>&1; then log 'install failed'; exit 1; fi
app='/Applications/Microsoft PowerPoint.app'
defaults write com.microsoft.PowerPoint kSubUIAppCompletedFirstRunSetup1507 -bool true
defaults write com.microsoft.autoupdate2 HowToCheck -string Manual
brew install cliclick >/dev/null 2>&1
open -a "$app" "$deck"; sleep 60
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14; do
  state="$(osascript -l JavaScript "$here/ui.js" state 2>&1)"
  case "$state" in dialog*) ;; *) break ;; esac
  osascript -l JavaScript "$here/ui.js" macros disable >/dev/null 2>&1; ui dismiss; sleep 6
done
$tools ppsm "$deck" "$out/interact.ppsm"
open -a "$app" "$out/interact.ppsm"
sleep 6
while read -r verb a b; do
  case "$verb" in
    shot) screencapture -x "$out/$a.png" && log "shot $a" ;;
    click) x=$(python3 -c "print(round($a*0.8))"); y=$(python3 -c "print(round(96+$b*0.8))"); cliclick "c:$x,$y" >/dev/null 2>&1; log "click $a,$b -> $x,$y" ;;
    wait) sleep "$a" ;;
    next) cliclick "c:155,656" >/dev/null 2>&1; log 'next' ;;
  esac
done < "$steps"
log 'done'
