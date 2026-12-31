cd /tmp/claude-0/s/062179889096/scratchpad/y26
for v in ".42 1" ".26 1" ".30 0"; do n=$(echo $v | tr -d ' .'); DAWN="$v" bl/bin/python k/peek.py scenes/x13/x13-dawn.py a 3.0,4.95,5.7 --w 1280 --spp 10 --cols 3 --threads 3 --out look/dawn-$n.jpg 2>&1 | grep -v "OCIO\|CUEW" | tail -1; done
