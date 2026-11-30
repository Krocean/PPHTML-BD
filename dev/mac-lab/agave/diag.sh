#!/bin/bash
# The example slides that stayed at their first frame on a Mac, each with a diagnostic panel (errors, pptshow,
# animations, frames, visibility): one screenshot at 4 s and one at 18 s per slide, the tool bar arrow between.
#   bash dev/mac-lab/agave/diag.sh diag-lab.pptm out-folder
set -u
deck="$1"; out="$2"; mkdir -p "$out"
here="$(cd "$(dirname "$0")/.." && pwd)"
tools="python3 $here/deck_tools.py"
log() { echo "[$(date +%T)] $*" | tee -a "$out/steps.log"; }
shot() { screencapture -x "$out/$1.png" && log "shot $1"; }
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
count="$($tools slides "$deck")"
$tools ppsm "$deck" "$out/diag.ppsm"
open -a "$app" "$out/diag.ppsm"
sleep 4
s=1
while [ "$s" -le "$count" ]; do
  shot "s$s-04"; sleep 14; shot "s$s-18"
  if [ "$s" -lt "$count" ]; then cliclick "c:155,656" >/dev/null 2>&1; sleep 4; fi
  s=$((s + 1))
done
log 'done'