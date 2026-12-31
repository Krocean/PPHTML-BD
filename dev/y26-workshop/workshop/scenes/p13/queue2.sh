Y=/tmp/claude-0/s/062179889096/scratchpad/y26; cd $Y/scenes/p13
until grep -q '^real' ../t13/log-film.txt; do sleep 1; done
(time $Y/bl/bin/python x13-turn.py --spp 5) > log-xfilm.txt 2>&1
(time $Y/bl/bin/python lantern.py --w 960 --spp 8 --out $Y/look/p13-lantern-c.jpg --guide) > log-l.txt 2>&1
(time $Y/bl/bin/python lantern.py --w 640 --spp 12 --lit 0 --out $Y/look/p13-dark-a.jpg) > log-d.txt 2>&1
(time $Y/bl/bin/python sea.py --w 640 --spp 12 --out $Y/look/p13-sea-b.jpg --guide) > log-s.txt 2>&1
