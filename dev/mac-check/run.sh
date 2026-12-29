#!/bin/bash
# run.sh OUT DECK... : opens decks in PowerPoint for Mac on a GitHub runner and photographs the screen (1024 x 768 there).
# decks.py builds them; plan.sh has a shell function for each deck, of the same name, that uses the helpers below.
set -u
out="$1"; shift; mkdir -p "$out"; out="$(cd "$out" && pwd)"; here="$(cd "$(dirname "$0")" && pwd)"; tmp="$(mktemp -d)"
ms() { perl -MTime::HiRes=time -MPOSIX=strftime -e '$t=time; printf "%s.%03d", strftime("%M:%S", localtime $t), ($t-int $t)*1000'; }
log() { echo "[$(ms)] $*" | tee -a "$out/steps.txt"; }
ui() { perl -e 'alarm 40; exec @ARGV' osascript -l JavaScript "$here/ui.js" "$@" 2>&1; }
key() { osascript -e "tell application \"System Events\" to key code $1" >/dev/null; }          # 124 right, 123 left, 49 space, 53 escape, 36 return
click() { cliclick "c:$(tr " " , <<<"$*")"; }
shot() { screencapture -x -t jpg "$tmp/$1.jpg"; echo "$1 $(ms)" >> "$out/shots.txt"; }         # NAME: goes to a sheet; NAME starting with "full-": kept whole
burst() { local i; for i in $(seq 1 "$2"); do shot "$1-$i"; done; }
colour() { shot look; python3 -c "from PIL import Image; print(*Image.open('$tmp/look.jpg').convert('RGB').getpixel(($1,$2)))"; }
ready() { local calm=0 i state said; for i in $(seq 1 30); do state="$(ui state)"
    case "$state" in
      dialog*) calm=0; said="$(ui macros disable | tail -1)"; case "$said" in *nothing*) log "dialog: $(ui dismiss | tr '\n' ' ' | cut -c1-400)" ;; esac ;;
      *AXStandardWindow*) calm=$((calm + 1)); [ $calm -ge 2 ] && return ;; *) calm=0 ;; esac; sleep 1.2; done; log "not calm: $state"; }
open_deck() { open -a "$app" "$1"; sleep 5; ready; sleep 2; }
close_deck() { osascript -e 'tell application "System Events" to keystroke "w" using command down'; sleep 2; case "$(ui state)" in dialog*) log "closing: $(ui dump | tr '\n' ' ' | cut -c1-300)"; osascript -e 'tell application "System Events" to keystroke "d" using command down'; sleep 1.5 ;; esac; }
log "macOS $(sw_vers -productVersion) $(uname -m), WebKit $(defaults read /System/Library/Frameworks/WebKit.framework/Resources/Info CFBundleVersion)"
(for i in 1 2 3 4; do brew install --cask microsoft-powerpoint && break; sleep $((i * 20)); brew update; done; brew install cliclick displayplacer) >"$tmp/brew.txt" 2>&1 & a=$!
python3 -m pip install -q --break-system-packages pillow 2>/dev/null || python3 -m pip install -q pillow
mkdir -p ~/Library/Fonts; cp "$here/../../assets/fonts/NotoSansKR-VF.subset.ttf" ~/Library/Fonts/
cc -framework ApplicationServices -o "$tmp/wheel" "$here/wheel.c" 2>&1 | tee -a "$out/steps.txt"
log "building: $(python3 --version)"; python3 "$here/decks.py" "$tmp/decks" "$@" 2>&1 | tee -a "$out/steps.txt"
wait $a; app='/Applications/Microsoft PowerPoint.app'; [ -d "$app" ] || { log 'no PowerPoint'; tail -25 "$tmp/brew.txt" | cut -c1-300 | tee -a "$out/steps.txt"; exit 1; }
log "PowerPoint $(defaults read "$app/Contents/Info.plist" CFBundleShortVersionString)"
defaults write com.microsoft.PowerPoint kSubUIAppCompletedFirstRunSetup1507 -bool true
defaults write com.microsoft.autoupdate2 HowToCheck -string Manual
sudo mdutil -a -i off >/dev/null 2>&1
. "$here/plan.sh"
# how long does a build take on a Mac that has nothing else to do?
for i in 1 2; do log "templates, build $i: $(python3 "$here/../../scripts/pptm.py" "$here/../../assets/templates" -o "$tmp/templates.pptm" 2>&1 | tail -1)"; done
log "one page: $(python3 "$here/../../scripts/pptm.py" "$here/../../assets/templates/kpi.html" -o "$tmp/one.pptm" 2>&1 | tail -1)"
line="$(displayplacer list | tee "$out/displays.txt" | grep '^displayplacer ' | tail -1)"; log "screen: $line"; display 1024x768
# on some of these machines PowerPoint says "This feature could not be started" for the first minutes: a small deck, until it runs there.
# The bar of that message is yellow, somewhere in the upper half of the slide.
yellow() { shot look; python3 -c "from PIL import Image; p = Image.open('$tmp/look.jpg').convert('RGB').crop((300, 130, 980, 460)).getdata(); print(sum(r > 235 and g > 225 and b < 225 and r - b > 20 for r, g, b in p) * 100 // len(p))"; }
for i in 1 2 3 4 5 6 7 8; do cp "$tmp/decks/$1.pptm" "$tmp/probe.pptm"; open -a "$app" "$tmp/probe.pptm"; [ $i = 1 ] && sleep 18; sleep 6; ready; sleep 4; c="$(yellow)"; cp "$tmp/look.jpg" "$out/probe-$i.jpg"; log "probe $i: $c % yellow"
  osascript -e 'tell application "System Events" to keystroke "w" using command down'; sleep 2; [ "$c" -lt 8 ] && break; sleep 10; done
for n in "$@"; do f="$(ls "$tmp/decks/$n".ppt?)"; cp "$f" "$tmp/"; log "== $n"; "$n" "$tmp/${f##*/}"; close_deck; done
sudo log show --last 40m --info --debug --predicate 'subsystem == "com.apple.WebKit" AND (eventMessage CONTAINS "crash" OR eventMessage CONTAINS "didTerminate" OR eventMessage CONTAINS "unresponsive" OR eventMessage CONTAINS "m_firstCallbackInCurrentRunloop")' --style compact 2>/dev/null | grep -v "^Timestamp" | cut -c1-220 | tail -60 > "$out/webkit.txt"
log "lost first signals: $(grep -c m_firstCallback "$out/webkit.txt")"
python3 "$here/sheet.py" "$tmp" "$out"; ls -la "$out" | tee -a "$out/steps.txt"
