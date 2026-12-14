#!/bin/sh
# tools/v9k/m2t47/lwait47.sh DONEFILE CAPSECONDS LANE (m2t47; m2v46's lwait.sh under m2t47's name): waits for a lane's
# done file, beating m2t47's lane lock and writing a line to the runs folder's progress.txt every 60 s; exit 4 at the cap
cd "$(dirname "$0")/../../.."
i=0
while [ $i -lt "$2" ]; do
  [ -f "$1" ] && exit 0
  python3 -I tools/emulock.py beat m2t47 --lane "$3" >/dev/null 2>&1
  [ $((i % 60)) -eq 0 ] && echo "$(date '+%F %T') m2t47 lane $3: waiting for $1 ($i s)" >> /Users/rodrigogarcia/msxports-work/v9k/m2t47_runs/progress.txt
  sleep 15; i=$((i + 15))
done
exit 4
