#!/bin/bash
# waitf.sh CAP_S FILE... : 0 when every FILE exists, 4 when the work dir is quiet for 8 min, 5 at the cap
CAP=$1; shift; end=$((SECONDS+CAP)); last=$SECONDS; prev=""; rc=5
while [ $SECONDS -lt $end ]; do
  all=1; for f in "$@"; do [ -e $f ] || all=0; done
  if [ $all = 1 ]; then rc=0; echo "DONE $*"; break; fi
  cur=$(du -sk /private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad/tm3p_work 2>/dev/null | cut -f1)
  if [ "$cur" != "$prev" ]; then prev=$cur; last=$SECONDS; fi
  if [ $((SECONDS-last)) -gt 480 ]; then rc=4; echo STALL; break; fi
  sleep 10
done
exit $rc
