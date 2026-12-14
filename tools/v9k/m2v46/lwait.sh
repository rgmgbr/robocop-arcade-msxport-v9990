#!/bin/sh
# tools/v9k/m2v46/lwait.sh DONEFILE CAPSECONDS LANE (m2v46; m2ts2's lwait.sh): waits for a lane's done file, beating
# m2v46's lane lock and writing a line to the runs folder's progress.txt every 60 s; exit 4 at the cap
cd "$(dirname "$0")/../../.."
i=0
while [ $i -lt "$2" ]; do
  [ -f "$1" ] && exit 0
  python3 -I tools/emulock.py beat m2v46 --lane "$3" >/dev/null 2>&1
  [ $((i % 60)) -eq 0 ] && echo "$(date '+%F %T') m2v46 lane $3: waiting for $1 ($i s)" >> /Users/rodrigogarcia/msxports-work/v9k/m2v46_runs/progress.txt
  sleep 15; i=$((i + 15))
done
exit 4
