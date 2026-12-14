#!/bin/sh
# lwait.sh DONEFILE CAPSECONDS LANE: waits for a lane's done file, beating m2pf's lane lock; exit 4 at the cap
cd /Users/rodrigogarcia/msxports-work/v9k/m2pf
i=0
while [ $i -lt "$2" ]; do
  [ -f "$1" ] && exit 0
  python3 -I tools/emulock.py beat m2pf --lane "$3" >/dev/null 2>&1
  echo "$(date '+%H:%M:%S') m2pf lane $3: waiting for $1 ($i s)" >> /Users/rodrigogarcia/msxports-work/v9k/m2pf_runs/progress.txt
  sleep 30; i=$((i + 30))
done
exit 4
