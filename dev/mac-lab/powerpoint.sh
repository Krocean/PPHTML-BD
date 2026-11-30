#!/bin/bash
# Real PowerPoint for Mac on a GitHub-hosted macOS runner: install it, open the deck, start the slide show,
# click the native buttons and take a screenshot after every step. Nothing here signs in to Microsoft 365
# (run 1 showed a full-screen Microsoft 365 sales sheet in front of everything), so this also records what a
# viewer without a subscription sees. Every step may fail: the log and the pictures are the result.
#
#   bash dev/mac-lab/powerpoint.sh deck.pptm out-folder
set -u
deck="$1"; out="$2"; mkdir -p "$out"
here="$(cd "$(dirname "$0")" && pwd)"
tools="python3 $here/deck_tools.py"
log() { echo "[$(date +%T)] $*" | tee -a "$out/steps.log"; }
shot() { if screencapture -x "$out/$1.png" 2>>"$out/steps.log"; then log "shot $1"; else log "screencapture failed for $1"; fi; }
# AppleScript with a short timeout: a PowerPoint that is blocked by a sheet does not answer at all.
as() { log "osascript: $1"; osascript -e 'with timeout of 25 seconds' -e "$1" -e 'end timeout' >>"$out/steps.log" 2>&1; local r=$?; log "  -> exit $r"; return $r; }
ui() { log "ui.js $1"; osascript -l JavaScript "$here/ui.js" "$1" >>"$out/steps.log" 2>&1; log "  -> exit $?"; }

log "macOS $(sw_vers -productVersion), $(uname -m)"
log 'installing PowerPoint (Homebrew cask)'
if ! brew install --cask microsoft-powerpoint >"$out/brew.log" 2>&1; then
  log 'install failed'; tail -30 "$out/brew.log"; exit 1
fi
app='/Applications/Microsoft PowerPoint.app'
log "PowerPoint $(defaults read "$app/Contents/Info.plist" CFBundleShortVersionString 2>/dev/null)"
# Skip first-run screens and update checks (documented admin preferences for Office for Mac).
defaults write com.microsoft.PowerPoint kSubUIAppCompletedFirstRunSetup1507 -bool true
defaults write com.microsoft.PowerPoint ShowWhatsNewOnLaunch -bool false
defaults write com.microsoft.office ShowWhatsNewOnLaunch -bool false
defaults write com.microsoft.office DiagnosticDataTypePreference -string ZeroDiagnosticData
defaults write com.microsoft.autoupdate2 HowToCheck -string Manual
defaults write com.microsoft.autoupdate2 AcknowledgedDataCollectionPolicy -string RequiredDataOnly
brew install cliclick >/dev/null 2>&1 && log 'cliclick ready' || log 'cliclick missing'

log 'opening the deck'
open -a "$app" "$deck"
sleep 60
shot 01-opened
ui dump
# Run 2 met: sales sheet -> "Skip/Continue to read-only mode" -> privacy notice ("Next" ...).
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14; do
  ui dismiss
  sleep 6
  shot "02-dismiss-$i"
  # "get name" is answered by macOS itself; counting presentations needs PowerPoint's own event loop.
  if osascript -e 'with timeout of 10 seconds' -e 'tell application "Microsoft PowerPoint" to count presentations' -e 'end timeout' >/dev/null 2>&1; then
    log "PowerPoint answers AppleEvents again after $i step(s)"; break
  fi
done
ui dump

log 'opening the deck again after the sheets'
open -a "$app" "$deck"
sleep 30
shot 03-reopened
ui dump
as 'tell application "Microsoft PowerPoint" to get name of active presentation'
as 'tell application "Microsoft PowerPoint" to get count of slides of active presentation'

log 'slide show from the beginning (AppleScript)'
if as 'tell application "Microsoft PowerPoint" to run slide show (slide show settings of active presentation)'; then
  sleep 12
else
  # A .ppsm opens straight into the slide show without asking PowerPoint for anything.
  log 'slide show through a .ppsm copy'
  $tools ppsm "$deck" "$out/deck.ppsm"
  open -a "$app" "$out/deck.ppsm"
  sleep 40
fi
shot 04-show-slide1

point="$($tools button "$deck" "$out/04-show-slide1.png" 2)"
log "button to slide 2 at $point"
if command -v cliclick >/dev/null && [ -n "$point" ]; then
  cliclick "c:$point" >>"$out/steps.log" 2>&1; log "  click exit $?"
  sleep 6; shot 05-after-button-to-slide2
fi

log 'next slides with the arrow key (the show has the focus after the click)'
cliclick kp:arrow-right >>"$out/steps.log" 2>&1; sleep 30; shot 06-slide3-calculator
cliclick kp:arrow-right >>"$out/steps.log" 2>&1; sleep 30; shot 07-slide4-simulator
ui dump
cliclick kp:esc >>"$out/steps.log" 2>&1; sleep 5; shot 08-after-esc

log 'processes at the end'
ps -axo pid,comm | grep -iE 'powerpoint|webkit|office|addin|webview' | grep -v grep | tee -a "$out/steps.log"
find ~/Library/Containers/com.microsoft.Powerpoint/Data/Library/Logs -type f -newer "$deck" 2>/dev/null | head -20 | tee -a "$out/steps.log"
log 'done'
