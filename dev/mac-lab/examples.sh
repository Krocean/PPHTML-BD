#!/bin/bash
# The example decks (Krocean/ppt-html-examples, upgraded with scripts/upgrade_pptm.py) on real PowerPoint for
# Mac: each deck as a slide show (.ppsm), one screenshot per slide after it has settled, the right arrow to go
# on. Nothing is clicked inside the pages here (dev/mac-lab parity checks do that in WebKit), so the keys stay
# with PowerPoint. Same conventions as powerpoint.sh (no AppleEvents to PowerPoint, System Events + cliclick).
#
#   bash dev/mac-lab/examples.sh out-folder deck1.pptm deck2.pptm ...
set -u
out="$1"; shift; mkdir -p "$out"
here="$(cd "$(dirname "$0")" && pwd)"
tools="python3 $here/deck_tools.py"
log() { echo "[$(date +%T)] $*" | tee -a "$out/steps.log"; }
shot() { if screencapture -x "$out/$1.png" 2>>"$out/steps.log"; then log "shot $1"; else log "screencapture failed for $1"; fi; }
ui() { log "ui.js $1"; osascript -l JavaScript "$here/ui.js" "$1" >>"$out/steps.log" 2>&1; log "  -> exit $?"; }
key() { log "key $1"; cliclick "kp:$1" >>"$out/steps.log" 2>&1; }

log "macOS $(sw_vers -productVersion), $(uname -m)"
if ! brew install --cask microsoft-powerpoint >"$out/brew.log" 2>&1; then
  log 'install failed'; tail -30 "$out/brew.log"; exit 1
fi
app='/Applications/Microsoft PowerPoint.app'
log "PowerPoint $(defaults read "$app/Contents/Info.plist" CFBundleShortVersionString 2>/dev/null)"
defaults write com.microsoft.PowerPoint kSubUIAppCompletedFirstRunSetup1507 -bool true
defaults write com.microsoft.autoupdate2 HowToCheck -string Manual
brew install cliclick >/dev/null 2>&1 && log 'cliclick ready' || log 'cliclick missing'

# The first deck in the editor: the first-run sheets and the macro question (answered "Disable Macros").
open -a "$app" "$1"
sleep 60
shot 00-opened
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14; do
  state="$(osascript -l JavaScript "$here/ui.js" state 2>&1)"
  log "state: $state"
  case "$state" in dialog*) ;; *) break ;; esac
  log "macro sheet: $(osascript -l JavaScript "$here/ui.js" macros disable 2>&1 | tail -1)"
  ui dismiss
  sleep 6
done
shot 01-ready

n=0
for deck in "$@"; do
  n=$((n + 1)); tag=$(printf '%02d' "$n")
  count="$($tools slides "$deck")"
  log "deck $tag $(basename "$deck"): $count slides"
  echo "$tag $(basename "$deck") $count" >>"$out/decks.txt"
  $tools ppsm "$deck" "$out/deck$tag.ppsm"
  open -a "$app" "$out/deck$tag.ppsm"
  sleep 40
  s=1
  while [ "$s" -le "$count" ]; do
    shot "d$tag-s$(printf '%02d' "$s")"
    # Run 2: a page that holds the keyboard focus kept the right arrow (its own next() does nothing on a Mac);
    # the slide show's own tool bar arrow (bottom left) always goes on.
    if [ "$s" -lt "$count" ]; then cliclick "c:155,656" >>"$out/steps.log" 2>&1; log "tool bar next"; sleep 16; fi
    s=$((s + 1))
  done
  key esc; sleep 3; key esc; sleep 6
  rm -f "$out/deck$tag.ppsm"
done
log 'done'
