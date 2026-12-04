#!/bin/bash
# wait.sh W DIRS... : exits when every DIR/ALLDONE exists (0), or nothing changed for 8 min (4), or after 45 min (5)
W=$1; shift; end=$((SECONDS+2700)); last=$SECONDS; prev=""; rc=5
while [ $SECONDS -lt $end ]; do
  all=1; for d in "$@"; do [ -f $W/$d/ALLDONE ] || all=0; done
  if [ $all = 1 ]; then rc=0; echo "ALLDONE $*"; break; fi
  cur=$(ls -l $W/G $W/E $W/G/*/ $W/E/*/ 2>/dev/null | wc -l; ls -l $W/G/*.ev $W/E/*.ev $W/G/*.txt $W/E/*.txt 2>/dev/null | md5)
  if [ "$cur" != "$prev" ]; then prev=$cur; last=$SECONDS; fi
  if [ $((SECONDS-last)) -gt 480 ]; then rc=4; echo STALL; break; fi
  sleep 15
done
for f in $W/G/*.txt $W/E/*.txt; do echo "== ${f#$W/}"; grep -E '^(RUN|READY|PLAY|PACE|OVER|GAMEOVER|FRONT|ENTRY|MODE4|SCORE|BTOVER|END)' $f | cut -c1-90; done
cat $W/qa.txt $W/qb.txt 2>/dev/null
exit $rc
