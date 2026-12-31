# 다 그린 영화 하나를 받는 일을 한 번에:  bash k/after.sh t12 "11>12" "0,.2,.4,.6,1,1.5,2,2.38" ["덱에서 볼 때들"]
#   장 수와 번쩍임 → 순간들(look/<이름>-film.jpg) → 덱에 굽기(H.264 다음 AV1) → 덱 안에서 본 모습(look/<이름>-deck.jpg)
cd /tmp/claude-0/s/062179889096/scratchpad/y26; echo -8 > /proc/self/autogroup; echo 500 > /proc/self/oom_score_adj; n=$1; w=$2; T=$3; D=${4:-$3}; P=bl/bin/python; M=deck/media/$n.mp4; N=${BAKE:-$n}
echo "$n $(ffprobe -v error -count_frames -show_entries stream=nb_read_frames,width,height,r_frame_rate -of csv=p=0 film/$n.mp4)"
$P k/flick.py film/$n.mp4 2>&1 | tail -1 &
$P scenes/try/grab.py film/$n.mp4 look/$n-film.jpg $T 4 640 2>&1 | tail -1 &
touch /dev/shm/after-$n; (cd tools && nice -n 5 ../$P media.py new ../film ../deck/media --only $n $BAKEARGS > ../look/$n-bake.txt 2>&1; echo "구웠다 $(date -u +%H:%M)" >> ../look/$n-bake.txt) & B=$!
for i in $(seq 1 200); do [ $M -nt /dev/shm/after-$n ] && [ -z "$(find $M -newermt '-2 seconds')" ] && break; kill -0 $B 2>/dev/null || break; sleep 1; done
wait %1 %2 2>/dev/null; [ -n "$w" ] && timeout -k 5 150 bash k/tease.sh "$w@$D;${w#*>}" $n-deck.jpg --cols 4 --cell 640 --w 1280 2>&1 | tail -1
ls -la --time-style=+%H:%M film/$n.mp4 $M look/$n-film.jpg look/$n-deck.jpg 2>/dev/null | awk '{print $5,$6,$7}'; echo "볼 것이 다 됐다 $(date -u +%H:%M)"; wait $B; tail -3 look/$n-bake.txt; ls -la --time-style=+%H:%M deck/media/win/$n.mp4 | awk '{print $5,$6,$7}'
