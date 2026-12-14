#!/bin/sh
# tools/v9k/m2ts2/cmp1.sh RUN [BUILDDIR] (m2ts2; m2ts.s cmp1.sh): map 1's by-tick checks of run folder RUN (TLC, TLE, KRGF, I, IS:
# tools/v9k/m2ts/lane_m1.tcl) against m2j2's (W/m2j2_runs/m1, build 4a1214b1, the baseline m2j2's brief set)
W=/Users/rodrigogarcia/msxports-work/v9k; C=$W/m2ts2; B=$W/m2j2_runs/m1; RUN=$1
LB0=$W/m2j2_runs/w3/p/game_v9k_test44.labels; LB=${2:-$W/m2ts2_runs/b2}/game_v9k_test44.labels
cd $C
for k in TLC TLE; do
  echo "== $k vs m2j2_runs/m1"
  python3 tools/v9k/m2a/m2a_tlc.py $B/$k $RUN/$k $LB0 $LB 2>&1 | grep -i -E 'differ|tick|frames|equal|E line|fault|play' | head -12
done
echo "== KRGF vs m2j2_runs/m1 (equal prefix, first difference)"
python3 tools/v9k/m2r/m2r_cmp.py $B/KRGF $RUN/KRGF 2>&1 | grep -E 'equal|^   [AB]' | head -24
for k in I IS; do echo "== $k vs m2j2_runs/m1"; python3 tools/v9k/m2k2/krgfcmp.py $B/$k $RUN/$k 2>&1 | tail -8; done
