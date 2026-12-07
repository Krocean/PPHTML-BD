#!/bin/bash
# Real PowerPoint for Mac on a GitHub-hosted macOS runner, without a Microsoft 365 sign-in:
# install it, walk through the first-run sheets into read-only mode, open the decks as .ppsm (straight into
# the slide show), click the native buttons and the live HTML, and take a screenshot after every step.
# No AppleEvents go to PowerPoint itself (they raise a macOS automation prompt over the screen); only
# System Events UI scripting (ui.js) and synthetic mouse/keyboard input (cliclick) are used.
#
#   bash dev/mac-lab/powerpoint.sh workshop.pptm probe.pptm out-folder [windows-built.pptm]
set -u
deck="$1"; probe="$2"; out="$3"; mkdir -p "$out"
here="$(cd "$(dirname "$0")" && pwd)"
tools="python3 $here/deck_tools.py"
log() { echo "[$(date +%T)] $*" | tee -a "$out/steps.log"; }
shot() { if screencapture -x "$out/$1.png" 2>>"$out/steps.log"; then log "shot $1"; else log "screencapture failed for $1"; fi; }
ui() { log "ui.js $1"; osascript -l JavaScript "$here/ui.js" "$1" >>"$out/steps.log" 2>&1; log "  -> exit $?"; }
click() { log "click $1 ($2)"; cliclick "c:$1" >>"$out/steps.log" 2>&1; }
key() { log "key $1"; cliclick "kp:$1" >>"$out/steps.log" 2>&1; }
# Screen point of a point given in the page's 1280x720 canvas: the fit stage scales by the frame width.
at() { awk -v l="$fl" -v t="$ft" -v w="$fw" -v x="$1" -v y="$2" 'BEGIN { s = w / 1280; printf "%d,%d", l + x * s, t + y * s }'; }

log "macOS $(sw_vers -productVersion), $(uname -m)"
log 'installing PowerPoint (Homebrew cask)'
if ! brew install --cask microsoft-powerpoint >"$out/brew.log" 2>&1; then
  log 'install failed'; tail -30 "$out/brew.log"; exit 1
fi
app='/Applications/Microsoft PowerPoint.app'
log "PowerPoint $(defaults read "$app/Contents/Info.plist" CFBundleShortVersionString 2>/dev/null)"
defaults write com.microsoft.PowerPoint kSubUIAppCompletedFirstRunSetup1507 -bool true
defaults write com.microsoft.autoupdate2 HowToCheck -string Manual
brew install cliclick >/dev/null 2>&1 && log 'cliclick ready' || log 'cliclick missing'

log 'opening the workshop deck'
open -a "$app" "$deck"
sleep 60
shot 01-opened
# Run 5: sales sheet -> "Skip/Continue to read-only mode" -> privacy notice -> "No, don't send optional data".
# Run 15: a deck with a VBA project (every deck since 3.2) first asks whether to disable its macros: Disable.
for i in 1 2 3 4 5 6 7 8 9 10 11 12 13 14; do
  state="$(osascript -l JavaScript "$here/ui.js" state 2>&1)"
  log "state: $state"
  case "$state" in dialog*) ;; *) break ;; esac
  log "macro sheet: $(osascript -l JavaScript "$here/ui.js" macros disable 2>&1 | tail -1)"
  ui dismiss
  sleep 6
done
shot 02-read-only
ui dump

# Run 16: a show started from the menu did not reach the screen of the runner (black, then the desktop): the
# show is opened as a .ppsm, which PowerPoint runs without asking about the macros.
log 'workshop deck as a slide show (.ppsm)'
$tools ppsm "$deck" "$out/workshop.ppsm"
open -a "$app" "$out/workshop.ppsm"
sleep 40
shot 10-workshop-slide1
point="$($tools button "$deck" "$out/10-workshop-slide1.png" 2)"
click "$point" 'native button to slide 2'
sleep 6; shot 11-workshop-slide2
key arrow-right; sleep 25; shot 12-workshop-slide3-calculator
read -r fl ft fw fh <<<"$($tools frame "$deck" "$out/12-workshop-slide3-calculator.png" 3)"
log "slide 3 frame on screen: left $fl top $ft size ${fw}x${fh}"
click "$(at 462 653)" 'calculator slider, right end (8 teams = 58 min)'
# Run 11: the first click into a block that does not have the focus yet may only focus it.
sleep 1; click "$(at 462 653)" 'calculator slider again'
sleep 3; shot 12b-calculator-8-teams
# Run 17: the page now lets the slider's focus go, so Esc + right arrow should reach the show.
key esc; sleep 2; key arrow-right; sleep 25; shot 13-workshop-slide4-simulator
if cmp -s "$out/12b-calculator-8-teams.png" "$out/13-workshop-slide4-simulator.png"; then
  log 'after the slider, Esc + right arrow did not change the slide: the native button instead'
  click "$($tools button "$deck" "$out/12b-calculator-8-teams.png" 4 3)" 'native button on slide 3 to slide 4'
  sleep 25; shot 13-workshop-slide4-simulator
else
  log 'after the slider, Esc + right arrow went on to slide 4'
fi
read -r fl ft fw fh <<<"$($tools frame "$deck" "$out/13-workshop-slide4-simulator.png" 4)"
log "slide 4 frame on screen: left $fl top $ft size ${fw}x${fh}"
click "$(at 1081 579)" 'simulator: fit the budget (66 min, 10:36, 4 min left)'
sleep 1; click "$(at 1081 579)" 'simulator: fit the budget again (it is idempotent)'
sleep 3; shot 13b-simulator-fit-budget
click "$(at 240 236)" 'simulator tab A/B'
sleep 4; shot 14-simulator-after-tab
key esc; sleep 4; key esc; sleep 4
shot 15-after-esc

log 'probe deck as a slide show'
$tools ppsm "$probe" "$out/probe.ppsm"
open -a "$app" "$out/probe.ppsm"
sleep 40
shot 20-probe
read -r fl ft fw fh <<<"$($tools frame "$probe" "$out/20-probe.png" 1)"
log "probe frame on screen: left $fl top $ft size ${fw}x${fh}"
# The Press button: 210 x 70 at the top right of the 1280x720 canvas.
click "$(at 1159 47)" 'probe Press'
sleep 3; shot 21-probe-after-press
# The yellow panel lists the CSS PowerPoint adds; enlarge it so it can be read.
sips -c 245 1024 --cropOffset 428 0 "$out/21-probe-after-press.png" --out "$out/21c-css.png" >/dev/null 2>&1 && sips -z 490 2048 "$out/21c-css.png" >/dev/null 2>&1 && log 'css panel enlarged'
click "$(at 1159 47)" 'probe Press again'
log 'typing into the probe'
cliclick t:abc >>"$out/steps.log" 2>&1
sleep 3; shot 22-probe-after-typing
log 'slide 2 of the probe deck: a page that loads its files while it runs (fetch, modules, worker)'
# Run 11: with the focus in the block the arrow keys stay in the page; Esc gives it back to PowerPoint.
key esc; sleep 2
key arrow-right; sleep 25; shot 22b-files-page
log 'slide 3 of the probe deck: which ways of loading a module work in the content block'
key arrow-right; sleep 25; shot 22c-module-probe
log 'slide 4 of the probe deck: the kit blank page (body grid, PH.deck)'
# (nothing was clicked on slide 2: the keys are still with PowerPoint)
key arrow-right; sleep 25; shot 23-kit-page
log 'pointer to the bottom-right corner (the kit tool bar shows there)'
cliclick "m:$(at 1200 650)" "m:$(at 1272 712)" >>"$out/steps.log" 2>&1
sleep 3; shot 24-kit-page-toolbar
# Run 14: the page reads its canvas coordinates. Focus the block on an empty spot, open the bar again,
# switch the pen on (its button sits at about 1195,696 of the canvas) and draw from 300,200 to 600,400.
click "$(at 100 650)" 'kit page: empty spot (focus)'
cliclick "m:$(at 1200 650)" "m:$(at 1272 712)" >>"$out/steps.log" 2>&1
sleep 2; click "$(at 1195 696)" 'kit tool bar: pen'
sleep 2
log 'drawing with the pen from canvas 300,200 to 600,400'
cliclick "dd:$(at 300 200)" "dm:$(at 375 250)" "dm:$(at 450 300)" "dm:$(at 525 350)" "du:$(at 600 400)" >>"$out/steps.log" 2>&1
sleep 2; shot 25-kit-pen-stroke
ui dump

# Runs 14-15: a deck built on Windows (VBA host + the same pages as content blocks), in a fresh PowerPoint
# with the macro setting of Preferences > Security (read at start): "warn" and "enable all". The blocks have
# to run either way, and the VBA must stay quiet on a Mac (no compile error, no Visual Basic window).
hybrid="${4:-}"
if [ -n "$hybrid" ] && [ -f "$hybrid" ]; then
  i=3
  for mode in disable enable; do
    killall "Microsoft PowerPoint" >/dev/null 2>&1; sleep 6
    # Run 17: the macros certainly off (no question) or certainly on, then the deck as a .ppsm.
    if [ "$mode" = enable ]; then setting=EnabledAll; else setting=DisabledWithoutWarnings; fi
    defaults write com.microsoft.PowerPoint VisualBasicMacroExecutionState -string "$setting"
    log "Windows-built deck, macro setting $setting"
    $tools ppsm "$hybrid" "$out/hybrid-$mode.ppsm"
    open -a "$app" "$out/hybrid-$mode.ppsm"
    sleep 35; shot "${i}0-hybrid-$mode-opened"
    for k in 1 2 3 4 5 6 7 8; do
      log "macro sheet: $(osascript -l JavaScript "$here/ui.js" macros $mode 2>&1 | tr '\n' ' ' | cut -c1-600)"
      sleep 4
      state="$(osascript -l JavaScript "$here/ui.js" state 2>&1)"
      log "state: $state"
      case "$state" in dialog*) ui dismiss; sleep 6 ;; *) break ;; esac
    done
    ui dump
    sleep 10; shot "${i}1-hybrid-$mode-slide1"
    read -r fl ft fw fh <<<"$($tools frame "$hybrid" "$out/${i}1-hybrid-$mode-slide1.png" 1)"
    log "hybrid slide 1 frame: left $fl top $ft size ${fw}x${fh}"
    click "$(at 462 653)" 'hybrid calculator slider, right end (8 teams = 58 min)'
    sleep 1; click "$(at 462 653)" 'hybrid calculator slider again'
    sleep 3; shot "${i}2-hybrid-$mode-8-teams"
    # Run 14: after the slider, Esc and the right arrow did not change the slide. Try it, then the show's own
    # tool bar (its right arrow, bottom left).
    key esc; sleep 2; key arrow-right; sleep 8; shot "${i}3a-hybrid-$mode-esc-arrow"
    cp "$out/${i}3a-hybrid-$mode-esc-arrow.png" "$out/${i}3b-hybrid-$mode-title-esc-arrow.png"
    if cmp -s "$out/${i}2-hybrid-$mode-8-teams.png" "$out/${i}3a-hybrid-$mode-esc-arrow.png"; then
      # Run 16: does the slider keep the keys? Click a spot of the page that takes no focus, then Esc + arrow.
      log 'Esc + right arrow left the slide as it was: a click on the page title, then Esc + right arrow'
      click "$(at 300 30)" 'page header (not focusable)'
      sleep 1; key esc; sleep 2; key arrow-right; sleep 8; shot "${i}3b-hybrid-$mode-title-esc-arrow"
    fi
    if cmp -s "$out/${i}2-hybrid-$mode-8-teams.png" "$out/${i}3b-hybrid-$mode-title-esc-arrow.png"; then
      log 'still on slide 1: the tool bar arrow instead'
      click '155,656' 'slide show tool bar: next'
      sleep 25
    else
      log 'Esc + right arrow changed the picture'
      sleep 18
    fi
    shot "${i}3-hybrid-$mode-slide2"
    read -r fl ft fw fh <<<"$($tools frame "$hybrid" "$out/${i}3-hybrid-$mode-slide2.png" 2)"
    click "$(at 1081 579)" 'hybrid simulator: fit the budget'
    sleep 1; click "$(at 1081 579)" 'hybrid simulator: fit the budget again'
    sleep 3; shot "${i}4-hybrid-$mode-fit-budget"
    ui dump
    # A click on the slide outside the block (the black band below it) is PowerPoint's: next = end of show.
    click '512,730' 'black band below the slide'
    sleep 4; shot "${i}5-hybrid-$mode-after-band-click"
    key esc; sleep 2; key esc; sleep 4
    i=$((i + 1))
  done
fi
# A deck built on Windows from the files page (fetch, XMLHttpRequest, modules, a worker, import()): in the block
# it has to show "ALL 6 OK" as it does in the slide show on Windows.
# The decks after it are opened the same way: the wide page (dev/policy-page: XMLHttpRequest in several kinds,
# a script element made by a script, a worker, modules that import each other and JSON), built on Windows and
# built on this Mac. It has to say "11 of 11" with the values the test in dev/test_portable_pptm.py expects.
n=5
for files in "${@:5}"; do
  if [ -n "$files" ] && [ -f "$files" ]; then
    name="$(basename "$files" .pptm)"
    killall "Microsoft PowerPoint" >/dev/null 2>&1; sleep 6
    defaults write com.microsoft.PowerPoint VisualBasicMacroExecutionState -string DisabledWithoutWarnings
    log "deck $name"
    $tools ppsm "$files" "$out/$name.ppsm"
    open -a "$app" "$out/$name.ppsm"
    sleep 45; shot "${n}0-$name"
    for k in 1 2 3; do
      state="$(osascript -l JavaScript "$here/ui.js" state 2>&1)"
      log "state: $state"
      case "$state" in dialog*) ui dismiss; sleep 8 ;; *) break ;; esac
    done
    sleep 10; shot "${n}1-$name"
    key esc; sleep 2; key esc; sleep 4
  else
    log "no deck $files"
  fi
  n=$((n + 1))
done
log 'processes at the end'
ps -axo pid,comm | grep -iE 'powerpoint|webkit|webcontent|addin|webview' | grep -v grep | tee -a "$out/steps.log"
log 'done'
