#!/bin/bash
# Temporary: win26.sh out file.pptm : the finished deck on a real Windows (win26.cjs): Edge, Direct3D 11
set -u
out="$1"; mkdir -p "$out"; here="$(cd "$(dirname "$0")" && pwd)"; tmp="$(mktemp -d)"
(cd "$tmp" && npm init -y >/dev/null && npm i --no-audit --no-fund playwright-core@1.56.1 2>&1 | tail -1); cp "$2" "$tmp/deck.pptm"
powershell -NoProfile -Command "(Get-CimInstance Win32_OperatingSystem).Caption; (Get-CimInstance Win32_Processor).Name; (Get-CimInstance Win32_Processor).NumberOfLogicalProcessors; (Get-Item 'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe').VersionInfo.ProductVersion" | tee "$out/steps.txt"
NODE_PATH="$(cygpath -w "$tmp/node_modules")" node "$(cygpath -w "$here/win26.cjs")" "$(cygpath -w "$out")" "$(cygpath -w "$tmp/deck.pptm")" 2>&1 | tee -a "$out/steps.txt"
