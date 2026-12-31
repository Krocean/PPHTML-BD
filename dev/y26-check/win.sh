#!/bin/bash
# win.sh out file.pptm films : the deck and its films on a real Windows (win.cjs, mp4.js and the folder of films lie beside this file): Edge, Direct3D 11
set -u
out="$1"; mkdir -p "$out"; here="$(cd "$(dirname "$0")" && pwd)"; tmp="$(mktemp -d)"
(cd "$tmp" && npm init -y >/dev/null && npm i --no-audit --no-fund playwright-core@1.56.1 2>&1 | tail -1); cp "$2" "$tmp/deck.pptm"; cp "$here/win.cjs" "$here/mp4.js" "$tmp/"; cp -r "$3" "$tmp/films"
powershell -NoProfile -Command "(Get-CimInstance Win32_OperatingSystem).Caption; (Get-CimInstance Win32_Processor).Name; (Get-CimInstance Win32_Processor).NumberOfLogicalProcessors; (Get-Item 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe').VersionInfo.ProductVersion" | tee "$out/steps.txt"
NODE_PATH="$(cygpath -w "$tmp/node_modules")" node "$(cygpath -w "$tmp/win.cjs")" "$(cygpath -w "$out")" "$(cygpath -w "$tmp/deck.pptm")" "$(cygpath -w "$tmp/films")" 2>&1 | tee -a "$out/steps.txt"
