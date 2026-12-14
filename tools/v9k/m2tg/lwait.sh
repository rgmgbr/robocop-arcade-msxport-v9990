#!/bin/sh
# tools/v9k/m2tg/lwait.sh DONEFILE CAPSECONDS LANE (m2tg; m2pf3's lwait.sh): waits for a lane's done file, beating
# m2pf3's lane lock and writing a line to the runs folder's progress.txt every 60 s; exit 4 at the cap
cd "$(dirname "$0")/../../.."
i=0
while [ $i -lt "$2" ]; do
  [ -f "$1" ] && exit 0
  python3 -I tools/emulock.py beat m2tg --lane "$3" >/dev/null 2>&1
  [ $((i % 60)) -eq 0 ] && echo "$(date '+%F %T') m2tg lane $3: waiting for $1 ($i s)" >> /Users/rodrigogarcia/msxports-work/v9k/m2tg_runs/progress.txt
  sleep 15; i=$((i + 15))
done
exit 4
