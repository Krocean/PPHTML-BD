#!/bin/bash
# Real PowerPoint for Mac on a GitHub-hosted macOS runner: install it, open the deck, start the slide show,
# click the native buttons and take a screenshot after every step. Nothing here signs in to Microsoft 365,
# so the interactive content may legitimately stay a picture; the screenshots say what a viewer without an
# account sees. Every step is allowed to fail: the log and the pictures are the result.
#
#   bash dev/mac-lab/powerpoint.sh deck.pptm out-folder
set -u
deck="$1"; out="$2"; mkdir -p "$out"
here="$(cd "$(dirname "$0")" && pwd)"
log() { echo "[$(date +%T)] $*" | tee -a "$out/steps.log"; }
shot() { if screencapture -x "$out/$1.png" 2>>"$out/steps.log"; then log "shot $1"; else log "screencapture failed for $1"; fi; }
as() { log "osascript: $1"; osascript -e "$1" >>"$out/steps.log" 2>&1; log "  -> exit $?"; }

log "macOS $(sw_vers -productVersion), $(uname -m)"
system_profiler SPDisplaysDataType 2>/dev/null | grep -E 'Resolution|Retina' | tee -a "$out/steps.log"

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
sleep 75
shot 01-opened
as 'tell application "System Events" to get name of every window of process "Microsoft PowerPoint"'
as 'tell application "Microsoft PowerPoint" to get name of active presentation'
as 'tell application "Microsoft PowerPoint" to get count of slides of active presentation'
# A sign-in or activation sheet may be in front: Esc once, then look again.
as 'tell application "System Events" to key code 53'
sleep 5
shot 02-after-esc

log 'slide show from the beginning'
as 'tell application "Microsoft PowerPoint" to run slide show (slide show settings of active presentation)'
sleep 12
shot 03-show-slide1

# Click the second native button of slide 1 ("6팀 기준안 보기" -> slide 2) at its place on the screen.
size="$(python3 - "$out/03-show-slide1.png" <<'EOF'
import struct, sys
with open(sys.argv[1], 'rb') as f:
    head = f.read(24)
print(*struct.unpack('>II', head[16:24]))
EOF
)"
log "screenshot pixels: $size"
point="$(python3 - "$deck" $size <<'EOF'
import re, sys, zipfile
deck, w, h = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
with zipfile.ZipFile(deck) as z:
    pres = z.read('ppt/presentation.xml').decode()
    slide = z.read('ppt/slides/slide1.xml').decode()
cx, cy = map(int, re.search(r'sldSz cx="(\d+)" cy="(\d+)"', pres).groups())
shapes = re.findall(r'name="Go to slide (\d+)".*?<a:off x="(\d+)" y="(\d+)"\s*/>\s*<a:ext cx="(\d+)" cy="(\d+)"', slide, re.S)
target = next(s for s in shapes if s[0] == '2')
x, y, sw, sh = map(int, target[1:])
# The show fills the screen keeping the slide's aspect ratio (letterbox).
scale = min(w / cx, h / cy)
left, top = (w - cx * scale) / 2, (h - cy * scale) / 2
px, py = left + (x + sw / 2) * scale, top + (y + sh / 2) * scale
# cliclick works in points; runner displays are not Retina, so pixels are points.
print(f'{round(px)},{round(py)}')
EOF
)"
log "button '6 teams' at $point"
if command -v cliclick >/dev/null && [ -n "$point" ]; then
  cliclick "c:$point" >>"$out/steps.log" 2>&1; log "  click exit $?"
  sleep 6; shot 04-after-button-to-slide2
fi

log 'to slide 3 (calculator content block)'
as 'tell application "Microsoft PowerPoint" to go to slide (slide show view of slide show window 1) number 3'
sleep 30
shot 05-show-slide3
log 'to slide 4 (workshop simulator content block)'
as 'tell application "Microsoft PowerPoint" to go to slide (slide show view of slide show window 1) number 4'
sleep 30
shot 06-show-slide4
as 'tell application "Microsoft PowerPoint" to exit slide show (slide show view of slide show window 1)'
sleep 5
shot 07-edit-view

log 'windows and processes at the end'
as 'tell application "System Events" to get name of every window of every process whose background only is false'
ps -axo pid,comm | grep -iE 'powerpoint|webkit|office|addin' | grep -v grep | tee -a "$out/steps.log"
# Office writes add-in and web view diagnostics here.
find ~/Library/Containers/com.microsoft.Powerpoint/Data/Library/Logs -type f -newer "$deck" 2>/dev/null | head -20 | tee -a "$out/steps.log"
log 'done'
