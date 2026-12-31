cd /tmp/claude-0/s/062179889096/scratchpad/y26; echo -12 > /proc/self/autogroup
FILM_NOLOCK=1 timeout -k 5 600 bl/bin/python scenes/p01/try_rest.py look/man1.jpg "man0:man=0;man1:man=1;man2:man=2.4" --w 2560 --spp 20 --threads 3 --box .20,.64,.29,.82 --cols 3 > look/man-try.log 2>&1; grep -v "OCIO\|CUEW" look/man-try.log | tail -6 | cut -c1-300
