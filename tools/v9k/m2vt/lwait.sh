#!/bin/sh
# tools/v9k/m2vt/lwait.sh DONEFILE CAPSECONDS (m2vt; m2s16's lwait.sh): waits for a lane's done file, beating m2vt's lane
# a lock and writing a line to W/m2vt_runs/progress.txt every 120 s; exit 4 at the cap
cd "$(dirname "$0")/../../.."
i=0
while [ $i -lt "$2" ]; do
  [ -f "$1" ] && exit 0
  python3 -I tools/emulock.py beat m2vt --lane a >/dev/null 2>&1
  [ $((i % 120)) -eq 0 ] && echo "$(date '+%F %T') m2vt lane a: waiting for $1 ($i s)" >> /Users/rodrigogarcia/msxports-work/v9k/m2vt_runs/progress.txt
  sleep 15; i=$((i + 15))
done
exit 4
