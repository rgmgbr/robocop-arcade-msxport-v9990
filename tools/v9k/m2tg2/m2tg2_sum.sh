#!/bin/sh
# tools/v9k/m2tg2/m2tg2_sum.sh RUN (m2tg2, 2026-12-14; m2tg's m2tg_sum.sh on this clone): the gate's figures of a run
# folder's map 2 courses: the pictures over 16 (tools/v9k/m2tg/m2tg_over.py), the records (tools/v9k/m2c/m2c_ana.py
# --records against MAME's m2n for CLR, CLS and CLK, m2q for QUI and QUS: RUN/K.ana.txt), the ones never made, the
# holds, the events and the stretches' means in view.
C=/Users/rodrigogarcia/msxports-work/v9k/m2tg2; RUN=$1
cd $C
for k in CLR CLS CLK QUI QUS SHO KRGF; do
  [ -d $RUN/$k ] || continue
  echo "== $k"
  python3 -I tools/v9k/m2tg/m2tg_over.py $RUN/$k 2>&1 | head -2
  case $k in CLR|CLS|CLK) M=build/v9k/mame2/m2n;; QUI|QUS|SHO) M=build/v9k/mame2/m2q;; *) continue;; esac
  python3 -I tools/v9k/m2c/m2c_ana.py $RUN/$k $M --records > $RUN/$k.ana.txt 2>&1
  grep -E "never made|records held" $RUN/$k.ana.txt | cut -c1-300
  grep -E "^\| (T|D|S|C) \|" $RUN/$k.ana.txt | head -4 | tr '\n' ' '; echo
  sed -n '/^## by stretch/,/^## pace/p' $RUN/$k.ana.txt | grep -E "^\| [A-F] \|" | awk -F'|' '{printf "%s:%s ", $2, $4}'; echo
done
