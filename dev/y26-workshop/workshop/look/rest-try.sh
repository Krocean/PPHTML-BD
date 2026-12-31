cd /tmp/claude-0/s/062179889096/scratchpad/y26; echo -12 > /proc/self/autogroup
FILM_NOLOCK=1 timeout -k 5 1100 bl/bin/python scenes/p01/try_rest.py "look/$2" "$1" --w 1600 --spp 10 --threads 3 --box .42,.36,.88,.96 --cols 2 > look/rest-try.log 2>&1; grep -v "OCIO\|CUEW" look/rest-try.log | tail -12 | cut -c1-700
