#!/bin/bash
# M1E: K4m's verification numbers for a chain (K4l/K4n's post scripts): kpost.sh PREFIX (K31_ or K32_)
SP=/private/tmp/claude-501/-Users-rodrigogarcia-Library-Mobile-Documents-com-apple-CloudDocs-Projects-VSCode-Projects-msxports/7b14b162-83e2-4077-bca6-1d4010268986/scratchpad
R=$SP/m1e_work; K=$SP/v9k/m1c; P=$HOME/.venvs/msxports/bin/python; X=$1
cd $K
for r in PG PS SP TW; do
  d=$R/$X$r; [ -d $d ] || continue
  echo "### $X$r $( [ -f $d/v9r_res.txt ] && echo done || echo NOT-DONE ) $( [ -f $d/k4g_stalled.txt ] && echo STALLED )"
  [ -f $d/k4i_pics.txt ] && awk '{if($3>m)m=$3; if($3>16)o++} END{printf "pics %d most %d over16 %d\n", NR, m, o}' $d/k4i_pics.txt
  if [ -f $d/k4j_ed.txt ]; then
    awk '{c=$4} $1=="B"||$1=="P"||$1=="W"||$1=="AP"||$1=="EI" {if(c==1536 && !e){e=$3}} $1=="N"{printf "ED_PH2 t %s tick %s cam-end tick %s -> %d ticks, entrance waited %s\n",$2,$3,e,$3-e,$5; e=0}' $d/k4j_ed.txt | head -3
  fi
  $P -I tools/v9k/k4i/k4i_log.py $d 2>&1 | grep "holds/ticks\|never came\|still queued" | cut -c1-200
done
echo "## pace"; $P -I tools/v9k/k4l/k4l_pace.py $R/${X}T $R/${X}PG 2>&1 | tail -12
sp() { awk -v a=$2 -v b=$3 -v n=$4 -v c=$5 '($1==c||c=="") {t=$n+0} ($1==c||c=="") && t>=a && t<b {if(p){d=(t-p)*1000; k++; s+=d; ss+=d*d; if(d>m)m=d} p=t} END{mu=s/k; printf "%s %g-%g: %.2f pics/s, %.1f %.1f %.1f\n", FILENAME, a, b, 1000/mu, mu, sqrt(ss/k-mu*mu), m}' $1; }
sp $R/${X}T/k4l_prof.txt 32 46 2 P; sp $R/${X}T/k4l_prof.txt 60 72 2 P; sp $R/${X}PG/k4i_pics.txt 60 72 1 ""; sp $R/${X}PG/k4i_pics.txt 74 86 1 ""
echo "## v9check TW"; $P -I tools/v9k/v9check.py $R/${X}TW $K/build/v9k/game 2>&1 | grep -o "swap_px [1-9][0-9]*\|store_bad [1-9][0-9]*\|tiles_bad [1-9][0-9]*\|canvas [1-9][0-9]*" | awk '{print $1}' | sort | uniq -c | tr '\n' ' '; echo
echo "## paltime TW"; $P -I tools/v9k/paltime.py $R/${X}TW 2>&1 | tail -2
