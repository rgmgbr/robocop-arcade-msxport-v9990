#!/bin/bash
# tools/v9k/m2pf2/m2pf2_tab.sh RUNS STEM (m2pf2, 2026-12-13; m2pf's m2pf_w5.sh): the tables of one build's map 2 batch
# (tools/v9k/m2pf2/lane_m2.tcl: prof/m2pf_01.txt = m2clear, GT; m2pf_02.txt = m2clears, ST, sampled) into RUNS/t/:
# the 5 s windows from the round's start to the clear (clr_w5, cls_w5), the van's windows by routine (van_clr,
# van_cls: T to the van, the fight's first 5 s, the passengers' second 5 s) and the van's phases' rates (pace.txt).
set -e
cd "$(dirname "$0")/../../.."
R=$1; S=$2; mkdir -p $R/t
p() { python3 -I tools/v9k/m2pf/m2pf_prof.py $S "$@"; }
w() { python3 -I tools/v9k/m2pf2/m2pf2_win.py $R/$1 --what $2; }
p $R/prof/m2pf_01.txt --auto5 $(w CLR auto) --top 0 > $R/t/clr_w5.txt
p $R/prof/m2pf_02.txt --auto5 $(w CLS auto) --top 0 > $R/t/cls_w5.txt
p $R/prof/m2pf_01.txt --win $(w CLR van) --top 40 --inclass 10 > $R/t/van_clr.txt
p $R/prof/m2pf_02.txt --win $(w CLS van) --top 40 --inclass 10 > $R/t/van_cls.txt
python3 -I tools/v9k/m2j3/m2j3_pace.py $R/CLR $R/CLS > $R/t/pace.txt
for f in clr cls; do
  printf "%-4s " $f; grep "^===" $R/t/${f}_w5.txt | awk '{printf "%s/%s ", $6, $8}' | sed "s/\/s,//g"; echo
done
