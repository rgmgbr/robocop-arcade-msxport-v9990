#!/bin/sh
# tools/v9k/m2y/cmp1.sh RUN (m2y; m2pf2's cmp1.sh): map 1's by-tick checks of run folder RUN (TLC, TLE, KRGF, I, IS) against
# 4a1214b1, the brief's baseline), then TLGR's new game (m2r3_tlg.py) against TLE's play 1
W=/Users/rodrigogarcia/msxports-work/v9k; C=$W/m2y; B=$W/m2j2_runs/m1; RUN=$1
LB0=$W/m2j2_runs/w3/p/game_v9k_test44.labels; LB=$W/m2y_runs/f1/game_v9k_test44.labels
cd $C
for k in TLC TLE; do
  echo "== $k vs m2j2_runs/m1"
  python3 tools/v9k/m2a/m2a_tlc.py $B/$k $RUN/$k $LB0 $LB 2>&1 | grep -i -E 'differ|tick|frames|equal|E line|fault|play' | head -12
done
echo "== KRGF vs m2j2_runs/m1 (equal prefix, first difference)"
python3 tools/v9k/m2r/m2r_cmp.py $B/KRGF $RUN/KRGF 2>&1 | grep -E 'equal|^   [AB]' | head -24
for k in I IS; do echo "== $k vs m2j2_runs/m1"; python3 tools/v9k/m2k2/krgfcmp.py $B/$k $RUN/$k 2>&1 | tail -8; done
echo "== TLGR's new game vs TLE's play 1 (this run)"
rm -rf $RUN/TLGRn; python3 tools/v9k/m2r3/m2r3_tlg.py $RUN/TLGR $RUN/TLGRn 2>&1 | tail -4
python3 tools/v9k/m2a/m2a_tlc.py $RUN/TLE $RUN/TLGRn $LB $LB 2>&1 | grep -i -E 'differ|tick|frames|equal|E line|fault|play|RAM' | head -16
