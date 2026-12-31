cd /tmp/claude-0/s/062179889096/scratchpad/y26
for a in 0 134 268; do bl/bin/python scenes/i01/where.py $a $((a+134)) 2>&1 | grep -v "CUEW\|OCIO" & done; wait; ls -la scenes/i01/where-*.npz
