# Part of plan.sh: when and why the graphics process of WebKit ended during the show.
/usr/bin/log show --last "${1:-16m}" --style compact --info --predicate 'eventMessage CONTAINS "GPUProcess" OR eventMessage CONTAINS "GPU process" OR eventMessage CONTAINS "WebKit.GPU"' 2>/dev/null | grep -iE 'unresponsive|terminat|exited|jetsam|crash|did become|timed out|launch' | cut -c1-420 | tail -80 > "$out/gpu.txt"
ls -la ~/Library/Logs/DiagnosticReports /Library/Logs/DiagnosticReports 2>/dev/null | grep -iE 'webkit|powerpoint|jetsam' >> "$out/gpu.txt"
for f in $(ls -t ~/Library/Logs/DiagnosticReports/*WebKit*.ips 2>/dev/null | head -2); do head -c 6000 "$f" > "$out/$(basename "$f").txt"; done
log "graphics process: $(grep -ciE 'unresponsive|terminat|exited|crash' "$out/gpu.txt") lines"
