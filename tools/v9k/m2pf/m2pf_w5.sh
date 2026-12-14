#!/bin/bash
# tools/v9k/m2pf/m2pf_w5.sh RUNS (m2pf, 2026-12-13): the 5 s windows' tables of m2pf's courses (RUNS: W/m2pf_runs,
# batch a: m2clear, m2clears, m2quiets, m2quiet on 8ef8f9db; batch b: KRGF, TLE, TLC), by class, into RUNS/t/*_w5.txt.
# The spans (emulated s) are the courses' own events (m2c_log.txt's B, ED_PH and FL_CLEAR; cr2_log.txt's PH lines).
set -e
cd "$(dirname "$0")/../../.."
R=$1; S=$R/p44/game_v9k_test44; mkdir -p $R/t
p() { python3 -I tools/v9k/m2pf/m2pf_prof.py $S "$@"; }
p $R/a/prof/m2pf_01.txt --auto5 40.5746 123.626 --top 0 > $R/t/clr_w5.txt
p $R/a/prof/m2pf_02.txt --auto5 40.5744 123.626 --top 0 > $R/t/cls_w5.txt
p $R/a/prof/m2pf_03.txt --auto5 40.5744 81.4776 --top 0 > $R/t/qus_w5.txt
p $R/a/prof/m2pf_04.txt --auto5 40.5746 81.4465 --top 0 > $R/t/qui_w5.txt
p $R/b/prof/m2pf_01.txt --auto5 39.03 84.605 --top 0 > $R/t/krgf_street_w5.txt
p $R/b/prof/m2pf_01.txt --auto5 86.776 129.0026 --top 0 > $R/t/krgf_fight_w5.txt
p $R/b/prof/m2pf_02.txt --auto5 38.87 79.982 --top 0 > $R/t/tle_street_w5.txt
p $R/b/prof/m2pf_02.txt --auto5 82.139 133.379 --top 0 > $R/t/tle_fight_w5.txt
p $R/b/prof/m2pf_03.txt --auto5 38.87 119.256 --top 0 > $R/t/tlc_w5.txt
# The van's windows by routine (the six heaviest of each class): T (ED_PH 1) to the van's arrival (ED_PH 2), the
# fight's first 5 s, the passengers' second 5 s window (m2c_log.txt's von 3 from 102.979 s).
p $R/a/prof/m2pf_01.txt --win 84.1113 86.2568 86.2568 91.2568 107.98 112.98 --top 6 > $R/t/van_clr.txt
p $R/a/prof/m2pf_02.txt --win 84.1113 86.2568 86.2568 91.2568 107.98 112.98 --top 6 > $R/t/van_cls.txt
p $R/a/prof/m2pf_03.txt --win 76.394 78.547 --top 6 > $R/t/van_qus.txt
p $R/a/prof/m2pf_04.txt --win 76.373 78.481 --top 6 > $R/t/van_qui.txt
for f in clr cls qus qui krgf_street krgf_fight tle_street tle_fight tlc; do
  printf "%-12s " $f; grep "^===" $R/t/${f}_w5.txt | awk '{printf "%s/%s ", $6, $8}' | sed "s/\/s,//g"; echo
done
