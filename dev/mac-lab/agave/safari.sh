#!/bin/bash
# WebGL on the runner's screen outside PowerPoint: the same pages in Safari. If Safari shows the 3D scene and
# PowerPoint's block does not, the block's compositing is the cause; if both are black, the virtual machine is.
#   bash dev/mac-lab/agave/safari.sh out-folder
set -u
out="$1"; mkdir -p "$out"
here="$(cd "$(dirname "$0")" && pwd)"
log() { echo "[$(date +%T)] $*" | tee -a "$out/steps.log"; }
killall "Microsoft PowerPoint" >/dev/null 2>&1; sleep 3
for page in webgl-probe spacex-2; do
  open -a Safari "$here/$page.html"
  sleep 25
  screencapture -x "$out/safari-$page.png" && log "shot safari-$page"
done
osascript -e 'tell application "System Events" to keystroke "q" using command down' >/dev/null 2>&1 || true
log 'safari done'