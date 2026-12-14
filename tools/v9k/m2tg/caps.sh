#!/bin/bash
# tools/v9k/m2tg/caps.sh RUN (m2tg; m2pf3's tools/v9k/m2pf3/caps.sh): m2k_caps.py --raster --mamepx on every picture dump
# of W/m2tg_runs/pic/RUN/d (tools/v9k/m2pf3/lane_pic.tcl's spkNNNNN), into W/m2tg_runs/caps/RUN (and RUN.log)
W=/Users/rodrigogarcia/msxports-work/v9k
cd $W/m2tg || exit 1
D=$W/m2tg_runs/pic/$1/d
mkdir -p $W/m2tg_runs/caps
exec ~/.venvs/msxports/bin/python tools/v9k/m2k/m2k_caps.py build/v9k build/v9k/map2_m2f build/v9k/d2s_runs \
  $W/m2j2_runs/m1/TLC/p1t00400 $W/m2tg_runs/caps/$1 $D --top 32 --low build/v9k/game2/m2k3_low.json --raster \
  --mamepx --car build/v9k/map2_m2f/car.npz --pics $(cd $D && ls spk*.v9 | sed 's/\.v9$//') > $W/m2tg_runs/caps/$1.log 2>&1
