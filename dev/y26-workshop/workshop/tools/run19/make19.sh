#!/bin/bash
# make19.sh : packs log19.pptm for this test out of the deck as it is NOW: a copy of it, build, still pictures, pack with the notes on the Mac pages (about 3 minutes; two threads)
set -eu
here="$(cd "$(dirname "$0")" && pwd)"; Y="$(cd "$here/../.." && pwd)"; C="$Y/deck/.build/t19-$(date -u +%H%M)"; mkdir "$C"
take() { cp -a "$Y/deck/src" "$Y/deck/media" "$Y/deck/deck.json" "$Y/deck/SOURCES.md" "$C/"; }
take; for i in 1 2 3 4 5 6; do diff -rq "$Y/deck/src" "$C/src" && diff -rq "$Y/deck/media" "$C/media" && break; echo 'somebody is writing there: once more'; sleep 5; take; done   # (nothing half written)
cd "$Y/tools"; python3 -I "$here/try19.py" > "$here/try19.json"
run() { nice -n "${NICE:-10}" "$@"; }
run node deck.mjs build "$C"; run node deck.mjs stills "$C"; WOW_LOG=1 WOW_TRY="$here/try19.json" run node deck.mjs wrap "$C"
cp "$C"/*.pptm "$here/log19.pptm"; ls -la "$here/log19.pptm"; echo "the copy: $C"
