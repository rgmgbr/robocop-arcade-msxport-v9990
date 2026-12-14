#!/bin/bash
# tools/v9k/m2pf2/m2pf2_rts.sh (m2pf2): each saving's routines (S1 m3_sbx's early miss, S2 sdt_go's far objects, S3
# x7_run's free blocks) in ms a second and a tick, by build and machine, over the windows given as T0:T1 (GT then ST).
# usage (in the runs folder): m2pf2_rts.sh GT_T0 GT_T1 ST_T0 ST_T1
R=/Users/rodrigogarcia/msxports-work/v9k/m2pf2/tools/v9k/m2pf2/m2pf2_rt.py
S1N="m3_sbx th_sboxes m5h_far m5_far m5f_in m5f_nc m5_miss"
S2N="sdt_go sdt0 sdt1 sdt_n sdt2"
S3N="x7_run x7r_n x7_one"
for m in GT ST; do
  if [ $m = GT ]; then t0=$1; t1=$2; L="b0:b0r/prof/m2pf_01 s1:mb1/prof/m2pf_01 s12:mb1/prof/m2pf_03 s123:mb1/prof/m2pf_05"
  else t0=$3; t1=$4; L="b0:b0r/prof/m2pf_02 s1:mb1/prof/m2pf_02 s12:mb1/prof/m2pf_04 s123:mb1/prof/m2pf_06"; fi
  for e in $L; do b=${e%%:*}; p=${e#*:}.txt
    for g in S1N S2N S3N; do echo "$m $b $g $(python3 $R $b/game_v9k_test44 $p $t0 $t1 ${!g})"; done
  done
done
