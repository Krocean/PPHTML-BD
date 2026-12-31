#!/bin/bash
# Temporary check in PowerPoint for Mac: opens one file, starts the show, photographs every slide a few times.
# run40.sh out-folder file.pptm slides "seconds seconds ..." (when to photograph a slide, counted from its start)
# A fifth argument: the seconds for the last slide. FILM="seconds of film": the show is filmed instead, "seconds ..." is then when the next slide is asked for.
set -u
out="$1"; file="$2"; many="$3"; at="$4"; more="${5:-}"; mkdir -p "$out"; here="$(cd "$(dirname "$0")" && pwd)"; tmp="$(mktemp -d)"
log() { echo "[$(date +%M:%S)] $*" | tee -a "$out/steps.txt"; }
ui() { osascript -l JavaScript "$here/ui.js" "$@" 2>&1; }
log "macOS $(sw_vers -productVersion) $(uname -m) cores $(sysctl -n hw.ncpu)"
brew install --cask microsoft-powerpoint >"$tmp/brew.txt" 2>&1 & a=$!
python3 -m pip install -q --break-system-packages pillow 2>/dev/null || python3 -m pip install -q pillow
wait $a || { log 'install failed'; tail -5 "$tmp/brew.txt"; exit 1; }
app='/Applications/Microsoft PowerPoint.app'; log "PowerPoint $(defaults read "$app/Contents/Info.plist" CFBundleShortVersionString)"
defaults write com.microsoft.PowerPoint kSubUIAppCompletedFirstRunSetup1507 -bool true
defaults write com.microsoft.autoupdate2 HowToCheck -string Manual
sudo mdutil -a -i off >/dev/null 2>&1
ready() { local calm=0 i state said; for i in $(seq 1 30); do state="$(ui state)"
    case "$state" in
      dialog*) calm=0; said="$(ui macros disable | tail -1)"; case "$said" in *nothing*) if [ "$1" = 1 ]; then log "dismiss: $(ui dismiss | tail -1)"; else log "a dialog without a macro question: $(ui dump | tr '\n' ' ' | cut -c1-300)"; fi ;; esac ;;
      *AXStandardWindow*) calm=$((calm + 1)); [ $calm -ge 2 ] && return ;; *) calm=0 ;; esac; sleep 1.2; done; log "not calm: $state"; }
cp "$here/pace5.pptm" "$tmp/00-probe.pptm"
for i in 1 2 3 4 5 6 7 8 9; do open -a "$app" "$tmp/00-probe.pptm"; if [ $i = 1 ]; then sleep 22; else sleep 6; fi; ready $i; sleep 4; screencapture -x -t jpg "$tmp/probe.jpg"; b="$(python3 "$here/bar.py" "$tmp/probe.jpg")"; log "probe $i: $b"
  osascript -e 'tell application "System Events" to keystroke "w" using command down'; sleep 2; [ "$b" = ok ] && break; sleep 10; done
cp "$file" "$tmp/deck.pptm"; open -a "$app" "$tmp/deck.pptm"; sleep 5; ready 2; sleep 2
if [ -n "${FILM:-}" ]; then . "$here/film.sh"; log done; exit 0; fi
ui show >/dev/null; sleep 5
for i in $(seq 1 "$many"); do [ $i -gt 1 ] && osascript -e 'tell application "System Events" to key code 124'; last=0
  w="$at"; [ $i = "$many" ] && [ -n "$more" ] && w="$more"
  for s in $w; do sleep "$(python3 -c "print($s-$last)")"; last=$s; screencapture -x -t jpg "$out/$i-$s.jpg"; done; done
osascript -e 'tell application "System Events" to key code 53'
log done
