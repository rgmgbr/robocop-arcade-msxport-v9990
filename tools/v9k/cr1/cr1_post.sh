#!/bin/bash
# tools/v9k/cr1/cr1_post.sh (CR1): K4m's verification numbers (tools/v9k/m1h/post.sh's) for tools/v9k/cr1/cr1_go.tcl's
# run folders: pictures over 16 (k4i_pics.txt), ED-209's arrival, holds and never came (k4i_log.py), the pace
# (pictures a second with the intervals' mean, sd and max: TM2F's walk at 32-46 s and 60-72 s, PG at 60-72 s and 74-86 s)
K=$(cd "$(dirname "$0")/../../.." && pwd); P=$HOME/.venvs/msxports/bin/python; cd "$K"
sp() { awk -v a=$2 -v b=$3 -v n=$4 -v c=$5 '($1==c||c=="") {t=$n+0} ($1==c||c=="") && t>=a && t<b {if(p){d=(t-p)*1000; k++; s+=d; ss+=d*d; if(d>m)m=d} p=t} END{if(k){mu=s/k; printf "%g-%g s: %.2f pictures/s, intervals %.1f %.1f %.1f ms\n", a, b, 1000/mu, mu, sqrt(ss/k-mu*mu), m}}' $1; }
for d in "$@"; do
  echo "### $(basename $d) $( [ -f $d/v9r_res.txt ] && echo done || echo NOT-DONE ) $( [ -f $d/k4g_stalled.txt ] && echo STALLED )"
  [ -f $d/k4i_pics.txt ] && awk '{if($3>m)m=$3; if($3>16)o++} END{printf "pictures %d most %d over16 %d\n", NR, m, o}' $d/k4i_pics.txt
  [ -f $d/k4i_pics.txt ] && awk '$3>16{printf "  over %s tick %s %d line %d\n",$1,$2,$3,$4}' $d/k4i_pics.txt | head -3
  [ -f $d/k4j_ed.txt ] && awk '{c=$4} $1=="B"||$1=="P"||$1=="W"||$1=="AP"||$1=="EI" {if(c==1536 && !e){e=$3}} $1=="N"{printf "ED_PH2 t %s tick %s cam-end tick %s -> %d ticks, entrance waited %s\n",$2,$3,e,$3-e,$5; e=0}' $d/k4j_ed.txt | head -3
  $P -I tools/v9k/k4i/k4i_log.py $d 2>&1 | grep "holds/ticks\|never came\|still queued" | cut -c1-220
  [ -f $d/k4l_prof.txt ] && { echo -n "T "; sp $d/k4l_prof.txt 32 46 2 P; echo -n "T "; sp $d/k4l_prof.txt 60 72 2 P; }
  if [ -f $d/k4i_pics.txt ] && [ "${d##*_}" = PG ]; then echo -n "PG "; sp $d/k4i_pics.txt 60 72 1 ""; echo -n "PG "; sp $d/k4i_pics.txt 74 86 1 ""; fi
done
