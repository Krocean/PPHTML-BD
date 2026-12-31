#!/bin/bash
# hang.sh pid out-folder name : what the graphics process of WebKit is waiting for, and what everybody else does in that moment
echo "$(date +%H:%M:%S) hang.sh $1 $3" >> "$2/hang.txt"
sudo -n sample "$1" 2 10 -mayDie -file "$2/hang-$3-gpu.txt" >>"$2/hang.txt" 2>&1
[ -e "$2/hang-all.txt.gz" ] || { sudo -n spindump -notarget 2 20 -file "$2/hang-all.txt" >>"$2/hang.txt" 2>&1; sudo -n chown "$(id -u)" "$2"/hang-* 2>/dev/null; gzip -9 "$2/hang-all.txt"; }
sudo -n chown "$(id -u)" "$2"/hang-* 2>/dev/null; echo "$(date +%H:%M:%S) done" >> "$2/hang.txt"
