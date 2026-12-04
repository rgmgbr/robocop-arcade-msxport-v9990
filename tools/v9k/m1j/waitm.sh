#!/bin/bash
# M1J (M1H's waitm.sh): waitm.sh CAP_S FILE... : exit 0 when every FILE exists, 4 when m1j_work is quiet for 10 min, 5 at the cap;
# beats both emulock lanes every 5 min meanwhile
SP=/private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
CAP=$1; shift; end=$((SECONDS+CAP)); last=$SECONDS; prev=""; rc=5; nb=0
while [ $SECONDS -lt $end ]; do
  all=1; for f in "$@"; do [ -e $f ] || all=0; done
  if [ $all = 1 ]; then rc=0; echo "DONE $*"; break; fi
  cur=$(find $SP/m1j_work -newermt "-60 seconds" -type f 2>/dev/null | head -1)
  if [ -n "$cur" ]; then last=$SECONDS; fi
  if [ $((SECONDS-last)) -gt 600 ]; then rc=4; echo "STALL at $SECONDS s"; break; fi
  if [ $SECONDS -ge $nb ]; then (cd $SP/v9k/m1c && python3 tools/emulock.py beat m1j >/dev/null 2>&1; python3 tools/emulock.py beat m1j --lane b >/dev/null 2>&1); nb=$((SECONDS+300)); fi
  sleep 15
done
for f in "$@"; do [ -e $f ] && echo "have $f" || echo "missing $f"; done
exit $rc
