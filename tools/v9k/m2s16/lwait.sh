#!/bin/sh
# tools/v9k/m2s16/lwait.sh DONEFILE CAPSECONDS LANE (m2s16; m2tg2's lwait.sh): waits for a lane's done file, beating
# m2s16's lane lock and writing a line to the runs folder's progress.txt every 120 s; exit 4 at the cap
cd "$(dirname "$0")/../../.."
i=0
while [ $i -lt "$2" ]; do
  [ -f "$1" ] && exit 0
  python3 -I tools/emulock.py beat m2s16 --lane "$3" >/dev/null 2>&1
  [ $((i % 120)) -eq 0 ] && echo "$(date '+%F %T') m2s16 lane $3: waiting for $1 ($i s)" >> /Users/rodrigogarcia/msxports-work/v9k/m2s16_runs/progress.txt
  sleep 15; i=$((i + 15))
done
exit 4
