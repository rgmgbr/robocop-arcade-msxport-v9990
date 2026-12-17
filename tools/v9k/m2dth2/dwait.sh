#!/bin/sh
# tools/v9k/m2dth2/dwait.sh DONEFILE CAPSECONDS (m2dth2; m2dth's dwait.sh): waits for a lane's done file, beating m2dth2's
# lane lock (lane a) and writing a line to W/m2dth2_runs/progress.txt every 60 s; exit 4 at the cap
cd "$(dirname "$0")/../../.."
i=0
while [ $i -lt "$2" ]; do
  [ -f "$1" ] && exit 0
  python3 -I tools/emulock.py beat m2dth2 --lane a >/dev/null 2>&1
  [ $((i % 60)) -eq 0 ] && echo "$(date '+%F %T') m2dth2 lane a: waiting for $1 ($i s)" >> "$HOME/msxports-work/v9k/m2dth2_runs/progress.txt"
  sleep 5; i=$((i + 5))
done
exit 4
