#!/bin/bash
# slot.sh <명령 ...> : 그림 그리는 일이 한꺼번에 셋을 넘지 않게 하는 문. 자리가 나고 메모리가 3.3GB 넘게 남으면 시작한다. 메모리는 처음 25초 동안 새로 잡히므로 그동안은 다음 사람을 들이지 않는다
# SLOT=4 를 앞에 붙이면 넷째 자리(정해 준 사람만 쓴다)
echo -6 > /proc/self/autogroup 2>/dev/null; echo 500 > /proc/self/oom_score_adj
while :; do for n in ${SLOT:-1 2 3}; do exec 9>/dev/shm/slot$n.lock; if flock -n 9; then
  exec 8>/dev/shm/slot-door.lock; flock 8; until [ "$(awk '/MemAvailable/{print int($2/1000)}' /proc/meminfo)" -gt 3300 ]; do sleep 2; done
  "$@" 8>&- & p=$!; ( sleep 25 ) ; flock -u 8; wait $p; exit $?
fi; done; sleep 2; done
