#!/bin/bash
# do.sh p05 < 명령(파이썬)   결과가 나올 때까지 기다린다
n=$1; rm -f /dev/shm/srv-$n.out; cat > /dev/shm/srv-$n.tmp; mv /dev/shm/srv-$n.tmp /dev/shm/srv-$n.cmd
while [ ! -f /dev/shm/srv-$n.out ]; do sleep .3; done; cat /dev/shm/srv-$n.out | grep -v CUEW
