#!/bin/bash
# win14.sh out log14.tar.xz : the page for Windows with its films in AV1 and in H.264 of the same size, in a real Edge (win.cjs and mp4.js lie beside this file; the archive holds the two pages and a folder of single films).
# First what the decoder makes of each film. Then whole shows, the two forms in turns, twice, because the machine is not equally busy all the time: one in which the decoder has to hand over every picture at once (as it is now)
# and one in which it may keep some to itself (?latency=0). In the end both turning fast, and photographs
set -u
out="$1"; mkdir -p "$out"; here="$(cd "$(dirname "$0")" && pwd)"; tmp="$(mktemp -d)"; w() { cygpath -w "$1"; }
(cd "$tmp" && npm init -y >/dev/null && npm i --no-audit --no-fund playwright-core@1.56.1 2>&1 | tail -1); cp "$here/win.cjs" "$here/mp4.js" "$tmp/"
python -c "import sys, tarfile; tarfile.open(sys.argv[1]).extractall(sys.argv[2])" "$(w "$2")" "$(w "$tmp")" 2>&1 | grep -v -i deprecat | tail -2; ls -la "$tmp"
powershell -NoProfile -Command "(Get-CimInstance Win32_OperatingSystem).Caption; (Get-CimInstance Win32_Processor).Name; (Get-CimInstance Win32_Processor).NumberOfLogicalProcessors; (Get-Item 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe').VersionInfo.ProductVersion" | tee "$out/steps.txt"
export NODE_PATH="$(w "$tmp/node_modules")"
play() { # heading, folder for the pictures, DO, page, switches of the page
  echo "=== $1" | tee -a "$out/steps.txt"; DO="$3" QUERY="$5" TURNS=2,8 PICS=.5 node "$(w "$tmp/win.cjs")" "$(w "$out/$2")" "$(w "$tmp/$4")" "$(w "$tmp/films14")" 2>&1 | tee -a "$out/steps.txt"; }
play "decoders" h264 decoders one-h264.html ""
for round in 1 2; do for f in h264 av1; do play "$f, every picture at once, round $round" $f show one-$f.html ""; play "$f, may keep some, round $round" $f show one-$f.html "&latency=0"; done; done
for f in h264 av1; do play "$f fast, may keep some" $f fast one-$f.html "&latency=0"; play "$f pictures" $f pictures one-$f.html "&latency=0"; done
rm -r "$tmp"
