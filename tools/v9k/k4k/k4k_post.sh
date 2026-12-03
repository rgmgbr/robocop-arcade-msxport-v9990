#!/bin/bash
# K4k's analysis of the verification chain (scratch)
SP=/private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
K=$SP/v9k/k4i; R=$SP/v9k/k4k_runs; P=$HOME/.venvs/msxports/bin/python
cd $K
for r in ${@:-X_L1 X_L2 X_L3 X_PG X_PS X_SP X_TW B_PG B_L1}; do
  [ -d $R/$r ] || continue
  echo "### $r $( [ -f $R/$r/v9r_res.txt ] && echo done || echo NOT-DONE ) $( [ -f $R/$r/k4g_stalled.txt ] && echo STALLED )"
  awk '{if($3>m)m=$3; if($3>16)o++} END{printf "pics %d most %d over16 %d\n", NR, m, o}' $R/$r/k4i_pics.txt
  awk '$3>16{printf "  over %s tick %s %d line %d\n",$1,$2,$3,$4}' $R/$r/k4i_pics.txt | head -4
  grep "^P \|^N " $R/$r/k4j_ed.txt 2>/dev/null | awk '$2>30' | tr '\n' ';' | cut -c1-600; echo
  echo "EI $(grep -c '^EI' $R/$r/k4j_ed.txt 2>/dev/null) AP-set $(grep '^AP' $R/$r/k4j_ed.txt 2>/dev/null | awk '$6>0' | wc -l)"
  awk '$1=="E" && ($6==31||$6==34||$6==45||$6==48) {printf "rec%d@%d ", $6, $3}' $R/$r/k4f_log.txt; echo
  $P -I tools/v9k/k4i/k4i_log.py $R/$r 2>&1 | grep "holds/ticks\|never came\|still queued" | cut -c1-200
done
