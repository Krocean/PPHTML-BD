#!/bin/bash
# win15.sh out file.pptm : the page for Windows out of the packed deck, in a real Edge (win.cjs lies beside this file): two whole shows, one turning fast, and photographs: the opening, the turns into 3 and 8, and pages 2, 5, 7, 9, 11, 12 and 13 while their small scenes play
set -u
out="$1"; mkdir -p "$out"; here="$(cd "$(dirname "$0")" && pwd)"; tmp="$(mktemp -d)"; w() { cygpath -w "$1"; }
(cd "$tmp" && npm init -y >/dev/null && npm i --no-audit --no-fund playwright-core@1.56.1 2>&1 | tail -1); cp "$here/win.cjs" "$here/mp4.js" "$tmp/"; cp "$2" "$tmp/deck.pptm"
powershell -NoProfile -Command "(Get-CimInstance Win32_OperatingSystem).Caption; (Get-CimInstance Win32_Processor).Name; (Get-CimInstance Win32_Processor).NumberOfLogicalProcessors; (Get-Item 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe').VersionInfo.ProductVersion" | tee "$out/steps.txt"
export NODE_PATH="$(w "$tmp/node_modules")"
play() { echo "=== $1" | tee -a "$out/steps.txt"; DO="$2" TIMES="${3:-1}" PICS=.75 TURNS=2,3,5,7,8,9,11,12,13 SCENES="2:1,2.5,6.5,11.5 5:1,3,8,11.5 7:2.6,6.5,10 9:2.5,6.5,11 11:3.5,8.5,12.5 12:4,8.5,12 13:4,10,14,30,44,50,58,64,68,72,76" node "$(w "$tmp/win.cjs")" "$(w "$out")" "$(w "$tmp/deck.pptm")" 2>&1 | tee -a "$out/steps.txt"; }
play 'two shows' show 2; play 'turning fast' fast; play 'photographs' pictures
rm -r "$tmp"
